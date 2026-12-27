"""Select one TESS product per target-sector by the frozen hierarchy."""
from __future__ import annotations

import json
import pathlib

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
PRODUCTS = CACHE / "products_all.json"
OUT = CACHE / "products_selected.csv"


def main():
    t = pd.read_csv(TEAM / "second_pairs_targets.csv")
    tics = t.tic.astype(int).tolist()
    j = json.loads(PRODUCTS.read_text())
    d = pd.DataFrame(j["data"])
    d["tic"] = d.target_name.astype(str).astype(int)
    d = d[d.tic.isin(tics)].copy()
    d["filename"] = d.dataURL.str.split("/").str[-1]
    d = d[~d.filename.str.contains("dvt", case=False, na=False)].copy()
    d = d[d.filename.str.endswith(".fits", na=False)].copy()
    d["prov_rank"] = d.provenance_name.map(
        {"SPOC": 1, "TESS-SPOC": 2, "QLP": 3, "TARS": 4}
    )
    d = d[d.prov_rank.notna()].copy()
    # per target-sector pick the highest priority
    d = d.sort_values(["tic", "sequence_number", "prov_rank"]).drop_duplicates(
        ["tic", "sequence_number"], keep="first"
    )
    # TARS only for a star that has no SPOC/TESS-SPOC/QLP at all
    higher = d[d.provenance_name.isin(["SPOC", "TESS-SPOC", "QLP"])]
    tars_tics = set(d[d.provenance_name == "TARS"].tic) - set(higher.tic)
    d = d[(d.provenance_name != "TARS") | d.tic.isin(tars_tics)].copy()
    d["sector"] = d.sequence_number.astype(int)
    d["download_url"] = "https://mast.stsci.edu/api/v0.1/Download/file?uri=" + d.dataURL.map(
        lambda u: requests.utils.quote(str(u), safe="")
    )
    d["dest"] = [
        str(CACHE / "lc" / str(int(tic)) / fn)
        for tic, fn in zip(d.tic, d.filename)
    ]
    out = d[["tic", "sector", "provenance_name", "t_exptime", "dataURL",
             "filename", "download_url", "dest"]].sort_values(["tic", "sector"])
    out.to_csv(OUT, index=False)
    print("selected", len(out), "files,", out.tic.nunique(), "tics")
    print(out.groupby("provenance_name").size().to_string())
    print(out.groupby(["tic", "provenance_name"]).size().unstack(fill_value=0).to_string())
    print("TARS stars:", sorted(tars_tics))


if __name__ == "__main__":
    main()
