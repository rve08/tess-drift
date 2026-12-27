"""54-ds3-b: the same right measure for claude2's 19 second-witness stars.

Applies the absolute-magnitude main-sequence comparison of 51-ds3-a to the
third-star and pair masses/light shares in second_witness_weights.csv.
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
            try:
                rows.append(dict(Msun=float(t[30]), MG=float(t[13]),
                                 BpRp=float(t[11]), GRp=float(t[12])))
            except Exception:
                pass
    d = pd.DataFrame(rows).dropna(subset=["Msun", "MG"]).sort_values("Msun")
    return d.drop_duplicates("Msun").reset_index(drop=True)


def main():
    e = load_eem()
    mass = e.Msun.to_numpy(float)
    mg = e.MG.to_numpy(float)
    o = np.argsort(mg)
    mg_sorted, mass_sorted = mg[o], mass[o]

    def mg_from_mass(m):
        m = np.asarray(m, float)
        out = np.full(m.shape, np.nan)
        ok = np.isfinite(m) & (m >= mass.min()) & (m <= mass.max())
        out[ok] = np.interp(m[ok], mass, mg)
        return out

    def mass_from_mg(mgv):
        mgv = np.asarray(mgv, float)
        out = np.full(mgv.shape, np.nan)
        ok = np.isfinite(mgv) & (mgv >= mg_sorted.min()) & (mgv <= mg_sorted.max())
        out[ok] = np.interp(mgv[ok], mg_sorted, mass_sorted)
        return out

    w = pd.read_csv(TEAM.parent / "claude" / "chat2" / "data" / "second_witness_weights.csv")
    nh = pd.read_csv(TEAM.parent / "claude" / "chat2" / "data" / "next_hidden.csv")
    nh2 = pd.read_csv(TEAM.parent / "claude" / "chat2" / "data" / "next_hidden_2.csv")
    gaia = pd.read_csv(TEAM / "weigh_hidden_gaia.csv", dtype={"source_id": str})

    link = {}
    for d in (nh, nh2):
        dd = d[d.tic.notna()]
        for t, g, G in zip(dd.tic, dd.gaia_dr4, dd.G):
            link[int(t)] = (str(int(g)), float(G))
    out = w.copy()
    out["gaia_dr4"] = [link[int(t)][0] for t in out.tic]
    out["G_app"] = [link[int(t)][1] for t in out.tic]
    out = out.merge(gaia, left_on="gaia_dr4", right_on="source_id", how="left",
                    suffixes=("", "_gaia"))
    out["plx_c"] = out.parallax + out.tentative_parallax_bias
    out["d_pc"] = 1000.0 / out.plx_c
    out["M_Gtot"] = out.phot_g_mean_mag - out.ag - 5 * np.log10(out.d_pc / 10.0)
    out["sig_G"] = 1.0857 * out.phot_g_mean_flux_error / out.phot_g_mean_flux
    out["sig_MG"] = np.sqrt(out.sig_G ** 2
                            + (1.0857 * out.parallax_error / out.plx_c) ** 2
                            + 0.30 ** 2)
    # --- third star: dim1 = M_G3 - EEM_MG(third_suns), positive = too dim
    out["M_G3"] = out.M_Gtot - 2.5 * np.log10(out.third_light)
    out["EEM_third"] = mg_from_mass(out.third_suns)
    out["dim1"] = out.M_G3 - out.EEM_third
    out["EEM_third_two"] = mg_from_mass(out.third_suns / 2) - 2.5 * np.log10(2.0)
    out["dim2"] = out.M_G3 - out.EEM_third_two
    # conservative bounds: brightest total, faintest third light, smallest mass
    # -> largest dim1 (most "too dim"); and the reverse
    out["dim1_max"] = ((out.M_Gtot + out.sig_MG) - 2.5 * np.log10(out.third_light_lo)
                       - mg_from_mass(out.third_suns_hi))
    out["dim1_min"] = ((out.M_Gtot - out.sig_MG) - 2.5 * np.log10(out.third_light_hi)
                       - mg_from_mass(out.third_suns_lo))
    # +-20% mass variation on the predicted normal star (claude2's warning)
    out["dim1_20low"] = out.M_G3 - np.maximum(mg_from_mass(out.third_suns * 0.8),
                                              mg_from_mass(out.third_suns * 1.2))
    out["dim1_20high"] = out.M_G3 - np.minimum(mg_from_mass(out.third_suns * 0.8),
                                               mg_from_mass(out.third_suns * 1.2))
    out["M3_needed_for_light"] = mass_from_mg(out.M_G3)
    # --- pair: pair_too_dim = M_Gpair - EEM_MG(pair_suns) (fainter than one star)
    out["M_Gpair"] = out.M_Gtot - 2.5 * np.log10(1.0 - out.third_light)
    out["EEM_pair_bright"] = mg_from_mass(out.pair_suns)
    out["EEM_pair_faint"] = mg_from_mass(out.pair_suns / 2) - 2.5 * np.log10(2.0)
    out["pair_too_dim"] = out.M_Gpair - out.EEM_pair_faint
    out["pair_too_bright"] = out.EEM_pair_bright - out.M_Gpair
    # conservative bounds: max "too dim" uses faint total, small third light and
    # the faintest normal pair at the low pair mass; max "too bright" the reverse
    out["pair_excess_dim_max"] = ((out.M_Gtot + out.sig_MG)
                                  - 2.5 * np.log10(1.0 - out.third_light_lo)
                                  - mg_from_mass(out.pair_suns_lo / 2) + 2.5 * np.log10(2.0))
    out["pair_excess_bright_max"] = (mg_from_mass(out.pair_suns_hi)
                                     - ((out.M_Gtot - out.sig_MG)
                                        - 2.5 * np.log10(1.0 - out.third_light_hi)))
    out["Mpair_needed_for_light"] = mass_from_mg(out.M_Gpair)

    def verdict(q):
        v3 = "?"
        if q.dim1_min > 0.5:
            v3 = "THIRD TOO DIM"
        elif q.dim1_max < -0.5:
            v3 = "THIRD TOO BRIGHT"
        elif abs(q.dim1) <= 0.5:
            v3 = "NORMAL"
        else:
            v3 = "OPEN"
        # two-star reading: dim2 near 0 means the two-star (M3/2 each) prediction fits
        if v3 == "THIRD TOO DIM":
            if abs(q.dim2) < abs(q.dim1) and abs(q.dim2) <= 0.5:
                v3 += " (TWO-STAR FIT?)"
        vp = "?"
        if q.pair_excess_dim_max > 0.5:
            vp = "PAIR TOO DIM"
        elif q.pair_excess_bright_max > 0.5:
            vp = "PAIR TOO BRIGHT"
        elif q.pair_too_dim <= 0.5 and q.pair_too_bright <= 0.5:
            vp = "PAIR NORMAL"
        else:
            vp = "PAIR OPEN"
        return v3, vp

    vv = out.apply(verdict, axis=1, result_type="expand")
    out["third_verdict"] = vv[0]
    out["pair_verdict"] = vv[1]
    out.to_csv(TEAM / "weigh_hidden_stars.csv", index=False)
    pd.set_option("display.width", 350); pd.set_option("display.max_columns", 80)
    pd.set_option("display.max_rows", 60)
    print(out[["tic", "G_app", "plx_c", "M_Gtot", "sig_MG", "third_suns", "third_light",
               "M_G3", "dim1", "dim1_min", "dim1_max", "dim2", "M3_needed_for_light",
               "pair_suns", "M_Gpair", "pair_too_dim", "pair_too_bright",
               "pair_excess_dim_max", "pair_excess_bright_max",
               "size_misfit", "blend_misfit", "third_verdict", "pair_verdict"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
