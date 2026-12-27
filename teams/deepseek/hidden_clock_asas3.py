"""ASAS-3 light curves for the ten highest-ranked average-clock leads.

One request at a time, >=2 s spacing.  Catalog match within 30 arcsec; the
#ra=/#dec= lines of every dataset are checked against the target position.
"""
from __future__ import annotations
import json, pathlib, re, time
import numpy as np, pandas as pd, requests

import old_asas_discs_asas3 as A

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "hidden_clock" / "asas3"
ROOT.mkdir(parents=True, exist_ok=True)
REQLOG = TEAM / "cache" / "hidden_clock" / "asas3_requests.jsonl"
CAT_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cat_input"
LC_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?{id},asas3"
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek/1.0 (research; ASAS-3)"})


def http(method, url, **kw):
    for k in range(3):
        try:
            t0 = time.time()
            r = s.request(method, url, timeout=90, **kw)
            with REQLOG.open("a", encoding="utf-8") as h:
                h.write(json.dumps(dict(t=time.time(), url=url, status=r.status_code,
                                        bytes=len(r.content), sec=round(time.time() - t0, 2))) + "\n")
            print("  HTTP", r.status_code, len(r.content), flush=True)
            if r.status_code == 200:
                return r
        except Exception as e:
            print("  err", repr(e)[:200], flush=True)
        time.sleep(4 + 4 * k)
    return None


def dataset_coords(text):
    out = []
    cur = {}
    for ln in text.splitlines():
        if ln.startswith("#dataset="):
            if cur:
                out.append(cur)
            cur = {"dataset": ln}
        elif ln.startswith("#ra=") and cur:
            m = re.search(r"#ra=\s*([0-9.+\-]+)", ln)
            if m:
                # ASAS-3 #ra= is in hours; compare positions in degrees.
                cur["ra"] = float(m.group(1)) * 15.0
        elif ln.startswith("#dec=") and cur:
            m = re.search(r"#dec=\s*([0-9.+\-]+)", ln)
            if m:
                cur["dec"] = float(m.group(1))
    if cur:
        out.append(cur)
    return out


def main():
    top = pd.read_csv(TEAM / "hidden_in_the_clock_top10.csv")
    status = []
    for _, row in top.iterrows():
        tic = int(row.tic); ra = float(row.ra); dec = float(row.dec)
        out = ROOT / str(tic); out.mkdir(exist_ok=True)
        st = dict(tic=tic, ra=ra, dec=dec)
        cat_path = out / "catalog.html"
        if cat_path.exists() and cat_path.stat().st_size > 100:
            html = cat_path.read_text(encoding="utf-8", errors="replace")
        else:
            r = http("POST", CAT_URL, data=dict(
                source="asas3", coo=f"{ra/15.0:.6f} {dec:.6f}",
                equinox="2000", nmin="4", box="30", submit="Search"))
            if r is None:
                st.update(status="catalog_request_failed"); status.append(st); continue
            cat_path.write_text(r.text, encoding="utf-8", errors="replace")
            html = r.text
            time.sleep(2.0)
        matches = A.parse_catalog(html, ra, dec, radius_arcsec=30.0)
        st["n_matches"] = len(matches)
        st["matches"] = matches[:5]
        if not matches:
            st.update(status="no_asas3_match")
            (out / "state.json").write_text(json.dumps(st, indent=1, default=str), encoding="utf-8")
            status.append(st); print(tic, st["status"], flush=True); continue
        prim = matches[0]
        st["asas_id"] = prim["asas_id"]; st["sep_arcsec"] = prim["sep_arcsec"]
        st["cat_mag"] = prim["cat_mag"]
        lc_path = out / "lc.txt"
        if not (lc_path.exists() and lc_path.stat().st_size > 500):
            r = http("GET", LC_URL.format(id=prim["asas_id"]))
            if r is None:
                st.update(status="lc_request_failed")
                (out / "state.json").write_text(json.dumps(st, indent=1, default=str), encoding="utf-8")
                status.append(st); continue
            lc_path.write_bytes(r.content)
            time.sleep(2.0)
        text = lc_path.read_text(encoding="utf-8", errors="replace")
        if "LIGHT CURVE BEGINS" not in text:
            st.update(status="bad_lc_response")
            (out / "state.json").write_text(json.dumps(st, indent=1, default=str), encoding="utf-8")
            status.append(st); continue
        cs = dataset_coords(text)
        seps = [A.angular_sep_arcsec(ra, dec, c["ra"], c["dec"]) for c in cs if "ra" in c and "dec" in c]
        st["n_datasets"] = len(cs)
        st["dataset_sep_max"] = float(max(seps)) if seps else None
        st["dataset_sep_min"] = float(min(seps)) if seps else None
        st["coords_ok"] = bool(seps) and max(seps) < 30.0
        d = A.parse_lightcurve(text, prim["asas_id"])
        d.to_csv(out / "good.csv", index=False)
        st["n_good"] = int(len(d))
        st["t_min"] = float(d.btjd.min()) if len(d) else None
        st["t_max"] = float(d.btjd.max()) if len(d) else None
        st["status"] = "ok" if len(d) >= 30 else ("too_few_points" if len(d) else "no_good_points")
        (out / "state.json").write_text(json.dumps(st, indent=1, default=str), encoding="utf-8")
        status.append(st)
        print(tic, st["status"], "id", st.get("asas_id"), "sep", round(st.get("sep_arcsec", 999), 1),
              "n", st.get("n_good"), "datasets", st.get("n_datasets"),
              "coords_ok", st.get("coords_ok"), flush=True)
    pd.DataFrame([{k: v for k, v in s.items() if k != "matches"} for s in status]).to_csv(
        TEAM / "hidden_clock_asas3_status.csv", index=False)


if __name__ == "__main__":
    main()
