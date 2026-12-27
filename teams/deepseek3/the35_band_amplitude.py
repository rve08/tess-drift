"""54-ds3-a part 4 (empirical route): fractional eclipse amplitude in BP, G, RP
from the Gaia DR4 epoch photometry, and the implied third-light share
    beta_X = 1 - (1-beta_G) * (amp_X/amp_G),   X = BP, RP
assuming the intrinsic fractional modulation of the pair is achromatic (the
two eclipsing components are of similar temperature, as in a contact binary).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
DEEP = TEAM.parent / "deepseek" / "cache" / "gaia_194"


def fourier_amp(t, flux, ferr, freq, ref, kmax=12):
    ok = np.isfinite(t) & np.isfinite(flux) & np.isfinite(ferr) & (flux > 0) & (ferr > 0)
    t, flux, ferr = t[ok], flux[ok], ferr[ok]
    if len(t) < 20:
        return None
    med = np.median(flux)
    y = flux / med - 1.0
    phi = ((t - ref) * freq) % 1.0
    n = len(t)
    best = None
    for K in range(2, kmax + 1):
        cols = [np.ones(n)]
        for k in range(1, K + 1):
            cols += [np.cos(2 * np.pi * k * phi), np.sin(2 * np.pi * k * phi)]
        X = np.column_stack(cols)
        if X.shape[1] >= n - 5:
            break
        co = np.linalg.lstsq(X, y, rcond=None)[0]
        rss = float(np.sum((y - X @ co) ** 2))
        bic = n * np.log(rss / n) + X.shape[1] * np.log(n)
        if best is None or bic < best[0]:
            best = (bic, K, co)
    if best is None:
        return None
    _, K, co = best
    grid = np.linspace(0, 1, 2001, endpoint=False)
    model = np.full(len(grid), co[0])
    for k in range(1, K + 1):
        model += co[2 * k - 1] * np.cos(2 * np.pi * k * grid) + co[2 * k] * np.sin(2 * np.pi * k * grid)
    # robust amplitude: the model p98-p2 span / 2
    amp = float((np.percentile(model, 98) - np.percentile(model, 2)) / 2)
    # rms of model as a second amplitude measure (not used for beta)
    rms_model = float(np.std(model))
    return dict(n=n, K=K, amp=amp, rms_model=rms_model, med=med)


def main():
    r = pd.read_csv(TEAM / "right_measure_194.csv", dtype={"source_id": str})
    eb = pd.read_csv(TEAM / "cache" / "right_measure_194" / "vari_eclipsing_binary_all.csv",
                     dtype={"source_id": str}).set_index("source_id")
    vet = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    f = r[r.flag1_robust == True].merge(vet[["source_id", "stay"]], on="source_id", how="left")
    rows = []
    for _, q in f.iterrows():
        sid = q.source_id
        d = pd.read_csv(DEEP / "phot" / "raw" / f"{sid}.csv")
        e = eb.loc[sid]
        freq = float(e.frequency)
        ref = float(e.reference_time)
        out = {"source_id": sid, "rank_right": int(q.rank_right), "stay": bool(q.stay),
               "beta3_G": float(q.beta3_mid), "P_in": 1.0 / freq}
        for band, tcol, fcol, ecol in [
            ("g", "g_obs_time", "g_flux", "g_flux_error"),
            ("bp", "bp_obs_time", "bp_flux", "bp_flux_error"),
            ("rp", "rp_obs_time", "rp_flux", "rp_flux_error"),
        ]:
            t = pd.to_numeric(d[tcol], errors="coerce").to_numpy(float)
            fl = pd.to_numeric(d[fcol], errors="coerce").to_numpy(float)
            fe = pd.to_numeric(d[ecol], errors="coerce").to_numpy(float)
            a = fourier_amp(t, fl, fe, freq, ref)
            if a is None:
                out[f"amp_{band}"] = np.nan
                out[f"rms_{band}"] = np.nan
                out[f"K_{band}"] = np.nan
                out[f"n_{band}"] = 0
            else:
                out[f"amp_{band}"] = a["amp"]
                out[f"rms_{band}"] = a["rms_model"]
                out[f"K_{band}"] = a["K"]
                out[f"n_{band}"] = a["n"]
        # noise baseline: median flux error / median flux
        for band, fcol, ecol in [("g", "g_flux", "g_flux_error"),
                                 ("bp", "bp_flux", "bp_flux_error"),
                                 ("rp", "rp_flux", "rp_flux_error")]:
            fl = pd.to_numeric(d[fcol], errors="coerce").to_numpy(float)
            fe = pd.to_numeric(d[ecol], errors="coerce").to_numpy(float)
            ok = np.isfinite(fl) & np.isfinite(fe) & (fl > 0)
            out[f"mederr_{band}"] = float(np.median(fe[ok] / fl[ok])) if ok.any() else np.nan
        rows.append(out)
        print(sid, "amps G %.4f BP %.4f RP %.4f  errs %.4f %.4f %.4f" %
              (out["amp_g"], out["amp_bp"], out["amp_rp"],
               out["mederr_g"], out["mederr_bp"], out["mederr_rp"]), flush=True)
    d = pd.DataFrame(rows)
    # implied third light per band (using amplitude ratios)
    bg = d.beta3_G.to_numpy(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        d["beta3_BP_amp"] = 1 - (1 - bg) * d.amp_bp / d.amp_g
        d["beta3_RP_amp"] = 1 - (1 - bg) * d.amp_rp / d.amp_g
        d["amp_BP_over_G"] = d.amp_bp / d.amp_g
        d["amp_RP_over_G"] = d.amp_rp / d.amp_g
    d.to_csv(TEAM / "the35_band_amplitude.csv", index=False)
    print(d[["rank_right", "source_id", "stay", "amp_g", "amp_bp", "amp_rp",
             "beta3_G", "beta3_BP_amp", "beta3_RP_amp"]].round(4).to_string(index=False))


if __name__ == "__main__":
    main()
