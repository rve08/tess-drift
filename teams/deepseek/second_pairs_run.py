"""Run the frozen second-pair cleaning/search over the 28 first-batch stars.

Checkpoints after every star under cache/second_pairs/{residuals,search} and
appends a one-row status to second_pairs_status.csv.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import time
import traceback

import numpy as np
import pandas as pd

import second_pairs_lib as L

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
MANIFEST = CACHE / "products_selected.csv"
TARGETS = TEAM / "second_pairs_targets.csv"
POSITIONS = TEAM / "second_pairs_gaia_positions.csv"
RESDIR = CACHE / "residuals"
SEARCHDIR = CACHE / "search"
STATUS = TEAM / "second_pairs_status.csv"
CLUSTERS = TEAM / "second_pairs_clusters.csv"


def tojson(x):
    if isinstance(x, dict):
        return {str(k): tojson(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [tojson(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    return x


def append_status(row: dict):
    df = pd.DataFrame([row])
    if STATUS.exists():
        old = pd.read_csv(STATUS, dtype={"tic": int})
        old = old[old.tic != int(row["tic"])]
        df = pd.concat([old, df], ignore_index=True)
    df.to_csv(STATUS, index=False)


def run_star(trow: pd.Series, manifest: pd.DataFrame, force: bool = False) -> dict:
    tic = int(trow.tic)
    n_sec = int((manifest.tic == tic).sum()) if len(manifest) else 0
    status_row = {
        "tic": tic, "order": int(trow.order), "group": trow.group,
        "n_files": n_sec, "n_ok": 0, "n_clusters": 0, "n_pass": 0,
        "top_period_d": np.nan, "top_S": np.nan, "top_fails": "",
        "status": "", "seconds": 0.0,
    }
    t_start = time.time()
    try:
        manifest = manifest.copy()
        if len(manifest) and "tic" in manifest:
            manifest["tic"] = manifest.tic.astype(int)
        mf = manifest[manifest.tic == tic].sort_values("sector") if len(manifest) else pd.DataFrame()
        if len(mf) == 0:
            status_row.update(status="no SPOC files", seconds=time.time() - t_start)
            append_status(status_row)
            return status_row
        RESPATH = RESDIR / f"{tic}.npz"
        SECPATH = SEARCHDIR / f"{tic}_prep.json"
        if len(mf) and not any(pathlib.Path(p).exists() for p in mf.dest):
            status_row.update(status="no downloaded TESS files", seconds=time.time() - t_start)
            append_status(status_row)
            return status_row
        if RESPATH.exists() and SECPATH.exists() and not force:
            prep = json.loads(SECPATH.read_text())
            secs = prep["sectors"]
            ok = [s for s in secs if s["ok"]]
            status_row["n_ok"] = len(ok)
            res = run_search(tic, trow, status_row, prep, RESPATH)
            res["seconds"] = round(time.time() - t_start, 2)
            append_status(res)
            return res

        sectors = []
        npz = {}
        for _, mr in mf.iterrows():
            sector = int(mr.sector)
            path = pathlib.Path(mr.dest)
            prov = str(mr.provenance_name)
            rec = {"sector": sector, "file": mr.filename, "provenance": prov,
                   "exptime": float(mr.t_exptime)}
            try:
                if not path.exists():
                    rec.update(ok=False, reason="file missing")
                else:
                    c = L.clean_sector(path, float(trow.pair_period_d), prov=prov,
                                       sector=sector, ra=float(trow.ra),
                                       dec=float(trow.dec))
                    if not c.get("ok"):
                        rec.update(ok=False, reason=str(c.get("reason", "clean failed")))
                    else:
                        rec.update(ok=True,
                                   n_bins=c["n_bins"],
                                   frac_kept=round(c["frac_kept"], 4),
                                   profile_depth=round(c["profile_depth"], 5),
                                   sigma_point=round(c["sigma_point"], 6),
                                   baseline_d=round(c["baseline_d"], 3))
                        npz[f"s{sector}_t"] = c["t"]
                        npz[f"s{sector}_y"] = c["y"]
            except Exception as exc:  # noqa: BLE001
                rec.update(ok=False, reason=f"{type(exc).__name__}: {exc}")
            sectors.append(rec)
        RESDIR.mkdir(parents=True, exist_ok=True)
        SEARCHDIR.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(RESPATH, **npz)
        prep = {"tic": tic, "pair_period_d": float(trow.pair_period_d),
                "sectors": sectors}
        SECPATH.write_text(json.dumps(tojson(prep), indent=1))
        status_row["n_ok"] = sum(1 for s in sectors if s["ok"])
        run_search(tic, trow, status_row, prep, RESPATH)
        status_row = pd.read_csv(STATUS, dtype={"tic": int}).query("tic == @tic").iloc[0].to_dict() if STATUS.exists() else status_row
        return status_row
    except Exception as exc:  # noqa: BLE001
        status_row.update(status=f"EXCEPTION {type(exc).__name__}: {exc}",
                          seconds=round(time.time() - t_start, 2))
        append_status(status_row)
        traceback.print_exc()
        return status_row


def run_search(tic: int, trow: pd.Series, status_row: dict, prep: dict, respath: pathlib.Path):
    ok = [s for s in prep["sectors"] if s.get("ok")]
    status_row["n_ok"] = len(ok)
    if len(ok) == 0:
        status_row.update(status="no usable sectors", top_fails="no_usable_sector")
        append_status(status_row)
        return status_row
    arr = np.load(respath)
    secdata = {}
    peaks = []
    for rec in ok:
        sector = int(rec["sector"])
        tt = arr[f"s{sector}_t"]
        yy = arr[f"s{sector}_y"]
        g = L.grid_search_sector(tt, yy)
        if g is None:
            rec["search_ok"] = False
            continue
        rec["search_ok"] = True
        rec["n_peaks"] = len(g["peaks"])
        rec["t_mid"] = float(0.5 * (tt.min() + tt.max()))
        secdata[sector] = {
            "tt": tt, "yy": yy, "sig": g["sig"], "bls": g["bls"],
            "t_mid": rec["t_mid"],
        }
        for p in g["peaks"]:
            q = dict(p)
            q["sector"] = sector
            q["t_mid"] = rec["t_mid"]
            peaks.append(q)
    # refresh prep json with search fields / t_mid
    (SEARCHDIR / f"{tic}_prep.json").write_text(json.dumps(tojson(prep), indent=1))

    n_usable = len(secdata)
    if n_usable == 0:
        status_row.update(status="no usable sectors after search",
                          top_fails="no_usable_sector")
        append_status(status_row)
        return status_row
    # concatenate all usable cleaned residuals for the fine global stage
    all_t = np.concatenate([secdata[s]["tt"] for s in sorted(secdata)])
    all_y = np.concatenate([secdata[s]["yy"] for s in sorted(secdata)])
    dy_parts = []
    for s in sorted(secdata):
        yy = secdata[s]["yy"]
        madp = 1.4826 * np.median(np.abs(yy - np.median(yy)))
        dy_parts.append(np.full(len(yy), madp if madp > 0 else 1e-4))
    all_dy = np.concatenate(dy_parts)
    order = np.argsort(all_t)
    all_t, all_y, all_dy = all_t[order], all_y[order], all_dy[order]
    sig_global = L.sigma_box(all_t, all_y)
    T_total = float(all_t.max() - all_t.min())
    t_typ = float(np.median([secdata[s]["tt"].max() - secdata[s]["tt"].min()
                             for s in secdata]))
    families = L.broad_families(peaks, t_typ)
    seeds = [f for f in families
             if len(f["members"]) >= (2 if n_usable >= 2 else 1)
             and f["S_local"] >= 7.0]
    skipped_families = len(seeds) - min(len(seeds), 12)
    seeds = seeds[:12]
    trials = []
    for fam in seeds:
        try:
            tr = L.global_refine_family(fam, secdata, all_t, all_y,
                                         all_dy, sig_global, T_total)
        except Exception as exc:  # noqa: BLE001
            trials.append({"P": np.nan, "fails": [f"global_exception:{type(exc).__name__}: {exc}"],
                           "pass": False, "Z_total": 0.0, "S_global_bls": 0.0})
            continue
        if tr is None:
            continue
        tr["fails"] = list(tr.get("fails", []))
        tr["fails"] += L.period_exclusion_fails(tr["P"], float(trow.pair_period_d))
        if n_usable < 2:
            tr["fails"] = list(tr["fails"]) + ["single_sector_only"]
        tr["pass"] = len(tr["fails"]) == 0
        tr["S_local_family"] = fam["S_local"]
        tr["family_sectors"] = sorted(int(m["sector"]) for m in fam["members"])
        tr["family_members"] = [
            {"sector": int(m["sector"]), "period_d": float(m["period_d"]),
             "S": float(m["S"]), "depth": float(m["depth"])}
            for m in fam["members"]
        ]
        trials.append(tr)
    trials = sorted(trials, key=lambda x: (-float(x.get("Z_total", 0.0)),
                                           -float(x.get("S_global_bls", 0.0))))
    passes = [t for t in trials if t.get("pass")]
    out = {
        "tic": int(tic), "pair_period_d": float(trow.pair_period_d),
        "n_usable_sectors": n_usable, "T_total_d": T_total,
        "n_peaks": len(peaks), "n_families": len(families),
        "n_seed_families": len(seeds), "n_skipped_families": int(skipped_families),
        "n_pass": len(passes), "trials": trials,
        "families_summary": [
            {"S_local": f["S_local"], "freq_mean": f["freq_mean"],
             "period_mean_d": float(1.0 / f["freq_mean"]),
             "n_sectors": len(f["members"]),
             "sectors": sorted(int(m["sector"]) for m in f["members"])}
            for f in families[:30]
        ],
        "sectors": prep["sectors"],
    }
    (SEARCHDIR / f"{tic}.json").write_text(json.dumps(tojson(out), indent=1))
    rows = []
    for e in trials:
        ph = e.get("phase", {})
        rows.append({
            "tic": int(tic), "period_d": e.get("P", np.nan),
            "t0_btjd": e.get("t0", np.nan),
            "duration_h": float(e.get("dur", np.nan)) * 24.0,
            "S_global_bls": e.get("S_global_bls", np.nan),
            "Z_total": e.get("Z_total", ph.get("Z_total", np.nan)),
            "n_sectors": ph.get("n_good_sectors", 0),
            "n_dips": ph.get("n_dips_good", 0),
            "n_valid_dips": ph.get("n_valid_dips", 0),
            "Z_first": ph.get("Z_first", np.nan),
            "Z_second": ph.get("Z_second", np.nan),
            "depth_ratio": e.get("depth_ratio", np.nan),
            "S_local_family": e.get("S_local_family", np.nan),
            "family_sectors": ";".join(map(str, e.get("family_sectors", []))),
            "pass": bool(e.get("pass", False)),
            "fails": ";".join(e.get("fails", [])),
        })
    if rows:
        df = pd.DataFrame(rows)
        if CLUSTERS.exists():
            old = pd.read_csv(CLUSTERS)
            old = old[old.tic != int(tic)]
            df = pd.concat([old, df], ignore_index=True)
        df.to_csv(CLUSTERS, index=False)
    top = trials[0] if trials else None
    status_row.update(
        n_clusters=len(families), n_pass=len(passes),
        top_period_d=round(float(top.get("P", np.nan)), 6) if top else np.nan,
        top_S=round(float(top.get("Z_total", np.nan)), 3) if top else np.nan,
        top_fails=(";".join(top.get("fails", [])) if top else "no_families"),
        status="ok",
    )
    append_status(status_row)
    return status_row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tic", type=int, default=None)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    manifest = pd.read_csv(MANIFEST, dtype={"tic": int}) if MANIFEST.exists() else pd.DataFrame(columns=["tic"])
    t = pd.read_csv(TARGETS).sort_values("order")
    if POSITIONS.exists():
        pos = pd.read_csv(POSITIONS, dtype={"source_id": str})
        pos = pos.rename(columns={"source_id": "gaia_dr4"})
        t["gaia_dr4"] = t.gaia_dr4.astype(str)
        t = t.merge(pos[["gaia_dr4", "ra", "dec"]], on="gaia_dr4", how="left")
    if args.tic is not None:
        t = t[t.tic == args.tic]
    elif args.limit is not None:
        t = t.head(args.limit)
    for _, tr in t.iterrows():
        print(f"[start] TIC {int(tr.tic)} ({tr.group})", flush=True)
        r = run_star(tr, manifest, force=args.force)
        print(f"[done ] TIC {r.get('tic')} status={r.get('status')} ok={r.get('n_ok')} "
              f"pass={r.get('n_pass')} topP={r.get('top_period_d')} topS={r.get('top_S')} "
              f"fails={r.get('top_fails')} t={r.get('seconds')}s", flush=True)


if __name__ == "__main__":
    main()
