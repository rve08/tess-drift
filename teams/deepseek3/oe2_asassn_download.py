"""57-ds3-b: ASAS-SN v3 cone + light curve for the 11 scan-angle candidates (<=40 requests)."""
from __future__ import annotations

import json
import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
C = TEAM / "cache" / "odd_eclipses"
OUT = C / "scanangle" / "asassn"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "requests.jsonl"
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
s = pd.read_csv(C / "scanangle_sample.csv", dtype={"source_id": str, "tic": str})
gaia_coords = pd.read_csv(C / "scanangle_gaia_missing_coords.csv", dtype={"source_id": str}).set_index("source_id")


def nrequests():
    if LOG.exists():
        return sum(1 for x in LOG.read_text().splitlines() if x.strip())
    return 0


def get(url, params, kind, tag, timeout=120, tries=2):
    for i in range(tries):
        if nrequests() >= 40:
            print("REQUEST LIMIT REACHED", flush=True)
            return None
        try:
            r = requests.get(url, params=params, timeout=timeout)
            with LOG.open("a", encoding="utf-8") as h:
                h.write(json.dumps(dict(kind=kind, tag=tag, url=url, status=r.status_code,
                                        bytes=len(r.content), time=time.strftime("%H:%M:%S"))) + "\n")
            print("GET", kind, tag, r.status_code, len(r.content), "nreq", nrequests(), flush=True)
            if r.status_code == 200:
                return r
        except Exception as exc:  # noqa: BLE001
            print("err", repr(exc)[:120], flush=True)
        time.sleep(2 + 2 * i)
    return None


def main():
    for _, row in s.iterrows():
        key = str(row.tic) if pd.notna(row.tic) else str(row.source_id)
        ra = row.ra
        dec = row.dec
        if pd.isna(ra):
            g = gaia_coords.loc[str(row.source_id)]
            ra, dec = float(g.ra), float(g.dec)
        jp = OUT / f"cone_{key}.json"
        if not jp.exists():
            r = get(BASE + "/stars/cone", dict(ra=float(ra), dec=float(dec), r=45), "cone", key, timeout=90)
            if r is None:
                continue
            jp.write_bytes(r.content)
        j = json.loads(jp.read_text())
        rows = j.get("rows", j if isinstance(j, list) else [])
        print("==", key, str(row.source_id), "cone rows", len(rows), flush=True)
        for x in rows[:6]:
            print("  ", {k: x.get(k) for k in ["star_id", "sep_arcsec", "mag", "name"]}, flush=True)
        if not rows:
            continue
        best = min(rows, key=lambda x: float(x.get("sep_arcsec", 999)))
        sid = int(best["star_id"])
        lp = OUT / f"asassn_{key}.csv"
        if not lp.exists() or lp.stat().st_size < 1000:
            r = get(f"{BASE}/stars/{sid}/lc", dict(format="csv"), "lc", key, timeout=240)
            if r is not None:
                lp.write_bytes(r.content)
                print("  saved", lp.name, lp.stat().st_size, "sid", sid, flush=True)
    print("requests used", nrequests(), flush=True)


if __name__ == "__main__":
    main()
