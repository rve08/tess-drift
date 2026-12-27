"""48-ds2-0: ASAS-SN Sky Patrol v3 light curves for the two targets.

Budget: <= 40 requests for deepseek2 today.  Every HTTP request is appended
to cache/kill_two_tippers/asassn_requests.jsonl.  One star at a time.
"""
from __future__ import annotations

import json
import pathlib
import time

import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "kill_two_tippers"
OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "asassn_requests.jsonl"
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research; anonymous)"})
info = json.loads((OUT / "info.json").read_text())

def get(url, params=None, tries=2, timeout=120):
    for k in range(tries):
        t0 = time.time()
        try:
            r = s.get(url, params=params, timeout=timeout)
            with LOG.open("a", encoding="utf-8") as h:
                h.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "url": url, "params": params, "status": r.status_code,
                                    "bytes": len(r.content), "attempt": k + 1}) + "\n")
            print("GET", r.status_code, len(r.content), url[-60:], params, flush=True)
            if r.status_code == 200:
                return r
        except Exception as e:
            with LOG.open("a", encoding="utf-8") as h:
                h.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "url": url, "params": params, "error": repr(e)[:200],
                                    "attempt": k + 1}) + "\n")
            print("ERR", repr(e)[:150], flush=True)
        time.sleep(3 + 3 * k)
    return None

for tic, meta in info.items():
    raw = OUT / f"asassn_resolve_{tic}.json"
    if raw.exists():
        j = json.loads(raw.read_text())
    else:
        r = get(f"{BASE}/resolve", {"q": f"TIC {tic}"})
        if r is None:
            print(tic, "resolve failed")
            continue
        raw.write_text(r.text, encoding="utf-8")
        j = r.json()
        time.sleep(1.0)
    cand = j.get("candidates") or j.get("matches") or []
    if not cand and "star_id" in j:
        cand = [j]
    print(tic, "resolve keys", list(j.keys())[:12], "n cand", len(cand), flush=True)
    if not cand:
        print(json.dumps(j)[:800], flush=True)
        continue
    ra, dec = meta["TIC_ra"], meta["TIC_dec"]
    for c in cand[:3]:
        print("  cand", {k: c.get(k) for k in ("star_id", "name", "ra", "dec", "sep_mas", "match_kind", "mag")}, flush=True)
    c0 = cand[0]
    sid = c0.get("star_id") or c0.get("id")
    if sid is None:
        print("no star_id"); continue
    lc = OUT / f"asassn_{tic}.csv"
    if lc.exists() and lc.stat().st_size > 1000:
        print("already have", lc, lc.stat().st_size)
        continue
    r = get(f"{BASE}/stars/{sid}/lc", {"format": "csv", "cols": "full"}, timeout=180)
    if r is not None:
        lc.write_bytes(r.content)
        print("saved", lc, len(r.content), flush=True)
    time.sleep(1.5)
print("requests so far:", sum(1 for _ in LOG.open(encoding="utf-8")))
