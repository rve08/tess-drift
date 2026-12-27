"""68-ds-a addendum 1: corrected S1-S4 on the confirmed slow eclipsers."""
from __future__ import annotations

import argparse
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import chi2 as chi2dist

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
sys.path.insert(0, str(TEAM))
from odd_slow_lib import (dip_full, robust_sigma, load_star, WIDTHS,
                          conjunctions_phase)  # noqa: E402


def wrap(a):
    return (a + 0.5) % 1.0 - 0.5


def dip_in_window(t, y, sec, P, center, half_phase, sigma_ref):
    """Best box dip whose centre lies inside +-half_phase of center."""
    if half_phase <= 0:
        return dict(z=0.0, depth=0.0, width=0, ncyc=0, phase=center)
    ph = (t / P) % 1.0
    m = np.abs(wrap(ph - center)) < half_phase
    if m.sum() < 30:
        return dict(z=0.0, depth=0.0, width=0, ncyc=0, phase=center)
    sd = dip_full(t[m], y[m], sec[m], P)
    z = sd["z"] * sd["sigma"] / sigma_ref if sigma_ref > 0 else 0.0
    return dict(z=float(z), depth=float(sd["depth"]), width=int(sd["width"]),
                ncyc=int(sd["ncyc"]), phase=float(sd["phase"]),
                nwin=int(sd["nwin"]))


def eclipse_window(t, y, P, phase0, nbins=200):
    """Full eclipse window from the folded 200-bin mean profile (>=10% of peak depth)."""
    ph = (t / P) % 1.0
    idx = np.minimum((ph * nbins).astype(int), nbins - 1)
    s = np.bincount(idx, weights=y, minlength=nbins)
    n = np.bincount(idx, minlength=nbins)
    mean = np.where(n > 0, s / np.maximum(n, 1), np.nan)
    b0 = int(round(phase0 * nbins)) % nbins
    # peak bin in a small neighbourhood of phase0
    cand = [(b0 + k) % nbins for k in range(-3, 4)]
    cand = [b for b in cand if np.isfinite(mean[b])]
    if not cand:
        return dict(left=b0, width=1, peak=0.0, center=((b0 + 0.5) / nbins) % 1.0)
    pb = min(cand, key=lambda b: mean[b])
    peak = -float(mean[pb])
    if peak <= 0:
        return dict(left=pb, width=1, peak=peak, center=((pb + 0.5) / nbins) % 1.0)
    thresh = 0.10 * peak
    left = right = 0
    while left > -(nbins // 2):
        b = (pb + left - 1) % nbins
        if np.isfinite(mean[b]) and -mean[b] >= thresh:
            left -= 1
        else:
            break
    while right < nbins // 2:
        b = (pb + right + 1) % nbins
        if np.isfinite(mean[b]) and -mean[b] >= thresh:
            right += 1
        else:
            break
    w = right - left + 1
    left_bin = (pb + left) % nbins
    center = ((left_bin + (w - 1) / 2.0 + 0.5) / nbins) % 1.0
    return dict(left=int(left_bin), width=int(w), peak=float(peak), center=float(center))


def per_cycle_full(t, y, P, center, width_bins, nbins=200, nsub=10):
    """Per-cycle depths for cycles that fully cover all nsub sub-bins of the window."""
    ph = (t / P) % 1.0
    dphi = wrap(ph - center)
    half = width_bins / nbins / 2.0
    inm = np.abs(dphi) < half
    # event index: nearest eclipse centre, so an eclipse straddling phase 0 stays one event
    cyc = np.floor(t / P - center + 0.5).astype("int64")
    T14 = 2 * half * P
    gap_max_allow = max(0.12 * T14, 0.03)
    edge_max_allow = max(0.08 * T14, 0.025)
    rows = []
    for c in np.unique(cyc[inm]):
        mcyc = cyc == c
        tin = mcyc & inm
        nin = int(tin.sum())
        if nin < nsub:
            continue
        rel = (dphi[tin] + half) / (2 * half)  # 0..1
        sb = np.minimum((rel * nsub).astype(int), nsub - 1)
        if len(np.unique(sb)) < nsub:
            continue
        ttimes = np.sort(t[tin])
        ctime = (c + center) * P
        wstart = ctime - half * P
        wend = ctime + half * P
        if ttimes[0] - wstart > edge_max_allow or wend - ttimes[-1] > edge_max_allow:
            continue  # window not covered at one edge
        if len(ttimes) > 1 and np.max(np.diff(ttimes)) > gap_max_allow:
            continue  # gap inside the window
        mout = mcyc & (~inm) & (np.abs(dphi) < 0.25)
        if mout.sum() < 20:
            continue
        yout = y[mout]
        sg = robust_sigma(yout)
        if not np.isfinite(sg) or sg <= 0:
            continue
        depth = float(np.median(yout) - y[tin].mean())
        err = float(sg / np.sqrt(nin))
        rows.append(dict(cycle=int(c), n=nin, depth=depth, err=err,
                         z=depth / err if err > 0 else np.nan, sigma_out=sg))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only-strange", action="store_true")
    a = ap.parse_args()
    ana = pd.read_csv(OUT / "odd_slow_analysis.csv", low_memory=False)
    sga = pd.read_csv(OUT / "sample_gaia.csv", low_memory=False)
    mas = pd.read_csv(OUT / "nss_masses.csv")
    # one mass row per source: prefer the one matching the slow solution type
    def pick(g):
        if len(g) == 1:
            return g.iloc[0]
        st = str(g.name_slow.iloc[0]) if "name_slow" in g.columns else ""
        for _, r in g.iterrows():
            m = str(r.get("combination_method", ""))
            if st and st.upper().replace("SPECTRO", "") in m.upper().replace("SPECTRO", ""):
                return r
        both = g[g.m1.notna() & g.m2.notna()]
        return (both if len(both) else g).iloc[0]
    stmap = ana.set_index("source_id").solution_type.to_dict()
    mas["name_slow"] = mas.source_id.map(stmap).fillna("")
    out_rows = []
    for sid, g in mas.groupby("source_id"):
        rr = pick(g)
        out_rows.append(dict(source_id=sid, m1=rr.m1, m2=rr.m2, fluxratio=rr.fluxratio,
                             combination_method=rr.combination_method, flag=rr.flag,
                             m1_ref=rr.m1_ref))
    m1 = pd.DataFrame(out_rows)
    d = ana.merge(m1, on="source_id", how="left")
    sga2 = sga[["source_id", "parallax_nss", "semi_major_axis", "inclination_nss"]].drop_duplicates("source_id")
    d = d.drop(columns=[c for c in ("parallax_nss", "semi_major_axis", "inclination_nss")
                        if c in d.columns])
    d = d.merge(sga2, on="source_id", how="left")
    d["a_au"] = np.where((d.semi_major_axis > 0) & (d.parallax_nss > 0),
                         d.semi_major_axis / d.parallax_nss, np.nan)
    d["M_tot_gaia"] = d.m1 + d.m2
    for c in ["S1c", "S2c", "S3c", "S4c"]:
        d[c] = False
    d["sec_in_window_z"] = np.nan
    d["sec_in_window_depth"] = np.nan
    d["sec_present"] = False
    d["geom_b_rsun"] = np.nan
    d["geom_sum_rsun"] = np.nan
    d["geom_must"] = False
    d["W_full_bins"] = np.nan
    d["T14_full_d"] = np.nan
    d["n_cycles_fullcov"] = 0
    d["pc_full_chi2"] = np.nan
    d["pc_full_p"] = np.nan
    d["pc_full_range"] = np.nan
    d["pc_full_missing"] = False
    d["pc_full_depths"] = ""

    slow = d[d.status == "slow"]
    coords = sga.drop_duplicates("source_id").set_index("source_id")[["ra", "dec"]]
    for i, (ix, r) in enumerate(slow.iterrows()):
        ra = float(coords.loc[r.source_id, "ra"]); dec = float(coords.loc[r.source_id, "dec"])
        lc = load_star(int(r.tic), ra, dec)
        if lc is None:
            continue
        t, y, sec = lc["t"], lc["y"], lc["sec"]
        P = float(r.P_slow)
        sigma = float(r.sigma) if np.isfinite(r.sigma) and r.sigma > 0 else robust_sigma(y)
        rad = float(r.rad) if np.isfinite(r.rad) else np.nan
        mtot = float(r.M_tot_gaia) if np.isfinite(r.M_tot_gaia) else np.nan
        # S1 corrected
        if np.isfinite(r.a_au) and np.isfinite(mtot) and np.isfinite(r.eccentricity):
            T14 = (r.s_width / 200.0) * P
            R_imp = float(np.pi * r.a_au * (T14 / P) * np.sqrt((1 + r.eccentricity) /
                                                               max(1 - r.eccentricity, 1e-6)) * 215.032)
            Rall = max(2 * rad, 1.6 * mtot ** 0.8) if np.isfinite(rad) else 1.6 * mtot ** 0.8
            d.at[ix, "R_imp_corr"] = R_imp
            d.at[ix, "R_allow_corr"] = Rall
            d.at[ix, "S1c"] = bool(R_imp > 2 * Rall)
        # secondary search in +-2 sigma_t around other conjunction
        cer = float(r.conj_other) if "conj_other" in r.index and np.isfinite(r.conj_other) else np.nan
        sigd = float(r.date_err_d) if np.isfinite(r.date_err_d) else 0.01 * P
        sigd = max(sigd, 0.01 * P)
        other = None
        if np.isfinite(cer):
            other = dip_in_window(t, y, sec, P, cer, 2 * sigd / P, sigma)
            d.at[ix, "sec_in_window_z"] = other["z"]
            d.at[ix, "sec_in_window_depth"] = other["depth"]
            sec_present = (other["z"] >= 20) or (other["z"] >= 10 and
                                                 other["depth"] >= 0.05 * r.s_depth)
            d.at[ix, "sec_present"] = bool(sec_present)
        else:
            sec_present = False
        # geometric necessity of secondary
        e = float(r.eccentricity); om = float(r.arg_periastron); inc = float(r.inclination_nss)
        geom_must = False
        if np.isfinite(e) and np.isfinite(om) and np.isfinite(mtot) and np.isfinite(inc):
            a_rel = (mtot * (P / 365.25) ** 2) ** (1 / 3)
            # which conjunction is the other one?
            cps = conjunctions_phase(P, float(r.t_periastron) + 936.875, e, om)
            thetas = [np.deg2rad(90.0 - om), np.deg2rad(270.0 - om)]
            j = int(np.argmin([abs(wrap(cer - c)) for c in cps])) if np.isfinite(cer) else 1
            rr = a_rel * (1 - e * e) / (1 + e * np.cos(thetas[j]))
            b = rr * abs(np.cos(np.deg2rad(inc)))
            R1 = rad if np.isfinite(rad) else float(r.m1) ** 0.8
            R2 = float(r.m2) ** 0.8 if np.isfinite(r.m2) else np.nan
            d.at[ix, "geom_b_rsun"] = b * 215.032
            d.at[ix, "geom_sum_rsun"] = R1 + R2
            geom_must = bool(np.isfinite(R2) and b * 215.032 < R1 + R2)
        d.at[ix, "geom_must"] = geom_must
        if geom_must and np.isfinite(r.m2) and r.m2 >= 1.0 and not sec_present:
            zexp_other = r.s_depth * np.sqrt(max(other["nwin"], 1)) / sigma if other is not None and sigma > 0 else 0
            if zexp_other >= 10:
                d.at[ix, "S2c"] = True
        # S3 brightening only if no dip in the date window
        if np.isfinite(cer) and not sec_present:
            br = dip_in_window(t, -y, sec, P, cer, 2 * sigd / P, sigma)
            if (br["z"] >= 10 and br["depth"] >= 0.10 * r.s_depth and br["ncyc"] >= 2):
                d.at[ix, "S3c"] = True
                d.at[ix, "bright_z"] = br["z"]
                d.at[ix, "bright_amp"] = br["depth"]
        # S4 revised
        ew = eclipse_window(t, y, P, float(r.s_phase))
        d.at[ix, "W_full_bins"] = ew["width"]
        d.at[ix, "T14_full_d"] = ew["width"] / 200.0 * P
        pc = per_cycle_full(t, y, P, ew["center"], ew["width"])
        d.at[ix, "n_cycles_fullcov"] = len(pc)
        if len(pc) >= 1:
            d.at[ix, "pc_full_depths"] = ";".join(
                f"{int(c)}:{dp:.4f}:{int(n)}" for c, dp, n in zip(pc.cycle, pc.depth, pc.n))
        if len(pc) >= 2:
            w = 1.0 / pc.err.values ** 2
            md = float(np.sum(pc.depth.values * w) / np.sum(w))
            chisq = float(np.sum(((pc.depth.values - md) / pc.err.values) ** 2))
            pv = float(chi2dist.sf(chisq, len(pc) - 1))
            rng = float((pc.depth.max() - pc.depth.min()) / md) if md > 0 else np.nan
            zexp_i = md * np.sqrt(pc.n.values) / pc.sigma_out.values
            missing = bool(np.any((zexp_i >= 10) & (pc.z.values < 3)))
            good = pc[pc.z >= 5]
            ratio = float(good.depth.max() / max(good.depth.min(), 1e-9)) if len(good) >= 2 else np.nan
            d.at[ix, "pc_full_chi2"] = chisq
            d.at[ix, "pc_full_p"] = pv
            d.at[ix, "pc_full_range"] = rng
            d.at[ix, "pc_full_missing"] = missing
            d.at[ix, "S4c"] = bool((pv < 0.001 and rng > 0.10) or missing or
                                   (np.isfinite(ratio) and ratio > 2))
        if (i + 1) % 50 == 0:
            print("done", i + 1, "of", len(slow), flush=True)
    d["strange_corr"] = d[["S1c", "S2c", "S3c", "S4c"]].any(axis=1)
    d.to_csv(OUT / "odd_slow_recheck.csv", index=False)
    print("slow", len(slow))
    for c in ["S1c", "S2c", "S3c", "S4c"]:
        print(c, int(d[c].sum()))
    print("strange_corr", int(d.strange_corr.sum()))
    x = d[d.strange_corr]
    if len(x):
        print(x[["rank_all", "tic", "P_slow", "m1", "m2", "fluxratio", "S1c", "S2c",
                 "S3c", "S4c", "T14_full_d", "n_cycles_fullcov", "pc_full_p",
                 "pc_full_range", "sec_in_window_z", "sec_in_window_depth"]].to_string())


if __name__ == "__main__":
    main()
