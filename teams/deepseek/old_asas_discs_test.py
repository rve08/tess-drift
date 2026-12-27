"""Per-star ASAS-3 line-up test for 46-ds-a-old-asas-discs.

Rule: rule_old_asas_discs.md.  Vectorised grid + 1,000 wrong date/lap draws.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import pathlib
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
ROOT = CACHE / "asas3"
SEL = CACHE / "sample_selected.csv"
RES_JSONL = CACHE / "results.jsonl"
RES_CSV = CACHE / "results.csv"
BTJD_J2016 = 388.5

KS = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
LS = np.array([-1.5, -0.75, 0.0, 0.75, 1.5])


def window_days(P):
    return np.clip(0.10 * np.asarray(P, dtype=float), 3.0, 40.0)


def stats_trials(t, m, P, T):
    """Return S for each trial (P,T arrays same shape).  -inf if invalid."""
    t = np.asarray(t, float)
    m = np.asarray(m, float)
    P = np.atleast_1d(np.asarray(P, float))
    T = np.atleast_1d(np.asarray(T, float))
    N = len(t)
    tot = m.sum()
    totsq = (m * m).sum()
    phi = ((t[None, :] - T[:, None]) / P[:, None] + 0.5) % 1.0 - 0.5
    h = window_days(P) / (2.0 * P)
    mask = np.abs(phi) <= h[:, None]
    n_in = mask.sum(axis=1).astype(float)
    n_out = N - n_in
    valid = (n_in >= 3) & (n_out >= 20)
    sum_in = (mask * m[None, :]).sum(axis=1)
    sumsq_in = (mask * (m * m)[None, :]).sum(axis=1)
    mean_in = np.divide(sum_in, n_in, out=np.full_like(sum_in, np.nan), where=n_in > 0)
    mean_out = np.divide(tot - sum_in, n_out, out=np.full_like(sum_in, np.nan),
                         where=n_out > 0)
    ssw = sumsq_in - sum_in * sum_in / np.where(n_in > 0, n_in, 1.0)
    ss_out = totsq - sumsq_in - (tot - sum_in) ** 2 / np.where(n_out > 0, n_out, 1.0)
    var_out = np.divide(ss_out, n_out - 1.0, out=np.full_like(sum_in, np.nan),
                        where=n_out > 1)
    var_out = np.where(np.isfinite(var_out), var_out, np.nan)
    denom = np.sqrt(np.where(var_out > 0, var_out, np.nan) *
                    (1.0 / np.where(n_in > 0, n_in, 1.0) +
                     1.0 / np.where(n_out > 0, n_out, 1.0)))
    S = (mean_in - mean_out) / denom
    S = np.where(valid & np.isfinite(S), S, -np.inf)
    return S, mask, n_in, n_out, mean_in, mean_out, var_out


def grid_trials(P0, Pe, T1, T2, ST1, ST2):
    ps, ts, bs, kk, ll = [], [], [], [], []
    for b, (T, ST) in enumerate([(T1, ST1), (T2, ST2)]):
        for k in KS:
            for l in LS:
                ps.append(max(P0 + k * Pe, 1.0))
                ts.append(T + l * ST)
                bs.append(b)
                kk.append(k)
                ll.append(l)
    return (np.array(ps), np.array(ts), np.array(bs),
            np.array(kk), np.array(ll))


def null_trials(P0, Pe, T1, T2, ST1, ST2, n_null=1000, n_date=500, seed=1):
    """(n_null, 2 branches, 5 k, 5 l) trial periods/times."""
    rng = np.random.default_rng(seed)
    Pw = np.empty(n_null)
    Pw[:n_date] = P0
    Pw[n_date:] = rng.uniform(50.0, 2000.0, size=n_null - n_date)
    # wrong date/lap: shift both conjunction dates by the same uniform offset
    shift = rng.uniform(0.0, 1.0, size=n_null) * Pw
    # build [n_null, 2, nK, nL]
    nK, nL = len(KS), len(LS)
    P = np.empty((n_null, 2, nK, nL))
    T = np.empty((n_null, 2, nK, nL))
    for b, (Tb, ST) in enumerate([(T1, ST1), (T2, ST2)]):
        for ki, k in enumerate(KS):
            pt = np.maximum(Pw + k * Pe, 1.0)
            for li, l in enumerate(LS):
                P[:, b, ki, li] = pt
                T[:, b, ki, li] = Tb + shift + l * ST
    return P, T


def star_test(t, m, P0, Pe, T1, T2, ST1, ST2, n_null=1000, seed=1,
              n_date=500):
    t = np.asarray(t, float)
    m = np.asarray(m, float)
    N = len(t)
    P_obs, T_obs, B_obs, K_obs, L_obs = grid_trials(P0, Pe, T1, T2, ST1, ST2)
    S_obs_arr, mask_obs, nin_obs, nout_obs, mi_obs, mo_obs, vo_obs = stats_trials(
        t, m, P_obs, T_obs)
    ib = int(np.argmax(S_obs_arr))
    S_obs = float(S_obs_arr[ib])
    out = {"n_good": int(N), "S_obs": S_obs,
           "best_P": float(P_obs[ib]), "best_T": float(T_obs[ib]),
           "best_branch": int(B_obs[ib] + 1), "best_k": int(K_obs[ib]),
           "best_l": float(L_obs[ib]),
           "window_days": float(window_days(P_obs[ib])),
           "window_phase_half": float(window_days(P_obs[ib]) / (2 * P_obs[ib])),
           "n_in": int(nin_obs[ib]) if np.isfinite(nin_obs[ib]) else 0,
           "n_out": int(nout_obs[ib]) if np.isfinite(nout_obs[ib]) else 0}
    # nominal S for both branches
    Sn, _, _, _, _, _, _ = stats_trials(t, m,
        np.array([P0, P0]), np.array([T1, T2]))
    out["s_nominal_b1"] = float(Sn[0]) if np.isfinite(Sn[0]) else None
    out["s_nominal_b2"] = float(Sn[1]) if np.isfinite(Sn[1]) else None
    if not np.isfinite(S_obs):
        out.update(p=1.0, p_date=1.0, p_lap=1.0, depth_mag=0.0,
                   depth_err=None, depth_flux_pct=0.0, n_laps_in=0,
                   n_laps_positive=0, s_drop1=None, flag=False, strong=False,
                   status="tested_no_valid_grid")
        return out
    depth = float(mi_obs[ib] - mo_obs[ib])
    dn = float(np.sqrt(vo_obs[ib] * (1.0 / nin_obs[ib] + 1.0 / nout_obs[ib])))
    out["depth_mag"] = depth
    out["depth_err"] = dn
    out["depth_flux_pct"] = float(100.0 * (1.0 - 10.0 ** (-0.4 * depth)))
    mask = mask_obs[ib]
    Pbest = float(P_obs[ib])
    Tbest = float(T_obs[ib])
    lap = np.round((t - Tbest) / Pbest).astype(np.int64)
    inlaps = np.unique(lap[mask])
    out["n_laps_in"] = int(len(inlaps))
    pos = 0
    lap_depths = []
    for lp in inlaps:
        mm = mask & (lap == lp)
        d = float(m[mm].mean() - mo_obs[ib])
        lap_depths.append(round(d, 4))
        if d > 0:
            pos += 1
    out["n_laps_positive"] = int(pos)
    out["lap_depths"] = json.dumps(lap_depths[:20])
    # drop the single faintest in-window point
    idx = np.where(mask)[0]
    if len(idx) > 1:
        drop = idx[np.argmax(m[idx])]
        keep = mask.copy()
        keep[drop] = False
        n_in2 = mask.sum() - 1
        if n_in2 >= 3:
            mi2 = m[keep].mean()
            Sdrop = (mi2 - mo_obs[ib]) / np.sqrt(vo_obs[ib] * (1.0 / n_in2 + 1.0 / nout_obs[ib]))
            out["s_drop1"] = float(Sdrop)
        else:
            out["s_drop1"] = None
    else:
        out["s_drop1"] = None
    # null
    rng = np.random.default_rng(seed + 7919)
    Pn, Tn = null_trials(P0, Pe, T1, T2, ST1, ST2, n_null=n_null,
                         n_date=n_date, seed=seed + 1000003)
    S_null = np.empty(n_null)
    chunk = 100
    for start in range(0, n_null, chunk):
        stop = min(start + chunk, n_null)
        Sn, _, _, _, _, _, _ = stats_trials(t, m, Pn[start:stop].reshape(-1),
                                            Tn[start:stop].reshape(-1))
        S_null[start:stop] = Sn.reshape(stop - start, -1).max(axis=1)
    out["p"] = float((1 + np.sum(S_null >= S_obs)) / (1 + n_null))
    out["p_date"] = float((1 + np.sum(S_null[:n_date] >= S_obs)) / (1 + n_date))
    out["p_lap"] = float((1 + np.sum(S_null[n_date:] >= S_obs)) /
                         (1 + (n_null - n_date)))
    flag = (out["p"] < 0.01 and depth >= 0.05 and
            out["n_laps_in"] >= 2 and out["n_laps_positive"] >= 2)
    strong = (flag and out["p"] <= 0.002 and out["p_date"] <= 0.02 and
              out["p_lap"] <= 0.02)
    out["flag"] = bool(flag)
    out["strong"] = bool(strong)
    out["status"] = "tested"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--n-null", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=1)
    args = ap.parse_args()
    sel = pd.read_csv(SEL, low_memory=False)
    # make sure the control states exist / all selected states; selected may
    # include forced controls at end
    done = {}
    if RES_JSONL.exists():
        for line in RES_JSONL.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                if r.get("status") == "tested":
                    done[str(r.get("source_id"))] = r
            except Exception:
                pass
    print("selected", len(sel), "already done", len(done), flush=True)
    rows = sel.to_dict("records")
    if args.limit:
        rows = rows[:args.limit]
    t0 = time.time()
    n_new = 0
    for row in rows:
        sid = str(int(row["source_id"]))
        if sid in done:
            continue
        if args.workers > 1:
            pass  # workers not used in this simple serial loop
        dpath = ROOT / sid
        base = {"source_id": sid, "tic": row.get("tic"),
                "selection_rank": row.get("selection_rank"),
                "in_top1500": bool(row.get("in_top1500")),
                "forced_control": bool(row.get("forced_control")),
                "gaia_ra": row.get("gs_ra"), "gaia_dec": row.get("gs_dec"),
                "gaia_G": row.get("phot_g_mean_mag"),
                "gaia_parallax": row.get("parallax"),
                "gaia_bp_rp": row.get("bp_rp"),
                "P0": row.get("period"), "sigma_P": row.get("period_error"),
                "t_conj_J2016_1": row.get("t_conj_J2016_1"),
                "t_conj_J2016_2": row.get("t_conj_J2016_2"),
                "sigma_T0_1": row.get("sigma_epoch_1"),
                "sigma_T0_2": row.get("sigma_epoch_2")}
        sp = dpath / "state.json"
        if not sp.exists():
            # not fetched yet: leave it out so a later run can test it
            continue
        else:
            st = json.loads(sp.read_text(encoding="utf-8"))
            res = dict(base)
            res["asas_id"] = st.get("asas_id")
            res["sep_arcsec"] = st.get("sep_arcsec")
            res["blend"] = st.get("blend")
            res["n_within_30"] = st.get("n_within_30")
            res["asas_status"] = st.get("status")
            if st.get("status") != "ok":
                res.update(status=st.get("status"), p=None, flag=False,
                           strong=False, S_obs=None, depth_mag=None,
                           n_good=st.get("n_good", 0))
            else:
                g = pd.read_csv(dpath / "good.csv")
                # ensure finite mags/times
                g = g[np.isfinite(g.btjd) & np.isfinite(g.MAG_0)]
                res["n_good"] = int(len(g))
                # guard against missing orbital inputs
                vals = [row.get("period"), row.get("period_error"),
                        row.get("t_conj_J2016_1"), row.get("t_conj_J2016_2"),
                        row.get("sigma_epoch_1"), row.get("sigma_epoch_2")]
                if any(v is None or not np.isfinite(float(v)) for v in vals):
                    res.update(status="bad_orbit", p=None, flag=False, strong=False)
                else:
                    out = star_test(
                        g.btjd.to_numpy(float), g.MAG_0.to_numpy(float),
                        float(row["period"]), float(row["period_error"]),
                        float(row["t_conj_J2016_1"]), float(row["t_conj_J2016_2"]),
                        float(row["sigma_epoch_1"]), float(row["sigma_epoch_2"]),
                        n_null=args.n_null,
                        seed=(int(sid) % (2**31 - 1)) + 17)
                    res.update(out)
        with RES_JSONL.open("a", encoding="utf-8") as h:
            h.write(json.dumps(res, default=str) + "\n")
        done[sid] = res
        n_new += 1
        if n_new % 10 == 0 or n_new == 1:
            print(f"new {n_new} elapsed {time.time()-t0:.0f}s last {sid} "
                  f"status={res.get('status')} p={res.get('p')} "
                  f"n_laps={res.get('n_laps_in')} flag={res.get('flag')}",
                  flush=True)
        if n_new % 50 == 0:
            pd.DataFrame(list(done.values())).to_csv(RES_CSV, index=False)
    # final csv
    df = pd.DataFrame(list(done.values()))
    df.to_csv(RES_CSV, index=False)
    print("done; total", len(df), "flags", int(df.get("flag", pd.Series()).fillna(False).sum())
          if len(df) else 0, "elapsed %.0f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
