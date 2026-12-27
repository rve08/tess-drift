"""68-ds-a: fold each selected star on P_slow, test eclipses, compute S1-S4 and save."""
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
from odd_slow_lib import (dip_full, anchored_box, per_cycle_depths, conjunctions_phase,
                          robust_sigma, load_star)  # noqa: E402

ETA_BTJD = 936.875


def gv(row, name):
    """NSS value: prefer the _nss column from sample_gaia, fall back to the sample column."""
    for c in (name + "_nss", name):
        if c in row.index:
            v = row[c]
            if isinstance(v, str):
                if v.strip().startswith("["):
                    vals = [float(x) for x in v.strip().strip("[]").split()
                            if x.lower() not in ("nan", "none")]
                    vals = [x for x in vals if np.isfinite(x)]
                    return vals[0] if vals else np.nan
                try:
                    return float(v)
                except Exception:
                    return v
            try:
                return float(v)
            except Exception:
                return v
    return np.nan


def wrap(a):
    return (a + 0.5) % 1.0 - 0.5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=150)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    s = pd.read_csv(OUT / "sample_gaia.csv")
    s = s.sort_values("rank_all").head(a.top).reset_index(drop=True)
    resfile = OUT / "odd_slow_analysis.csv"
    done = pd.read_csv(resfile) if resfile.exists() else pd.DataFrame()
    if a.force or len(done) == 0:
        done = pd.DataFrame()
    med_tperr = pd.to_numeric(done.get("t_periastron_error", pd.Series(dtype=float)),
                              errors="coerce").median()
    med_perr = pd.to_numeric(done.get("period_error", pd.Series(dtype=float)),
                             errors="coerce").median()
    if not np.isfinite(med_tperr):
        med_tperr = 10.0
    if not np.isfinite(med_perr):
        med_perr = 1e-4

    todo = s[~s.source_id.isin(done.source_id.astype("int64"))] if len(done) else s
    print("todo", len(todo), "of", len(s), "already", len(done), flush=True)
    for i, (_, r) in enumerate(todo.iterrows()):
        o = dict(rank_all=int(r.rank_all), source_id=int(r.source_id), tic=int(r.tic),
                 P_slow=float(r.period), P_eb=float(r.p_eb), g_median=float(r.g_median),
                 rad=float(r.rad) if pd.notna(r.get("rad", np.nan)) else np.nan,
                 mass=float(r.mass) if pd.notna(r.get("mass", np.nan)) else np.nan,
                 Teff=float(r.Teff) if pd.notna(r.get("Teff", np.nan)) else np.nan,
                 logg=float(r.logg) if pd.notna(r.get("logg", np.nan)) else np.nan,
                 g_skewness=float(r.g_skewness),
                 inclination=float(r.inclination) if pd.notna(r.inclination) else np.nan,
                 eccentricity=float(gv(r, "eccentricity")),
                 arg_periastron=float(gv(r, "arg_periastron")),
                 arg_periastron_error=float(gv(r, "arg_periastron_error")),
                 t_periastron=float(gv(r, "t_periastron")),
                 t_periastron_error=float(gv(r, "t_periastron_error")),
                 period_error=float(gv(r, "period_error")),
                 semi_major_axis=float(gv(r, "semi_major_axis")),
                 mass_function=float(gv(r, "mass_function")),
                 semi_amplitude_primary=float(gv(r, "semi_amplitude_primary")),
                 mass_ratio=float(gv(r, "mass_ratio")),
                 parallax=float(gv(r, "parallax")),
                 phot_g_n_obs=float(gv(r, "phot_g_n_obs")),
                 rv_n_obs_primary=float(gv(r, "rv_n_obs_primary")),
                 rv_n_obs_secondary=float(gv(r, "rv_n_obs_secondary")),
                 significance=float(gv(r, "significance")),
                 gof=float(gv(r, "gof")),
                 astrometric_n_obs_al=float(gv(r, "astrometric_n_obs_al")),
                 g_luminosity_ratio=float(gv(r, "g_luminosity_ratio")),
                 model_type=r.get("model_type", ""),
                 solution_type=gv(r, "solution_type"),
                 status="", note="")
        lc = load_star(int(r.tic), float(r.ra), float(r.dec))
        if lc is None:
            o["status"] = "no_light"
            o["strange"] = False
            o["strange_tags"] = ""
            for tag in ("S1", "S2", "S3", "S4"):
                o["flag_" + tag] = False
            done = pd.concat([done, pd.DataFrame([o])], ignore_index=True)
            if (i + 1) % 50 == 0:
                done.to_csv(resfile, index=False)
                print("saved", len(done), flush=True)
            continue
        t, y, sec = lc["t"], lc["y"], lc["sec"]
        o["npts"] = len(t)
        o["nsec"] = int(len(np.unique(sec)))
        o["span"] = float(t.max() - t.min())
        o["prov"] = ",".join(sorted(set(lc["prov"])))
        P = o["P_slow"]
        Peb = o["P_eb"]
        sd = dip_full(t, y, sec, P)
        fd = dip_full(t, y, sec, Peb)
        for k, v in sd.items():
            if k != "sigma":
                o["s_" + k] = v
        for k, v in fd.items():
            if k != "sigma":
                o["f_" + k] = v
        o["sigma"] = sd["sigma"]
        gd = float(r.derived_primary_ecl_depth) if pd.notna(r.derived_primary_ecl_depth) else np.nan
        o["gaia_depth"] = gd
        thr = 0.2 * gd if (np.isfinite(gd) and gd > 0) else 0.005
        o["depth_thr"] = thr
        s_sig = (sd["z"] >= 20) and (sd["depth"] >= thr)
        f_sig = (fd["z"] >= 20) and (fd["depth"] >= thr)
        f_present = f_sig and (fd["ncyc"] >= 3)
        slow_multi = s_sig and (sd["ncyc"] >= 2)
        o["s_sig"] = bool(s_sig)
        o["f_sig"] = bool(f_sig)
        o["f_present"] = bool(f_present)
        o["slow_multi"] = bool(slow_multi)

        # Gaia conjunction phases and dates
        e = gv(r, "eccentricity")
        om = gv(r, "arg_periastron")
        tp = gv(r, "t_periastron")
        tp_err = gv(r, "t_periastron_error")
        perr = gv(r, "period_error")
        if np.isfinite(e) and np.isfinite(om) and np.isfinite(tp) and np.isfinite(P):
            tpb = tp + ETA_BTJD
            cps = conjunctions_phase(P, tpb, e, om)
            o["conj1_phase"], o["conj2_phase"] = cps
            o["tperi_btjd"] = tpb
            N = (np.median(t) - tpb) / P
            te = tp_err if np.isfinite(tp_err) and tp_err > 0 else med_tperr
            pe = perr if np.isfinite(perr) and perr > 0 else med_perr
            sig_t = float(np.sqrt(te ** 2 + (N * pe) ** 2))
            o["date_err_d"] = sig_t
            # direct phase match of the best slow fold dip
            dt = min(abs(wrap(sd["phase"] - c)) * P for c in cps)
            o["s_to_conj_d"] = float(dt)
            o["phase_match"] = bool(s_sig and dt < 2 * sig_t)
            # anchored boxes at both predicted conjunction phases
            anch = []
            for c in cps:
                ab = anchored_box(t, y, P, c, sigma=sd["sigma"], sign=1.0)
                anch.append(ab)
            o["anch_z_max"] = max(ab["z"] for ab in anch)
            o["anch_amp_max"] = max(ab["amp"] for ab in anch)
            o["anch_match"] = bool(o["anch_z_max"] >= 20 and o["anch_amp_max"] >= thr)
            o["slow_gaia_date"] = bool(o["phase_match"] or o["anch_match"])
        else:
            o["conj1_phase"] = np.nan; o["conj2_phase"] = np.nan
            o["date_err_d"] = np.nan
            o["s_to_conj_d"] = np.nan
            o["phase_match"] = False; o["anch_match"] = False
            o["slow_gaia_date"] = False

        slow_any = bool(slow_multi or o["slow_gaia_date"])
        if slow_any and f_present:
            o["status"] = "both_laps"
        elif slow_any:
            o["status"] = "slow"
        elif f_present:
            o["status"] = "fast_only"
        elif s_sig:
            o["status"] = "slow_unconfirmed"
        else:
            o["status"] = "not_slow"

        # ---------- strange criteria for confirmed slow eclipsers ----------
        for tag in ("S1", "S2", "S3", "S4"):
            o["flag_" + tag] = False
        if o["status"] == "slow":
            a_au = gv(r, "semi_major_axis")
            M_tot = (a_au ** 3) * (365.25 / P) ** 2 if np.isfinite(a_au) and a_au > 0 else np.nan
            o["M_tot"] = M_tot
            T14 = (sd["width"] / 200.0) * P
            o["T14_d"] = T14
            if np.isfinite(M_tot) and np.isfinite(e):
                o["R_imp"] = float(np.pi * a_au * (T14 / P) * np.sqrt((1 + e) / (1 - e)))
            else:
                o["R_imp"] = np.nan
            rad = o["rad"]
            if np.isfinite(M_tot):
                r_all_mass = 1.6 * M_tot ** 0.8
                r_all = max(2 * rad, r_all_mass) if np.isfinite(rad) else r_all_mass
            elif np.isfinite(rad):
                r_all = 2 * rad
            else:
                r_all = np.nan
            o["R_allow"] = float(r_all) if np.isfinite(r_all) else np.nan
            if np.isfinite(o["R_imp"]) and np.isfinite(r_all) and r_all > 0:
                o["S1_ratio"] = float(o["R_imp"] / r_all)
                o["flag_S1"] = bool(o["R_imp"] > 2 * r_all)
            else:
                o["S1_ratio"] = np.nan
            # identify primary / other conjunction
            c1, c2 = o.get("conj1_phase", np.nan), o.get("conj2_phase", np.nan)
            if np.isfinite(c1) and np.isfinite(c2):
                d1 = abs(wrap(sd["phase"] - c1)); d2 = abs(wrap(sd["phase"] - c2))
                cpri, coth = (c1, c2) if d1 <= d2 else (c2, c1)
                o["conj_primary"] = cpri; o["conj_other"] = coth
                other = anchored_box(t, y, P, coth, sigma=sd["sigma"], sign=1.0,
                                     want_cycles=True)
                o["other_z"] = other["z"]; o["other_depth"] = other["amp"]
                o["other_n"] = other["n"]; o["other_ncyc"] = other["ncyc"]
                zexp_other = sd["depth"] * np.sqrt(max(other["n"], 1)) / sd["sigma"] if sd["sigma"] > 0 else 0.0
                o["other_zexp"] = float(zexp_other)
                nos = (other["z"] < 10) or (other["amp"] < 0.05 * sd["depth"])
                if np.isfinite(M_tot):
                    o["flag_S2"] = bool(M_tot >= 3.0 and nos and zexp_other >= 10)
                bright = anchored_box(t, y, P, coth, sigma=sd["sigma"], sign=-1.0,
                                      want_cycles=True)
                o["other_bright_z"] = bright["z"]; o["other_bright_amp"] = bright["amp"]
                o["other_bright_ncyc"] = bright["ncyc"]
                o["flag_S3"] = bool(bright["z"] >= 10 and bright["amp"] >= 0.10 * sd["depth"]
                                    and bright["ncyc"] >= 2)
            else:
                o["other_z"] = np.nan; o["other_depth"] = np.nan
                o["other_bright_z"] = np.nan; o["other_bright_amp"] = np.nan
            pc = per_cycle_depths(t, y, P, sd["phase"], sd["width"], sigma=sd["sigma"])
            o["ncycle_depth"] = int(len(pc))
            if len(pc) >= 1:
                w = 1.0 / pc["err"].values ** 2
                mean_depth = float(np.sum(pc["depth"].values * w) / np.sum(w))
                o["pc_mean_depth"] = mean_depth
            if len(pc) >= 2:
                w = 1.0 / pc["err"].values ** 2
                mean_depth = float(np.sum(pc["depth"].values * w) / np.sum(w))
                chisq = float(np.sum(((pc["depth"].values - mean_depth) / pc["err"].values) ** 2))
                pval = float(chi2dist.sf(chisq, len(pc) - 1))
                o["pc_chisq"] = chisq; o["pc_p"] = pval
                zexp_i = mean_depth * np.sqrt(pc["n"].values) / sd["sigma"] if sd["sigma"] > 0 else 0
                o["pc_missing"] = bool(np.any((zexp_i >= 10) & (pc["z"].values < 3)))
                good = pc[pc["z"] >= 5]
                if len(good) >= 2:
                    o["pc_deep_range"] = float(good["depth"].max() / max(good["depth"].min(), 1e-9))
                else:
                    o["pc_deep_range"] = np.nan
                o["flag_S4"] = bool(pval < 0.001 or o["pc_missing"] or
                                    (np.isfinite(o["pc_deep_range"]) and o["pc_deep_range"] > 2))
            else:
                o["pc_chisq"] = np.nan; o["pc_p"] = np.nan; o["pc_missing"] = False
                o["pc_deep_range"] = np.nan
        o["strange"] = bool(any(o["flag_" + tag] for tag in ("S1", "S2", "S3", "S4")))
        o["strange_tags"] = ",".join(tag for tag in ("S1", "S2", "S3", "S4") if o["flag_" + tag])
        done = pd.concat([done, pd.DataFrame([o])], ignore_index=True)
        if (i + 1) % 50 == 0:
            done.to_csv(resfile, index=False)
            print("saved", len(done), "i", i + 1, flush=True)
    done.to_csv(resfile, index=False)
    print("wrote", resfile, len(done), flush=True)
    print(done.status.value_counts().to_string(), flush=True)
    dm = done.strange.fillna(False).astype(bool)
    print("strange", int(dm.sum()), done[dm][
        ["rank_all", "tic", "P_slow", "status", "strange_tags"]].to_string(), flush=True)


if __name__ == "__main__":
    main()
