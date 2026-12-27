"""51-ds3-a: right measure (normal main-sequence luminosity) of the 194 Gaia VIMO
third-body candidates.  Implements teams/deepseek3/rule_right_measure_194.md.

Inputs (read-only): teams/deepseek/gaia_194.csv + its cache tables, plus my Gaia
TAP pulls and the EEM dwarf table in cache/right_measure_194/.
Output: teams/deepseek3/right_measure_194.csv
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm

TEAM = pathlib.Path(__file__).resolve().parent
RM = TEAM / "cache" / "right_measure_194"
DEEP = TEAM.parent / "deepseek" / "cache" / "gaia_194"
RSUN_AU = 0.00465047
FMIN, FMAX = 0.075, 5.4          # EEM M_G(mass) coverage
MG_MIN, MG_MAX = None, None       # filled from the table
FAINT_ALLOW = 0.50                # mag, faint edge of normal MS used in robust flags
MG_SYS = 0.30                     # mag allowance on M_Gtot


def load_eem():
    lines = (RM / "EEM_dwarf_UBVIJHK_colors_Teff.txt").read_text(encoding="utf-8").splitlines()
    rows = []
    for i, l in enumerate(lines):
        t = l.split()
        if len(t) == 32 and i > 22:
            def val(j):
                try:
                    return float(t[j])
                except Exception:
                    return np.nan
            rows.append(dict(spt=t[0], Teff=val(1), BCv=val(3), logL=val(5 - 1),
                             Mv=val(7), GV=val(10), BpRp=val(11), MG=val(13),
                             Msun=val(30)))
    d = pd.DataFrame(rows).dropna(subset=["Msun", "MG"])
    d = d.sort_values("Msun").drop_duplicates("Msun").reset_index(drop=True)
    # BC_G = BCv - (G-V): M_G is brighter than M_V by (G-V) for a positive
    # G-V.  Check G2V: -0.085 - (-0.165) = +0.08, Mbol 4.715 (table 4.72).
    d["BCG"] = d.BCv - d.GV
    return d


def solve_m3(mpair, fmass):
    if not np.isfinite(mpair) or not np.isfinite(fmass) or mpair <= 0 or fmass <= 0:
        return np.nan
    fn = lambda m: m ** 3 / (mpair + m) ** 2 - fmass
    hi = max(10.0, 10.0 * fmass ** (1 / 3) + mpair)
    while fn(hi) < 0:
        hi *= 2
    return float(brentq(fn, 1e-7, hi, xtol=1e-12))


class EEM:
    def __init__(self, d):
        self.mass = d.Msun.to_numpy(float)
        self.mg = d.MG.to_numpy(float)
        self.bprp = d.BpRp.to_numpy(float)
        self.teff = d.Teff.to_numpy(float)
        self.bcg = d.BCG.to_numpy(float)
        self.MG_MIN, self.MG_MAX = self.mg.min(), self.mg.max()
        # M_G -> mass (M_G decreases with mass)
        o = np.argsort(self.mg)
        self._mg_x, self._mg_m = self.mg[o], self.mass[o]
        # colour -> Teff (colour increases, Teff decreases)
        ok = np.isfinite(self.bprp) & np.isfinite(self.teff)
        o = np.argsort(self.bprp[ok])
        self._col_x, self._col_t = self.bprp[ok][o], self.teff[ok][o]
        ok = np.isfinite(self.bcg) & np.isfinite(self.teff)
        o = np.argsort(self.teff[ok])
        self._bc_x, self._bc_y = self.teff[ok][o], self.bcg[ok][o]

    def mass_from_mg(self, mg):
        mg = np.asarray(mg, float)
        out = np.full(mg.shape, np.nan)
        good = np.isfinite(mg) & (mg >= self.MG_MIN) & (mg <= self.MG_MAX)
        out[good] = np.interp(mg[good], self._mg_x, self._mg_m)
        return out

    def mg_from_mass(self, m):
        m = np.asarray(m, float)
        out = np.full(m.shape, np.nan)
        good = np.isfinite(m) & (m >= FMIN) & (m <= FMAX)
        out[good] = np.interp(m[good], self.mass, self.mg)
        return out

    def teff_from_colour(self, c):
        c = np.asarray(c, float)
        out = np.full(c.shape, np.nan)
        good = np.isfinite(c) & (c >= self._col_x.min()) & (c <= self._col_x.max())
        out[good] = np.interp(c[good], self._col_x, self._col_t)
        return out

    def bcg_from_teff(self, T):
        T = np.asarray(T, float)
        out = np.full(T.shape, np.nan)
        good = np.isfinite(T) & (T >= self._bc_x.min()) & (T <= self._bc_x.max())
        out[good] = np.interp(T[good], self._bc_x, self._bc_y)
        return out


def light_to_fraction(depth_mag, depth_err):
    """Fractional G light lost at eclipse max, evaluated at depth - 1sigma."""
    d0 = np.clip(depth_mag - np.nan_to_num(depth_err, nan=0.0), 0.0, 6.0)
    return float(np.clip(1.0 - 10 ** (-0.4 * d0), 0.0, 0.98))


def fmass_of(a_au, p_yr):
    return a_au ** 3 / p_yr ** 2


def main():
    orb = pd.read_csv(DEEP / "vimo_orbits.csv", dtype={"source_id": str})
    gs = pd.read_csv(DEEP / "vimo_gaia_source.csv", dtype={"source_id": str})
    ds = pd.read_csv(TEAM.parent / "deepseek" / "gaia_194.csv", dtype={"source_id": str})
    extra = pd.read_csv(RM / "extra_gaia_source.csv", dtype={"source_id": str})
    eb = pd.read_csv(RM / "vari_eclipsing_binary_all.csv", dtype={"source_id": str})
    d = orb.merge(gs, on="source_id", how="left", suffixes=("", "_gs"), validate="one_to_one")
    d = d.merge(extra, on="source_id", how="left", suffixes=("", "_x"), validate="one_to_one")
    d = d.merge(eb, on="source_id", how="left", suffixes=("", "_eb"), validate="one_to_one")
    d = d.merge(ds[["source_id", "is_known_control"]], on="source_id", how="left")
    e = EEM(load_eem())

    cols = {}
    for key in ["phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "bp_rp",
                "parallax", "parallax_error", "teff", "ag", "phot_g_mean_flux",
                "phot_g_mean_flux_error"]:
        if key in d.columns:
            cols[key] = d[key]

    out = []
    rng = np.random.default_rng(20261226)

    for _, r in d.iterrows():
        sid = r.source_id
        rec = dict(source_id=sid, is_known_control=bool(r.is_known_control))
        # ---- basic photometry ----
        plx = float(r.parallax_x) if "parallax_x" in d.columns else float(r.parallax)
        # extra merge may create parallax_x because vimo_orbits has parallax too
        if not np.isfinite(plx):
            plx = float(r.parallax)
        pe = float(r.parallax_error_x) if "parallax_error_x" in d.columns else float(r.parallax_error)
        bias = float(r.tentative_parallax_bias) if np.isfinite(r.tentative_parallax_bias) else 0.0
        plx_c = plx + bias
        distance = 1000.0 / plx_c
        G = float(r.phot_g_mean_mag_x) if "phot_g_mean_mag_x" in d.columns else float(r.phot_g_mean_mag)
        ag = float(r.ag)
        m_g0 = G - ag - 5 * np.log10(distance / 10.0)
        col = float(r.bp_rp_x) if "bp_rp_x" in d.columns else float(r.bp_rp)
        red = float(r.ebpminrp) if np.isfinite(r.ebpminrp) else 0.0
        col0 = col - red
        # G photometric error from flux
        fg = float(r.phot_g_mean_flux) if np.isfinite(r.phot_g_mean_flux) else np.nan
        fe = float(r.phot_g_mean_flux_error) if np.isfinite(r.phot_g_mean_flux_error) else np.nan
        sig_g = 1.0857 * fe / fg if (np.isfinite(fg) and fg > 0 and np.isfinite(fe)) else 0.01
        sig_mg = float(np.sqrt(sig_g ** 2 + (1.0857 * pe / plx_c) ** 2 + MG_SYS ** 2))
        rec.update(plx=plx, plx_bias=bias, plx_c=plx_c, distance_pc=distance,
                   G=G, ag=ag, bp_rp=col, ebpminrp=red, bp_rp_0=col0,
                   M_Gtot=m_g0, sig_MG=sig_mg, sig_G=sig_g)

        period = float(r.period)
        perr = float(r.period_error) if np.isfinite(r.period_error) else 0.0
        semi = float(r.semi_major_axis)
        serr = float(r.semi_major_axis_error) if np.isfinite(r.semi_major_axis_error) else 0.0
        fac = float(r.flux_factor_cms_vim)
        facerr = float(r.flux_factor_cms_vim_error) if np.isfinite(r.flux_factor_cms_vim_error) else 0.0
        a_au = semi / plx_c
        rel_a = float(np.hypot(serr / semi, pe / plx_c)) if semi > 0 else np.nan
        rel_p = perr / period
        fmass = fmass_of(a_au, period / 365.25)
        rec.update(period_d=period, period_err_d=perr, semi_major_axis_mas=semi,
                   a_AU=a_au, rel_a=rel_a, rel_P=rel_p, fmass=fmass,
                   flux_factor=fac, factor_err=facerr,
                   orbit_significance=float(r.significance) if np.isfinite(r.significance) else np.nan)

        # ---- eclipse data (prefer derived_* columns from vari_eclipsing_binary) ----
        pdep = float(r.derived_primary_ecl_depth) if np.isfinite(r.derived_primary_ecl_depth) else float(r.eb_primary_depth)
        sdep = float(r.derived_secondary_ecl_depth) if np.isfinite(r.derived_secondary_ecl_depth) else float(r.eb_secondary_depth)
        pderr = float(r.derived_primary_ecl_depth_error) if np.isfinite(r.derived_primary_ecl_depth_error) else 0.0
        sderr = float(r.derived_secondary_ecl_depth_error) if np.isfinite(r.derived_secondary_ecl_depth_error) else 0.0
        pdur = float(r.derived_primary_ecl_duration) if np.isfinite(r.derived_primary_ecl_duration) else float(r.eb_primary_duration)
        pdurerr = float(r.derived_primary_ecl_duration_error) if np.isfinite(r.derived_primary_ecl_duration_error) else 0.0
        f_in = 1.0 / float(r.eb_frequency) if np.isfinite(r.eb_frequency) else np.nan
        rec.update(P_in_d=f_in, primary_depth=pdep, secondary_depth=sdep,
                   primary_depth_err=pderr, secondary_depth_err=sderr,
                   primary_duration=pdur, primary_duration_err=pdurerr,
                   eb_model_type=str(r.model_type),
                   eb_reduced_chi2=float(r.reduced_chi2) if np.isfinite(r.reduced_chi2) else np.nan,
                   eb_global_ranking=float(r.global_ranking) if np.isfinite(r.global_ranking) else np.nan)

        # ---- flux split range ----
        l1 = light_to_fraction(pdep, pderr)
        l2 = light_to_fraction(sdep, sderr)
        f1_lo = max(0.5, l1)
        f1_hi = min(0.98, 1.0 - l2)
        if not np.isfinite(f1_hi) or f1_hi <= f1_lo + 0.01:
            f1_lo, f1_hi = 0.5, 0.98
        fgrid = np.linspace(f1_lo, f1_hi, 15)
        rec.update(f1_lo=f1_lo, f1_hi=f1_hi)

        # ---- 2a light-based pair mass ----
        mg_grid = [m_g0 - sig_mg, m_g0, m_g0 + sig_mg]
        mplight = []
        for mgt in mg_grid:
            # corrected sign (addendum 1): a component with flux fraction f
            # is FAINTER, M_G = M_Gtot - 2.5 log10 f.
            mg1 = mgt - 2.5 * np.log10(fgrid)
            mg2 = mgt - 2.5 * np.log10(1 - fgrid)
            m1 = e.mass_from_mg(mg1)
            m2 = e.mass_from_mg(mg2)
            ok = np.isfinite(m1) & np.isfinite(m2)
            mplight.extend((m1[ok] + m2[ok]).tolist())
        if mplight:
            lp_lo, lp_hi = float(np.min(mplight)), float(np.max(mplight))
        else:
            lp_lo = lp_hi = np.nan
        rec.update(Mpair_light_lo=lp_lo, Mpair_light_hi=lp_hi)

        # ---- 2b geometry/density pair mass ----
        T_col = float(e.teff_from_colour(np.array([col0]))[0])
        T_gaia = float(r.teff_x) if "teff_x" in d.columns else float(r.teff)
        Ts = [t for t in (T_col, T_gaia) if np.isfinite(t) and t > 0]
        geo = []
        if len(Ts) and np.isfinite(pdur) and pdur > 0 and np.isfinite(f_in):
            d_half = max(pdurerr, 0.05 * pdur)
            Dgrid = [pdur - d_half, pdur, pdur + d_half]
            for T in Ts:
                bc = float(e.bcg_from_teff(np.array([T]))[0])
                if not np.isfinite(bc):
                    continue
                for mgt in mg_grid:
                    mbol = mgt + bc
                    L = 10 ** ((4.74 - mbol) / 2.5)
                    R_area = np.sqrt(L) * (5772.0 / T) ** 2
                    for f in fgrid:
                        rsum = R_area * (np.sqrt(f) + np.sqrt(1 - f))
                        for D in Dgrid:
                            if not np.isfinite(D) or D <= 0:
                                continue
                            a_rsun = rsum / (np.pi * D)
                            a_au_in = a_rsun * RSUN_AU
                            mgeo = a_au_in ** 3 / (f_in / 365.25) ** 2
                            if np.isfinite(mgeo) and mgeo > 0:
                                geo.append(mgeo)
        if geo:
            gp_lo, gp_hi = float(np.min(geo)), float(np.max(geo))
        else:
            gp_lo = gp_hi = np.nan
        rec.update(Mpair_geo_lo=gp_lo, Mpair_geo_hi=gp_hi,
                   Teff_col=T_col, Teff_gaia=T_gaia)

        # addendum 1: the adopted range is the light-split range.  The
        # geometry value is reported only as a diagnostic.
        if np.isfinite(lp_lo) and np.isfinite(lp_hi):
            mp_lo, mp_hi = lp_lo, lp_hi
            mp_mid = float(np.sqrt(mp_lo * mp_hi))
        else:
            mp_lo = mp_hi = mp_mid = np.nan
        rec.update(Mpair_lo=mp_lo, Mpair_hi=mp_hi, Mpair_mid=mp_mid)
        if np.isfinite(gp_lo) and np.isfinite(gp_hi) and np.isfinite(mp_lo):
            rec["geo_overlap_light"] = bool(gp_lo <= mp_hi and gp_hi >= mp_lo)
        else:
            rec["geo_overlap_light"] = False

        # ---- 3 third-body mass ----
        m3_lo = m3_hi = m3_mid = np.nan
        if np.isfinite(mp_lo):
            m3_lo = solve_m3(mp_lo, fmass_of(a_au * (1 - rel_a), (period * (1 + rel_p)) / 365.25))
            m3_hi = solve_m3(mp_hi, fmass_of(a_au * (1 + rel_a), (period * (1 - rel_p)) / 365.25))
            m3_mid = solve_m3(mp_mid, fmass)
        rec.update(M3_lo=m3_lo, M3_mid=m3_mid, M3_hi=m3_hi)
        if np.isfinite(m3_lo):
            q3_lo = m3_lo / (mp_lo + m3_lo)
            q3_mid = m3_mid / (mp_mid + m3_mid)
            rec.update(q3_lo=q3_lo, q3_mid=q3_mid)
            beta_mid = fac * q3_mid
            beta_hi1 = (fac + facerr) * q3_lo
            beta_hi2 = (fac + 2 * facerr) * q3_lo
            rec.update(beta3_mid=beta_mid, beta3_hi_1s=beta_hi1, beta3_hi_2s=beta_hi2)

            # observed third-star absolute G magnitude at mid
            if beta_mid > 0:
                mg3_obs = m_g0 - 2.5 * np.log10(beta_mid)
                rec["M_G3_obs"] = mg3_obs
                pred1 = float(e.mg_from_mass(np.array([m3_mid]))[0])
                pred2 = float(e.mg_from_mass(np.array([m3_mid / 2]))[0] - 2.5 * np.log10(2))
                rec["M_G_pred1"] = pred1
                rec["M_G_pred2"] = pred2
                rec["dim1_mag"] = mg3_obs - pred1 if np.isfinite(pred1) else np.nan
                rec["dim2_mag"] = mg3_obs - pred2 if np.isfinite(pred2) else np.nan
                rec["ratio1"] = 10 ** (0.4 * rec["dim1_mag"]) if np.isfinite(rec["dim1_mag"]) else np.nan
                rec["flag1_nominal"] = bool(np.isfinite(rec["dim1_mag"]) and rec["dim1_mag"] > 0)
                rec["flag2_nominal"] = bool(np.isfinite(rec["dim2_mag"]) and rec["dim2_mag"] > 0)
            # robust flags at lowest mass, brightest allowed third light
            mg_obs_rob = (m_g0 - sig_mg) - 2.5 * np.log10(beta_hi1)
            mg_obs_rob2 = (m_g0 - sig_mg) - 2.5 * np.log10(beta_hi2)
            p1_lo = float(e.mg_from_mass(np.array([m3_lo]))[0])
            p2_lo = float(e.mg_from_mass(np.array([m3_lo / 2]))[0] - 2.5 * np.log10(2))
            rec.update(M_G3_obs_robust=mg_obs_rob, M_G_pred1_lo=p1_lo, M_G_pred2_lo=p2_lo)
            rec["flag1_robust"] = bool(np.isfinite(p1_lo) and mg_obs_rob > p1_lo + FAINT_ALLOW)
            rec["flag2_robust"] = bool(np.isfinite(p2_lo) and mg_obs_rob > p2_lo + FAINT_ALLOW)
            rec["flag1_robust2"] = bool(np.isfinite(p1_lo) and mg_obs_rob2 > p1_lo + FAINT_ALLOW)
            rec["flag2_robust2"] = bool(np.isfinite(p2_lo) and mg_obs_rob2 > p2_lo + FAINT_ALLOW)
            rec["dim1_robust_mag"] = mg_obs_rob - p1_lo - FAINT_ALLOW
            rec["dim2_robust_mag"] = mg_obs_rob - p2_lo - FAINT_ALLOW

            # ---- 5 measurement sigma via Monte Carlo on beta ----
            nsim = 2000
            mp_s = np.clip(rng.normal(mp_mid, max((mp_hi - mp_lo) / 2.0, 1e-4), nsim), 0.02, None)
            a_s = rng.normal(a_au, max(a_au * rel_a, 1e-8), nsim)
            p_s = rng.normal(period, max(period * rel_p, 1e-8), nsim)
            f_s = rng.normal(fac, max(facerr, 1e-6), nsim)
            qs = []
            for mm, aa, pp, ff in zip(mp_s, a_s, p_s, f_s):
                if aa <= 0 or pp <= 0 or ff <= 0:
                    continue
                fm = fmass_of(aa, pp / 365.25)
                m3 = solve_m3(mm, fm)
                if np.isfinite(m3):
                    qs.append(ff * m3 / (mm + m3))
            if len(qs) > 5:
                beta_s = np.array(qs)
                mg_s = m_g0 - 2.5 * np.log10(beta_s)
                sig_meas = float(np.std(mg_s))
            else:
                sig_meas = np.nan
            rec["sig_meas_mag"] = sig_meas
            if np.isfinite(sig_meas):
                s_tot1 = np.sqrt(FAINT_ALLOW ** 2 + sig_meas ** 2)
                rec["p_null_single"] = float(norm.cdf(-rec["dim1_mag"] / s_tot1))
                rec["p_null_pair"] = float(norm.cdf(-rec["dim2_mag"] / s_tot1))

        # ---- 4 turn it round: pair too dim for its weight ----
        roots = []
        m_grid3 = np.logspace(np.log10(FMIN), np.log10(FMAX), 500)
        mg3 = e.mg_from_mass(m_grid3)
        pred = 10 ** (-0.4 * (mg3 - m_g0))
        obs = fac * np.sqrt(fmass / m_grid3)
        diff = obs - pred
        for i in range(len(m_grid3) - 1):
            if np.isfinite(diff[i]) and np.isfinite(diff[i + 1]) and diff[i] == 0:
                roots.append(float(m_grid3[i]))
            elif np.isfinite(diff[i]) and np.isfinite(diff[i + 1]) and diff[i] * diff[i + 1] < 0:
                try:
                    roots.append(float(brentq(lambda m: fac * np.sqrt(fmass / m) -
                                               10 ** (-0.4 * (float(e.mg_from_mass(np.array([m]))[0]) - m_g0)),
                                               m_grid3[i], m_grid3[i + 1], xtol=1e-10)))
                except Exception:
                    pass
        roots = sorted(set(round(x, 8) for x in roots))
        rec["n_pair_dim_roots"] = len(roots)
        cand = []
        for m3r in roots:
            mtot = m3r ** 1.5 / np.sqrt(fmass)
            mpair = mtot - m3r
            beta = fac * np.sqrt(fmass / m3r)
            if mpair >= 0.05 and 0 < beta < 1:
                mgpair = m_g0 - 2.5 * np.log10(1 - beta)
                # addendum 1: for a fixed total mass the SINGLE star is the
                # brightest normal pair and two equal stars the faintest.
                mg_eq = float(e.mg_from_mass(np.array([mpair / 2]))[0] - 2.5 * np.log10(2))
                mg_single = float(e.mg_from_mass(np.array([mpair]))[0])
                if np.isfinite(mg_eq) and np.isfinite(mg_single):
                    cand.append(dict(root=m3r, Mtot=mtot, Mpair_dyn=mpair, beta3=beta,
                                     M_Gpair=mgpair,
                                     pair_too_dim_mag=mgpair - mg_eq,
                                     pair_too_bright_mag=mg_single - mgpair))
        if cand:
            pick = min(cand, key=lambda c: abs(c["root"] - m3_mid)) if np.isfinite(m3_mid) else cand[0]
            for k in ["Mtot_dyn", "Mpair_dyn", "beta3_dyn", "M_Gpair",
                      "pair_too_dim_mag", "pair_too_bright_mag"]:
                rec[k] = pick[k.replace("Mtot_dyn", "Mtot").replace("beta3_dyn", "beta3")]
            rec["pair_dim_root"] = pick["root"]
            rec["flag_pair_too_dim"] = bool(pick["pair_too_dim_mag"] > 0.5)
            rec["flag_pair_too_dim_loose"] = bool(pick["pair_too_dim_mag"] > 0)
            rec["pair_dim_root_used"] = pick["root"]
        else:
            rec["flag_pair_too_dim"] = False
            rec["flag_pair_too_dim_loose"] = False

        rec["_source_id"] = sid
        out.append(rec)

    res = pd.DataFrame(out)
    # ranking for the post-dedup table
    res = res.sort_values(["flag1_robust", "dim1_mag", "orbit_significance"],
                          ascending=[False, False, False], na_position="last").reset_index(drop=True)
    res.insert(0, "rank_right", np.arange(1, len(res) + 1))
    res.to_csv(TEAM / "right_measure_194.csv", index=False)

    print("rows", len(res))
    print("valid pair ranges", res.Mpair_lo.notna().sum(),
          "valid m3", res.M3_mid.notna().sum(),
          "valid dim1", res.dim1_mag.notna().sum())
    for c in ["flag1_robust", "flag1_robust2", "flag2_robust", "flag2_robust2",
              "flag1_nominal", "flag2_nominal", "flag_pair_too_dim",
              "flag_pair_too_dim_loose"]:
        print(c, int(res[c].fillna(False).astype(bool).sum()))
    print("p_null_single sum", res.p_null_single.sum(),
          "p_null_pair sum", res.p_null_pair.sum())
    print(res[["rank_right", "source_id", "Mpair_lo", "Mpair_hi", "M3_lo", "M3_mid",
               "beta3_mid", "dim1_mag", "dim2_mag", "ratio1",
               "flag1_robust", "flag2_robust", "flag1_robust2",
               "flag_pair_too_dim"]].head(25).to_string())
    print("--- TIC 276984693 / 2193616755020113536 ---")
    print(res[res.source_id == "2193616755020113536"][
        ["source_id", "Mpair_lo", "Mpair_hi", "M3_lo", "M3_mid", "M3_hi", "beta3_mid",
         "dim1_mag", "dim2_mag", "ratio1", "flag1_robust", "flag2_robust",
         "flag1_nominal", "flag2_nominal"]].to_string())
    print("--- pair too dim ---")
    print(res[res.flag_pair_too_dim_loose.fillna(False).astype(bool)][
        ["source_id", "Mpair_dyn", "Mtot_dyn", "M_Gpair", "pair_too_dim_mag",
         "pair_too_bright_mag", "orbit_significance", "n_pair_dim_roots"]].to_string())


if __name__ == "__main__":
    main()
