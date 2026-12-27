"""54-ds3-a part 5: is there GALEX ultraviolet light in excess of what the pair
can give?

Uses the SVO filter curves for GALEX NUV and Gaia G to predict the NUV-G colour
of a blackbody at the Gaia/colour temperature of the pair:
    m_X(AB) = -2.5 log10( <Bnu(T)>_filter ) + const,   <Bnu> = int Bnu T dnu/nu / int T dnu/nu
and compares it with the observed GALEX NUV (AB) minus Gaia G (turned into AB
with the standard +0.0987 mag correction).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "the35"
CACHE.mkdir(parents=True, exist_ok=True)
H = 6.62607015e-27   # erg s
C_LIGHT = 2.99792458e10  # cm/s
KB = 1.380649e-16
G_AB_MINUS_G = 0.0987  # approximate Gaia G -> AB correction (documented approx.)


def get_filter(idname, fname):
    p = CACHE / fname
    if not p.exists():
        r = requests.get("http://svo2.cab.inta-csic.es/theory/fps/getdata.php?format=ascii&id=" + idname,
                         timeout=60)
        r.raise_for_status()
        p.write_text(r.text, encoding="utf-8")
    a = np.loadtxt(p)
    return a[:, 0], a[:, 1]  # wavelength Angstrom, transmission


def mean_bnu(T, wl, tr):
    nu = C_LIGHT / (wl * 1e-8)  # Hz
    x = H * nu / (KB * T)
    b = 2 * H * nu ** 3 / C_LIGHT ** 2 / np.expm1(x)
    w = tr / nu
    return float(np.trapezoid(b * w, nu) / np.trapezoid(w, nu))


def bb_colour(T, nu_nuv, tr_nuv, nu_g, tr_g):
    bnu = mean_bnu(T, nu_nuv, tr_nuv)
    bg = mean_bnu(T, nu_g, tr_g)
    return -2.5 * np.log10(bnu / bg)


def main():
    wl_n, tr_n = get_filter("GALEX/GALEX.NUV", "svo_GALEX_NUV.txt")
    wl_g, tr_g = get_filter("GAIA/GAIA3.G", "svo_GAIA3_G.txt")
    gal = pd.read_csv(TEAM / "the35_galex.csv", dtype={"source_id": str})
    r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str})
    v = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    f = r[r.flag1_robust == True].merge(v[["source_id", "stay"]], on="source_id", how="left")
    gmap = gal.set_index("source_id")
    rows = []
    for _, q in f.iterrows():
        sid = q.source_id
        out = dict(source_id=sid, rank_right=int(q.rank_right), stay=bool(q.stay),
                   G=float(q.G) if "G" in q else np.nan,
                   Teff_gaia=float(q.Teff_gaia), Teff_col=float(q.Teff_col))
        if sid in gmap.index:
            g = gmap.loc[sid]
            out["nuv_mag"] = float(g.nuv_mag)
            out["nuv_err"] = float(g.nuv_magerr)
            out["nuv_artifact"] = float(g.nuv_artifact)
            out["fuv_mag"] = float(g.fuv_mag)
            out["fuv_err"] = float(g.fuv_magerr)
            out["fuv_artifact"] = float(g.fuv_artifact)
            out["galex_sep"] = float(g.sep_arcsec)
            out["nuv_detected"] = bool(np.isfinite(g.nuv_mag) and g.nuv_mag > 0 and g.nuv_mag < 90)
        else:
            out.update(nuv_mag=np.nan, nuv_err=np.nan, fuv_mag=np.nan,
                       nuv_detected=False, galex_sep=np.nan)
        if out.get("nuv_detected"):
            g_ab = out["G"] + G_AB_MINUS_G
            obs_colour = out["nuv_mag"] - g_ab
            preds = [bb_colour(T, wl_n, tr_n, wl_g, tr_g)
                     for T in (out["Teff_gaia"], out["Teff_col"]) if np.isfinite(T)]
            out["obs_NUV_minus_G"] = obs_colour
            out["pred_NUV_minus_G_gaia"] = bb_colour(out["Teff_gaia"], wl_n, tr_n, wl_g, tr_g) if np.isfinite(out["Teff_gaia"]) else np.nan
            out["pred_NUV_minus_G_col"] = bb_colour(out["Teff_col"], wl_n, tr_n, wl_g, tr_g) if np.isfinite(out["Teff_col"]) else np.nan
            out["uv_excess_vs_gaia"] = out["pred_NUV_minus_G_gaia"] - obs_colour
            out["uv_excess_vs_col"] = out["pred_NUV_minus_G_col"] - obs_colour
        rows.append(out)
    d = pd.DataFrame(rows)
    d.to_csv(TEAM / "the35_uv.csv", index=False)
    print(d[["rank_right", "source_id", "stay", "G", "Teff_gaia", "nuv_mag",
             "obs_NUV_minus_G", "pred_NUV_minus_G_gaia",
             "uv_excess_vs_gaia", "uv_excess_vs_col", "nuv_artifact"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
