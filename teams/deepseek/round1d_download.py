"""Download all manifest light curves for Round 1d.

The downloader from Round 1 is reused with extended-specific manifest and
log paths.  It uses at most five concurrent MAST requests.
"""

import pathlib
import download_lc as dl

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache"
dl.MANIFEST = CACHE / "round1d_manifest.csv"
dl.OUTDIR = CACHE / "lc"
dl.FAILURES = CACHE / "round1d_download_failures.csv"
dl.LOG = CACHE / "round1d_download.log"
dl.MAX_WORKERS = 5
dl.main()
