"""Download the second-pairs SPOC LC manifest with the team downloader."""
import pathlib
import download_lc as dl

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "second_pairs"
dl.MANIFEST = CACHE / "manifest.csv"
dl.OUTDIR = CACHE / "lc"
dl.FAILURES = CACHE / "download_failures.csv"
dl.LOG = CACHE / "download.log"
dl.MAX_WORKERS = 5
dl.main()
