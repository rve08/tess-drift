"""Side-by-side clock (deepseek) vs Gaia speed (deepseek2) comparison.

Written/saved before opening claude2's slide_search.md.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
import clock_nine_lib as L
import clock_nine_orbit as O

TICS = [63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980, 39718089]


def main():
    clk = pd.read_csv(L.TEAM / "clock_nine.csv").set_index("tic")
    spd = pd.read_csv(L.TEAM.parent / "deepseek2" / "speeds_nine.csv").set_index("tic")
    oc = pd.read_csv(L.TEAM / "clock_nine_oc.csv")
    prof = pd.read_csv(L.TEAM / "clock_nine_profile.csv")
    rows = []
    for tic in TICS:
        g = oc[oc.tic == tic].sort_values("t_centre").reset_index(drop=True)
        t = g.t_centre.values.astype(float)
        y = g.delay_s.values.astype(float)
        sig = g.delay_err_s.values.astype(float)
        ist = (g.instrument.values == "TESS").astype(float)
        c = clk.loc[tic]; s = spd.loc[tic]
        tmean = t.mean()
        P, e, phi = float(c.P_out_d), float(c.stretch_e), float(c.phi0) if "phi0" in c else np.nan
        # models.csv holds phi0; clock_nine.csv does not - reload from models for phi0
        md = pd.read_csv(L.TEAM / "clock_nine_models.csv").set_index("tic").loc[tic]
        P, e, phi = float(md.P_out), float(md.e), float(md.phi0)
        chi2, co = O.orbit_chi2_fixed(t, y, sig, ist, P, e, phi)
        C, D = co[-2], co[-1]
        # dense grid over the overlap of the two series
        # DeepSeek2's t_first is days since J2010; their BTJD reference is tref_btjd
        tg = np.linspace(max(float(s.tref_btjd), float(t.min())),
                         min(float(s.tref_btjd) + float(s.span_d), float(t.max())), 2000)
        # clock light-time Keplerian part derivative -> predicted speed of the timed pair (km/s)
        def delay(times):
            M = 2 * np.pi * (times - tmean) / P + phi
            E = O.kepler_E(M, e)
            return C * (np.cos(E) - e) + D * np.sqrt(1 - e * e) * np.sin(E)
        dt = 0.25
        vclk = (delay(tg + dt) - delay(tg - dt)) / (2 * dt) / 86400.0 * 299792.458
        # DeepSeek2 velocity model v = gamma + A*C + B*S, M=2pi((t-tref)/P - p0)
        P2, e2, p02 = float(s.P), float(s.e), float(s.p0)
        M2 = 2 * np.pi * ((tg - float(s.tref_btjd)) / P2 - p02)
        E2 = O.kepler_E(M2, e2)
        den = 1 - e2 * np.cos(E2)
        vspd = float(s.A) * np.cos(E2) / den + float(s.B) * np.sin(E2) / den
        r = float(np.corrcoef(vclk - vclk.mean(), vspd - vspd.mean())[0, 1])
        # amplitude comparison: semi-amplitudes of derivative prediction vs speed K (approx)
        Tperi_c = float(md.t_peri_near)
        Tperi_s = float(s.date_peri_btjd)
        dT = Tperi_c - Tperi_s
        # centre the phase difference in [-0.5,0.5] using a mean P
        Pm = 0.5 * (P + P2)
        dphi = ((dT / Pm + 0.5) % 1.0) - 0.5
        # clock profile near the speed lap
        pp = prof[prof.tic == tic].sort_values("P")
        near = pp[(pp.P > P2 * 0.97) & (pp.P < P2 * 1.03)]
        # nearest profile point to speed P
        if len(near):
            nearmin = float(near.dchi2.min()); nearP = float(near.loc[near.dchi2.idxmin(), "P"])
        else:
            j = int(np.argmin(abs(pp.P - P2)))
            nearmin = float(pp.dchi2.iloc[j]); nearP = float(pp.P.iloc[j])
        # profile value at best refined P's closest grid
        jb = int(np.argmin(abs(pp.P - P)))
        bestgrid = float(pp.dchi2.iloc[jb])
        rows.append(dict(
            tic=tic,
            P_clk=float(P), P_clk_err=float(md.P_out_err), P_spd=float(P2),
            P_diff=float(P2 - P), P_diff_over_clk_err=float((P2 - P) / md.P_out_err),
            e_clk=float(e), e_clk_err=float(md.e_err), e_spd=float(e2),
            e_diff=float(e2 - e), e_diff_over_clk_err=float((e2 - e) / md.e_err),
            Tperi_clk=float(Tperi_c), Tperi_spd=float(Tperi_s),
            Tperi_diff_d=float(dT), Tperi_phase_diff=float(dphi),
            sign_corr_clock_vs_speed=float(r),
            clock_profile_near_speedP=float(nearmin), clock_profile_near_P=nearP,
            clock_profile_at_bestP=float(bestgrid),
            speed_chi2_par=float(s.chi2_par), speed_chi2_orbit=float(s.chi2_orbit),
            speed_dchi2_par=float(s.dchi2_par),
            speed_K_kms=float(s.K_kms), speed_swing_pp=float(s.swing_pp_kms),
        ))
        print(tic, "Pclk", round(P, 1), "Pspd", round(P2, 1), f"({(P2-P)/md.P_out_err:+.1f} sig)",
              "eclk", round(e, 3), "espd", round(e2, 3), f"({(e2-e)/md.e_err:+.1f} sig)",
              "dTphase", round(dphi, 3), "signr", round(r, 2),
              "nearSpdP dchi2", round(nearmin, 1), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(L.TEAM / "clock_nine_compare_table.csv", index=False)
    print("WROTE clock_nine_compare_table.csv")


if __name__ == "__main__":
    main()
