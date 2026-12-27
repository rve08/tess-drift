"""56-ds-a-hidden-in-the-clock: average (primary+secondary)/2 clock for the 171
turning-orbit stars, following rule_hidden_in_the_clock.md (+ addendum 1).

Inputs are the already measured per-sector Tp, Ts and mean_time of
turn_sector_times.csv (QLP repaired timestamps).  For each star we form the
midpoint O-C, remove the linear ephemeris as a straight line, remove the
quadratic turning rest of the gap, and look for a bend or a sinusoid wave.
Fair fakes permute the paired (value, error) across the fixed sector times.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import time

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CKPT = TEAM / "cache" / "hidden_clock_checkpoints"
FREQS = np.linspace(1.0, 12.0, 441)  # cycles per observed span (Round-4 grid)


def load_valid():
    d = pd.read_csv(TEAM / "turn_sector_times.csv")
    d = d[d["valid"] == True].copy()
    good = (
        (d["e_dp"] > 0)
        & (d["e_ds"] > 0)
        & (d["dp"] >= 5 * d["e_dp"])
        & (d["ds"] >= 5 * d["e_ds"])
        & (np.maximum(d["hp_h"], d["hs_h"]) < 0.12 * d["P"] * 24)
    )
    d = d[good].copy()
    return d


def wls(X, y, sig):
    w = 1.0 / (sig * sig)
    A = (X * w[:, None]).T @ X
    b = np.linalg.solve(A, (X * w[:, None]).T @ y)
    r = y - X @ b
    chi = float(np.sum((r / sig) ** 2))
    return b, chi


def jitter_for_line(x, y, sig, dof):
    """smallest j^2 >= 0 with weighted straight-line chi2/dof <= 1."""
    X = np.column_stack([np.ones(len(x)), x])

    def red(j2):
        s = np.sqrt(sig * sig + j2)
        return wls(X, y, s)[1] / max(dof, 1)

    if red(0.0) <= 1.0:
        return 0.0
    lo, hi = 0.0, 1.0
    while red(hi) > 1.0:
        hi *= 2.0
        if hi > 1e14:
            return hi
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if red(mid) > 1.0:
            lo = mid
        else:
            hi = mid
    return hi


def jitter_for_gap(x, g, sigg):
    X = np.column_stack([np.ones(len(x)), x, x * x])
    dof = len(x) - 3

    def red(j2):
        s = np.sqrt(sigg * sigg + j2)
        return wls(X, g, s)[1] / max(dof, 1)

    if red(0.0) <= 1.0:
        return 0.0
    lo, hi = 0.0, 1.0
    while red(hi) > 1.0:
        hi *= 2.0
        if hi > 1e14:
            return hi
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if red(mid) > 1.0:
            lo = mid
        else:
            hi = mid
    return hi


def design_freqs(x):
    """(F,n,4) sinusoid designs [1,x,cos,sin]; x is in units of full span."""
    F = len(FREQS)
    n = len(x)
    X = np.empty((F, n, 4), dtype=float)
    X[:, :, 0] = 1.0
    X[:, :, 1] = x
    for i, f in enumerate(FREQS):
        ang = 2.0 * np.pi * f * x
        X[i, :, 2] = np.cos(ang)
        X[i, :, 3] = np.sin(ang)
    return X


def _chi2_fixed(Xw, X, Y, W, sumsq):
    """Batch weighted chi2 for fixed designs; W,Y (B,n), X (n,k)."""
    G = np.einsum("bn,nk->bk", Y * W, X, optimize=True)
    # Xw = W * X, so Xw^T X = X^T W X is the weighted normal matrix.
    A = np.einsum("bni,nj->bij", Xw, X, optimize=True)
    beta = np.linalg.solve(A, G[:, :, None])[:, :, 0]
    explained = np.einsum("bk,bk->b", G, beta)
    return sumsq - explained, beta


def observed_models(x, y, sig):
    """Observed quadratic and sinusoid fits; returns dicts with amplitudes."""
    n = len(y)
    ln = math.log(n)
    Xlin = np.column_stack([np.ones(n), x])
    Xquad = np.column_stack([np.ones(n), x, x * x])
    blin, chi_lin = wls(Xlin, y, sig)
    bq, chi_q = wls(Xquad, y, sig)
    q = float(bq[2])
    qterm = q * x * x
    amp_q = float(np.ptp(qterm))
    dbic_q = chi_lin - chi_q - ln

    Xs = design_freqs(x)
    best = dict(dbic=-np.inf, f=np.nan, amp=np.nan, A=np.nan, B=np.nan, chi=np.inf)
    best_noamp = dict(dbic=-np.inf)
    for i, f in enumerate(FREQS):
        bs, chi_s = wls(Xs[i], y, sig)
        comp = bs[2] * np.cos(2 * np.pi * f * x) + bs[3] * np.sin(2 * np.pi * f * x)
        amp = float(np.ptp(comp))
        d = chi_lin - chi_s - 3.0 * ln
        if d > best_noamp["dbic"]:
            best_noamp = dict(dbic=float(d), f=float(f), amp=amp)
        if amp >= 30.0 and d > best["dbic"]:
            best = dict(dbic=float(d), f=float(f), amp=amp,
                        A=float(bs[2]), B=float(bs[3]), chi=float(chi_s))
    return dict(chi_lin=chi_lin, blin=blin, dbic_q=float(dbic_q),
                q=q, amp_q=amp_q, chi_q=float(chi_q),
                dbic_s=float(best["dbic"]), f_s=float(best["f"]),
                amp_s=float(best["amp"]), A_s=float(best["A"]),
                B_s=float(best["B"]),
                dbic_s_noamp=float(best_noamp["dbic"]),
                f_s_noamp=float(best_noamp["f"]),
                amp_s_noamp=float(best_noamp["amp"]))


def best_damp(obs):
    cands = []
    if obs["amp_q"] >= 30.0:
        cands.append(("bend", obs["dbic_q"], obs["amp_q"]))
    if np.isfinite(obs["dbic_s"]) and obs["amp_s"] >= 30.0:
        cands.append(("wave", obs["dbic_s"], obs["amp_s"]))
    if not cands:
        return -np.inf
    return max(c[1] for c in cands)


def permutation_null(x, y, sig, shuffles, rng, chunk=500):
    """Batch Freedman-Lane permutation null of D_amp.

    The straight line is fitted first; the paired residuals (r_i, sigma_i) are
    shuffled across the fixed sector times and added back to the fitted line.
    Shuffling y itself would not be exchangeable here because the observed
    ordering is the one in which the fitted straight line works; the reduced
    model must stay in every null draw.
    """
    n = len(y)
    ln = math.log(n)
    Xlin = np.column_stack([np.ones(n), x])
    Xquad = np.column_stack([np.ones(n), x, x * x])
    Xs = design_freqs(x)
    blin, _ = wls(Xlin, y, sig)
    eta = Xlin @ blin
    resid = y - eta
    null = np.empty(shuffles, dtype=float)
    done = 0
    while done < shuffles:
        b = min(chunk, shuffles - done)
        P = np.argsort(rng.random((b, n)), axis=1)
        Yb = eta[None, :] + resid[P]
        Sb = sig[P]
        W = 1.0 / (Sb * Sb)
        sumsq = np.sum(Yb * Yb * W, axis=1)
        Wlin = W[:, :, None] * Xlin[None]
        chi_lin, _ = _chi2_fixed(Wlin, Xlin, Yb, W, sumsq)
        Wq = W[:, :, None] * Xquad[None]
        chi_q, bq = _chi2_fixed(Wq, Xquad, Yb, W, sumsq)
        dq = chi_lin - chi_q - ln
        ampq = np.abs(bq[:, 2]) * np.max(x * x)
        dbest = np.where(ampq >= 30.0, dq, -np.inf)
        for i in range(len(FREQS)):
            Xi = Xs[i]
            Wi = W[:, :, None] * Xi[None]
            chi_i, bi = _chi2_fixed(Wi, Xi, Yb, W, sumsq)
            d = chi_lin - chi_i - 3.0 * ln
            # peak-to-peak of fitted sinusoid at the observed times
            vals = bi[:, 2:4] @ Xi[:, 2:4].T
            ampi = vals.max(axis=1) - vals.min(axis=1)
            dbest = np.maximum(dbest, np.where(ampi >= 30.0, d, -np.inf))
        null[done:done + b] = dbest
        done += b
    return null


def loo_check(x, y, sig, family):
    """Drop each sector in turn; re-fit same family, same absolute grid.
    Returns (all_pass, min_dbic, min_amp)."""
    n = len(x)
    ln = math.log(n - 1)
    fails = 0
    mind = np.inf
    mina = np.inf
    for k in range(n):
        keep = np.arange(n) != k
        xk, yk, sk = x[keep], y[keep], sig[keep]
        if family == "bend":
            Xlin = np.column_stack([np.ones(len(xk)), xk])
            Xq = np.column_stack([np.ones(len(xk)), xk, xk * xk])
            chi0 = wls(Xlin, yk, sk)[1]
            bq, chiq = wls(Xq, yk, sk)
            d = chi0 - chiq - ln
            amp = float(np.ptp(bq[2] * xk * xk))
        else:
            Xlin = np.column_stack([np.ones(len(xk)), xk])
            chi0 = wls(Xlin, yk, sk)[1]
            Xs = design_freqs(xk)
            best = -np.inf
            bestamp = 0.0
            for i, f in enumerate(FREQS):
                bs, chis = wls(Xs[i], yk, sk)
                comp = bs[2] * np.cos(2 * np.pi * f * xk) + bs[3] * np.sin(2 * np.pi * f * xk)
                amp = float(np.ptp(comp))
                if amp >= 30.0:
                    dd = chi0 - chis - 3.0 * ln
                    if dd > best:
                        best = dd
                        bestamp = amp
            if best == -np.inf:
                best = -np.inf
                bestamp = 0.0
            d, amp = float(best), float(bestamp)
        mind = min(mind, d)
        mina = min(mina, amp)
        if not (d > 10.0 and amp >= 30.0):
            fails += 1
    return fails == 0, float(mind), float(mina)


def analyze_star(tic, rows, P, nshuffles, seed):
    t = rows["mean_time"].to_numpy(float)
    Tp = rows["Tp"].to_numpy(float)
    Ts = rows["Ts"].to_numpy(float)
    eTp = rows["e_Tp_min"].to_numpy(float)
    eTs = rows["e_Ts_min"].to_numpy(float)
    n = len(t)
    span = float(t.max() - t.min())
    # Cycle numbering: use the FIRST primary time as reference.  A median Tp
    # can fall half a cycle away when N is even and the middle two sectors are
    # separated by an odd number of cycles (it then jumps by P/2 across the
    # median).  Anchor the integer cycle to the first eclipse instead.
    tref = float(Tp.min())
    ncyc = np.round((Tp - tref) / P).astype(float)
    # Pair each primary with the NEXT secondary in the same cycle, then take the
    # midpoint of that pair.  (Ts-Tp) mod P is the separation D; Ts itself may
    # be recorded before Tp when the secondary falls in the previous cycle.
    sep_d = (Ts - Tp) % P
    M = Tp + 0.5 * sep_d
    y = (M - (tref + ncyc * P)) * 86400.0
    sig_formal = 0.5 * np.sqrt(eTp * eTp + eTs * eTs) * 60.0
    x = (t - t.mean()) / span
    out = dict(tic=int(tic), P_d=float(P), n_sectors=int(n), span_d=span,
               jitter2_y=float("nan"), jitter_used_s=float("nan"))
    if n < 5:
        out.update(note="too few sectors for leave-one-out test (N<5)",
                   tested=False)
        return out

    # --- gap and its quadratic turning rest ---
    G = (rows["sep_min"].to_numpy(float) - P * 720.0) * 60.0
    sig_g = np.sqrt(eTp * eTp + eTs * eTs) * 60.0
    jg = jitter_for_gap(x, G, sig_g)
    sig_g_eff = np.sqrt(sig_g * sig_g + jg)
    Xg = np.column_stack([np.ones(n), x, x * x])
    bg, chi_g = wls(Xg, G, sig_g_eff)
    g2 = float(bg[2])

    # --- raw average clock ---
    jy = jitter_for_line(x, y, sig_formal, n - 2)
    sig_y = np.sqrt(sig_formal ** 2 + jy)
    obs_raw = observed_models(x, y, sig_y)
    D_raw = best_damp(obs_raw)

    # --- turning-adjusted average clock ---
    y_adj = y - 0.5 * g2 * x * x
    jy2 = jitter_for_line(x, y_adj, sig_formal, n - 2)
    sig_adj = np.sqrt(sig_formal ** 2 + jy2)
    obs_adj = observed_models(x, y_adj, sig_adj)
    D_adj = best_damp(obs_adj)

    # raw-passes rules (dBIC > 20, amp >=30)
    raw_cand = bool(D_raw > 20.0)
    adj_cand = bool(D_adj > 20.0)

    # leave-one-out for each family on raw and adjusted
    loo = {}
    for label, yy, ss in (("raw", y, sig_y), ("adj", y_adj, sig_adj)):
        for family in ("bend", "wave"):
            ok, mind, mina = loo_check(x, yy, ss, family)
            loo[f"loo_{label}_{family}"] = bool(ok)
            loo[f"loo_{label}_{family}_min_dbic"] = mind
            loo[f"loo_{label}_{family}_min_amp"] = mina

    # candidate requires every family-qualified path to pass LOO on both clocks.
    # Determine which families actually reach the detection threshold with amp.
    def family_pass(obs):
        f = []
        if obs["dbic_q"] > 20.0 and obs["amp_q"] >= 30.0:
            f.append("bend")
        if np.isfinite(obs["dbic_s"]) and obs["dbic_s"] > 20.0 and obs["amp_s"] >= 30.0:
            f.append("wave")
        return f

    fam_raw = family_pass(obs_raw)
    fam_adj = family_pass(obs_adj)
    all_loo = all(loo[f"loo_raw_{f}"] for f in fam_raw) and \
        all(loo[f"loo_adj_{f}"] for f in fam_adj)
    candidate = bool(fam_raw and fam_adj and all_loo)

    # --- permutation null on the turning-adjusted clock (primary test) ---
    rng = np.random.default_rng(seed + int(tic))
    null = permutation_null(x, y_adj, sig_adj, nshuffles, rng)
    p = float((1 + np.count_nonzero(null >= D_adj)) / (1 + nshuffles))
    # also permutation null of the raw clock? store only p from adjusted per rule;
    # and the shuffled "fires" rate at dBIC>20 & amp>=30.
    fire_adj = float(np.count_nonzero(null > 20.0) / nshuffles)
    rng2 = np.random.default_rng(seed + int(tic) + 999983)
    null_raw = permutation_null(x, y, sig_y, nshuffles, rng2)
    p_raw = float((1 + np.count_nonzero(null_raw >= D_raw)) / (1 + nshuffles))
    fire_raw = float(np.count_nonzero(null_raw > 20.0) / nshuffles)

    out.update(
        tested=True,
        jitter2_y=float(jy), jitter_used_s=float(math.sqrt(jy)),
        jitter2_adj=float(jy2), jitter_used_adj_s=float(math.sqrt(jy2)),
        sigma_formal_med_s=float(np.median(sig_formal)),
        sigma_eff_med_s=float(np.median(sig_y)),
        gap_g2_s=float(g2), gap_g2_err_s=float(0.0), gap_jitter_used_s=float(math.sqrt(jg)),
        gap_chi2=float(chi_g), gap_dof=int(n - 3),
        D_raw=float(D_raw), D_adj=float(D_adj),
        dbic_q_raw=obs_raw["dbic_q"], amp_q_raw=obs_raw["amp_q"],
        dbic_q_adj=obs_adj["dbic_q"], amp_q_adj=obs_adj["amp_q"],
        q_raw=obs_raw["q"], q_adj=obs_adj["q"],
        dbic_s_raw=obs_raw["dbic_s"], amp_s_raw=obs_raw["amp_s"],
        f_s_raw=obs_raw["f_s"], P_s_raw=float(span / obs_raw["f_s"]),
        dbic_s_adj=obs_adj["dbic_s"], amp_s_adj=obs_adj["amp_s"],
        f_s_adj=obs_adj["f_s"], P_s_adj=float(span / obs_adj["f_s"]),
        dbic_s_noamp_adj=obs_adj["dbic_s_noamp"],
        f_s_noamp_adj=obs_adj["f_s_noamp"],
        amp_s_noamp_adj=obs_adj["amp_s_noamp"],
        p_perm=p, p_perm_raw=p_raw,
        fire_rate_adj=fire_adj, fire_rate_raw=fire_raw,
        null_q95=float(np.nanquantile(null, 0.95)),
        null_max=float(np.nanmax(null)),
        fam_raw=";".join(fam_raw), fam_adj=";".join(fam_adj),
        candidate=candidate,
        **loo,
    )
    if candidate:
        out["note"] = "candidate: bend/wave >30 s, dBIC>20 both clocks, LOO passes"
    elif adj_cand or raw_cand:
        out["note"] = "one clock passes dBIC>20 but not both + LOO"
    else:
        out["note"] = ""
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shuffles", type=int, default=500)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seed", type=int, default=20261226)
    ap.add_argument("--out", default=str(TEAM / "hidden_in_the_clock.csv"))
    args = ap.parse_args()
    CKPT.mkdir(parents=True, exist_ok=True)
    d = load_valid()
    stars = pd.read_csv(TEAM / "turning_orbits.csv").sort_values("new_rank")
    rows = []
    t0 = time.monotonic()
    for i, r in stars.reset_index(drop=True).iterrows():
        if args.limit is not None and i >= args.limit:
            break
        tic = int(r.tic)
        ck = CKPT / f"{tic}.json"
        if ck.exists():
            rows.append(json.loads(ck.read_text(encoding="utf-8")))
            continue
        g = d[d.tic == tic].sort_values("mean_time")
        assert len(g) == int(r.n_sectors_used), (tic, len(g), r.n_sectors_used)
        try:
            out = analyze_star(tic, g, float(r.P_d), args.shuffles, args.seed)
        except Exception as e:
            out = dict(tic=tic, error=repr(e), tested=False)
        ck.write_text(json.dumps(out, default=float), encoding="utf-8")
        rows.append(out)
        print(f"[{i+1}/{len(stars)}] tic={tic} n={out.get('n_sectors')} "
              f"D_adj={out.get('D_adj')} p={out.get('p_perm')} "
              f"cand={out.get('candidate')} ({time.monotonic()-t0:.0f}s)",
              flush=True)
    res = pd.DataFrame(rows)
    if "new_rank" in res.columns:
        pass
    res["_rank"] = [int(t) for t in res.tic]
    res = res.sort_values(["candidate", "p_perm", "D_adj"], ascending=[False, True, False],
                          na_position="last")
    res.to_csv(args.out, index=False)
    print("WROTE", args.out, len(res), "rows; candidates:",
          int(res.get("candidate", pd.Series(dtype=bool)).fillna(False).sum()))


if __name__ == "__main__":
    main()
