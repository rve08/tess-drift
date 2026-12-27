"""57-ds3-a: own ASAS-3 catalogue + light-curve fetch for TIC 66033395 (sequential)."""
from __future__ import annotations

import json
import pathlib
import re
import time

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "asas3"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "requests.jsonl"
CAT_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cat_input"
LC_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data"
RA, DEC = 114.79744120531892, -1.8714502105018038
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek3/1.0 (research; ASAS-3; sequential)"})


def log(e):
    with LOG.open("a", encoding="utf-8") as h:
        h.write(json.dumps(e) + "\n")


def parse_asas_id(idstr):
    m = re.match(r"^(\d\d)(\d\d)(\d\d)([+-])(\d\d)(\d\d)\.(\d)$", idstr.strip())
    if not m:
        return np.nan, np.nan
    hh, mm, ss, sign, dd, dm, tenth = m.groups()
    ra = (int(hh) + int(mm) / 60.0 + int(ss) / 3600.0) * 15.0
    dec = int(dd) + (int(dm) + int(tenth) / 10.0) / 60.0
    if sign == "-":
        dec = -dec
    return ra, dec


def sep_arcsec(ra1, dec1, ra2, dec2):
    c = np.radians(0.5 * (dec1 + dec2))
    return float(3600.0 * np.hypot((ra1 - ra2) * np.cos(c), dec1 - dec2))


def parse_blocks(text):
    blocks = []
    cur = None
    for ln in text.splitlines():
        if ln.startswith("#dataset="):
            if cur is not None:
                blocks.append(cur)
            cur = {"meta": {}, "rows": 0}
            continue
        if cur is None:
            continue
        if ln.startswith("#") and "=" in ln and not ln.startswith("#dataset="):
            k, v = ln[1:].split("=", 1)
            cur["meta"][k.strip()] = v.strip()
        elif ln.strip() and not ln.startswith("#"):
            cur["rows"] += 1
    if cur is not None:
        blocks.append(cur)
    return blocks


def main():
    cat = OUT / "catalog.html"
    if not (cat.exists() and cat.stat().st_size > 100):
        data = dict(source="asas3", coo=f"{RA / 15.0:.6f} {DEC:.6f}", equinox="2000",
                    nmin="4", box="60", submit="Search")
        time.sleep(4.0)
        r = s.post(CAT_URL, data=data, timeout=120)
        log({"kind": "catalog", "status": r.status_code, "bytes": len(r.content)})
        print("CAT", r.status_code, len(r.content), flush=True)
        if r.status_code == 200 and len(r.content) > 200:
            cat.write_bytes(r.content)
    html = cat.read_text(encoding="utf-8", errors="replace")
    pat = re.compile(r"asas_variable/([0-9]{6}[+-][0-9]{4}\.[0-9]),asas3[^>]*>([^<]*)</a>\s*([0-9.]+)\s+([0-9.]+)\s+(\d+)")
    rows = []
    for m in pat.finditer(html):
        idstr, label, mag, err, nobs = m.groups()
        cra, cdec = parse_asas_id(idstr)
        rows.append(dict(id=idstr, label=label, mag=float(mag), err=float(err), nobs=int(nobs),
                         ra=cra, dec=cdec, sep_arcsec=sep_arcsec(RA, DEC, cra, cdec)))
    if not rows:
        for m in re.finditer(r"([0-9]{6}[+-][0-9]{4}\.[0-9])", html):
            idstr = m.group(1)
            cra, cdec = parse_asas_id(idstr)
            rows.append(dict(id=idstr, label="?", mag=np.nan, err=np.nan, nobs=0,
                             ra=cra, dec=cdec, sep_arcsec=sep_arcsec(RA, DEC, cra, cdec)))
    print("catalogue matches", len(rows), flush=True)
    dd = {}
    for z in rows:
        if z["id"] not in dd or z["nobs"] > dd[z["id"]]["nobs"]:
            dd[z["id"]] = z
    matches = sorted(dd.values(), key=lambda z: z["sep_arcsec"])
    for z in matches[:12]:
        print("  ", z, flush=True)
    (OUT / "matches.json").write_text(json.dumps(matches, indent=1, default=str))
    for z in [q for q in matches if q["sep_arcsec"] <= 45.0][:6]:
        idstr = z["id"]
        fn = OUT / f"asas3_{idstr}.txt"
        if fn.exists() and fn.stat().st_size > 500 and "LIGHT CURVE BEGINS" in fn.read_text(encoding="utf-8", errors="replace"):
            txt = fn.read_text(encoding="utf-8", errors="replace")
        else:
            time.sleep(4.0)
            url = LC_URL + "?" + idstr.replace("+", "%2B") + ",asas3"
            r = s.get(url, timeout=120)
            log({"kind": "lc", "id": idstr, "status": r.status_code, "bytes": len(r.content)})
            print("  LC", idstr, r.status_code, len(r.content), flush=True)
            if r.status_code != 200 or len(r.content) < 500:
                continue
            txt = r.content.decode("utf-8", errors="replace")
            fn.write_text(txt, encoding="utf-8")
        print("   lines", len(txt.splitlines()), "has LC", "LIGHT CURVE BEGINS" in txt, flush=True)
        blocks = parse_blocks(txt)
        for b in blocks:
            m = b["meta"]
            print("    block", {k: m.get(k) for k in ["desig", "ra", "dec", "ndata", "dataset"]},
                  "rows", b["rows"], flush=True)


if __name__ == "__main__":
    main()
