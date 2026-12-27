"""Exploration of ASAS-SN light curves folded with TESS ephemeris."""
import sys, pathlib
import numpy as np
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kt_lib import load_asassn
ROOT = pathlib.Path("teams/deepseek2/cache/kill_two_tippers")

EPH = {
    "349202681": dict(P=9.0407883, T0=2235.51127, sep=0.44),   # secondary ~ T0+0.44*P (will refine)
    "453535118": dict(P=3.47624, T0=3072.03181, sep=-0.5),
}

def season_split(d, gap=60.0):
    t = np.sort(d.btjd.to_numpy())
    breaks = np.where(np.diff(t) > gap)[0]
    bounds = np.r_[t[0], t[breaks], t[-1]]
    # assign each row to a season via searchsorted on break starts
    starts = np.r_[t[0], t[breaks + 1]]
    sid = np.searchsorted(starts, d.btjd.to_numpy(), side="right") - 1
    return sid

for tic in ["349202681", "453535118"]:
    e = EPH[tic]
    P, T0, sep = e["P"], e["T0"], e["sep"]
    d = load_asassn(tic, quality0=True)
    print("\n########", tic, "P", P, "T0", T0, "n", len(d))
    d["phase_p"] = ((d.btjd - T0) / P + 0.5) % 1.0 - 0.5
    d["phase_s"] = ((d.btjd - (T0 + sep * P)) / P + 0.5) % 1.0 - 0.5
    for band in ["V", "g"]:
        x = d[d.band == band].copy().sort_values("btjd").reset_index(drop=True)
        x["sid"] = season_split(x)
        print("=== band", band, "n", len(x), "range", x.btjd.min(), x.btjd.max(), "seasons", x.sid.nunique())
        # seasonal baseline: out-of-eclipse points |phase_p|>0.06 and |phase_s|>0.06
        oot = (np.abs(x.phase_p) > 0.06) & (np.abs(x.phase_s) > 0.06)
        base = x[oot].groupby("sid").mag.median()
        x["m0"] = x.sid.map(base)
        x["y"] = 10 ** (-0.4 * (x.mag - x.m0))
        # combined profiles
        for tag, ph, half in [("P", "phase_p", 5.0 if tic == "349202681" else 2.5), ("S", "phase_s", 6.0 if tic == "349202681" else 2.5)]:
            hrs = x[ph].to_numpy() * P * 24
            m = np.abs(hrs) < half
            edges = np.linspace(-half, half, 25)
            idx = np.digitize(hrs[m], edges) - 1
            prof = []
            for j in range(len(edges) - 1):
                q = idx == j
                prof.append((1 - np.mean(x.y.to_numpy()[m][q])) * 100 if q.sum() > 0 else np.nan)
            s = " ".join("  .   " if not np.isfinite(v) else "%5.2f" % v for v in prof)
            print("  %s profile |%s|" % (tag, s))
            cnts = [int((idx == j).sum()) for j in range(len(edges) - 1)]
            print("    counts   ", cnts)
        # per-season depths: mean flux deficit inside primary and secondary windows based on TESS half width (phase)
        wp = (0.017 if tic == "349202681" else 0.0174)   # HWHM in phase approx from TESS
        def seas_depth(sub, phasecol):
            ph = sub[phasecol].to_numpy()
            inw = np.abs(ph) < wp * 1.4
            return len(sub), int(inw.sum()), (1 - np.mean(sub.y.to_numpy()[inw])) * 100 if inw.sum() > 0 else np.nan
        print("   season   start        end          n   nP  depthP%  nS  depthS%  medmag  oot_sigma")
        for sid, sub in x.groupby("sid"):
            n, np_, dp = seas_depth(sub, "phase_p")
            _, ns, ds = seas_depth(sub, "phase_s")
            oot_sig = 1.4826 * np.median(np.abs(sub.mag[oot.reindex(sub.index).fillna(False)] - sub.m0[oot.reindex(sub.index).fillna(False)]))
            # fix indexing: oot from x index
            ootm = sub[(np.abs(sub.phase_p) > 0.06) & (np.abs(sub.phase_s) > 0.06)]
            oot_sig = 1.4826 * np.median(np.abs(ootm.mag - ootm.m0)) if len(ootm) else np.nan
            print("   %3d   %9.2f  %9.2f  %5d %3d  %7.3f  %3d  %7.3f   %6.3f   %.4f" % (sid, sub.btjd.min(), sub.btjd.max(), n, np_, dp, ns, ds, sub.m0.iloc[0], oot_sig))
