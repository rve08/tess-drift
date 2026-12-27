"""Gaia DR4 epoch-photometry eclipse depths (G, BP, RP) and RV statistics
for the 89 long-eclipse stars (job 30-ds3-b).

The eclipse phase is found empirically in the G-band points folded on the
lap; the depth at that phase is then measured in BP and RP (blue vs red).
"""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
GAIA = TEAM / "cache" / "odd" / "gaia"

WEIGHED = {
    "394277090", "357031563", "287996698", "283270571", "196433833",
    "143149326", "9825807", "283027405", "107947020", "100527598", "400590337",
}


def cdist(ph, c):
    return np.abs(((ph - c + 0.5) % 1.0) - 0.5)


def depth_at(t, f, P, center, w):
    ph = ((t - center) / P) % 1.0
    d = cdist(ph, 0.0)
    inn = d < w
    out = d > 2 * w
    if inn.sum() < 2 or out.sum() < 5:
        return np.nan, np.nan, int(inn.sum()), int(out.sum())
    base = np.median(f[out])
    depth = 1.0 - np.median(f[inn]) / base
    sc = 1.4826 * np.median(np.abs(f[out] - base))
    err = sc * np.sqrt(1.0 / inn.sum() + 1.0 / out.sum()) / base
    return float(depth), float(err), int(inn.sum()), int(out.sum())


def find_phase(t, f, P, w):
    """Scan phase for the strongest dip of half-width w (in phase)."""
    ph = (t / P) % 1.0
    best = (0.0, 0.5, 0.0, 0)  # snr, center, depth, nin
    for c in np.linspace(0, 1, 240, endpoint=False):
        d = cdist(ph, c)
        inn = d < w
        out = d > 2 * w
        if inn.sum() < 2 or out.sum() < 5:
            continue
        base = np.median(f[out])
        sc = 1.4826 * np.median(np.abs(f[out] - base))
        if sc <= 0:
            continue
        dep = 1.0 - np.median(f[inn]) / base
        snr = dep / (sc / base * np.sqrt(1 / inn.sum() + 1 / out.sum()))
        if snr > best[0]:
            best = (float(snr), float(c), float(dep), int(inn.sum()))
    return best


def main():
    L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                    dtype={"gaia_dr4": str, "tic": str})
    L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
    sub = L[~L["tic_s"].isin(WEIGHED)].reset_index(drop=True)
    T = pd.read_csv(TEAM / "odd_tess_stars.csv", dtype={"tic": str})
    Tmap = T.set_index("tic")
    rows = []
    for _, r in sub.iterrows():
        sid = str(r["gaia_dr4"])
        tic = r["tic_s"]
        P = float(r["lap_d"])
        tt = Tmap.loc[tic] if tic in Tmap.index else None
        T14 = np.nan
        if tt is not None and pd.notna(tt.get("tess_T14", np.nan)):
            T14 = float(tt["tess_T14"])
        elif pd.notna(r["length_d"]):
            T14 = max(float(r["length_d"]), 0.05)
        else:
            T14 = 0.3
        w = float(np.clip(0.5 * T14 / P, 0.004, 0.12))
        try:
            p = pd.read_csv(GAIA / f"{sid}_PHOT.csv")
        except Exception:
            p = pd.DataFrame()
        out = dict(tic=tic, gaia_dr4=sid, n_phot=len(p), width_phase=w, T14_assumed=T14)
        if len(p) > 5 and p["g_flux"].notna().sum() >= 6:
            g = p[p.g_flux.notna() & (p.g_flux > 0)].copy()
            tg = g.g_obs_time.to_numpy(float) - 1802.5
            fg = g.g_flux.to_numpy(float) / np.median(g.g_flux.to_numpy(float))
            snr, c, dep, nin = find_phase(tg, fg, P, w)
            out.update(g_phase=c, g_depth_scan=dep, g_scan_snr=snr, g_nin=nin)
            # measure each band at the G phase
            for band in ["g", "bp", "rp"]:
                d = p[p[f"{band}_flux"].notna() & (p[f"{band}_flux"] > 0)]
                if len(d) < 4:
                    out[f"{band}_depth"] = np.nan
                    out[f"{band}_err"] = np.nan
                    out[f"{band}_nin"] = 0
                    continue
                tb = d[f"{band}_obs_time"].to_numpy(float) - 1802.5
                fb = d[f"{band}_flux"].to_numpy(float) / np.median(d[f"{band}_flux"].to_numpy(float))
                dd, ee, ni, no = depth_at(tb, fb, P, c * P, w)
                out[f"{band}_depth"] = dd
                out[f"{band}_err"] = ee
                out[f"{band}_nin"] = ni
            # colour ratio
            if np.isfinite(out.get("bp_depth", np.nan)) and np.isfinite(out.get("rp_depth", np.nan)) and out.get("rp_depth", 0) > 0:
                out["bp_over_rp"] = out["bp_depth"] / out["rp_depth"]
            else:
                out["bp_over_rp"] = np.nan
            # G outliers outside eclipse (extra dip candidates)
            ph = ((tg - c * P) / P) % 1.0
            outside = cdist(ph, 0.0) > 2 * w
            base = np.median(fg[outside])
            sc = 1.4826 * np.median(np.abs(fg[outside] - base))
            low = outside & (fg < base - 4 * max(sc, 1e-4)) & (fg < base - 0.02)
            out["g_low_outliers"] = int(low.sum())
            if low.any():
                # minimum phase and depth
                k = np.argmin(fg * (~low) + 1e9 * low)
                out["g_low_min_phase"] = float(ph[k])
                out["g_low_min_depth"] = float(1 - fg[k] / base)
            else:
                out["g_low_min_phase"] = np.nan
                out["g_low_min_depth"] = np.nan
        else:
            out.update(g_phase=np.nan, g_depth_scan=np.nan, g_scan_snr=np.nan, g_nin=0,
                       g_depth=np.nan, bp_depth=np.nan, rp_depth=np.nan, bp_over_rp=np.nan,
                       g_low_outliers=0)
        # RV statistics
        try:
            rv = pd.read_csv(GAIA / f"{sid}_RV.csv")
            rv = rv[rv["rv_validity_flag"].astype(str).str.lower() == "true"]
            rv = rv[np.isfinite(rv["radial_velocity"]) & (rv["radial_velocity_error"] > 0)]
        except Exception:
            rv = pd.DataFrame()
        out["n_rv"] = len(rv)
        if len(rv):
            out["rv_median_err"] = float(rv["radial_velocity_error"].median())
            out["rv_std"] = float(rv["radial_velocity"].std())
            out["rv_ptp"] = float(rv["radial_velocity"].max() - rv["radial_velocity"].min())
            out["rv_median"] = float(rv["radial_velocity"].median())
            # weighted scatter about median
            ww = 1 / rv["radial_velocity_error"].to_numpy(float) ** 2
            mean = np.average(rv["radial_velocity"], weights=ww)
            out["rv_wrms"] = float(np.sqrt(np.average((rv["radial_velocity"] - mean) ** 2, weights=ww)))
        else:
            out.update(rv_median_err=np.nan, rv_std=np.nan, rv_ptp=np.nan, rv_median=np.nan, rv_wrms=np.nan)
        rows.append(out)
    G = pd.DataFrame(rows)
    G.to_csv(TEAM / "odd_gaia_summary.csv", index=False)
    print("phot stars", len(G), "with G dip", int(G.g_scan_snr.notna().sum()),
          "with BP & RP", int((G.bp_depth.notna() & G.rp_depth.notna()).sum()), flush=True)
    print("colours extremes:")
    print(G.sort_values("bp_over_rp").head(8)[["tic", "g_depth", "bp_depth", "rp_depth", "bp_over_rp", "g_scan_snr"]].round(3).to_string(index=False))
    print(G.sort_values("bp_over_rp", ascending=False).head(8)[["tic", "g_depth", "bp_depth", "rp_depth", "bp_over_rp", "g_scan_snr"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
