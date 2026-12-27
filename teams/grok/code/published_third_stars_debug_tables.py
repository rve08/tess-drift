"""Print first data row of each parsed HTML table."""
from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location(
    "ex", Path(__file__).with_name("published_third_stars_extract.py")
)
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)

for name in [
    "borkovits2016.html",
    "conroy2014.html",
    "mitnyan2024.html",
    "borkovits2025.html",
]:
    path = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "arxiv" / name
    print("FILE", name)
    for i, table in enumerate(ex.parse_tables(path)):
        body = [r for r in table if r and not ex.looks_like_header(r) and ex.kic_or_tic(r[0])]
        if not body:
            continue
        print(i, "nrows", len(body), "head", table[0][:6], "row", body[0][:7])
