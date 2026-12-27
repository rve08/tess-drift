from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location(
    "ex", Path(__file__).with_name("published_third_stars_extract.py")
)
ex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ex)
path = Path(__file__).resolve().parents[1] / "cache" / "published_third_stars" / "arxiv" / "borkovits2016.html"
print("exists", path.exists(), path.stat().st_size)
tables = ex.parse_tables(path)
print("ntables", len(tables))
for i, table in enumerate(tables):
    head = " ".join(table[0]).lower() if table else ""
    if "p_{2}" in head:
        print(i, "head", head[:120], "skipfp", ("f(m" in head and "m_{\\mathrm{ab}}" in head))
