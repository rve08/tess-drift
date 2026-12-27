import pathlib
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "odd" / "gaia"
L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                dtype={"gaia_dr4": str, "tic": str})
ids = ",".join(L["gaia_dr4"].astype(str).unique())
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

for sql, name in [
    (f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", "gaia_source_89.csv"),
    (f"SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({ids})", "vari_eclipsing_binary_89.csv"),
]:
    r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                     timeout=(30, 300))
    print(name, r.status_code, len(r.text), r.text[:200].replace("\n", " | "))
    if r.ok:
        (OUT / name).write_text(r.text, encoding="utf-8")
