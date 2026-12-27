"""Merge the 194-star derived table with photometry metrics -> gaia_194.csv."""
from __future__ import annotations

import pathlib

import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "gaia_194"


def main() -> None:
    d = pd.read_csv(ROOT / "gaia_194_derived.csv", dtype={"source_id": str})
    m = pd.read_csv(ROOT / "phot_metrics.csv", dtype={"source_id": str})
    out = d.merge(m, on="source_id", how="left", validate="one_to_one")
    out["darker_than_fair_share"] = out.flux_factor_cms_vim < 1.0
    out["brighter_than_fair_share"] = out.flux_factor_cms_vim > 1.0
    out["outside_variable_flag"] = (
        (out.out_fourier_rms_mag >= 0.02)
        & (out.out_fourier_over_err >= 20)
        & (out.n_out >= 5)
    )
    out = out.sort_values("rank_all").reset_index(drop=True)
    out.to_csv(TEAM / "gaia_194.csv", index=False)
    print("wrote", TEAM / "gaia_194.csv", "rows", len(out))
    print("phot files missing", int(out.phot_files_missing.fillna(True).sum()))
    print("outside_variable_flag", int(out.outside_variable_flag.sum()))
    print(out.loc[out.rank_new <= 5, [
        "rank_new", "source_id", "n_phot", "n_out", "phase_bins_20",
        "out_rms_mag", "out_fourier_rms_mag", "out_fourier_over_err",
        "outside_variable_flag",
    ]].to_string(index=False))


if __name__ == "__main__":
    main()
