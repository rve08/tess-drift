"""64-ds2-a: Gaia DR4 orbit rows for the 16 control stars (16 ids, one TAP query)."""
import pathlib, time
import pandas as pd, requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
COLS = ("source_id, solution_type, subtype, period, period_error, t_periastron, "
        "t_periastron_error, eccentricity, eccentricity_error, inclination, inclination_error, "
        "arg_periastron, arg_periastron_error, pos_ascending_node, pos_ascending_node_error, "
        "correlations, significance, gof, bic, flags, semi_major_axis, semi_major_axis_error, "
        "phot_g_n_obs, phot_g_n_good_obs, esinw, ecosw")
IDS = [270031882460719360, 4515264384911734016, 5329503318496519680, 5786621090154074240,
       5772491919057111424, 2073575717651114752, 2228101077501418240, 1870771652581668352,
       1849392443551822848, 2054971259344550528, 3057233935495286528, 5639580479597482112,
       4538147214732828032, 2058085351143518464, 3116700197246549632, 4973506334166805376]

sql = f"SELECT {COLS} FROM gaiadr4.nss_two_body_orbit WHERE source_id IN (" + ",".join(map(str, IDS)) + ")"
dest = OUT / "controls_orbit.csv"
if dest.exists() and dest.stat().st_size > 10:
    print("exists", dest)
else:
    for attempt in range(8):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": sql},
                             timeout=(60, 600))
            print("status", r.status_code, len(r.content))
            if r.status_code == 200:
                dest.write_text(r.text, encoding="utf-8")
                break
            time.sleep(8 * (attempt + 1))
        except Exception as exc:
            print("retry", repr(exc)[:160], flush=True)
            time.sleep(5 * (attempt + 1))
d = pd.read_csv(dest)
print(d.shape, d.solution_type.value_counts().to_dict())
print(d[["source_id", "solution_type", "period", "period_error", "eccentricity", "arg_periastron",
         "t_periastron", "inclination", "significance"]].sort_values(["source_id", "period"]).to_string())
