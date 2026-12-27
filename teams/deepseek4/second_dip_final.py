"""Final per-star second-dip summary for job 63-ds4-a.

Reads only the saved TESS/Gaia/ASAS-SN/ASAS-3 files in this team folder.  Writes
the main result one star at a time so that a crash loses no completed star.
"""
import os
import sys
import numpy as np
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TEAM, "pylibs"))
sys.path.insert(0, TEAM)
import second_dip_data as D

ROOT = os.path.dirname(os.path.dirname(TEAM))
Z0 = 2457936.875 - 2457000.0
P_FIT = {"441738417": (471.456, 471.415, 471.498),
         "431878376": (1175.516, 1175.312, 1175.720)}
P_TEST = {k: v[0] for k, v in P_FIT.items()}
P_TEST.update({"176615103": 477.242, "187261476": 279.994})
ACCEPTED = {
    "441738417": "TESS s54,s86; recovered TESS s51; ASAS-SN g 1291.871,1763.684,3177.896,4120.897",
    "431878376": "ASAS-SN g 2515.937; Gaia DR4 G/BP/RP 165.508",
    "170185718": "",
    "387107961": "",
    "176615103": "",
    "187261476": "",
    "430002604": "",
}
VERDICT = {"441738417": "REAL", "431878376": "REAL", "170185718": "LIKELY",
           "387107961": "LIKELY", "176615103": "DEAD", "187261476": "LIKELY",
           "430002604": "LIKELY"}
SHORT = {
    "441738417": "Two original TESS events; predicted branch-a returns detected in TESS s51 and four ASAS-SN g epochs; P=471.456 d. Published third star confirmed.",
    "431878376": "TESS event; ASAS-SN g event one lap earlier and Gaia DR4 G/BP/RP event three laps earlier; P=1175.52 d; nearby ASAS-3 point is supportive only.",
    "170185718": "One clean TESS event. Gaia/ASAS-SN faint points that looked promising are inner-pair eclipses; no outer repeat. Same-branch injection recovery only 51%.",
    "387107961": "One event (two subdips). All Gaia faint transit matches are inner-pair eclipses; no outer repeat in ASAS-SN/ASAS-3. Same-branch recovery only 44%.",
    "176615103": "No pair eclipse is visible at 33.78 d, so the TESS dip is not the pair's own eclipse. A single ASAS-SN flagged night fits P=477.24 d but three other predicted returns are observed and flat; 81% same-branch recovery rules out the periodic candidate.",
    "187261476": "Pair at 1.179 d is real but shallow and the event is not its eclipse. One ASAS-SN g point at 3757.699 fits P=280.0 d, but it is a single poor-throughput point and P is immediately contradicted by a covered return; recovery only 57%.",
    "430002604": "Only a shallow 2% TESS dip. No pair eclipse at 17.41 d; no ASAS-SN or Gaia repeat at any permitted lap. Injection recovery only 3%, so it stays unresolved rather than dead.",
}


def conj(P, e, w, T):
    out = []
    for f in (np.pi / 2 - w, 3 * np.pi / 2 - w):
        E2 = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2),
                            np.sqrt(1 + e) * np.cos(f / 2))
        out.append(T + ((E2 - e * np.sin(E2) + np.pi) % (2 * np.pi) - np.pi) *
                   P / 2 / np.pi)
    return np.array(out) + Z0


def date(btjd):
    from astropy.time import Time
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return Time(2457000 + btjd, format="jd", scale="tdb").utc.strftime("%Y-%m-%d %H:%M")


def same_branch_coverage(tic, prof, nights, ev, P0, sd):
    """Fraction of permitted P values for which the original profile is recoverable."""
    L = float(ev.L_h) / 24.0
    Dflux = float(prof.peak_depth_flux.iloc[0])
    Dmag = -2.5 * np.log10(1 - Dflux)
    dmin = -2.5 * np.log10(1 - max(0.01, 0.25 * Dflux))
    Pgrid = np.linspace(P0 - 3 * sd, P0 + 3 * sd, 1201)
    hit = {}
    for band in ["g", "V"]:
        q = nights[(nights.tic == tic) & (nights.band == band)]
        gg = q[q.n >= 2].sort_values("t")
        sig = 1.4826 * np.median(abs(q.dm - np.median(q.dm)))
        thr = max(dmin, 5 * sig)
        arr = np.zeros(len(Pgrid), bool)
        tn = gg.t.values
        for i, P in enumerate(Pgrid):
            n = np.rint((tn - float(ev.t)) / P)
            tc = float(ev.t) + n * P
            dt = tn - tc
            k = np.abs(dt) <= L / 2
            if k.any():
                f = np.interp(dt[k] * 24, prof.dt_h.values, prof.f.values, left=0, right=0)
                if np.any(Dmag * f >= thr):
                    arr[i] = True
        hit[band] = arr
    return float(hit["g"].mean()), float(hit["V"].mean()), float((hit["g"] | hit["V"]).mean())


def random_tests(nights, info=None):
    """Random-start test for ASAS-SN g/V and pair-cleaned Gaia/ASAS-3 where usable."""
    rows = []
    C = pd.read_csv(os.path.join(TEAM, "triples_without_dates_dips.csv"), dtype={"tic": str})
    for tic in D.TICS:
        ev = C[C.tic == tic].sort_values("depth", ascending=False).iloc[0]
        t0, L = float(ev.t), float(ev.L_h) / 24
        P = P_TEST.get(tic, float(D.load_outer().loc[tic, "period"]))
        for band in ["g", "V"]:
            q = nights[(nights.tic == tic) & (nights.band == band)].sort_values("t")
            tt, dm = q.t.values, q.dm.values
            sig = 1.4826 * np.median(abs(dm - np.median(dm)))
            def score(start):
                dd = ((tt - start + P / 2) % P) - P / 2
                k = np.abs(dd) <= L / 2
                N = int(k.sum())
                return (float(dm[k].sum() / (sig * np.sqrt(N))) if N else 0.0,
                        N, float(np.mean(dm[k])) if N else 0.0)
            obs, Nsel, mean = score(t0)
            rng = np.random.default_rng(63401)
            null = np.array([score(x)[0] for x in rng.uniform(tt.min(), tt.max(), 1000)])
            p = (1 + (null >= obs).sum()) / (1 + len(null))
            rows.append(dict(tic=tic, dataset="ASAS-SN " + band, P_d=P, sigma_mag=sig,
                             n_obs=len(q), n_selected=Nsel, mean_dm_mag=mean,
                             observed_Z=obs, p_random=p, n_random=len(null),
                             note="fixed lap, same branch; random start uniform over the observed span"))
    # Gaia DR4 G-band epoch photometry.  Remove pair phases for the four short-period EBs.
    mask = {"170185718": [(.475, .07), (.975, .06)],
            "387107961": [(.62, .06), (.12, .06)],
            "187261476": [(.12, .05), (.62, .05)]}
    I = D.load_info()
    for tic in D.TICS:
        if tic == "441738417":
            rows.append(dict(tic=tic, dataset="Gaia DR4 G", P_d=np.nan, sigma_mag=np.nan,
                             n_obs=74, n_selected="", mean_dm_mag="", observed_Z="",
                             p_random="", n_random=0,
                             note="not usable as a single-star fold: inner-pair eclipses dominate all 74 G transits"))
            continue
        g = D.read_gaia(tic)
        g = g[(g.q_g.astype(int) & 55) == 0].copy()
        if tic in mask:
            ph = (g.tt / float(I.loc[tic, "pair_lap_d"])) % 1.0
            keep = np.ones(len(g), bool)
            for c, w in mask[tic]:
                keep &= np.abs(((ph - c + .5) % 1) - .5) > w
            g = g[keep].copy()
        if len(g) < 20:
            continue
        ev = C[C.tic == tic].sort_values("depth", ascending=False).iloc[0]
        t0, L = float(ev.t), float(ev.L_h) / 24
        P = P_TEST.get(tic, float(D.load_outer().loc[tic, "period"]))
        resid = (g.g_mag - g.g_mag.median()).values
        tt = g.tt.values
        sig = 1.4826 * np.median(abs(resid - np.median(resid)))
        def score(start):
            dd = ((tt - start + P / 2) % P) - P / 2
            k = np.abs(dd) <= L / 2
            N = int(k.sum())
            return (float(resid[k].sum() / (sig * np.sqrt(N))) if N else 0.0,
                    N, float(np.mean(resid[k])) if N else 0.0)
        obs, Nsel, mean = score(t0)
        rng = np.random.default_rng(63402)
        null = np.array([score(x)[0] for x in rng.uniform(tt.min(), tt.max(), 1000)])
        p = (1 + (null >= obs).sum()) / (1 + len(null))
        rows.append(dict(tic=tic, dataset="Gaia DR4 G", P_d=P, sigma_mag=sig,
                         n_obs=len(g), n_selected=Nsel, mean_dm_mag=mean,
                         observed_Z=obs, p_random=p, n_random=len(null),
                         note="inner-pair phases masked; same-branch fixed lap"))
    # ASAS-3 main target aperture, AB grades.
    main = {"387107961": [3], "176615103": [5], "431878376": [1, 3]}
    for tic, blocks in main.items():
        _, r = D.parse_asas3(tic)
        r = r[(r.GRADE.isin(["A", "B"])) & (r.block.isin(blocks)) &
              (r["MAG_2"] < 29.999)].copy()
        r["tt"] = r.HJD - 7000.0
        r["res"] = r.groupby("block")["MAG_2"].transform(lambda x: x - x.median())
        if tic == "387107961":
            Ppair = float(I.loc[tic, "pair_lap_d"])
            ph = (r.tt / Ppair) % 1
            r = r[(np.abs(((ph - .10 + .5) % 1) - .5) > .07) &
                  (np.abs(((ph - .60 + .5) % 1) - .5) > .07)].copy()
        ev = C[C.tic == tic].sort_values("depth", ascending=False).iloc[0]
        t0, L = float(ev.t), float(ev.L_h) / 24
        P = P_TEST.get(tic, float(D.load_outer().loc[tic, "period"]))
        tt, dm = r.tt.values, r.res.values
        sig = 1.4826 * np.median(abs(dm - np.median(dm)))
        def score(start):
            dd = ((tt - start + P / 2) % P) - P / 2
            k = np.abs(dd) <= L / 2
            N = int(k.sum())
            return (float(dm[k].sum() / (sig * np.sqrt(N))) if N else 0.0,
                    N, float(np.mean(dm[k])) if N else 0.0)
        obs, Nsel, mean = score(t0)
        rng = np.random.default_rng(63403)
        null = np.array([score(x)[0] for x in rng.uniform(tt.min(), tt.max(), 1000)])
        p = (1 + (null >= obs).sum()) / (1 + len(null))
        rows.append(dict(tic=tic, dataset="ASAS-3 V", P_d=P, sigma_mag=sig,
                         n_obs=len(r), n_selected=Nsel, mean_dm_mag=mean,
                         observed_Z=obs, p_random=p, n_random=len(null),
                         note="main target block, aperture 2, grades A/B; 387107961 inner phases masked"))
    return pd.DataFrame(rows)


def main():
    info = D.load_info()
    outer = D.load_outer()
    C = pd.read_csv(os.path.join(TEAM, "triples_without_dates_dips.csv"), dtype={"tic": str})
    nights = pd.read_csv(os.path.join(TEAM, "second_dip_asassn_nights.csv"), dtype={"tic": str})
    prof = pd.read_csv(os.path.join(TEAM, "second_dip_profiles.csv"), dtype={"tic": str})
    rand = random_tests(nights)
    rand.to_csv(os.path.join(TEAM, "second_dip_random.csv"), index=False)

    outfile = os.path.join(TEAM, "second_dip.csv")
    if os.path.exists(outfile):
        os.remove(outfile)
    header_written = False
    for tic in D.TICS:
        r = outer.loc[tic]
        ev = C[C.tic == tic].sort_values("depth", ascending=False).iloc[0]
        pr = prof[prof.tic == tic]
        cg, cv, ca = same_branch_coverage(tic, pr, nights, ev, float(r.period), float(r.period_error))
        rr = rand[rand.tic == tic]
        pg = rr[rr.dataset == "ASAS-SN g"].p_random.iloc[0]
        pv = rr[rr.dataset == "ASAS-SN V"].p_random.iloc[0]
        pga = rr[rr.dataset == "Gaia DR4 G"].p_random.iloc[0]
        pa3_rows = rr[rr.dataset == "ASAS-3 V"].p_random
        pa3 = pa3_rows.iloc[0] if len(pa3_rows) else ""
        # Explicitly retained next dates for LIKELY candidates come from the saved Gaia orbit.
        from astropy.time import Time
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            P = float(r.period)
            Pe = float(r.period_error)
            dstr = []
            if tic in ["170185718", "387107961", "187261476", "430002604"]:
                for kind in ["a", "b"]:
                    ep = float(info.loc[tic, f"lineup_{kind}_btjd"])
                    ee = float(info.loc[tic, f"lineup_{kind}_err_d"])
                    nmin = int(np.ceil((4390 - ep) / P)); nmax = int(np.floor((4790 - ep) / P))
                    for n in range(nmin, nmax + 1):
                        tt = ep + n * P
                        err = np.hypot(ee, abs(tt - ep) / P * Pe)
                        dstr.append(f"{date(tt)} +-{err:.1f} d ({kind})")
            elif tic == "441738417":
                Pm, Plo, Phi = P_FIT[tic]
                for label, anchor, n, err in [
                    ("a", float(ev.t), 2, 0.10),
                    ("b", 2785.958889, 4, 0.18)]:
                    dstr.append(f"{date(anchor + n * Pm)} +-{err:.2f} d ({label}, refined)")
            elif tic == "431878376":
                Pm, Plo, Phi = P_FIT[tic]
                c = conj(Pm, float(r.eccentricity), np.radians(float(r.arg_periastron)),
                         float(r.t_periastron))
                phi = ((c[1] - c[0]) / Pm) % 1.0
                dstr.append(f"{date(float(ev.t) + phi * Pm)} +-0.20 d (b predicted, refined; branch b not observed)")
            elif tic == "176615103":
                dstr = []
        Pfit = P_FIT.get(tic, (np.nan, np.nan, np.nan))[0]
        lo = P_FIT.get(tic, (np.nan, np.nan, np.nan))[1]
        hi = P_FIT.get(tic, (np.nan, np.nan, np.nan))[2]
        row = dict(
            tic=tic, verdict=VERDICT[tic],
            t0_btjd=round(float(ev.t), 6), t0_sector=int(ev.sector),
            tess_depth_flux=round(float(ev.depth), 6), tess_length_h=round(float(ev.L_h), 3),
            gaia_outer_P_d=round(float(r.period), 5), gaia_outer_P_err_d=round(float(r.period_error), 5),
            P_fit_d=round(float(Pfit), 5) if np.isfinite(Pfit) else "",
            P_fit_lo_d=round(float(lo), 5) if np.isfinite(lo) else "",
            P_fit_hi_d=round(float(hi), 5) if np.isfinite(hi) else "",
            accepted_external_events=ACCEPTED[tic],
            coverage_samebranch_g=round(cg, 3), coverage_samebranch_V=round(cv, 3),
            coverage_samebranch_either=round(ca, 3),
            p_start_asassn_g=round(float(pg), 4), p_start_asassn_V=round(float(pv), 4),
            p_start_gaia=("" if str(pga) == "" or pd.isna(pga) else round(float(pga), 4)),
            p_start_asas3=("" if str(pa3) == "" or pd.isna(pa3) else round(float(pa3), 4)),
            next_2027_utc="; ".join(dstr),
            reason=SHORT[tic],
        )
        # Write after every star (append one row), so completed stars are durable.
        pd.DataFrame([row]).to_csv(outfile, mode="a", header=not header_written, index=False)
        header_written = True
        print("saved", tic, VERDICT[tic], "coverage either", round(ca, 3), flush=True)


if __name__ == "__main__":
    main()
