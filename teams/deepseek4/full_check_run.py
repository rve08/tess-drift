"""Job 66-ds4-a: per-star full check.  Saves one row per star to full_check.csv."""
import os
import sys
import json
import glob
import datetime
import numpy as np
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TEAM)
import full_check_score as FS
import full_check_data as FD

TICS = ["130730352", "221722175", "134357753", "259983537", "363084592", "282622566"]
FULL = ["130730352", "221722175"]
RANK = {"130730352": 469, "221722175": 319, "134357753": 310, "259983537": 509,
        "363084592": 348, "282622566": 457}


def btjd_to_str(x):
    """BTJD -> 'YYYY-MM-DD HH:MM' UTC (BTJD = BJD_TDB - 2457000; ignore <1 min offset)."""
    dt = datetime.datetime(2000, 1, 1, 12, 0) + datetime.timedelta(days=float(x) + 2457000.0 - 2451545.0)
    return dt.strftime("%Y-%m-%d %H:%M")


BTJD_2027_0 = 2461406.5 - 2457000.0
BTJD_2028_0 = BTJD_2027_0 + 365.0


def pair_fit(tic):
    """Try to fit a common ephemeris to the deep TESS excursions (>50% of max)."""
    D = FS.dip_table(tic)
    maxd = float(D.depth.max())
    deep = D[D.depth > 0.5 * maxd].sort_values("t")
    t = deep.t.values
    out = dict(n_deep=len(t), P_pair_true=np.nan, pair_maxres_d=np.nan, pair_kind="none")
    if len(t) >= 3:
        gaps = np.diff(t)
        trial = float(gaps.min())
        # refine on the deep-event times by circular concentration
        best = None
        for P in np.linspace(trial * 0.997, trial * 1.003, 6001):
            ph = (t / P) % 1
            R = abs(np.mean(np.exp(2j * np.pi * ph)))
            if best is None or R > best[0]:
                best = (R, P, np.angle(np.mean(np.exp(2j * np.pi * ph))) / (2 * np.pi) % 1)
        R, P, ph0 = best
        res = (((t / P - ph0 + 0.5) % 1) - 0.5) * P
        out.update(P_pair_true=float(P), pair_maxres_d=float(np.max(np.abs(res))),
                   pair_R=float(R), pair_kind="short-period train")
        # shallow (secondary) events projected on the same lap
        shallow = D[(D.depth > 0.03 * maxd) & (D.depth <= 0.5 * maxd)].sort_values("t")
        if len(shallow):
            phs = ((shallow.t.values / P - ph0 + 0.5) % 1) - 0.5
            out["secondary_phase"] = float(np.median(phs))
            out["n_secondary"] = int(len(shallow))
    elif len(t) == 2:
        out.update(pair_kind="two dips only", two_dip_spacing_d=float(np.diff(t)[0]))
        # if the spacing is close to an integer number of Gaia outer laps, record that
        Pg = float(FD.info().loc[tic].outer_lap_d)
        nround = round(float(np.diff(t)[0]) / Pg)
        if nround >= 1:
            out["spacing_over_Pgaia"] = float(np.diff(t)[0] / Pg)
            out["spacing_as_P"] = float(np.diff(t)[0] / nround)
    return out, deep, D


def weights(tic, orb, gs, depth, L_days):
    """Mass function from the astrometric orbit; pair mass from absolute G."""
    plx = float(gs.parallax)
    a_phot = float(orb.semi_major_axis) / plx
    P_yr = float(orb.period) / 365.25
    f_m = a_phot ** 3 / P_yr ** 2
    MG = float(gs.phot_g_mean_mag) - 5 * np.log10(1000.0 / plx / 10.0)
    M_equiv = 10 ** ((4.7 - MG) / 10.5)
    M_pair = float(M_equiv)
    # solve M3^3/(M_pair+M3)^2 = f
    def solve(Mp):
        lo, hi = 0.01, 10.0
        for _ in range(200):
            mid = (lo + hi) / 2
            val = mid ** 3 / (Mp + mid) ** 2
            if val < f_m:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    M3 = solve(M_pair)
    Mtot = M_pair + M3
    a_rel = a_phot * Mtot / M3
    e = float(orb.eccentricity)
    om = np.radians(float(orb.arg_periastron))
    # conjunction branch u=90 -> nu=90-omega
    nu = np.radians(90.0) - om
    vt = (2 * np.pi * a_rel / float(orb.period)) * (1 + e * np.cos(nu)) / np.sqrt(1 - e ** 2)
    chord = vt * L_days
    chord_rsun = chord * 215.032
    return dict(a_phot_AU=float(a_phot), f_mass_Msun=float(f_m), MG=float(MG),
                M_pair_from_G=float(M_pair), M3_from_f=float(M3), a_rel_AU=float(a_rel),
                v_conj_AU_d=float(vt), chord_Rsun=float(chord_rsun))


def lineup_fixedP(orb, t_dip, Pnew, ndraw=4000, seed=777):
    """MC line-up error at t_dip with the period fixed at Pnew (other elements drawn)."""
    P, e, w, T, wd, ed, Pd, Td = FS.lineup_mc(orb, n=ndraw, seed=seed)
    Z0 = 936.875
    out = []
    for k, u in enumerate((90, 270)):
        a = FS.conj_times(Pnew, e, w, T)[k]
        ncy = int(round((t_dip - Z0 - a) / Pnew))
        tt = a + ncy * Pnew + Z0
        ts = np.array([FS.conj_times(Pnew, edd, wdd, Tdd)[k] for edd, wdd, Tdd in zip(ed, wd, Td)]) + ncy * Pnew + Z0
        ts = ts + np.round((tt - ts) / Pnew) * Pnew
        sig = 1.4826 * np.median(np.abs(ts - np.median(ts)))
        out.append(dict(u=u, ncycle=ncy, lineup_btjd=float(tt), sigma=float(sig),
                        dt=float(t_dip - tt), z=float((t_dip - tt) / sig)))
    return out


def analyze(tic, nshuffle=500, nstart=1000):
    info = FD.info().loc[tic]
    orb = FD.orbit_row(tic)
    gs = FD.gaia_source_row(tic)
    eb = FD.eb_row(tic)
    C = FS.candidates(tic)
    cand = C.iloc[0]
    t0 = float(cand.t); L = float(cand.L_h) / 24.0; depth = float(cand.depth)
    Dmag = -2.5 * np.log10(1 - depth)

    row = dict(tic=tic, role=("full" if tic in FULL else "short"), rank=RANK[tic],
               G=float(info.G), P_gaia_d=float(orb.period), P_gaia_err_d=float(orb.period_error),
               e_orbit=float(orb.eccentricity), i_orbit_deg=float(orb.inclination),
               P_pair_claim_d=float(info.pair_lap_d), EB_freq=float(eb.frequency),
               EB_depth_primary_pct=float(eb.derived_primary_ecl_depth),
               EB_duration_phase=float(eb.derived_primary_ecl_duration),
               candidate_t_btjd=t0, candidate_sector=int(cand.sector),
               candidate_L_h=float(cand.L_h), candidate_depth_flux=depth, candidate_Dmag=float(Dmag))

    pf, deep, D = pair_fit(tic)
    row.update(pf)
    # is the candidate one of the deep events?
    res = np.nan
    if np.isfinite(row.get("P_pair_true", np.nan)) and pf["pair_kind"] == "short-period train":
        # use same fit to compute candidate residual
        t_all = deep.t.values
        # reconstruct phase zero from candidate nearest event by using phase of nearest deep
        P = pf["P_pair_true"]
        # shift phase so candidate is at 0; residual of the rest
        rr = ((t_all - t0) / P + 0.5) % 1 - 0.5
        row["pair_candidate_resid_d"] = float(abs(rr[np.argmin(abs(t_all - t0))]) * P)
        row["pair_aligned"] = bool(row["pair_candidate_resid_d"] < 0.02)
        row["pair_fraction_aligned"] = float(np.mean(np.abs(rr) * P < 0.02))
    else:
        row["pair_aligned"] = False
        row["pair_fraction_aligned"] = np.nan
    if pf["pair_kind"] == "short-period train":
        # is this short period far below Gaia's outer period?
        row["pair_is_short"] = bool(pf["P_pair_true"] < 0.1 * float(orb.period))
    else:
        row["pair_is_short"] = False

    # Gaia line-ups for the strongest dip
    lu = FS.lineups_at(orb, t0)
    bestlu = min(lu, key=lambda d: abs(d["z"]))
    row["lineup_branch_u"] = bestlu["u"]; row["lineup_ncycle"] = bestlu["ncycle"]
    row["lineup_btjd"] = bestlu["lineup_btjd"]; row["lineup_sigma_d"] = bestlu["sigma"]
    row["lineup_dt_d"] = bestlu["dt"]; row["lineup_z"] = bestlu["z"]
    row["lineup_pass2"] = bool(abs(bestlu["z"]) <= 2.0)
    # both branches listed compactly
    row["lineup_both"] = ";".join("u%d:+%.2fd/%.2fsig(z=%+.2f)" % (d["u"], d["dt"], d["sigma"], d["z"]) for d in lu)

    # weights
    w = weights(tic, orb, gs, depth, L)
    row.update(w)

    # free-lap score
    N = FS.load_nights(tic)
    ds = FS.make_datasets(N)
    Pg = FS.pgrid(float(orb.period), float(orb.period_error))
    W, meta = FS.build_design(ds, t0, L, Pg)
    vf = FS.flat_values(ds)
    score, per_p, z = FS.score_for_W(W, meta, ds, vf)
    ibest = int(np.argmax(per_p))
    Pbest = float(Pg[ibest])
    row.update(best_P=Pbest, best_P_sigma_from_gaia=float((Pbest - float(orb.period)) / float(orb.period_error)),
               best_score=float(score))
    # events / detections at the best P
    mb = meta[meta.pi == ibest].copy()
    mb["dm"] = np.asarray(W[meta.pi.values == ibest] @ vf).ravel()
    mb["z"] = z[meta.pi.values == ibest]
    if len(mb):
        mb["det"] = (mb.dm > 0.4 * Dmag) & (mb.z > 3)
        row["n_covered_dataset_events"] = int(len(mb))
        row["n_detected_dataset_events"] = int(mb.det.sum())
        row["n_covered_without_dip"] = int((~mb.det).sum())
        # unique events covered
        row["n_unique_covered_events"] = int(mb.n.nunique())
        nod = mb[~mb.det]
        row["no_dip_events"] = ";".join("%s:n%d:t%.1f:dm%+.3f:z%+.1f" % (
            ds[di]["name"], nv, tp, dm, zz) for di, nv, tp, dm, zz in
            zip(nod.di.values, nod.n.values, nod.tpred.values, nod.dm.values, nod.z.values))
        row["detected_events"] = ";".join("%s:n%d:t%.1f:dm%+.3f:z%+.1f" % (
            ds[di]["name"], nv, tp, dm, zz) for di, nv, tp, dm, zz in
            zip(mb[mb.det].di.values, mb[mb.det].n.values, mb[mb.det].tpred.values,
                mb[mb.det].dm.values, mb[mb.det].z.values))
    # TESS coverage of the non-anchor predictions at Pbest
    tt, rr, sec = FD.tess_resid(tic)
    tsec = []
    for s in np.unique(sec):
        ts = tt[sec == s]
        tsec.append((s, ts.min(), ts.max()))
    covered_tess = []
    nrange = range(-int((t0 - tt.min()) / Pbest) - 1, int((tt.max() - t0) / Pbest) + 2)
    for n in nrange:
        if n == 0:
            continue
        tp = t0 + n * Pbest
        for s, a, b in tsec:
            if a <= tp <= b:
                w = (tt > tp - L / 2) & (tt < tp + L / 2)
                dmin = float(np.min(rr[w])) if w.sum() else np.nan
                nbelow = int(np.sum(rr[w] < -0.5 * depth)) if w.sum() else 0
                covered_tess.append(dict(sector=int(s), n=int(n), t=float(tp), minres=dmin, nbelow=nbelow))
    row["tess_covered_events_at_bestP"] = ";".join(
        "s%d:n%d:t%.1f:minres%.3f:nbelow%d" % (c["sector"], c["n"], c["t"], c["minres"], c["nbelow"])
        for c in covered_tess)
    row["n_tess_covered_events_at_bestP"] = len(covered_tess)
    row["n_tess_covered_with_dip_at_bestP"] = sum(1 for c in covered_tess if c["nbelow"] >= 3)

    # nulls
    valid_compare = (pf["pair_kind"] != "short-period train")
    if valid_compare:
        sh = FS.shuffle_null(ds, W, meta, Pg, nsim=nshuffle, seed=66)
        rs = FS.random_start_null(ds, t0, L, Pg, nsim=nstart, seed=67)
        row["p_shuffle"] = float((1 + (sh >= score).sum()) / (1 + len(sh)))
        row["p_random_start"] = float((1 + (rs >= score).sum()) / (1 + len(rs)))
        row["shuffle_max"] = float(sh.max()); row["random_start_max"] = float(rs.max())
        row["n_shuffle"] = nshuffle; row["n_random_start"] = nstart
    else:
        # test anyway, but the ASAS-SN residual still contains the real short pair eclipses
        sh = FS.shuffle_null(ds, W, meta, Pg, nsim=200, seed=66)
        rs = FS.random_start_null(ds, t0, L, Pg, nsim=200, seed=67)
        row["p_shuffle"] = float((1 + (sh >= score).sum()) / (1 + len(sh)))
        row["p_random_start"] = float((1 + (rs >= score).sum()) / (1 + len(rs)))
        row["shuffle_max"] = float(sh.max()); row["random_start_max"] = float(rs.max())
        row["n_shuffle"] = 200; row["n_random_start"] = 200
        row["score_note"] = "score contaminated by real short-period pair eclipses left in the ASAS-SN residual"

    # line-up with the dip-fitted period only (consistency statement)
    lf = lineup_fixedP(orb, t0, Pbest)
    blf = min(lf, key=lambda d: abs(d["z"]))
    row["lineup_fixedP_z"] = blf["z"]; row["lineup_fixedP_u"] = blf["u"]
    row["lineup_fixedP_sigma"] = blf["sigma"]; row["lineup_fixedP_dt"] = blf["dt"]

    # 2027 prediction for the TESS-anchored sequence (best P from the score grid)
    nlo = int(np.ceil((BTJD_2027_0 - t0) / Pbest)); nhi = int(np.floor((BTJD_2028_0 - t0) / Pbest))
    dates = []
    for n in range(nlo, nhi + 1):
        x = t0 + n * Pbest
        dates.append("%s (BTJD %.2f, n=%d)" % (btjd_to_str(x), x, n))
    row["next_2027_tess_sequence"] = "; ".join(dates)
    row["n_2027"] = len(dates)
    # also Gaia orbit nominal line-ups in 2027 for the record
    gl = []
    P = float(orb.period)
    for k in (0, 1):
        a = FS.conj_times(P, float(orb.eccentricity), np.radians(float(orb.arg_periastron)),
                          float(orb.t_periastron))[k] + 936.875
        nlo = int(np.ceil((BTJD_2027_0 - a) / P)); nhi = int(np.floor((BTJD_2028_0 - a) / P))
        for n in range(nlo, nhi + 1):
            gl.append("u%d %s" % (90 if k == 0 else 270, btjd_to_str(a + n * P)))
    row["gaia_lineups_2027"] = "; ".join(gl)

    return row


if __name__ == "__main__":
    tics = sys.argv[1:] or TICS
    outp = os.path.join(TEAM, "full_check.csv")
    if os.path.exists(outp):
        old = pd.read_csv(outp, dtype={"tic": str})
    else:
        old = pd.DataFrame()
    for tic in tics:
        r = analyze(tic)
        s = pd.DataFrame([r])
        old = old[old.tic != tic] if len(old) else old
        old = pd.concat([old, s], ignore_index=True) if len(old) else s
        old.to_csv(outp, index=False)
        with open(os.path.join(TEAM, "full_check_%s.json" % tic), "w") as f:
            json.dump({k: (None if isinstance(v, float) and np.isnan(v) else
                           bool(v) if isinstance(v, (np.bool_,)) else
                           float(v) if isinstance(v, (np.floating,)) else
                           int(v) if isinstance(v, (np.integer,)) else v)
                       for k, v in r.items()}, f, indent=1, default=str)
        print("saved", tic, "Pbest", round(r["best_P"], 4), "score", round(r["best_score"], 2),
              "p_shuf", r.get("p_shuffle"), "p_start", r.get("p_random_start"), flush=True)
