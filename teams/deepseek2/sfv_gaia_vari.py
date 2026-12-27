"""64-ds2-a: Gaia vari_eclipsing_binary frequencies (pair periods) for the 16 controls.
Gaia TAP has been returning 503 all evening; retry with sleeps, run in the background."""
import pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IDS = [270031882460719360, 4515264384911734016, 5329503318496519680, 5786621090154074240,
       5772491919057111424, 2073575717651114752, 2228101077501418240, 1870771652581668352,
       1849392443551822848, 2054971259344550528, 3057233935495286528, 5639580479597482112,
       4538147214732828032, 2058085351143518464, 3116700197246549632, 4973506334166805376]
dest = OUT / "controls_eb.csv"
if dest.exists() and dest.stat().st_size > 10:
    print("exists"); raise SystemExit
cols = "source_id, frequency, derived_primary_ecl_depth, derived_secondary_ecl_depth, significance"
sql = f"SELECT {cols} FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN (" + ",".join(map(str, IDS)) + ")"
for attempt in range(15):
    try:
        r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                         timeout=(60, 300))
        print(attempt, "status", r.status_code, len(r.content), flush=True)
        if r.status_code == 200 and len(r.content) > 50:
            dest.write_text(r.text, encoding="utf-8")
            print(r.text[:1000])
            break
    except Exception as exc:
        print("retry", repr(exc)[:160], flush=True)
    time.sleep(30 + 15 * attempt)
