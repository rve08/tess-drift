from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location(
    "ex", Path(__file__).with_name("published_third_stars_extract.py")
)
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)
path = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "arxiv" / "borkovits2025b.html"
for i, table in enumerate(ex.parse_tables(path)):
    if not table:
        continue
    tics = [ex.kic_or_tic(c) for c in table[0][1:]]
    if len([t for t in tics if t]) != 2:
        continue
    print("TABLE", i, table[0][:4])
    for row in table[:12]:
        print(" ", row[:6])
