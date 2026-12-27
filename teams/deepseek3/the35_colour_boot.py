"""Bootstrap uncertainty on the band-amplitude third-light shares for the
stayers (the amplitude route of the_35.md section 4).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
DEEP = TEAM.parent / "deepseek" / "cache" / "gaia_194"
RNG = np.random.default_rng(51226)


def fit_amp(t, flux, ferr, freq, ref, K):
    ok = np.isfinite(t) & np.isfinite(flux) & np.isfinite(ferr) & (flux > 0) & (ferr > 0)
    t, flux = t[ok], flux[ok]
    if len(t) < 20:
        return np.nan
    med = np.median(flux)
    y = flux / med - 1.0
    phi = ((t - ref) * freq) % 1.0
    cols = [np.ones(len(t))]
    for k in range(1, K + 1):
        cols += [np.cos(2 * np.pi * k * phi), np.sin(2 * np.pi * k * phi)]
    X = np.column_stack(cols)
    co = np.linalg.lstsq(X, y, rcond=None)[0]
    grid = np.linspace(0, 1, 501, endpoint=False)
    model = np.full(len(grid), co[0])
    for k in range(1, K + 1):
        model += co[2 * k - 1] * np.cos(2 * np.pi * k * grid) + co[2 * k] * np.sin(2 * np.pi * k * grid)
    return float((np.percentile(model, 98) - np.percentile(model, 2)) / 2)


def main():
    amp = pd.read_csv(TEAM / "the35_band_amplitude.csv", dtype={"source_id": str})
    eb = pd.read_csv(TEAM / "cache" / "right_measure_194" / "vari_eclipsing_binary_all.csv",
                     dtype={"source_id": str}).set_index("source_id")
    stay = amp[amp.stay == True]
    rows = []
    for _, q in stay.iterrows():
        sid = q.source_id
        d = pd.read_csv(DEEP / "phot" / "raw" / f"{sid}.csv")
        e = eb.loc[sid]
        freq, ref = float(e.frequency), float(e.reference_time)
        n = len(d)
        draws = {}
        for band, tc, fc in [("g", "g_obs_time", "g_flux"),
                             ("bp", "bp_obs_time", "bp_flux"),
                             ("rp", "rp_obs_time", "rp_flux")]:
            t = pd.to_numeric(d[tc], errors="coerce").to_numpy(float)
            f = pd.to_numeric(d[fc], errors="coerce").to_numpy(float)
            K = int(q[f"K_{band}"])
            vals = []
            for _ in range(200):
                idx = RNG.integers(0, n, n)
                # mask: only use valid flux (same mask for all bands is not
                # needed for the bootstrap; each band uses its own valid rows)
                ok = np.isfinite(t[idx]) & np.isfinite(f[idx]) & (f[idx] > 0)
                tt, ff = t[idx][ok], f[idx][ok]
                if len(tt) < 20:
                    vals.append(np.nan); continue
                vals.append(fit_amp(tt, ff, np.ones(len(tt)), freq, ref, K))
            draws[band] = np.asarray(vals, float)
        bg = float(q.beta3_G)
        bb = 1 - (1 - bg) * draws["bp"] / draws["g"]
        br = 1 - (1 - bg) * draws["rp"] / draws["g"]
        rows.append(dict(source_id=sid, rank_right=int(q.rank_right),
                         beta3_BP_boot_mean=float(np.nanmean(bb)),
                         beta3_BP_boot_sd=float(np.nanstd(bb)),
                         beta3_RP_boot_mean=float(np.nanmean(br)),
                         beta3_RP_boot_sd=float(np.nanstd(br)),
                         beta3_RP_minus_BP_mean=float(np.nanmean(br - bb)),
                         beta3_RP_minus_BP_sd=float(np.nanstd(br - bb)),
                         frac_boot_positive=float(np.nanmean(br > bb))))
        print(sid, rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(TEAM / "the35_colour_boot.csv", index=False)


if __name__ == "__main__":
    main()
