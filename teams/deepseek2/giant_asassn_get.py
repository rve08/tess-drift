"""ASAS-SN Sky Patrol v3 light curves for the two 37-ds2-a candidates.

Run only after 01:00 Europe/Brussels (00:00 UTC, daily allowance reset).
Two requests per star: resolve (q='DR4 <source_id>') + light curve.
"""
import json
import pathlib
import time
from datetime import datetime, time as dtime
from zoneinfo import ZoneInfo

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "giant"
OUT.mkdir(parents=True, exist_ok=True)
BR = ZoneInfo("Europe/Brussels")

STARS = {
    "C": dict(source_id="5593826360487373696", ra=117.097641, dec=-34.384836),
    "W": dict(source_id="3051609624280753664", ra=106.204469, dec=-7.849172),
}
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research; anonymous)"})


def wait_until_0100():
    from datetime import timedelta
    now = datetime.now(BR)
    target = now.replace(hour=1, minute=0, second=30, microsecond=0)
    if target <= now:
        target = target + timedelta(days=1)
    sec = (target - now).total_seconds()
    print("now", now.isoformat(), "waiting %.0f s until %s" % (sec, target.isoformat()), flush=True)
    time.sleep(sec)
    return target


def get(url, **kw):
    for k in range(4):
        try:
            r = s.get(url, timeout=120, **kw)
            print("GET", r.status_code, len(r.content), url[:120], flush=True)
            if r.status_code == 200:
                return r
            print(r.text[:300], flush=True)
        except Exception as e:
            print("err", repr(e)[:200], flush=True)
        time.sleep(5 + 5 * k)
    return None


def main():
    target = wait_until_0100()
    if datetime.now(BR) < target:
        raise SystemExit("refusing to call ASAS-SN before 01:00 Brussels")
    for tag, st in STARS.items():
        sid = st["source_id"]
        raw = OUT / f"asassn_resolve_{tag}.json"
        if raw.exists():
            j = json.loads(raw.read_text())
        else:
            r = get(f"{BASE}/resolve", params={"q": f"DR4 {sid}"})
            if r is None:
                raise SystemExit("resolve failed for " + tag)
            raw.write_text(r.text, encoding="utf-8")
            j = r.json()
        # find the best candidate
        cand = j.get("candidates") or j.get("matches") or []
        if not cand and "star_id" in j:
            cand = [j]
        print(tag, "resolve keys", list(j.keys())[:12], "n cand", len(cand), flush=True)
        if not cand:
            print(json.dumps(j)[:1500], flush=True)
            continue
        c0 = cand[0]
        print(tag, "candidate:", {k: c0.get(k) for k in ("star_id", "name", "ra", "dec", "sep_mas", "match_kind")}, flush=True)
        star_id = c0.get("star_id") or c0.get("id")
        if star_id is None:
            raise SystemExit("no star_id for " + tag)
        lc = OUT / f"asassn_{tag}.csv"
        if lc.exists() and lc.stat().st_size > 1000:
            print("already have", lc, flush=True)
            continue
        r = get(f"{BASE}/stars/{star_id}/lc", params={"format": "csv", "cols": "full"})
        if r is None:
            raise SystemExit("lc failed for " + tag)
        lc.write_bytes(r.content)
        print("saved", lc, len(r.content), flush=True)
        time.sleep(2)


if __name__ == "__main__":
    main()
