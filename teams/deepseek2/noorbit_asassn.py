"""ASAS-SN v3 light curves for top-10 no-orbit primary candidates (20 requests)."""
import json, pathlib, time
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "noorbit_ground" / "asassn"
OUT.mkdir(parents=True, exist_ok=True)
top = pd.read_csv(TEAM / "dark_without_orbit.csv")
top = top[top.control == False].sort_values("primary_rank").head(10)
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research; anonymous)"})
used = 0
log_path = TEAM / "dark_without_orbit_asassn_log.csv"
log = pd.read_csv(log_path).to_dict("records") if log_path.exists() else []
for _, r in top.iterrows():
    sid = int(r.source_id)
    lcf = OUT / f"{sid}_lc.csv"; resf = OUT / f"{sid}_resolve.json"
    if lcf.exists() and lcf.stat().st_size > 1000:
        print("have", sid); continue
    if used + 2 > 20: break
    try:
        rr = s.get(f"{BASE}/resolve", params={"q": f"DR4 {sid}"}, timeout=120); used += 1
        print("resolve", sid, rr.status_code, len(rr.content), rr.text[:80])
        if rr.status_code == 429:
            print("429 stop"); break
        if rr.status_code != 200:
            log.append(dict(source_id=sid, status=f"resolve HTTP {rr.status_code}")); continue
        resf.write_text(rr.text, encoding="utf-8")
        j = rr.json()
        cand = j.get("candidates") or j.get("matches") or ([j] if "star_id" in j else [])
        if not cand:
            log.append(dict(source_id=sid, status="no candidate")); continue
        star_id = cand[0].get("star_id") or cand[0].get("id")
        lr = s.get(f"{BASE}/stars/{star_id}/lc", params={"format": "csv", "cols": "full"}, timeout=120); used += 1
        print(" lc", star_id, lr.status_code, len(lr.content))
        if lr.status_code == 429:
            print("429 stop"); break
        if lr.status_code == 200 and len(lr.content) > 1000:
            lcf.write_bytes(lr.content); log.append(dict(source_id=sid, star_id=star_id, status="ok"))
        else:
            log.append(dict(source_id=sid, star_id=star_id, status=f"lc HTTP {lr.status_code}"))
    except Exception as e:
        log.append(dict(source_id=sid, status="ERR " + repr(e)[:100]))
    time.sleep(1)
pd.DataFrame(log).to_csv(TEAM / "dark_without_orbit_asassn_log.csv", index=False)
print("used", used)
