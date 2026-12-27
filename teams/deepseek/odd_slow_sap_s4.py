"""68-ds-a: S4 re-test on a uniform signal (raw SAP_FLUX for every provenance)."""
from __future__ import annotations
import pathlib, sys
import numpy as np, pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd_slow"
sys.path.insert(0, str(TEAM))
from odd_slow_lib import dip_full, robust_sigma  # noqa: E402
from odd_slow_recheck import eclipse_window, per_cycle_full  # noqa: E402
from odd_slow_sapcheck import load_fluxes  # noqa: E402


def main():
    rk = pd.read_csv(OUT / "odd_slow_recheck.csv", low_memory=False)
    sga = pd.read_csv(OUT / "sample_gaia.csv", low_memory=False).drop_duplicates("source_id")
    coords = sga.set_index("source_id")[["ra", "dec"]]
    slow = rk[rk.status == "slow"].copy()
    rows = []
    for i, (_, r) in enumerate(slow.iterrows()):
        tic = int(r.tic)
        ra = float(coords.loc[r.source_id, "ra"]); dec = float(coords.loc[r.source_id, "dec"])
        res = load_fluxes(tic, ra, dec)
        if res["sap"] is None:
            continue
        t, y, sec = res["sap"]
        P = r.P_slow
        sd = dip_full(t, y, sec, P)
        sigma = sd["sigma"]
        ew = eclipse_window(t, y, P, sd["phase"])
        pc = per_cycle_full(t, y, P, ew["center"], ew["width"])
        out = dict(rank_all=int(r.rank_all), tic=tic, P_slow=P,
                   sap_z=sd["z"], sap_depth=sd["depth"], sap_ncyc=int(sd["ncyc"]),
                   sap_phase=sd["phase"], sap_width=int(sd["width"]),
                   W_full_bins=ew["width"], n_cycles_fullcov=len(pc),
                   S4c_old=bool(r.S4c))
        if len(pc) >= 2:
            w = 1.0 / pc.err.values ** 2
            md = float(np.sum(pc.depth.values * w) / np.sum(w))
            chisq = float(np.sum(((pc.depth.values - md) / pc.err.values) ** 2))
            from scipy.stats import chi2 as chi2dist
            pv = float(chi2dist.sf(chisq, len(pc) - 1))
            rng = float((pc.depth.max() - pc.depth.min()) / md) if md > 0 else np.nan
            zexp_i = md * np.sqrt(pc.n.values) / pc.sigma_out.values
            missing = bool(np.any((zexp_i >= 10) & (pc.z.values < 3)))
            good = pc[pc.z >= 5]
            ratio = float(good.depth.max() / max(good.depth.min(), 1e-9)) if len(good) >= 2 else np.nan
            out.update(pc_full_p=pv, pc_full_range=rng, pc_full_missing=missing,
                       pc_full_ratio=ratio,
                       S4c_sap=bool((pv < 0.001 and rng > 0.10) or missing or
                                    (np.isfinite(ratio) and ratio > 2)))
            out["pc_depths"] = ";".join(f"{int(c)}:{dp:.4f}:{int(n)}"
                                        for c, dp, n in zip(pc.cycle, pc.depth, pc.n))
        else:
            out.update(pc_full_p=np.nan, pc_full_range=np.nan, pc_full_missing=False,
                       pc_full_ratio=np.nan, S4c_sap=False)
        rows.append(out)
        if (i + 1) % 25 == 0:
            print(i + 1, "/", len(slow), flush=True)
            pd.DataFrame(rows).to_csv(OUT / "odd_slow_sap_s4.csv", index=False)
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "odd_slow_sap_s4.csv", index=False)
    print("S4c_sap", int(out.S4c_sap.fillna(False).sum()), "of", len(out))
    print("old S4c", int(out.S4c_old.sum()))
    print(out[out.S4c_sap.fillna(False)][
        ["rank_all", "tic", "P_slow", "sap_depth", "n_cycles_fullcov", "pc_full_p",
         "pc_full_range", "pc_full_missing", "pc_full_ratio"]].to_string())


if __name__ == "__main__":
    main()
