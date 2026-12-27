"""Derive the 194 VIMO companion mass/light table under the fixed rule."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import brentq

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "gaia_194"
KNOWN = {"5621637682477223040", "5303294470289151104"}  # TIC 190498704, 122501841


def solve_third_mass(f_mass: float, m_pair: float) -> float:
    """Positive root of M3^3/(M_pair+M3)^2 = f_mass."""
    if not np.isfinite(f_mass) or f_mass <= 0 or not np.isfinite(m_pair) or m_pair <= 0:
        return np.nan
    fn = lambda x: x**3 / (m_pair + x) ** 2 - f_mass
    hi = max(10.0, 100.0 * np.cbrt(f_mass) + m_pair)
    while fn(hi) < 0:
        hi *= 2
    return float(brentq(fn, 1e-6, hi, xtol=1e-10))


def main() -> None:
    orb = pd.read_csv(ROOT / "vimo_orbits.csv", dtype={"source_id": str})
    gs = pd.read_csv(ROOT / "vimo_gaia_source.csv", dtype={"source_id": str})
    d = orb.merge(gs, on="source_id", how="left", suffixes=("", "_gs"), validate="one_to_one")

    out = pd.DataFrame()
    out["source_id"] = d.source_id
    out["solution_type"] = d.solution_type
    out["ra"] = d.ra
    out["dec"] = d.dec
    out["pmra"] = d.pmra
    out["pmdec"] = d.pmdec
    out["period_d"] = d.period
    out["period_err_d"] = d.period_error
    out["period_yr_ratio"] = d.period / 365.25
    out["near_year_5pct"] = np.abs(d.period - 365.25) / 365.25 < 0.05
    out["near_half_year_5pct"] = np.abs(d.period - 182.625) / 182.625 < 0.05
    out["near_year_20pct"] = np.abs(d.period - 365.25) / 365.25 < 0.20
    out["eccentricity"] = d.eccentricity
    out["eccentricity_err"] = d.eccentricity_error
    out["inclination_deg"] = d.inclination
    out["inclination_err_deg"] = d.inclination_error
    out["arg_periastron_deg"] = d.arg_periastron
    out["Omega_deg"] = d.pos_ascending_node
    out["semi_major_axis_mas"] = d.semi_major_axis
    out["semi_major_axis_err_mas"] = d.semi_major_axis_error
    out["thiele_innes_size_mas"] = np.nan  # unavailable for all VIMO; paper confirms
    out["parallax_mas"] = d.parallax
    out["parallax_err_mas"] = d.parallax_error
    out["parallax_snr"] = d.parallax / d.parallax_error
    out["phot_g_mean_mag"] = d.phot_g_mean_mag
    out["phot_bp_mean_mag"] = d.phot_bp_mean_mag
    out["phot_rp_mean_mag"] = d.phot_rp_mean_mag
    out["bp_rp"] = d.bp_rp
    out["ag"] = d.ag
    out["teff"] = d.teff
    out["logg"] = d.logg
    out["eb_pair_period_d"] = 1.0 / d.eb_frequency
    out["eb_pair_frequency"] = d.eb_frequency
    out["eb_primary_depth"] = d.eb_primary_depth
    out["eb_secondary_depth"] = d.eb_secondary_depth
    out["eb_primary_phase"] = d.eb_primary_phase
    out["eb_secondary_phase"] = d.eb_secondary_phase
    out["eb_primary_duration"] = d.eb_primary_duration
    out["eb_secondary_duration"] = d.eb_secondary_duration
    out["eb_reference_time"] = d.eb_reference_time
    out["eb_global_ranking"] = d.eb_global_ranking
    out["eb_reduced_chi2"] = d.eb_reduced_chi2
    out["flux_factor_cms_vim"] = d.flux_factor_cms_vim
    out["flux_factor_cms_vim_err"] = d.flux_factor_cms_vim_error
    rf = ROOT / "vimo_ref_flux_paper.csv"
    if rf.exists():
        rfd = pd.read_csv(rf, dtype={"source_id": str})
        out["ref_flux_g_paper"] = out.source_id.map(
            rfd.set_index("source_id").ref_flux_g_paper
        )
    out["factor_snr"] = d.flux_factor_cms_vim / d.flux_factor_cms_vim_error
    out["factor_rel_err"] = d.flux_factor_cms_vim_error / d.flux_factor_cms_vim
    out["factor_upper_1s"] = d.flux_factor_cms_vim + d.flux_factor_cms_vim_error
    out["factor_upper_2s"] = d.flux_factor_cms_vim + 2 * d.flux_factor_cms_vim_error
    out["factor_upper_1645s"] = d.flux_factor_cms_vim + 1.645 * d.flux_factor_cms_vim_error
    out["factor_lower_2s"] = d.flux_factor_cms_vim - 2 * d.flux_factor_cms_vim_error
    out["significance"] = d.significance
    out["gof"] = d.gof
    out["efficiency"] = d.efficiency
    out["ruwe"] = d.ruwe
    out["astrometric_gof_al"] = d.astrometric_gof_al
    out["astrometric_excess_noise"] = d.astrometric_excess_noise
    out["ipd_frac_multi_peak"] = d.ipd_frac_multi_peak
    out["ipd_frac_odd_win"] = d.ipd_frac_odd_win
    out["radial_velocity"] = d.radial_velocity
    out["radial_velocity_err"] = d.radial_velocity_error
    out["rv_nb_transits"] = d.rv_nb_transits
    out["is_known_control"] = d.source_id.isin(KNOWN)

    # Main-sequence brightness/distance envelope from the fixed rule.
    out["distance_pc"] = 1000.0 / d.parallax
    out["M_G0"] = d.phot_g_mean_mag - d.ag - 5 * np.log10(out["distance_pc"] / 10)
    out["L_G_sun"] = 10 ** (0.4 * (4.67 - out["M_G0"]))
    out["M_pair_lo"] = out.L_G_sun ** (1 / 4.5) * 10 ** (-0.16 / 4.5)
    out["M_pair_hi"] = 2 ** (1 - 1 / 3.0) * out.L_G_sun ** (1 / 3.0) * 10 ** (0.16 / 3.0)
    out["M_pair_mid"] = np.sqrt(out.M_pair_lo * out.M_pair_hi)

    out["a_V_AU"] = d.semi_major_axis / d.parallax
    out["a_V_AU_err"] = out.a_V_AU * np.hypot(
        d.semi_major_axis_error / d.semi_major_axis,
        d.parallax_error / d.parallax,
    )
    out["f_mass_sun"] = out.a_V_AU**3 / (d.period / 365.25) ** 2
    rel_f = np.sqrt(
        (3 * d.semi_major_axis_error / d.semi_major_axis) ** 2
        + (3 * d.parallax_error / d.parallax) ** 2
        + (2 * d.period_error / d.period) ** 2
    )
    out["f_mass_rel_err"] = rel_f

    # Nine combinations of pair mass, a_V and P at their low/mid/high corners.
    rows = []
    for i in range(len(out)):
        r = out.iloc[i]
        mvs = [r.M_pair_lo, r.M_pair_mid, r.M_pair_hi]
        avals = [r.a_V_AU - r.a_V_AU_err, r.a_V_AU, r.a_V_AU + r.a_V_AU_err]
        pvals = [r.period_d + r.period_err_d, r.period_d, r.period_d - r.period_err_d]
        m3s, shares = [], []
        for mv in mvs:
            for av in avals:
                for pv in pvals:
                    f = av**3 / (pv / 365.25) ** 2
                    m3 = solve_third_mass(f, mv)
                    m3s.append(m3)
                    shares.append(m3 / (mv + m3))
        rows.append(
            dict(
                M3_lo=np.nanmin(m3s), M3_mid=solve_third_mass(r.f_mass_sun, r.M_pair_mid),
                M3_hi=np.nanmax(m3s), mass_share_lo=np.nanmin(shares),
                mass_share_mid=solve_third_mass(r.f_mass_sun, r.M_pair_mid)
                / (r.M_pair_mid + solve_third_mass(r.f_mass_sun, r.M_pair_mid)),
                mass_share_hi=np.nanmax(shares),
            )
        )
    extra = pd.DataFrame(rows, index=out.index)
    out = pd.concat([out, extra], axis=1)
    out["third_light_share_lo"] = np.clip(
        (out.flux_factor_cms_vim - out.flux_factor_cms_vim_err) * out.mass_share_lo, 0, 1
    )
    out["third_light_share_mid"] = out.flux_factor_cms_vim * out.mass_share_mid
    out["third_light_share_hi"] = np.clip(
        (out.flux_factor_cms_vim + out.flux_factor_cms_vim_err) * out.mass_share_hi, 0, 1
    )
    out["dark_for_weight_2s"] = out.factor_upper_2s < 0.2
    out["underluminous_2s"] = out.factor_upper_2s < 1.0
    out["too_bright_inverted"] = (out.factor_lower_2s > 5.0) | (
        out.third_light_share_lo > 1.0
    )
    out["factor_class"] = np.where(
        out.dark_for_weight_2s,
        "dark_for_weight",
        np.where(
            out.underluminous_2s,
            "underluminous",
            np.where(out.too_bright_inverted, "too_bright_inverted", "normal"),
        ),
    )
    out["evolved_or_compact_brightness_flag"] = (
        (out.logg < 3.5) | (out.bp_rp > 1.5) | (out.M_G0 < -1.0)
    )
    out = out.sort_values(
        ["factor_upper_1645s", "flux_factor_cms_vim", "source_id"],
        ascending=[True, True, True],
    ).reset_index(drop=True)
    out.insert(0, "rank_all", np.arange(1, len(out) + 1))

    # Put the 192 non-known stars in their own order for choosing best five.
    mask_new = ~out.is_known_control
    out.insert(1, "rank_new", pd.Series(np.nan, index=out.index))
    out.loc[mask_new, "rank_new"] = np.arange(1, int(mask_new.sum()) + 1)

    # Gaia nss_masses cross-check, one compact row per star where available.
    mp = ROOT / "vimo_nss_masses.csv"
    if mp.exists():
        masses = pd.read_csv(mp, dtype={"source_id": str})
        pref = masses[masses.combination_method.isin(["VIMO_M1", "VIMO_M2"])].copy()
        for sid, grp in masses.groupby("source_id"):
            pick = pref[pref.source_id == sid]
            row = (pick if len(pick) else grp).iloc[0]
            out.loc[out.source_id == sid, "gaia_mass_m1"] = row.m1
            out.loc[out.source_id == sid, "gaia_mass_m2"] = row.m2
            out.loc[out.source_id == sid, "gaia_mass_method"] = row.combination_method
            out.loc[out.source_id == sid, "gaia_mass_fluxratio"] = row.fluxratio

    out.to_csv(ROOT / "gaia_194_derived.csv", index=False)
    print("rows", len(out))
    print(out.factor_class.value_counts().to_dict())
    print(out[["rank_new", "source_id", "period_d", "flux_factor_cms_vim",
               "flux_factor_cms_vim_err", "M_pair_mid", "M3_mid",
               "mass_share_mid", "third_light_share_mid", "factor_class"]].head(12).to_string(index=False))


if __name__ == "__main__":
    main()
