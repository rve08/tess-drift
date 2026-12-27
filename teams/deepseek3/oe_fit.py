"""57-ds3-a: fit the own cutout apertures, QLP SAP and TARS per sector (rule model)."""
from __future__ import annotations

import pathlib
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from oe_lib import D, P_FID, load_dataset, fit_sector  # noqa: E402

OUT = D / "fit_results.csv"
COLS = ["dataset", "sector", "tmid", "tmin", "tmax", "n_total", "n_used", "n_clipped",
        "texp_s", "chi2_red", "rms_resid", "resid_sigma", "b0", "b1", "abs_flux_med",
        "depth_p", "e_depth_p", "fwhm_p_h", "e_fwhm_p_h", "n_p",
        "depth_s", "e_depth_s", "fwhm_s_h", "e_fwhm_s_h", "n_s",
        "T_p", "e_T_p", "T_s", "e_T_s", "phase_sep", "success", "message"]


def main():
    tasks = []
    for sec in (7, 34, 88, 111):
        tasks.append(("cut_r1.5", sec))
        tasks.append(("cut_r2.5", sec))
    for sec in (7, 34, 88):
        tasks.append(("QLP", sec))
        tasks.append(("TARS", sec))
    rows = []
    if OUT.exists() and "--resume" in sys.argv:
        rows = pd.read_csv(OUT).to_dict("records")
        done = {(r["dataset"], int(r["sector"])) for r in rows}
    else:
        done = set()
    for dataset, sec in tasks:
        if (dataset, sec) in done:
            print("cached", dataset, sec, flush=True)
            continue
        st = time.time()
        rec = load_dataset(dataset, sec)
        out, res = fit_sector(rec["t"], rec["flux"], rec["texp"])
        out = dict(dataset=dataset, sector=sec, **out)
        rows.append(out)
        pd.DataFrame(rows, columns=COLS).to_csv(OUT, index=False)
        print(f"{dataset:9s} S{sec:3d} n={out['n_used']:5d}/{out['n_total']:5d} "
              f"chi2red={out['chi2_red']:.3f} rms={out['rms_resid']:.4f} "
              f"dp={out['depth_p']:.4f}+-{out['e_depth_p']:.4f} "
              f"fwhm_p={out['fwhm_p_h']:.3f}h[{out['e_fwhm_p_h']:.3f}] "
              f"ds={out['depth_s']:.4f}+-{out['e_depth_s']:.4f} "
              f"fwhm_s={out['fwhm_s_h']:.3f}h[{out['e_fwhm_s_h']:.3f}] "
              f"sep={out['phase_sep']:.4f} ({time.time()-st:.1f}s)", flush=True)
        print("   T_p", out["T_p"], "+-", out["e_T_p"], "T_s", out["T_s"], "+-", out["e_T_s"],
              "n_p", out["n_p"], "n_s", out["n_s"], out["message"], flush=True)


if __name__ == "__main__":
    main()
