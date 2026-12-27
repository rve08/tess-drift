"""48-ds2-a: ASAS-SN v3 light curves for the nine leads: 2 requests per star (resolve + lc)."""
from __future__ import annotations
import json, pathlib, time
import requests
TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "changing_leads" / "asassn"; OUT.mkdir(parents=True, exist_ok=True)
LOG = OUT / "requests.jsonl"
IDS = ["19492883", "455509774", "356318101", "279563154", "242294505", "240968435", "66033395", "80379953", "48207256"]
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
s = requests.Session(); s.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research; anonymous)"})

def get(url, params=None, tries=2, timeout=120):
    for k in range(tries):
        try:
            r = s.get(url, params=params, timeout=timeout)
            with LOG.open("a", encoding="utf-8") as h:
                h.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "url": url, "params": params, "status": r.status_code, "bytes": len(r.content), "attempt": k + 1}) + "\n")
            print("GET", r.status_code, len(r.content), url[-55:], params, flush=True)
            if r.status_code == 200:
                return r
        except Exception as e:
            with LOG.open("a", encoding="utf-8") as h:
                h.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "url": url, "params": params, "error": repr(e)[:200]}) + "\n")
            print("ERR", repr(e)[:120], flush=True)
        time.sleep(3)
    return None

used = sum(1 for _ in LOG.open(encoding="utf-8")) if LOG.exists() else 0
for tic in IDS:
    raw = OUT / f"resolve_{tic}.json"; lc = OUT / f"lc_{tic}.csv"
    if lc.exists() and lc.stat().st_size > 1000:
        print("have lc", tic); continue
    if raw.exists():
        j = json.loads(raw.read_text())
    else:
        if used >= 36:
            print("budget guard stop"); break
        r = get(f"{BASE}/resolve", {"q": f"TIC {tic}"}); used += 1
        if r is None:
            print("resolve failed", tic); continue
        raw.write_text(r.text, encoding="utf-8"); j = r.json(); time.sleep(0.8)
    cand = j.get("candidates") or j.get("matches") or []
    if not cand and "star_id" in j:
        cand = [j]
    if not cand:
        print("no candidate", tic, json.dumps(j)[:200]); continue
    c0 = cand[0]; sid = c0.get("star_id") or c0.get("id")
    print(" ", tic, "cand", {k: c0.get(k) for k in ("star_id", "name", "ra", "dec", "match_kind", "mag")}, flush=True)
    if sid is None:
        continue
    if used >= 36:
        print("budget guard stop lc"); break
    r = get(f"{BASE}/stars/{sid}/lc", {"format": "csv", "cols": "full"}, timeout=180); used += 1
    if r is not None:
        lc.write_bytes(r.content); print("  saved", lc, len(r.content), flush=True)
    time.sleep(1.0)
print("requests used this job:", used)
