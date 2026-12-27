"""Build the nine-row clock_nine.csv summary from all intermediate tables."""
import numpy as np
import pandas as pd

base = "teams/deepseek/"
mod = pd.read_csv(base + "clock_nine_models.csv").set_index("tic")
fake = pd.read_csv(base + "clock_nine_fakes_summary.csv").set_index("tic")
var = pd.read_csv(base + "clock_nine_variants.csv").set_index("tic")
prof = pd.read_csv(base + "clock_nine_profile.csv")
res = pd.read_csv(base + "clock_nine_residuals.csv").set_index("tic")
off = pd.read_csv(base + "clock_nine_band_offsets.csv").set_index("tic")

rows = []
for tic in mod.index:
    m = mod.loc[tic]
    p = prof[prof.tic == tic].sort_values("P")
    P = p.P.values
    dc = p.dchi2.values
    # local minima
    idx = [i for i in range(len(dc)) if (i == 0 or dc[i] <= dc[i - 1]) and (i == len(dc) - 1 or dc[i] <= dc[i + 1])]
    idx = sorted(idx, key=lambda i: dc[i])
    bestP = float(m.P_out)
    # candidate "other lap": lowest local minimum outside 0.8-1.25 of best
    other = [(P[i], dc[i]) for i in idx if P[i] < 0.8 * bestP or P[i] > 1.25 * bestP]
    otherP, otherdc = (other[0] if other else (np.nan, np.nan))
    lowlaps = ";".join(f"{P[i]:.0f}:{dc[i]:.1f}" for i in idx[:6])
    row = dict(
        tic=int(tic),
        P_in_d=float(pd.read_csv(base + "cache/clock_nine/targets_input.csv").set_index("tic").loc[tic, "P_in"]),
        n_oc_points=int(m.n), n_asassn_blocks=int(m.n_asassn), n_tess_sectors=int(m.n_tess),
        chi2_line=float(m.chi2_line), chi2_parabola=float(m.chi2_par), chi2_orbit=float(m.chi2_orb),
        dchi2_orbit_parabola=float(m.dchi2_orbit_par),
        dBIC_orbit_parabola=float(m.dBIC_orbit_par),
        chi2red_orbit=float(m.chi2red_orb),
        P_out_d=bestP, P_out_err_d=float(m.P_out_err),
        stretch_e=float(m.e), stretch_e_err=float(m.e_err),
        K_s=float(m.K_s), semi_range_s=float(m.semi_range_s), omega_deg=float(m.omega_deg),
        date_peri_btjd=float(m.t_peri_near), date_maxdelay_btjd=float(m.t_maxdelay_near),
        other_lap_P=float(otherP), other_lap_dchi2=float(otherdc),
        top_local_minima_P_dchi2=lowlaps,
        p_fake_500=float(fake.loc[tic, "p_ge"]), n_fake_ge_500=int(fake.loc[tic, "n_ge"]),
        n_fake=500, fake_dchi2_median=float(fake.loc[tic, "fake_dchi2_median"]),
        fake_dchi2_p95=float(fake.loc[tic, "fake_dchi2_p95"]),
        fake_dchi2_max=float(fake.loc[tic, "fake_dchi2_max"]),
        no_offset_dchi2_orbit_parabola=float(var.loc[tic, "dchi2_orbit_par_nooff"]),
        no_offset_P_out=float(var.loc[tic, "P_nooff"]), no_offset_stretch_e=float(var.loc[tic, "e_nooff"]),
        band_offset_s=float(off.loc[tic, "offset_s"]),
        band_offset_err_s=float(off.loc[tic, "offset_err_s"]),
        notes=""
    )
    rows.append(row)
out = pd.DataFrame(rows).sort_values("tic").reset_index(drop=True)
out.to_csv(base + "clock_nine.csv", index=False)
print(out.to_string())
print("WROTE", base + "clock_nine.csv")
