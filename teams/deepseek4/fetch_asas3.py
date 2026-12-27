"""Sequential ASAS-3 catalogue search and light-curve retrieval (job 63-ds4-a)."""
import html
import os
import re
import sys
import time
import pandas as pd
import requests
import netlog

TEAM = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(TEAM, "cache", "second_dip")
os.makedirs(OUT, exist_ok=True)
BASE = "https://www.astrouw.edu.pl"
SEARCH = BASE + "/cgi-asas/asas_cat_input"
TICS = ["441738417", "170185718", "387107961", "176615103", "187261476", "430002604", "431878376"]


def stream_post(tic, label, url, data, dest):
    """ASAS-3 returns truncated chunked responses; keep the complete ASCII payload."""
    t0 = time.time()
    raw = b""
    err = ""
    status = "ERR"
    try:
        r = requests.post(url, data=data, headers={"Accept-Encoding": "identity", "Connection": "close"},
                          stream=True, timeout=(20, 120))
        status = r.status_code
        try:
            for chunk in r.iter_content(65536, decode_unicode=False):
                raw += chunk
        except Exception as exc:
            err = repr(exc)
    except Exception as exc:
        err = repr(exc)
    if raw:
        with open(dest, "wb") as f:
            f.write(raw)
    netlog.log_request("asas3", tic, label, "POST", url, status, len(raw), "",
                       "elapsed=%.2fs %s" % (time.time() - t0, err[:100]))
    return status, raw, err


def main():
    info = pd.read_csv(os.path.join(TEAM, "unsearched_ranked.csv"), dtype={"tic": str})
    info["tic"] = info["tic"].str.replace(r"\.0$", "", regex=True)
    info = info.set_index("tic")
    todo = sys.argv[1:] or TICS
    for tic in todo:
        ra, dec = float(info.loc[tic, "ra"]), float(info.loc[tic, "dec"])
        post = {"source": "asas3", "coo": "%0.8f %0.8f" % (ra / 15.0, dec),
                "equinox": "2000", "nmin": "4", "box": "25", "submit": "Search"}
        r = netlog.get("asas3", tic, "catalogue_search", SEARCH, method="POST", data=post)
        search_dest = os.path.join(OUT, "asas3_search_%s.html" % tic)
        with open(search_dest, "wb") as f:
            f.write(r.content)
        text = r.text
        plain = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text)))
        m = re.search(r'href=["\']?(/cgi-asas/asas_variable/[^ >"\']+)', text, re.I)
        if not m:
            print(tic, r.status_code, "NO MATCH", plain[:250].encode("ascii", "replace").decode(), flush=True)
            time.sleep(2)
            continue
        tail = m.group(1)
        url = BASE + tail if tail.startswith("/") else tail
        r2 = netlog.get("asas3", tic, "lightcurve_link", url)
        with open(os.path.join(OUT, "asas3_link_%s.html" % tic), "wb") as f:
            f.write(r2.content)
        m2 = re.search(r"ACTION=(/cgi-asas/asas_cgi_get_data\?[^ >]+)", r2.text, re.I)
        m3 = re.search(r"NAME=desig[^>]*VALUE=([^ >]+)", r2.text, re.I)
        if not m2 or not m3:
            print(tic, "link did not contain data form", flush=True)
            time.sleep(2)
            continue
        data_url = BASE + m2.group(1).strip("\"'")
        desig = m3.group(1).strip("\"'")
        dest = os.path.join(OUT, "asas3_%s.dat" % tic)
        status, raw, err = stream_post(tic, "lightcurve_data", data_url,
                                       {"desig": desig, "GetData": "GetData"}, dest)
        print(tic, r.status_code, "link", tail, "data", status, len(raw), err[:80], flush=True)
        time.sleep(2)


if __name__ == "__main__":
    main()
