"""Add data-quality flags to the TESS event fits and build a per-star table."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

import odd_tess_fit as ot

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd"


def coverage(t, t0, T):
    dt = np.median(np.diff(t))
    cin = int(np.sum(np.abs(t - t0) < T / 2))
    exp = T / dt
    nl = int(np.sum((t > t0 - 1.6 * T) & (t < t0 - 0.7 * T)))
    nr = int(np.sum((t > t0 + 0.7 * T) & (t < t0 + 1.6 * T)))
    return cin / max(exp, 1), nl, nr, dt


def main():
    L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                    dtype={"gaia_dr4": str, "tic": str})
    L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
    sub = L[~L["tic_s"].isin(ot.WEIGHED)].copy().reset_index(drop=True)
    R = pd.read_csv(TEAM / "odd_tess_events.csv", dtype={"tic_s": str, "g": str})
    S = pd.read_csv(TEAM / "odd_tess_secondary.csv", dtype={"tic_s": str})
    D = pd.read_csv(TEAM / "odd_extra_dips.csv", dtype={"tic_s": str})

    # quality of primary-event fits
    cov = []
    for _, r in R.iterrows():
        try:
            t, y, _ = ot.load_lc(str(r.tic_s), int(r.sector))
        except Exception:
            cov.append((np.nan, np.nan, np.nan, np.nan))
            continue
        c = coverage(t, r.t0_fit, max(r.T14_d, 0.02))
        cov.append(c)
    C = pd.DataFrame(cov, columns=["cov_in", "n_left", "n_right", "dt_d"])
    R = pd.concat([R.reset_index(drop=True), C], axis=1)
    R["good"] = (R.cov_in >= 0.7) & (R.n_left >= 8) & (R.n_right >= 8) & (R.depth_fit > 0.015)
    R.to_csv(TEAM / "odd_tess_events_quality.csv", index=False)

    # quality of secondary-event fits
    if len(S):
        cov2 = []
        for _, r in S.iterrows():
            try:
                t, y, _ = ot.load_lc(str(r.tic_s), int(r.sector))
            except Exception:
                cov2.append((np.nan, np.nan, np.nan))
                continue
            c = coverage(t, r.t0_fit, max(r.T14_d, 0.02))
            cov2.append(c[:3])
        S = pd.concat([S.reset_index(drop=True), pd.DataFrame(cov2, columns=["cov_in", "n_left", "n_right"])], axis=1)
        S["good"] = (S.cov_in >= 0.7) & (S.n_left >= 8) & (S.n_right >= 8) & (S.depth_fit > 0.01) & np.isfinite(S.err_depth) & (S.err_depth > 0)
        S["snr2"] = S.depth_fit / S.err_depth.where(S.err_depth > 0)
        S.to_csv(TEAM / "odd_tess_secondary_quality.csv", index=False)

    rows = []
    for _, r in sub.iterrows():
        tic = r["tic_s"]
        ev = R[R.tic_s == tic]
        sv = S[S.tic_s == tic] if len(S) else S
        good = ev[ev.good] if len(ev) else ev
        use = good if len(good) else ev
        d = dict(tic=tic, gaia_dr4=str(r["gaia_dr4"]), name=r.get("name", ""), G=r["G"],
                 lap_d=r["lap_d"], depth_asas_pct=r["depth_pct"], length_asas_d=r["length_d"],
                 second_phase=r["second_phase"], second_depth_pct=r["second_depth_pct"],
                 stretch=r["stretch"], tilt=r["tilt"], tess_eclipses=r["tess_eclipses"])
        d["tess_events"] = len(ev)
        d["tess_good_events"] = len(good)
        if len(use):
            d["tess_depth"] = float(np.median(use.depth_fit))
            d["tess_depth_min"] = float(use.depth_fit.min())
            d["tess_depth_max"] = float(use.depth_fit.max())
            d["tess_T14"] = float(np.median(use.T14_d))
            d["tess_q"] = float(np.median(use.q_edge))
            d["tess_qin"] = float(np.median(use.q_in))
            d["tess_qout"] = float(np.median(use.q_out))
            d["tess_asym"] = float(np.median(use.asym))
            d["tess_chi2red"] = float(np.median(use.chi2red))
            d["tess_ev_bad"] = int((~ev.good).sum())
        else:
            for k in ["tess_depth", "tess_depth_min", "tess_depth_max", "tess_T14", "tess_q",
                      "tess_qin", "tess_qout", "tess_asym", "tess_chi2red"]:
                d[k] = np.nan
            d["tess_ev_bad"] = len(ev)
        if len(sv):
            sg = sv[sv.good]
            d["second_fits"] = len(sv)
            d["second_good"] = len(sg)
            d["second_covered"] = True
            if len(sg):
                d["second_depth_med"] = float(sg.depth_fit.median())
                d["second_snr_med"] = float(sg.snr2.median()) if "snr2" in sg else np.nan
            else:
                d["second_depth_med"] = np.nan
                d["second_snr_med"] = np.nan
        else:
            d["second_fits"] = 0
            d["second_good"] = 0
            d["second_covered"] = False
            d["second_depth_med"] = np.nan
            d["second_snr_med"] = np.nan
        ex = D[D.tic_s == tic] if len(D) else D
        d["extra_dips_n"] = len(ex)
        d["extra_dips_max_snr"] = float(ex.snr.max()) if len(ex) else np.nan
        if len(ex):
            e0 = ex.sort_values("snr", ascending=False).iloc[0]
            d["extra_dip_time"] = float(e0.tc)
            d["extra_dip_depth"] = float(e0.depth)
            d["extra_dip_width"] = float(e0.width)
        else:
            d["extra_dip_time"] = np.nan
            d["extra_dip_depth"] = np.nan
            d["extra_dip_width"] = np.nan
        rows.append(d)
    T = pd.DataFrame(rows)
    T.to_csv(TEAM / "odd_tess_stars.csv", index=False)
    print("event rows good", int(R.good.sum()), "/", len(R), flush=True)
    print("stars with good event", int((T.tess_good_events > 0).sum()), "of", len(T), flush=True)
    print("secondary covered stars", int(T.second_covered.sum()), "good fits stars", int((T.second_good > 0).sum()), flush=True)
    print("extra-dip stars", int((T.extra_dips_n > 0).sum()), flush=True)


if __name__ == "__main__":
    main()
