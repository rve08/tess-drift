"""51-ds3-b: ASAS-3 catalogue + light-curve fetch, ONE request at a time.

Every returned light-curve block's #ra=/#dec= is checked against the TIC
position.  Outputs under cache/kill_four_tippers/asas3/.
"""
from __future__ import annotations

import json
import pathlib
import re
import time

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_four_tippers" / "asas3"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "requests.jsonl"
CAT_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cat_input"
LC_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data"
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek3/1.0 (research; ASAS-3; sequential)"})
TIC = pd.read_csv(TEAM / "cache" / "kill_four_tippers" / "tic_info.csv", dtype={"ID": str})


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
    for _, row in TIC.iterrows():
        tic = str(row.ID)
        ra, dec = float(row.ra), float(row.dec)
        cat = OUT / f"catalog_{tic}.html"
        if not (cat.exists() and cat.stat().st_size > 100):
            data = dict(source="asas3", coo=f"{ra / 15.0:.6f} {dec:.6f}", equinox="2000",
                        nmin="4", box="60", submit="Search")
            time.sleep(4.0)
            t0 = time.time()
            try:
                r = s.post(CAT_URL, data=data, timeout=120)
                log({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": "catalog",
                     "tic": tic, "status": r.status_code, "bytes": len(r.content),
                     "sec": round(time.time() - t0, 1)})
                print("CAT", tic, r.status_code, len(r.content), round(time.time() - t0, 1), flush=True)
                if r.status_code == 200 and len(r.content) > 200:
                    cat.write_bytes(r.content)
                else:
                    print("  catalog failed", flush=True)
                    continue
            except Exception as exc:
                log({"kind": "catalog", "tic": tic, "error": repr(exc)[:200]})
                print("CAT ERR", repr(exc)[:120], flush=True)
                continue
        html = cat.read_text(encoding="utf-8", errors="replace")
        pat = re.compile(r"asas_variable/([0-9]{6}[+-][0-9]{4}\.[0-9]),asas3[^>]*>([^<]*)</a>\s*([0-9.]+)\s+([0-9.]+)\s+(\d+)")
        rows = []
        for m in pat.finditer(html):
            idstr, label, mag, err, nobs = m.groups()
            cra, cdec = parse_asas_id(idstr)
            rows.append(dict(id=idstr, label=label, mag=float(mag), err=float(err), nobs=int(nobs),
                             ra=cra, dec=cdec, sep_arcsec=sep_arcsec(ra, dec, cra, cdec)))
        if not rows:
            for m in re.finditer(r"([0-9]{6}[+-][0-9]{4}\.[0-9])", html):
                idstr = m.group(1)
                cra, cdec = parse_asas_id(idstr)
                rows.append(dict(id=idstr, label="?", mag=np.nan, err=np.nan, nobs=0,
                                 ra=cra, dec=cdec, sep_arcsec=sep_arcsec(ra, dec, cra, cdec)))
        dd = {}
        for z in rows:
            if z["id"] not in dd or z["nobs"] > dd[z["id"]]["nobs"]:
                dd[z["id"]] = z
        matches = sorted(dd.values(), key=lambda z: z["sep_arcsec"])
        print("=== catalogue", tic, "matches", len(matches), flush=True)
        for z in matches[:8]:
            print("   ", z, flush=True)
        (OUT / f"matches_{tic}.json").write_text(json.dumps(matches, indent=1))
        for z in [q for q in matches if q["sep_arcsec"] <= 45.0][:6]:
            idstr = z["id"]
            fn = OUT / f"asas3_{tic}_{idstr}.txt"
            if fn.exists() and fn.stat().st_size > 500 and "LIGHT CURVE BEGINS" in fn.read_text(encoding="utf-8", errors="replace"):
                txt = fn.read_text(encoding="utf-8", errors="replace")
            else:
                time.sleep(4.0)
                url = LC_URL + "?" + idstr.replace("+", "%2B") + ",asas3"
                try:
                    r = s.get(url, timeout=120)
                    log({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": "lc",
                         "tic": tic, "id": idstr, "status": r.status_code, "bytes": len(r.content),
                         "sec": 0})
                    print("  LC", tic, idstr, r.status_code, len(r.content), flush=True)
                    if r.status_code != 200 or len(r.content) < 500:
                        continue
                    txt = r.content.decode("utf-8", errors="replace")
                    fn.write_text(txt, encoding="utf-8")
                except Exception as exc:
                    log({"kind": "lc", "tic": tic, "id": idstr, "error": repr(exc)[:200]})
                    continue
            if "LIGHT CURVE BEGINS" not in txt:
                print("   bad response", flush=True)
                continue
            blocks = parse_blocks(txt)
            checks = []
            for b in blocks:
                m = b["meta"]
                if "ra" not in m or "dec" not in m:
                    continue
                try:
                    bra = float(m["ra"].split()[0]) * 15.0
                    bdec = float(m["dec"].split()[0])
                    checks.append(dict(desig=m.get("desig"), ra_deg=bra, dec_deg=bdec,
                                       sep_from_tic_arcsec=sep_arcsec(bra, bdec, ra, dec),
                                       rows=b["rows"], ndata=m.get("ndata"), dataset=m.get("dataset")))
                except Exception as exc:
                    checks.append(dict(desig=m.get("desig"), parse_error=repr(exc)[:80]))
            (OUT / f"check_{tic}_{idstr}.json").write_text(json.dumps(checks, indent=1))
            good = [c for c in checks if c.get("sep_from_tic_arcsec", 99) < 2.0]
            print("    blocks", len(checks), "within 2 arcsec of TIC:", len(good),
                  "nearest:", round(min([c.get("sep_from_tic_arcsec", 99) for c in checks], default=99), 2),
                  flush=True)


if __name__ == "__main__":
    main()
