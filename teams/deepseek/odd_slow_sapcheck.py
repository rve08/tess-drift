"""68-ds-a: check the S3/S4 candidates with QLP SAP_FLUX instead of KSPSAP_FLUX."""
import sys, glob, pathlib
sys.path.insert(0, r"teams/deepseek")
sys.path.insert(0, r"teams/claude/chat4/qlp_clock")
import numpy as np, pandas as pd
from astropy.io import fits
import odd_slow_lib as L


def load_fluxes(tic, ra, dec):
    out = {"ks": [], "sap": []}
    T = []
    for f in sorted(glob.glob(str(L.LC / str(int(tic)) / "*.fits"))):
        name = pathlib.Path(f).name
        with fits.open(f, memmap=False) as h:
            d = h[1].data; names = d.columns.names
            q = np.asarray(d["QUALITY"]).astype(int)
            t = np.asarray(d["TIME"], float)
            if "qlp" in name.lower():
                sec = L._sector_from_name(name)
                try:
                    from qlp_time import true_time
                    if "CADENCENO" in names:
                        tt = true_time(sec, np.asarray(d["CADENCENO"], float), ra, dec)
                        ok = np.isfinite(tt)
                        if ok.sum() > 0.5 * len(tt): t = tt
                except Exception:
                    pass
                cols = {}
                pc = next((c for c in ("DET_FLUX", "KSPSAP_FLUX", "SAP_FLUX") if c in names), None)
                cols["ks"] = pc
                cols["sap"] = "SAP_FLUX" if "SAP_FLUX" in names else pc
                for key, col in cols.items():
                    if col is None: continue
                    fl = np.asarray(d[col], float)
                    good = (q == 0) & np.isfinite(t) & np.isfinite(fl) & (fl > 0)
                    if good.sum() < 50: continue
                    y = fl[good] / np.median(fl[good]) - 1
                    sg = L.robust_sigma(y)
                    keep = y < max(.05, 8 * sg)
                    out[key].append((t[good][keep], y[keep], np.full(keep.sum(), sec)))
            else:
                cols = {"ks": "PDCSAP_FLUX" if "PDCSAP_FLUX" in names else "SAP_FLUX",
                        "sap": "SAP_FLUX" if "SAP_FLUX" in names else "PDCSAP_FLUX"}
                for key, col in cols.items():
                    if col not in names: continue
                    fl = np.asarray(d[col], float)
                    good = (q == 0) & np.isfinite(t) & np.isfinite(fl) & (fl > 0)
                    if good.sum() < 50: continue
                    y = fl[good] / np.median(fl[good]) - 1
                    sg = L.robust_sigma(y)
                    keep = y < max(.05, 8 * sg)
                    sec = L._sector_from_name(name)
                    out[key].append((t[good][keep], y[keep], np.full(keep.sum(), sec)))
    res = {}
    for key in ("ks", "sap"):
        if not out[key]: res[key] = None; continue
        t = np.concatenate([x[0] for x in out[key]]); y = np.concatenate([x[1] for x in out[key]])
        sec = np.concatenate([x[2] for x in out[key]])
        o = np.argsort(t); res[key] = (t[o], y[o], sec[o])
    return res


def main():
    a = pd.read_csv("teams/deepseek/cache/odd_slow/odd_slow_recheck.csv").set_index("rank_all")
    s = pd.read_csv("teams/deepseek/cache/odd_slow/sample_gaia.csv", low_memory=False).set_index("rank_all")
    for rank in [141, 65, 217, 232, 128, 42, 7, 57]:
        r = a.loc[rank]; sr = s.loc[rank]
        res = load_fluxes(int(r.tic), float(sr.ra), float(sr.dec))
        print("=== rank", rank, "TIC", int(r.tic), "P", round(r.P_slow, 2), "s_phase", r.s_phase)
        for key in ("ks", "sap"):
            if res[key] is None:
                print("  ", key, "none"); continue
            t, y, sec = res[key]
            sd = L.dip_full(t, y, sec, r.P_slow)
            print("  ", key, "n", len(t), "s_z", round(sd["z"], 1), "depth%", round(sd["depth"] * 100, 2),
                  "ncyc", sd["ncyc"], "phase", round(sd["phase"], 4), "width", sd["width"])
            # brightening at .425 if rank65
            if rank == 65:
                ab = L.anchored_box(t, y, r.P_slow, 0.425, sigma=sd["sigma"], sign=-1.0, want_cycles=True)
                print("     bright .425", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in ab.items()})
            # per-cycle fixed-window depths at s_phase, w=2
            pc = L.per_cycle_depths(t, y, r.P_slow, r.s_phase, max(int(r.s_width), 2), sigma=L.robust_sigma(y))
            if len(pc):
                print("     cycle depths:", [(int(c), round(float(dp), 4), int(n)) for c, dp, n in zip(pc.cycle, pc.depth, pc.n)][:12])


if __name__ == "__main__":
    main()
