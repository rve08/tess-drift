"""Build the SPOC 120-s light-curve manifest for the 311 Round-1d stars.

Reuses the already-tested sector-manifest fetcher from Round 1; only the
input catalogue and output path are changed.
"""

import pathlib
import build_manifest as bm

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
bm.PILOT = ROOT / "data" / "extended.csv"
bm.OUT = TEAM / "cache" / "round1d_manifest.csv"
bm.main()
