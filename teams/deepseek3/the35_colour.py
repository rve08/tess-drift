"""54-ds3-a part 4: light share of the third body in BP, G and RP separately.

Method (rule section 4): use the Gaia mean fluxes in extra_gaia_source.csv and
the EEM dwarf table's M_G(m), (BP-RP)(m), (G-RP)(m).  For the 15-point f1 grid
and the +-sig_MG envelope, interpolate the pair's absolute BP, G, RP magnitudes
from the two light-split components, then
    beta3_X = 1 - (Fpair_X/Fpair_G) / (Ftot_X/Ftot_G),  X = BP, G, RP.
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
RM = TEAM / "cache" / "right_measure_194"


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
            rows.append(dict(Msun=val(30), MG=val(13), BpRp=val(11), GRp=val(12)))
    d = pd.DataFrame(rows).dropna(subset=["Msun", "MG"]).sort_values("Msun")
    d = d.drop_duplicates("Msun").reset_index(drop=True)
    return d


def main():
    e = load_eem()
    mass = e.Msun.to_numpy(float)
    mg_tab = e.MG.to_numpy(float)
    bprp_tab = e.BpRp.to_numpy(float)
    grp_tab = e.GRp.to_numpy(float)
    # EEM.object's own direction: np.interp needs increasing x, so for M_G -> mass
    # sort by M_G (as right_measure_194.py did).
    o_mg = np.argsort(mg_tab)
    mg_sorted, mass_sorted = mg_tab[o_mg], mass[o_mg]

    def from_mass(m, tab):
        m = np.asarray(m, float)
        out = np.full(m.shape, np.nan)
        ok = np.isfinite(m) & (m >= mass.min()) & (m <= mass.max())
        out[ok] = np.interp(m[ok], mass, tab)
        return out

    def mass_from_mg(mg):
        mg = np.asarray(mg, float)
        out = np.full(mg.shape, np.nan)
        ok = np.isfinite(mg) & (mg >= mg_sorted.min()) & (mg <= mg_sorted.max())
        out[ok] = np.interp(mg[ok], mg_sorted, mass_sorted)
        return out

    r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str})
    x = pd.read_csv(RM / "extra_gaia_source.csv", dtype={"source_id": str})
    f = r[r.flag1_robust == True].merge(
        x[["source_id", "phot_bp_mean_flux", "phot_bp_mean_flux_error",
           "phot_g_mean_flux", "phot_g_mean_flux_error",
           "phot_rp_mean_flux", "phot_rp_mean_flux_error"]],
        on="source_id", how="left")
    v = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    f = f.merge(v[["source_id", "stay"]], on="source_id", how="left")

    rows = []
    for _, q in f.iterrows():
        mgt0, sig = float(q.M_Gtot), float(q.sig_MG)
        f1lo, f1hi = float(q.f1_lo), float(q.f1_hi)
        if not np.isfinite(f1hi) or f1hi <= f1lo + 0.01:
            f1lo, f1hi = 0.5, 0.98
        fgrid = np.linspace(f1lo, f1hi, 15)
        mgs = [mgt0 - sig, mgt0, mgt0 + sig]

        # observed total flux ratios from the Gaia mean fluxes, dereddened with
        # Ebpminrp.  The Gaia extinction coefficients give E(BP-G) ~ 0.55 E(BP-RP)
        # and E(G-RP) ~ 0.45 E(BP-RP) (Riello+2021-like ratios; also checked
        # against ag: 0.55*0.2586=0.142 vs 0.295*ag=0.152 for rank 1).
        gflux = float(q.phot_g_mean_flux)
        r_obs_bp = float(q.phot_bp_mean_flux) / gflux
        r_obs_rp = float(q.phot_rp_mean_flux) / gflux
        ebprp = float(q.ebpminrp) if np.isfinite(q.ebpminrp) else 0.0
        r_obs_bp *= 10 ** (0.4 * 0.55 * ebprp)
        r_obs_rp *= 10 ** (0.4 * 0.45 * ebprp)
        beta_g = float(q.beta3_mid)
        if not np.isfinite(beta_g):
            beta_g = 0.0

        beta_bp, beta_g_list, beta_rp = [], [], []
        for mgt in mgs:
            m1 = mass_from_mg(mgt - 2.5 * np.log10(fgrid))
            m2 = mass_from_mg(mgt - 2.5 * np.log10(1 - fgrid))
            ok = np.isfinite(m1) & np.isfinite(m2)
            if not ok.any():
                continue
            m1, m2 = m1[ok], m2[ok]
            g1 = from_mass(m1, mg_tab); g2 = from_mass(m2, mg_tab)
            # EEM gives BP-RP and G-RP:  BP-G = (BP-RP) - (G-RP),  M_BP = M_G + BP-G
            cbp1 = from_mass(m1, bprp_tab) - from_mass(m1, grp_tab)
            cbp2 = from_mass(m2, bprp_tab) - from_mass(m2, grp_tab)
            crp1 = from_mass(m1, grp_tab); crp2 = from_mass(m2, grp_tab)
            bp1 = g1 + cbp1; bp2 = g2 + cbp2
            rp1 = g1 - crp1; rp2 = g2 - crp2
            fg = 10 ** (-0.4 * g1) + 10 ** (-0.4 * g2)
            fbp = 10 ** (-0.4 * bp1) + 10 ** (-0.4 * bp2)
            frp = 10 ** (-0.4 * rp1) + 10 ** (-0.4 * rp2)
            beta_bp.extend((1 - (1 - beta_g) * (fbp / fg) / r_obs_bp).tolist())
            beta_g_list.extend((1 - fg / 10 ** (-0.4 * mgt)).tolist())
            beta_rp.extend((1 - (1 - beta_g) * (frp / fg) / r_obs_rp).tolist())

        def qs(a):
            a = np.asarray(a, float)
            a = a[np.isfinite(a)]
            if len(a) == 0:
                return (np.nan, np.nan, np.nan)
            return (float(np.median(a)), float(np.percentile(a, 16)), float(np.percentile(a, 84)))

        bb, bg, br = qs(beta_bp), qs(beta_g_list), qs(beta_rp)
        # the G-band share is the VIMO value (the EEM light-split fixes it to 0);
        # keep bg as a diagnostic of the grid's G band consistency.
        rows.append(dict(
            source_id=q.source_id, rank_right=int(q.rank_right), stay=bool(q.stay),
            beta3_BP=bb[0], beta3_BP_lo=bb[1], beta3_BP_hi=bb[2],
            beta3_G_eem=bg[0], beta3_G_eem_lo=bg[1], beta3_G_eem_hi=bg[2],
            beta3_G_vimo=float(q.beta3_mid),
            beta3_RP=br[0], beta3_RP_lo=br[1], beta3_RP_hi=br[2],
            beta3_BP_minus_RP=bb[0] - br[0],
            beta3_RP_over_BP=(br[0] / bb[0]) if bb[0] > 0 else np.nan,
            beta3_RP_over_G=(br[0] / beta_g) if beta_g > 0 else np.nan,
            beta3_BP_over_G=(bb[0] / beta_g) if beta_g > 0 else np.nan,
            r_obs_bp=r_obs_bp, r_obs_rp=r_obs_rp,
        ))
        print(q.source_id, "BP %.3f G %.3f (vimo %.3f) RP %.3f  RP/B? %.3f" %
              (bb[0], bg[0], q.beta3_mid, br[0], br[0] / bb[0] if bb[0] > 0 else np.nan), flush=True)

    out = pd.DataFrame(rows)
    out.to_csv(TEAM / "the35_colour.csv", index=False)
    print(out[["rank_right", "source_id", "beta3_BP", "beta3_G_eem",
               "beta3_G_vimo", "beta3_RP", "beta3_RP_over_BP", "stay"]].to_string(index=False))


if __name__ == "__main__":
    main()
