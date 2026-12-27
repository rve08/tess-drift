"""48-ds2-0: ASAS-3 catalogue match and light curves, ONE request at a time.

Verifies #ra= / #dec= in every returned light-curve file against the requested
ASAS-3 id and the TIC position (rule RULE_kill_two_tippers.md).
"""
from __future__ import annotations

import json
import pathlib
import re
import time

import numpy as np
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_tippers" / "asas3"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "requests.jsonl"
CAT_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cat_input"
LC_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data"
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research; ASAS-3; sequential)"})
info = json.loads((TEAM / "cache" / "kill_two_tippers" / "info.json").read_text())
ID_RE = re.compile(r"^\d{6}[+-]\d{4}\.\d$")


def log(entry):
    with LOG.open("a", encoding="utf-8") as h:
        h.write(json.dumps(entry) + "\n")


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


def hms_to_deg(tok):
    # formats: HH:MM:SS.s or HH MM SS.s or decimal hours?
    if ":" in tok:
        parts = tok.split(":")
    else:
        parts = tok.split()
    if len(parts) == 3:
        return (float(parts[0]) + float(parts[1]) / 60 + float(parts[2]) / 3600) * 15.0
    return float(tok) * 15.0


def dms_to_deg(tok):
    if ":" in tok:
        parts = tok.split(":")
    else:
        parts = tok.split()
    sign = -1.0 if parts[0].strip().startswith("-") else 1.0
    p = [abs(float(x)) for x in parts]
    dec = p[0] + p[1] / 60 + (p[2] / 3600 if len(p) > 2 else 0)
    return sign * dec


def parse_blocks(text):
    """Return list of (meta, columns, nrows)."""
    blocks = []
    cur = None
    for ln in text.splitlines():
        if ln.startswith("#dataset="):
            if cur is not None:
                blocks.append(cur)
            cur = {"meta": {}, "cols": None, "rows": 0}
            continue
        if cur is None:
            continue
        if ln.startswith("#") and "=" in ln and not ln.startswith("#dataset="):
            k, v = ln[1:].split("=", 1)
            cur["meta"][k.strip()] = v.strip()
        elif ln.startswith("#") and "HJD" in ln:
            cur["cols"] = ln[1:].split()
        elif ln.strip() and not ln.startswith("#"):
            cur["rows"] += 1
    if cur is not None:
        blocks.append(cur)
    return blocks


for tic in ["349202681", "453535118"]:
    ra, dec = float(info[tic]["TIC_ra"]), float(info[tic]["TIC_dec"])
    cat = OUT / f"catalog_{tic}.html"
    if not cat.exists() or cat.stat().st_size < 100:
        data = dict(source="asas3", coo=f"{ra / 15.0:.6f} {dec:.6f}", equinox="2000", nmin="4", box="60", submit="Search")
        r = None
        for k in range(3):
            time.sleep(4.0)
            t0 = time.time()
            try:
                r = s.post(CAT_URL, data=data, timeout=120)
                log({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": "catalog", "tic": tic,
                     "status": r.status_code, "bytes": len(r.content), "sec": round(time.time() - t0, 1), "attempt": k + 1})
                print("CAT", tic, r.status_code, len(r.content), round(time.time() - t0, 1), flush=True)
                if r.status_code == 200 and len(r.content) > 200:
                    break
            except Exception as e:
                log({"kind": "catalog", "tic": tic, "error": repr(e)[:200]})
                print("CAT ERR", repr(e)[:120], flush=True)
            time.sleep(6 + 6 * k)
        if r is None or r.status_code != 200:
            print("catalog failed for", tic); continue
        cat.write_bytes(r.content)
        time.sleep(4.0)
    html = cat.read_text(encoding="utf-8", errors="replace")
    print("=== catalogue", tic, "html chars", len(html), "contains asas_variable", html.count("asas_variable"))
    # generic link regex allowing any id
    pat = re.compile(r"asas_variable/([0-9]{6}[+-][0-9]{4}\.[0-9]),asas3[^>]*>([^<]*)</a>\s*([0-9.]+)\s+([0-9.]+)\s+(\d+)")
    rows = []
    for m in pat.finditer(html):
        idstr, label, mag, err, nobs = m.groups()
        cra, cdec = parse_asas_id(idstr)
        rows.append(dict(id=idstr, label=label, mag=float(mag), err=float(err), nobs=int(nobs),
                         ra=cra, dec=cdec, sep_arcsec=sep_arcsec(ra, dec, cra, cdec)))
    # fallback: plain text lines with ids
    if not rows:
        for m in re.finditer(r"([0-9]{6}[+-][0-9]{4}\.[0-9])", html):
            idstr = m.group(1)
            cra, cdec = parse_asas_id(idstr)
            rows.append(dict(id=idstr, label="?", mag=np.nan, err=np.nan, nobs=0, ra=cra, dec=cdec, sep_arcsec=sep_arcsec(ra, dec, cra, cdec)))
    # dedupe
    dd = {}
    for z in rows:
        if z["id"] not in dd or (z["nobs"], -z["err"]) > (dd[z["id"]]["nobs"], -dd[z["id"]]["err"]):
            dd[z["id"]] = z
    matches = sorted(dd.values(), key=lambda z: z["sep_arcsec"])
    print("matches:", len(matches))
    for z in matches[:10]:
        print("  ", z)
    (OUT / f"matches_{tic}.json").write_text(json.dumps(matches, indent=1))
    # fetch light curves for matches within 45 arcsec, sequentially
    for z in [q for q in matches if q["sep_arcsec"] <= 45.0][:6]:
        idstr = z["id"]
        fn = OUT / f"asas3_{tic}_{idstr}.txt"
        have = fn.exists() and fn.stat().st_size > 500 and "LIGHT CURVE BEGINS" in fn.read_text(encoding="utf-8", errors="replace")
        if have:
            print("  have", fn.name, flush=True)
        url = LC_URL + "?" + idstr.replace("+", "%2B") + ",asas3"
        ok = have
        for k in range(3):
            if ok:
                break
            time.sleep(4.0)
            t0 = time.time()
            try:
                r = s.get(url, timeout=120)
                log({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": "lc", "tic": tic, "id": idstr,
                     "status": r.status_code, "bytes": len(r.content), "sec": round(time.time() - t0, 1), "attempt": k + 1})
                print("  LC", tic, idstr, r.status_code, len(r.content), flush=True)
                if r.status_code == 200 and len(r.content) > 500:
                    fn.write_bytes(r.content)
                    ok = True
                    break
            except Exception as e:
                log({"kind": "lc", "tic": tic, "id": idstr, "error": repr(e)[:200]})
                print("  LC ERR", repr(e)[:100], flush=True)
            time.sleep(6 + 6 * k)
        if not ok:
            continue
        txt = fn.read_text(encoding="utf-8", errors="replace")
        if "LIGHT CURVE BEGINS" not in txt:
            print("  bad response:", txt[:120].replace("\n", " ")); continue
        blocks = parse_blocks(txt)
        print("  blocks", len(blocks), "desigs", sorted(set(b["meta"].get("desig", "?") for b in blocks))[:8])
        checks = []
        for b in blocks:
            m = b["meta"]
            if "ra" not in m or "dec" not in m:
                checks.append({"desig": m.get("desig"), "no_radec": True}); continue
            try:
                # format: "#ra=    7.623169  07:37:23.4" -> first token = decimal hours
                #         "#dec= -22.952339 -22:57:08.4" -> first token = decimal degrees
                bra = float(m["ra"].split()[0]) * 15.0
                bdec = float(m["dec"].split()[0])
                checks.append({"desig": m.get("desig"), "ra": m["ra"], "dec": m["dec"], "ra_deg": bra, "dec_deg": bdec,
                               "sep_from_id_arcsec": sep_arcsec(bra, bdec, z["ra"], z["dec"]),
                               "sep_from_tic_arcsec": sep_arcsec(bra, bdec, ra, dec), "rows": b["rows"],
                               "ndata": m.get("ndata"), "dataset": m.get("dataset")})
            except Exception as e:
                checks.append({"desig": m.get("desig"), "parse_error": repr(e)[:100], "ra": m.get("ra"), "dec": m.get("dec")})
        (OUT / f"check_{tic}_{idstr}.json").write_text(json.dumps(checks, indent=1))
        for c in checks[:4]:
            print("    check", c)
        naps = sum(1 for c in checks if "sep_from_id_arcsec" in c and c["sep_from_id_arcsec"] > 1.0)
        print("    blocks with ra/dec >1 arcsec from requested id:", naps, "of", len(checks))
print("done; request log lines:", sum(1 for _ in LOG.open(encoding="utf-8")))
