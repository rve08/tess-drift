"""Vet the one rule candidate TIC 460008294 with TESScut pixels."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
TIC = 460008294


def main():
    j = json.loads((CACHE / "search" / f"{TIC}.json").read_text())
    tr = [t for t in j["trials"] if t.get("pass")][0]
    ph = tr["phase"]
    dips = pd.DataFrame(ph["dips"])
    dips.to_csv(TEAM / "second_pairs_candidate_dips.csv", index=False)

    rows = []
    for r in ph["sectors"]:
        rows.append({"sector": r["sector"], "n_valid_dips": r["n_valid"],
                     "Z": r["Z"], "mean_depth": r["mean_depth"],
                     "sigma_box_dur": r["sigma_box_dur"]})
    sec = pd.DataFrame(rows)
    sec.to_csv(TEAM / "second_pairs_candidate_sector_check.csv", index=False)

    out = []
    for s in sec.sector:
        p = CACHE / f"candidate_460008294_s{s}_cutout.fits"
        if not p.exists():
            out.append({"sector": int(s), "tesscut_events": 0,
                        "note": "no cutout"})
            continue
        with fits.open(p) as h:
            d = h[1].data
            t = np.asarray(d["TIME"], float)
            flux = np.asarray(d["FLUX"], float) - np.asarray(d["FLUX_BKG"], float)
            q = np.asarray(d["QUALITY"])
            ap = np.nansum(flux[:, 3:7, 3:7], axis=(1, 2))
            good = (q == 0) & np.isfinite(t) & np.isfinite(ap)
        for x in dips[(dips.sector == s) & (dips.S >= 4) & (dips.depth > 0)].itertuples():
            tc = float(x.time)
            ind = good & (np.abs(t - tc) <= 0.05)
            outm = good & (np.abs(t - tc) >= 0.07) & (np.abs(t - tc) <= 0.25)
            if ind.sum() < 2 or outm.sum() < 5:
                out.append({"sector": int(s), "dip_time": tc,
                            "tesscut_events": int(ind.sum()), "aperture_depth": np.nan})
                continue
            co = np.polyfit(t[outm] - tc, ap[outm], 1)
            pred = np.polyval(co, t[ind] - tc)
            depth = float(1 - np.median(ap[ind] / pred))
            out.append({"sector": int(s), "dip_time": tc,
                        "tesscut_events": int(ind.sum()), "aperture_depth": depth})
    pd.DataFrame(out).to_csv(TEAM / "second_pairs_candidate_tesscut.csv", index=False)
    print("wrote candidate vetting tables;", len(dips), "predicted dips,",
          "rule hit P", tr["P"], "Z", tr["Z_total"])
    print("good dips", int(((dips.S >= 4) & (dips.depth > 0)).sum()),
          "of", len(dips), "median S", float(dips.S.median()))


if __name__ == "__main__":
    main()
