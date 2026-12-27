"""65-ds-a: filter the downloaded TESS SPOC 2-min sector scripts to the sample TICs."""
from __future__ import annotations

import pathlib
import re

import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "wrong_laps"
SCRIPTS = OUT / "tess_scripts"
PAT = re.compile(r"-o (\S+)\s+(https://\S+)")
FPAT = re.compile(r"tess\d+-s(\d{4})-(\d{16})-\d{4}-s_lc\.fits")


def main():
    s = pd.read_csv(OUT / "samples_with_tics.csv")
    tics = set(int(x) for x in s.tic.dropna().astype(int))
    rows = []
    for f in sorted(SCRIPTS.glob("tesscurl_sector_*_lc.sh")):
        for line in f.read_text(errors="replace").splitlines():
            m = PAT.search(line)
            if not m:
                continue
            fn, url = m.group(1), m.group(2)
            mm = FPAT.match(fn)
            if not mm:
                continue
            tic = int(mm.group(2))
            if tic in tics:
                rows.append({"tic": tic, "sector": int(mm.group(1)), "filename": fn, "url": url})
    man = pd.DataFrame(rows).sort_values(["tic", "sector"]).reset_index(drop=True)
    man.to_csv(OUT / "tess_manifest.csv", index=False)
    cnt = man.groupby("tic").size()
    s["n_lc"] = s.tic.map(cnt).fillna(0).astype(int)
    s["sectors_lc"] = s.tic.map(man.groupby("tic").sector.apply(lambda x: " ".join(map(str, sorted(x))))).fillna("")
    s.to_csv(OUT / "samples_with_tics.csv", index=False)
    print("manifest rows", len(man), "tics with >=1 LC", man.tic.nunique(), "of", len(tics))
    print(s.groupby("group")[["n_lc"]].describe().round(1).to_string())
    print("no LC:", s[s.n_lc == 0].group.value_counts().to_dict())


if __name__ == "__main__":
    main()
