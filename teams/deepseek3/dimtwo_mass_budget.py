"""48-ds3-b mass budgets for the two dim-third-body candidates.

Uses own light-curve geometry (dimtwo_lcfit.py), own raw Gaia astrometry
(dimtwo_astrometry.py), TIC/ Gaia photometry, and the Pecaut & Mamajek
EEM dwarf table (for a normal main-sequence star of the dynamical mass).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import interp1d
from scipy.optimize import brentq

TEAM = Path(__file__).resolve().parent
D = TEAM / "cache" / "two_dim"
RSUN_AU = 0.00465047

# EEM dwarf sequence anchors: mass (Msun), M_G, log10 L/Lsun, BC_G
# from https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt
EEM = np.array([
    [0.102, 14.26, -2.98, 1.28], [0.123, 13.35, -2.79, 1.24],
    [0.162, 12.45, -2.52, 1.18], [0.184, 12.04, -2.40, 1.14],
    [0.23, 11.21, -2.14, 1.07], [0.27, 10.87, -2.03, 1.05],
    [0.37, 10.05, -1.79, 0.94], [0.40, 9.67, -1.64, 0.90],
    [0.44, 9.29, -1.54, 0.86], [0.47, 8.98, -1.44, 0.83],
    [0.50, 8.82, -1.39, 0.81], [0.54, 8.44, -1.27, 0.77],
    [0.57, 8.16, -1.16, 0.73], [0.64, 7.57, -1.00, 0.64],
    [0.69, 7.02, -0.86, 0.57], [0.70, 6.83, -0.76, 0.51],
    [0.73, 6.53, -0.69, 0.47], [0.78, 6.20, -0.55, 0.38],
    [0.82, 5.83, -0.43, 0.31], [0.86, 5.65, -0.39, 0.30],
    [0.88, 5.553, -0.34, 0.29], [0.90, 5.34, -0.26, 0.22],
    [0.94, 5.098, -0.17, 0.16], [0.95, 5.006, -0.13, 0.12],
    [0.97, 4.914, -0.10, 0.10], [0.98, 4.801, -0.05, 0.07],
    [0.985, 4.757, -0.04, 0.06], [0.99, 4.703, -0.01, 0.04],
    [1.00, 4.635, 0.01, 0.02], [1.03, 4.462, 0.08, 0.00],
    [1.06, 4.325, 0.13, 0.03],
])
fMG = interp1d(EEM[:, 0], EEM[:, 1], bounds_error=False, fill_value="extrapolate")
fBC = interp1d(EEM[:, 0], EEM[:, 3], bounds_error=False, fill_value="extrapolate")


def bcg_from_teff(T):
    # EEM is tabulated by mass; approximate a BC_G(Teff) from its G/K rows
    # BC_G = BCv - (G-V) from the EEM table (derived here from its M_G and logL)
    teff = np.array([3060, 3210, 3430, 3560, 3660, 3850, 4100, 4300, 4440,
                     4600, 4830, 5100, 5170, 5270, 5380, 5480, 5550, 5600,
                     5680, 5930])
    bc = np.array([-1.41, -1.12, -0.835, -0.70, -0.605, -0.52, -0.33, -0.13,
                   -0.19, -0.065, -0.085, -0.015, 0.065, 0.037, 0.05, 0.067,
                   0.059, 0.076, 0.083, 0.09])
    return float(np.interp(T, teff, bc))


def solve_m3(mpair, pyr, a_au):
    f = lambda m: m / (mpair + m) * ((mpair + m) * pyr ** 2) ** (1 / 3) - a_au
    return brentq(f, 1e-4, 50)


def run():
    astro = json.loads((TEAM / "two_dim_astrometry_summary.json").read_text())
    lc = json.loads((TEAM / "two_dim_lcfit_summary.json").read_text())
    tic = pd.read_csv(D / "tic_info.csv", dtype={"ID": str}).set_index("ID")
    rows = []
    for ticid in ["23871462", "146379120"]:
        a = astro[ticid]
        l = lc[ticid]
        g = pd.read_csv(D / "gaia" / f"{ticid}_gaia_source.csv").iloc[0]
        t = tic.loc[ticid]
        plx = float(g.parallax) + float(g.tentative_parallax_bias)
        d_pc = 1000.0 / plx
        MG = float(g.phot_g_mean_mag) - 5 * np.log10(d_pc / 10)
        P_in = 1.0 / float(pd.read_csv(D / "gaia" / f"{ticid}_vari_eclipsing_binary.csv").iloc[0].frequency)
        pyr_in = P_in / 365.25
        rfrac = float(np.hypot(l["r1_a"], l["r2_a"]))
        pyr_out = float(a["Pcat"]) / 365.25
        a_au = float(a["catalog_a_var_mas"]) / plx
        ff = float(a["flux_factor_cms_vim"])
        for label, L, T, AG in [
            ("A_TIC_L_Teff_TICext", float(t.lum), float(t.Teff), 2.74 * float(t.ebv)),
            ("B_GaiaG_TICext_TeffGaia", None, float(g.teff), 2.74 * float(t.ebv)),
            ("C_GaiaG_Gaiag_TeffGaia", None, float(g.teff), float(g.ag)),
        ]:
            if L is None:
                MG0 = MG - AG
                Mbol = MG0 + bcg_from_teff(T)
                L = 10 ** ((4.74 - Mbol) / 2.5)
            Rarea = np.sqrt(L) * (5772.0 / T) ** 2  # Rsun
            a_rsun = Rarea / rfrac
            a_au_in = a_rsun * RSUN_AU
            mtot = a_au_in ** 3 / pyr_in ** 2
            m3 = solve_m3(mtot, pyr_out, a_au)
            q2 = m3 / (mtot + m3)
            beta = q2 * ff
            MG3 = float(fMG(m3))
            predfrac = 10 ** (-0.4 * (MG3 - (MG - AG)))
            rows.append(dict(tic=ticid, set=label, L=L, Teff=T, AG=AG,
                             R_area_Rsun=Rarea, r_area_over_a=rfrac,
                             M_pair=mtot, M3=m3, q2=q2,
                             beta_G_observed=beta, MG3_MS=MG3,
                             pred_G_fraction_MS=predfrac, obs_over_pred=beta / predfrac))
    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "two_dim_mass_budget.csv", index=False)
    print(out.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


if __name__ == "__main__":
    run()
