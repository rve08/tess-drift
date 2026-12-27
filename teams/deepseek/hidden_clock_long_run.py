"""Run the longer-clock block-delay follow-up for the top ten leads."""
from __future__ import annotations
import json, pathlib, math
import numpy as np, pandas as pd

import hidden_clock_run as H
import hidden_clock_long as L

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "hidden_clock"


def tess_clock(tic):
    g = L.VALID[L.VALID.tic == tic].sort_values("mean_time")
    P = float(g.P.iloc[0])
    t = g.mean_time.to_numpy(float)
    Tp = g.Tp.to_numpy(float); Ts = g.Ts.to_numpy(float)
    eTp = g.e_Tp_min.to_numpy(float); eTs = g.e_Ts_min.to_numpy(float)
    n = len(t); span = float(t.max() - t.min())
    tref = float(Tp.min())
    ncyc = np.round((Tp - tref) / P).astype(float)
    sep_d = (Ts - Tp) % P
    M = Tp + 0.5 * sep_d
    y = (M - (tref + ncyc * P)) * 86400.0
    sig_formal = 0.5 * np.sqrt(eTp * eTp + eTs * eTs) * 60.0
    x = (t - t.mean()) / span
    G = (g.sep_min.to_numpy(float) - P * 720.0) * 60.0
    sig_g = np.sqrt(eTp * eTp + eTs * eTs) * 60.0
    jg = H.jitter_for_gap(x, G, sig_g)
    bg = H.wls(np.column_stack([np.ones(n), x, x * x]), G,
               np.sqrt(sig_g ** 2 + jg))[0]
    g2 = float(bg[2])
    y_adj = y - 0.5 * g2 * x * x
    jy2 = H.jitter_for_line(x, y_adj, sig_formal, n - 2)
    sig_adj = np.sqrt(sig_formal ** 2 + jy2)
    return t, y_adj, sig_adj


def survey_blocks(tic, eph):
    rows = []
    for survey, reader, blockf in (("asassn", L.read_asassn, L.asassn_blocks),
                                   ("asas3", L.read_asas3, L.asas3_blocks),
                                   ("gaia", L.read_gaia, L.gaia_blocks)):
        try:
            d = reader(tic)
        except Exception as e:
            print("  read err", survey, repr(e)[:100], flush=True); d = None
        if d is None or not len(d):
            continue
        if survey == "gaia":
            blocks = L.gaia_blocks(d, block_days=730.0, minpts=40)
        else:
            blocks = blockf(d)
        print(" ", survey, "points", len(d), "blocks", len(blocks), flush=True)
        for g in blocks:
            r = L.block_fit(g.t.values, g.y.values, g.sig.values,
                            g.band.values, eph)
            if not r.get("ok"):
                continue
            rows.append(dict(tic=tic, survey=survey, t=float(g.t.mean()),
                             n=int(r["n"]), nin=int(r["nin"]),
                             dm_s=float(r["dm_s"]), err_s=float(r["err_s"]),
                             chi2red=float(r["chi2red"])))
    return pd.DataFrame(rows)


def wls_chi(X, y, sig):
    w = 1.0 / sig ** 2
    A = (X * w[:, None]).T @ X
    b = np.linalg.solve(A, (X * w[:, None]).T @ y)
    r = y - X @ b
    chi = float(np.sum((r / sig) ** 2))
    return b, chi


def combined_fit(tic, delays, P):
    tT, yT, sT = tess_clock(tic)
    # Drop aliased / poorly constrained block fits before combining.
    if len(delays):
        delays = delays[(delays.nin >= 12) &
                        (np.abs(delays.dm_s) < 0.30 * P * 86400.0) &
                        (delays.err_s < 0.15 * P * 86400.0)].copy()
    ts, ys, ss, lab = [tT], [yT], [sT], [np.zeros(len(tT), int)]
    for j, (survey, code) in enumerate((("asassn", 1), ("asas3", 2), ("gaia", 3))):
        q = delays[delays.survey == survey]
        if len(q):
            ts.append(q.t.values); ys.append(q.dm_s.values); ss.append(q.err_s.values)
            lab.append(np.full(len(q), code))
    t = np.concatenate(ts); y = np.concatenate(ys); sig = np.concatenate(ss)
    lab = np.concatenate(lab)
    n = len(t); spans = float(t.max() - t.min())
    x = (t - t.mean()) / spans
    surveys = sorted(set(lab))
    # intercept per survey + common slope
    D = np.column_stack([(lab == s).astype(float) for s in surveys])
    Xlin = np.column_stack([D, x])
    # Per-survey error rescaling until each survey has chi2/dof ~ 1.  The block
    # delays have model-dependent errors (a super-Gaussian template fit to
    # ground-based data), so the formal curvature errors underestimate the
    # real scatter; this is the same jitter idea as in the main analysis.
    f = np.ones(len(surveys))
    for _ in range(30):
        se = sig * f[np.searchsorted(surveys, lab)]
        blin, chi_lin = wls_chi(Xlin, y, se)
        r = (y - Xlin @ blin) / se
        any_change = False
        for j, s in enumerate(surveys):
            m = lab == s
            d = float(m.sum())
            if d > 2:
                red = float(np.sum(r[m] ** 2)) / max(d - 1, 1)
                new = f[j] * math.sqrt(max(red, 1e-12))
                new = min(max(new, 1e-3), 1e6)
                if abs(new - f[j]) / f[j] > 1e-5:
                    any_change = True
                f[j] = new
        if not any_change:
            break
    se = sig * f[np.searchsorted(surveys, lab)]
    blin, chi_lin = wls_chi(Xlin, y, se)
    # per-survey intercept only (no slope) for reference
    b0, chi_const = wls_chi(D, y, sig)
    ln = math.log(n)
    Xq = np.column_stack([Xlin, x * x])
    bq, chi_q = wls_chi(Xq, y, se)
    dbic_q = chi_lin - chi_q - ln
    amp_q = float(np.ptp(bq[-1] * x * x))
    # sinusoid: log-spaced periods 30 to 60000 d
    periods = np.exp(np.linspace(np.log(30.0), np.log(60000.0), 1500))
    best = dict(dbic=-np.inf, P=np.nan, amp=np.nan)
    for P in periods:
        Xs = np.column_stack([Xlin, np.cos(2 * np.pi * t / P), np.sin(2 * np.pi * t / P)])
        bs, chis = wls_chi(Xs, y, se)
        comp = bs[-2] * np.cos(2 * np.pi * t / P) + bs[-1] * np.sin(2 * np.pi * t / P)
        amp = float(np.ptp(comp))
        d = chi_lin - chis - 3 * ln
        if d > best["dbic"]:
            best = dict(dbic=float(d), P=float(P), amp=amp)
    out = dict(tic=int(tic), n_total=int(n), n_tess=int(len(tT)),
               n_asassn=int((lab == 1).sum()), n_asas3=int((lab == 2).sum()),
               n_gaia=int((lab == 3).sum()), span_d=float(t.max() - t.min()),
               chi2red_lin=float(chi_lin / max(n - Xlin.shape[1], 1)),
               dbic_q=float(dbic_q), amp_q_s=amp_q,
               dbic_s=best["dbic"], P_s_d=best["P"], amp_s_s=best["amp"],
               survey_scale=";".join(f"{s}:{v:.2f}" for s, v in zip(surveys, f)))
    out["long_signal"] = bool((dbic_q > 20 and amp_q >= 30) or
                              (best["dbic"] > 20 and best["amp"] >= 30))
    return out


def main():
    top = pd.read_csv(TEAM / "hidden_in_the_clock_top10.csv")
    allrows = []
    summ = []
    cache_path = TEAM / "hidden_clock_long_delays.csv"
    existing = pd.read_csv(cache_path) if cache_path.exists() else pd.DataFrame()
    for _, row in top.iterrows():
        tic = int(row.tic)
        print("\nTIC", tic, flush=True)
        eph = L.ephemeris(tic)
        if len(existing) and (existing.tic == tic).any():
            dd = existing[existing.tic == tic].copy()
        else:
            dd = survey_blocks(tic, eph)
        # ASAS-3: only use stars whose #ra=/#dec= dataset coords all lie within
        # 30 arcsec of the TIC position (rule section 7).
        stpath = TEAM / "hidden_clock_asas3_status.csv"
        if stpath.exists():
            st3 = pd.read_csv(stpath)
            bad3 = set(int(x) for x in st3.loc[st3.coords_ok != True, "tic"].dropna())
            if bad3:
                dd = dd[~((dd.survey == "asas3") & dd.tic.isin(bad3))]
        if len(dd):
            allrows.append(dd)
        sf = combined_fit(tic, dd, eph["P"])
        sf["tic"] = tic
        summ.append(sf)
        print("  combined:", {k: (round(v, 2) if isinstance(v, float) else v)
                             for k, v in sf.items()}, flush=True)
    if allrows:
        pd.concat(allrows, ignore_index=True).to_csv(TEAM / "hidden_clock_long_delays.csv", index=False)
    pd.DataFrame(summ).to_csv(TEAM / "hidden_clock_long_summary.csv", index=False)
    print("\nWROTE hidden_clock_long_delays.csv, hidden_clock_long_summary.csv")


if __name__ == "__main__":
    main()
