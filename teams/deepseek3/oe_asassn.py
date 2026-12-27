"""57-ds3-a: own ASAS-SN Sky Patrol v3 cone search + light curve for TIC 66033395."""
from __future__ import annotations

import json
import pathlib
import time

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_eclipses" / "asassn"
OUT.mkdir(parents=True, exist_ok=True)
RA, DEC = 114.79744120531892, -1.8714502105018038
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"


def get(url, params, n=4, timeout=120):
    for i in range(n):
        try:
            r = requests.get(url, params=params, timeout=timeout)
            print("GET", url, r.status_code, len(r.content), flush=True)
            if r.status_code == 200:
                return r
        except Exception as exc:  # noqa: BLE001
            print("err", repr(exc)[:150], flush=True)
        time.sleep(3 + 3 * i)
    return None


def main():
    jp = OUT / "cone.json"
    if not jp.exists():
        r = get(BASE + "/stars/cone", dict(ra=RA, dec=DEC, r=30), timeout=90)
        if r is None:
            raise RuntimeError("cone failed")
        jp.write_bytes(r.content)
    j = json.loads(jp.read_text())
    rows = j.get("rows", j if isinstance(j, list) else [])
    print("cone rows", len(rows), flush=True)
    for x in rows[:10]:
        print({k: x.get(k) for k in ["star_id", "sep_arcsec", "mag", "ra", "dec", "name"]}, flush=True)
    if not rows:
        return
    best = min(rows, key=lambda x: float(x.get("sep_arcsec", 999)))
    sid = int(best["star_id"])
    lp = OUT / f"asassn_{sid}_lc.csv"
    if not lp.exists() or lp.stat().st_size < 1000:
        r = get(f"{BASE}/stars/{sid}/lc", dict(format="csv"), timeout=240)
        if r is not None:
            lp.write_bytes(r.content)
            print("saved", lp.name, lp.stat().st_size, flush=True)
    else:
        print("lc cached", lp.stat().st_size, flush=True)


if __name__ == "__main__":
    main()
