"""Fetch ASAS-SN v3 light curves for top 43-ds2-b candidates (<=60 requests)."""
import json, pathlib, sys, time
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "more_giants" / "asassn"
OUT.mkdir(parents=True, exist_ok=True)
TARGETS = TEAM / "more_giants_followup_targets.csv"
BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek2/1.0 (research; anonymous)"})
MAX_REQ = 60


def get(url, params=None):
    for k in range(3):
        try:
            r = s.get(url, params=params, timeout=120)
            print("GET", r.status_code, len(r.content), url, params, flush=True)
            if r.status_code == 200:
                return r
            print(r.text[:200], flush=True)
            if r.status_code == 429:
                return None
        except Exception as e:
            print("err", repr(e)[:200], flush=True)
        time.sleep(4 + 3 * k)
    return None


def main():
    if not TARGETS.exists():
        print("no targets file"); return
    d = pd.read_csv(TARGETS)
    used = 0
    log = []
    for i, r in d.iterrows():
        sid = int(r.source_id)
        resf = OUT / f"{sid}_resolve.json"
        lcf = OUT / f"{sid}_lc.csv"
        if lcf.exists() and lcf.stat().st_size > 1000:
            print("have lc", sid, flush=True); continue
        if used + 2 > MAX_REQ:
            print("request budget reached", used, flush=True); break
        if not resf.exists():
            if used >= MAX_REQ: break
            rr = get(f"{BASE}/resolve", {"q": f"DR4 {sid}"})
            used += 1
            if rr is None:
                log.append(dict(source_id=sid, status="resolve_failed")); continue
            resf.write_text(rr.text, encoding="utf-8")
        try:
            j = json.loads(resf.read_text())
        except Exception:
            log.append(dict(source_id=sid, status="bad_resolve_json")); continue
        cand = j.get("candidates") or j.get("matches") or []
        if not cand and "star_id" in j:
            cand = [j]
        if not cand:
            log.append(dict(source_id=sid, status="no_candidate")); continue
        c0 = cand[0]
        star_id = c0.get("star_id") or c0.get("id")
        sep = c0.get("sep_mas")
        print(sid, "->", star_id, "sep", sep, flush=True)
        if star_id is None:
            log.append(dict(source_id=sid, status="no_star_id")); continue
        if used >= MAX_REQ: break
        lr = get(f"{BASE}/stars/{star_id}/lc", {"format": "csv", "cols": "full"})
        used += 1
        if lr is not None:
            lcf.write_bytes(lr.content)
            log.append(dict(source_id=sid, star_id=star_id, status="ok", sep_mas=sep))
        else:
            log.append(dict(source_id=sid, star_id=star_id, status="lc_failed", sep_mas=sep))
        time.sleep(1)
    pd.DataFrame(log).to_csv(TEAM / "more_giants_asasn_log.csv", index=False)
    print("requests used", used, "of", MAX_REQ, flush=True)


if __name__ == "__main__":
    main()
