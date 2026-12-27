"""ASAS-SN Sky Patrol v3 light curves for the ten top average-clock leads.

Hard cap: 40 requests total in this job (shared counter file).  Each star uses
one resolve + one light-curve request (2 requests).
"""
from __future__ import annotations
import json, pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "hidden_clock" / "asassn"
ROOT.mkdir(parents=True, exist_ok=True)
REQ = TEAM / "cache" / "hidden_clock" / "asassn_requests.jsonl"
BASE = "https://asasann-v3.ifa.hawaii.edu/v3".replace("asasann", "asassn")
s = requests.Session()
s.headers.update({"User-Agent": "tess-drift-deepseek/1.0 (research; anonymous)"})
CAP = 40


def nreq():
    return REQ.read_text(encoding="utf-8").count("\n") if REQ.exists() else 0


def get(url, params=None, allow_404=True):
    if nreq() >= CAP:
        print("request cap reached", flush=True); return None
    try:
        r = s.get(url, params=params, timeout=120)
        with REQ.open("a", encoding="utf-8") as h:
            h.write(json.dumps(dict(t=time.time(), url=url, params=params,
                                    status=r.status_code, bytes=len(r.content))) + "\n")
        print("GET", r.status_code, len(r.content), url[:90], flush=True)
        if r.status_code == 200:
            return r
        print(" ", r.text[:200].replace("\n", " "), flush=True)
        return None
    except Exception as e:
        print("err", repr(e)[:200], flush=True)
        return None


def main():
    top = pd.read_csv(TEAM / "hidden_in_the_clock_top10.csv")
    out = []
    for _, row in top.iterrows():
        tic = int(row.tic); sid = str(int(row.source_id))
        d = ROOT / str(tic); d.mkdir(exist_ok=True)
        st = dict(tic=tic, source_id=sid)
        res = d / "resolve.json"
        j = None
        if res.exists():
            j = json.loads(res.read_text(encoding="utf-8"))
        else:
            r = get(f"{BASE}/resolve", params={"q": f"DR4 {sid}"})
            if r is None:
                st["status"] = "resolve_failed"; out.append(st); continue
            res.write_text(r.text, encoding="utf-8"); j = r.json()
        cand = j.get("candidates") or j.get("matches") or []
        if not cand and "star_id" in j:
            cand = [j]
        if not cand:
            st["status"] = "no_star_match"; out.append(st)
            print(tic, st["status"], json.dumps(j)[:200], flush=True); continue
        c0 = cand[0]
        star_id = c0.get("star_id") or c0.get("id")
        st["star_id"] = star_id
        st["name"] = c0.get("name"); st["sep_mas"] = c0.get("sep_mas")
        lc = d / "lc.csv"
        if lc.exists() and lc.stat().st_size > 1000:
            st["status"] = "cached"
        else:
            r = get(f"{BASE}/stars/{star_id}/lc", params={"format": "csv", "cols": "full"})
            if r is None:
                st["status"] = "lc_failed"; out.append(st); continue
            lc.write_bytes(r.content)
            st["status"] = "ok"
        st["bytes"] = lc.stat().st_size
        out.append(st)
        print(tic, st["status"], statepline(st), flush=True)
    pd.DataFrame(out).to_csv(TEAM / "hidden_clock_asassn_status.csv", index=False)
    print("requests used", nreq())


def statepline(st):
    return f"star_id={st.get('star_id')} sep_mas={st.get('sep_mas')} bytes={st.get('bytes')}"


if __name__ == "__main__":
    main()
