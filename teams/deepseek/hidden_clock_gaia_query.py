"""Direct Gaia DR4 TAP check for the ten highest-ranked average-clock leads."""
from __future__ import annotations
import pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "hidden_clock_gaia"
OUT.mkdir(parents=True, exist_ok=True)
T = "https://gea.esac.esa.int/tap-server/tap/sync"
top = pd.read_csv(TEAM / "hidden_in_the_clock_top10.csv")
ids = [str(int(s)) for s in top.source_id]
inlist = ",".join(ids)
tables = [
    ("gaia_source", f"SELECT * FROM gaiadr4.gaia_source WHERE source_id IN ({inlist})"),
    ("nss_two_body_orbit", f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({inlist})"),
    ("nss_acceleration_astro", f"SELECT * FROM gaiadr4.nss_acceleration_astro WHERE source_id IN ({inlist})"),
    ("nss_non_linear_spectro", f"SELECT * FROM gaiadr4.nss_non_linear_spectro WHERE source_id IN ({inlist})"),
    ("nss_multiple_orbits", f"SELECT * FROM gaiadr4.nss_multiple_orbits WHERE source_id IN ({inlist})"),
    ("nss_masses", f"SELECT * FROM gaiadr4.nss_masses WHERE source_id IN ({inlist})"),
]

def q(sql, out):
    for k in range(4):
        try:
            r = requests.post(T, data={"REQUEST": "doQuery", "LANG": "ADQL",
                                       "FORMAT": "csv", "QUERY": sql}, timeout=300)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                out.write_text(r.text, encoding="utf-8")
                print(out.name, "OK", len(r.text), "bytes",
                      r.text.count("\n") - 1, "rows", flush=True)
                return True
            print(out.name, "HTTP", r.status_code, r.text[:150].replace("\n", " "), flush=True)
        except Exception as e:
            print(out.name, "err", repr(e)[:200], flush=True)
        time.sleep(3 + 3 * k)
    return False

for name, sql in tables:
    q(sql, OUT / (name + ".csv"))
    time.sleep(0.5)
print("done")
