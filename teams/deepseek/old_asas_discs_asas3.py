"""Fetch ASAS-3 catalogue matches and light curves for the frozen sample.

Resumable: one state.json per star and raw HTML/text in
cache/old_asas_discs/asas3/<source_id>/.
Rule: rule_old_asas_discs.md (at most 2 concurrent requests, pause, stop on
refusal).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import pathlib
import re
import threading
import time

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
ROOT = CACHE / "asas3"
SEL = CACHE / "sample_selected.csv"
PROGRESS = CACHE / "asas3_progress.csv"
REQLOG = CACHE / "asas3_requests.jsonl"
CAT_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cat_input"
LC_URL = "https://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?{id},asas3"
LOCK = threading.Lock()
STOP = threading.Event()
REQUEST_COUNT = {"n": 0}
CONSEC_FAIL = {"n": 0}
_TLS = threading.local()


def get_session():
    s = getattr(_TLS, "session", None)
    if s is None:
        s = requests.Session()
        s.headers.update({"User-Agent": "tess-drift-deepseek/1.0 (research; ASAS-3)"})
        _TLS.session = s
    return s

ID_RE = re.compile(r"HHMMSSDDMM\.d")


def parse_asas_id(idstr):
    """'100246-5218.1' -> (ra_deg, dec_deg)."""
    m = re.match(r"^(\d\d)(\d\d)(\d\d)([+-])(\d\d)(\d\d)\.(\d)$", idstr.strip())
    if not m:
        return np.nan, np.nan
    hh, mm, ss, sign, dd, dm, tenth = m.groups()
    ra = (int(hh) + int(mm) / 60.0 + (int(ss) + 0.0) / 3600.0) * 15.0
    dec = int(dd) + (int(dm) + int(tenth) / 10.0) / 60.0
    if sign == "-":
        dec = -dec
    return ra, dec


def angular_sep_arcsec(ra1, dec1, ra2, dec2):
    c = np.radians(0.5 * (dec1 + dec2))
    return 3600.0 * np.hypot((ra1 - ra2) * np.cos(c), dec1 - dec2)


def log_request(entry):
    with LOCK:
        with REQLOG.open("a", encoding="utf-8") as h:
            h.write(json.dumps(entry) + "\n")


def http_request(method, url, **kwargs):
    """One request with a couple of retries; set STOP on a refusal."""
    last = ""
    for attempt in range(3):
        if STOP.is_set():
            return None, "stopped"
        t0 = time.time()
        try:
            s = get_session()
            if method == "GET":
                r = s.get(url, timeout=90, **kwargs)
            else:
                r = s.post(url, timeout=90, **kwargs)
            with LOCK:
                REQUEST_COUNT["n"] += 1
            log_request({"t": time.time(), "url": url, "status": r.status_code,
                         "bytes": len(r.content), "sec": round(time.time() - t0, 2),
                         "attempt": attempt + 1})
            text_low = r.text[:500].lower() if r.status_code != 200 else ""
            refused = (r.status_code in (403, 429, 503, 502) or
                       any(w in text_low for w in ("too many", "limit", "refus",
                                                   "denied", "busy", "error")))
            if r.status_code == 200 and not (refused and len(r.content) < 3000):
                with LOCK:
                    CONSEC_FAIL["n"] = 0
                return r, ""
            last = f"HTTP {r.status_code} bytes={len(r.content)} {r.text[:100]!r}"
            if refused:
                STOP.set()
                print("STOP set:", last, url[:100], flush=True)
                return None, last
        except Exception as exc:
            last = repr(exc)[:200]
            log_request({"t": time.time(), "url": url, "exception": last,
                         "attempt": attempt + 1})
        time.sleep(min(4 + 3 * attempt, 12))
    with LOCK:
        CONSEC_FAIL["n"] += 1
    return None, last


def parse_catalog(html, ra, dec, radius_arcsec=30.0):
    """Return list of candidate dicts parsed from catalog HTML."""
    rows = []
    # match each link and the numbers following it
    pat = re.compile(
        r"asas_variable/([^,\s\"'<>]+),asas3[^>]*>[^<]*</a>\s*([0-9.]+)\s+([0-9.]+)\s+(\d+)")
    for m in pat.finditer(html):
        idstr, mag, err, nobs = m.groups()
        if not re.match(r"^\d{6}[+-]\d{4}\.\d$", idstr):
            continue
        cra, cdec = parse_asas_id(idstr)
        sep = angular_sep_arcsec(ra, dec, cra, cdec)
        if not np.isfinite(sep):
            continue
        rows.append(dict(asas_id=idstr, cat_mag=float(mag), cat_err=float(err),
                         cat_nobs=int(nobs), ra=cra, dec=cdec, sep_arcsec=float(sep)))
    # dedupe by id: keep max nobs row (then smallest cat_err)
    d = {}
    for r in rows:
        if r["sep_arcsec"] > radius_arcsec:
            continue
        k = r["asas_id"]
        if k not in d or (r["cat_nobs"], -r["cat_err"]) > (d[k]["cat_nobs"], -d[k]["cat_err"]):
            d[k] = r
    return sorted(d.values(), key=lambda z: z["sep_arcsec"])


def parse_lightcurve(text, matched_id):
    """Parse ASAS-3 per-dataset blocks, return good-point DataFrame."""
    lines = text.splitlines()
    blocks = []
    cur = None
    columns = None
    for ln in lines:
        if ln.startswith("#dataset="):
            if cur is not None:
                blocks.append(cur)
            cur = dict(meta={}, cols=None, rows=[])
            columns = None
            continue
        if cur is None:
            continue
        if ln.startswith("#") and ln.strip().startswith("#") and "=" in ln and not ln.startswith("#dataset="):
            k, v = ln[1:].split("=", 1)
            cur["meta"][k.strip()] = v.strip()
        elif ln.startswith("#") and "HJD" in ln:
            columns = ln[1:].split()
            cur["cols"] = columns
        elif ln.strip() and not ln.startswith("#"):
            cur["rows"].append(ln)
    if cur is not None:
        blocks.append(cur)
    recs = []
    for bi, b in enumerate(blocks):
        if b["meta"].get("desig", "").strip() != matched_id:
            continue
        cols = b.get("cols") or []
        if not cols or not b["rows"]:
            continue
        for row in b["rows"]:
            parts = row.split()
            if len(parts) < len(cols):
                continue
            rec = {"dataset": bi}
            rec.update(dict(zip(cols, parts[:len(cols)])))
            recs.append(rec)
    if not recs:
        return pd.DataFrame()
    d = pd.DataFrame(recs)
    for c in ["HJD", "MAG_0", "MER_0"]:
        if c not in d.columns:
            return pd.DataFrame()
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["GRADE"] = d.get("GRADE", "").astype(str).str.strip()
    good = (d.GRADE.isin(["A", "B"]) & d.HJD.notna() & d.MAG_0.notna() &
            d.MER_0.notna() & (d.MER_0 > 0) & (d.MAG_0 != 29.999))
    d = d[good].copy()
    d["btjd"] = d.HJD - 7000.0
    keep = [c for c in ["dataset", "HJD", "MAG_0", "MER_0", "GRADE", "btjd"] if c in d.columns]
    d = d[keep]
    # sort and drop exact duplicate rows
    d = d.drop_duplicates()
    return d.sort_values("HJD").reset_index(drop=True)


def process_star(row, sleep_s=0.35):
    sid = str(int(row["source_id"]))
    out = ROOT / sid
    out.mkdir(parents=True, exist_ok=True)
    state_path = out / "state.json"
    if state_path.exists():
        try:
            st = json.loads(state_path.read_text(encoding="utf-8"))
            if st.get("done") is True:
                return st
        except Exception:
            pass
    if STOP.is_set():
        return {"source_id": sid, "done": False, "status": "stopped"}
    ra = float(row["gs_ra"])
    dec = float(row["gs_dec"])
    st = {"source_id": sid, "tic": row.get("tic"), "ra": ra, "dec": dec,
          "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        cat_path = out / "catalog.html"
        if cat_path.exists() and cat_path.stat().st_size > 100:
            html = cat_path.read_text(encoding="utf-8", errors="replace")
        else:
            html, err = http_request(
                "POST", CAT_URL,
                data=dict(source="asas3", coo=f"{ra/15.0:.6f} {dec:.6f}",
                          equinox="2000", nmin="4", box="30", submit="Search"))
            if html is None:
                st.update(done=False, status="fetch_failed", error=err)
                state_path.write_text(json.dumps(st, indent=2), encoding="utf-8")
                return st
            cat_path.write_text(html.text, encoding="utf-8")
            html = html.text
            time.sleep(sleep_s)
        matches = parse_catalog(html, ra, dec, radius_arcsec=30.0)
        st["n_catalog_within_30"] = len(matches)
        st["matches"] = matches[:50]
        if not matches:
            st.update(done=True, status="no_asas3")
            state_path.write_text(json.dumps(st, indent=2), encoding="utf-8")
            return st
        prim = matches[0]
        st["asas_id"] = prim["asas_id"]
        st["sep_arcsec"] = prim["sep_arcsec"]
        st["cat_mag"] = prim["cat_mag"]
        st["cat_nobs"] = prim["cat_nobs"]
        st["blend"] = False
        st["n_within_30"] = len(matches)
        st["near_matches"] = matches[1:6]
        for m in matches[1:]:
            if m["sep_arcsec"] <= 30.0 and abs(m["cat_mag"] - prim["cat_mag"]) < 2.0:
                st["blend"] = True
        lc_path = out / "lc.txt"
        if not (lc_path.exists() and lc_path.stat().st_size > 500):
            resp, err = http_request("GET", LC_URL.format(id=prim["asas_id"]))
            if resp is None:
                st.update(done=False, status="lc_fetch_failed", error=err)
                state_path.write_text(json.dumps(st, indent=2), encoding="utf-8")
                return st
            lc_path.write_bytes(resp.content)
            time.sleep(sleep_s)
        text = lc_path.read_text(encoding="utf-8", errors="replace")
        if "LIGHT CURVE BEGINS" not in text:
            st.update(done=False, status="lc_bad_response",
                      error="no light-curve marker: " + text[:100].replace("\n", " "))
            state_path.write_text(json.dumps(st, indent=2), encoding="utf-8")
            return st
        d = parse_lightcurve(text, prim["asas_id"])
        d.to_csv(out / "good.csv", index=False)
        st["n_good"] = int(len(d))
        st["n_datasets_file"] = text.count("#dataset=")
        st["time_min_btjd"] = float(d.btjd.min()) if len(d) else None
        st["time_max_btjd"] = float(d.btjd.max()) if len(d) else None
        if len(d) == 0:
            st.update(done=True, status="no_good_points")
        elif len(d) < 30:
            st.update(done=True, status="too_few_points")
        else:
            st.update(done=True, status="ok")
        st["done_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    except Exception as exc:
        st.update(done=False, status="exception", error=repr(exc)[:400])
    state_path.write_text(json.dumps(st, indent=2), encoding="utf-8")
    return st


def progress_row(st):
    return {"source_id": st.get("source_id"), "tic": st.get("tic"),
            "status": st.get("status"), "done": st.get("done"),
            "asas_id": st.get("asas_id"), "sep_arcsec": st.get("sep_arcsec"),
            "cat_mag": st.get("cat_mag"), "n_good": st.get("n_good"),
            "blend": st.get("blend"), "n_within_30": st.get("n_within_30"),
            "error": st.get("error")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--sleep", type=float, default=0.35)
    args = ap.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    sel = pd.read_csv(SEL, low_memory=False)
    # normalise TIC if present; not essential
    rows = sel.to_dict("records")
    if args.limit:
        rows = rows[:args.limit]
    # resume: any done states skipped inside process_star
    print("stars to process", len(rows), "workers", args.workers, flush=True)
    t0 = time.time()
    n_done = 0
    last_print = 0
    # progress file: write/update whole table periodically from states
    cols = ["source_id", "tic", "status", "done", "asas_id", "sep_arcsec",
            "cat_mag", "n_good", "blend", "n_within_30", "error"]
    if not PROGRESS.exists():
        pd.DataFrame(columns=cols).to_csv(PROGRESS, index=False)
    with cf.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futures = {}
        it = iter(rows)
        # keep at most 2 in flight
        for r in it:
            if STOP.is_set():
                break
            futures[ex.submit(process_star, r, args.sleep)] = r
            if len(futures) >= args.workers:
                done, _ = cf.wait(futures, timeout=None, return_when=cf.FIRST_COMPLETED)
                for f in done:
                    st = f.result()
                    futures.pop(f, None)
                    n_done += 1
                    if n_done % 10 == 0 or time.time() - last_print > 30:
                        last_print = time.time()
                        print(f"{n_done}/{len(rows)} status={st.get('status')} "
                              f"n_good={st.get('n_good')} elapsed={time.time()-t0:.0f}s "
                              f"req={REQUEST_COUNT['n']}", flush=True)
                    if STOP.is_set():
                        break
        for f in list(futures):
            st = f.result()
            n_done += 1
    # collect all states
    prog = []
    for stf in ROOT.glob("*/state.json"):
        try:
            s = json.loads(stf.read_text(encoding="utf-8"))
            prog.append(progress_row(s))
        except Exception:
            pass
    pd.DataFrame(prog).sort_values("source_id").to_csv(PROGRESS, index=False)
    statuses = pd.Series([p["status"] for p in prog]).value_counts().to_dict()
    print("finished/updated", len(prog), "statuses", statuses, "requests",
          REQUEST_COUNT["n"], "stopped", STOP.is_set(),
          "elapsed %.0f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
