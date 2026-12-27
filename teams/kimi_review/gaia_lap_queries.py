"""Aggregate Gaia control counts and five deterministic candidate rematches."""
import csv
import random
import time
import urllib.parse
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).parent
BASE = "https://gea.esac.esa.int/tap-server/tap/sync"


def tap(query):
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query,
    }).encode()
    req = urllib.request.Request(BASE, data=data, headers={"User-Agent": "tess-drift-independent-review/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            return response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        print("HTTP", exc.code, exc.read().decode("utf-8", errors="replace")[:4000], flush=True)
        raise


control_query = """
SELECT COUNT(*) AS n_stars, COUNT(o.source_id) AS n_orbital
FROM (
    SELECT source_id, phot_g_mean_mag FROM gaiadr4.gaia_source
    WHERE random_index < 200000
      AND phot_g_mean_mag >= {lo} AND phot_g_mean_mag < {hi}
) AS g
LEFT JOIN (
    SELECT DISTINCT source_id FROM gaiadr4.nss_two_body_orbit
    WHERE solution_type = 'Orbital'
) AS o ON o.source_id = g.source_id
"""

with (ROOT / "teams/claude/shared/quad_laps.csv").open(newline="") as h:
    candidates = [r for r in csv.DictReader(h) if not r["published_outer_period_d"].strip()]
rng = random.Random(320025)
selected = rng.sample(candidates, 5)
ids = ",".join(r["gaia_dr4"] for r in selected)
rematch_query = f"""
SELECT source_id, solution_type, period, period_error,
       eccentricity, eccentricity_error, t_periastron, t_periastron_error,
       arg_periastron, inclination, inclination_error,
       semi_major_axis, semi_major_axis_error, parallax, significance, gof
FROM gaiadr4.nss_two_body_orbit
WHERE source_id IN ({ids})
"""

queries = [(f"gaia_control_{lo}_{hi}.csv", control_query.format(lo=lo, hi=hi))
           for lo, hi in [(9, 11), (11, 13), (13, 15)]]
if not (HERE / "gaia_rematch5.csv").exists():
    queries.append(("gaia_rematch5.csv", rematch_query))
for name, query in queries:
    print("query", name, flush=True)
    text = tap(query)
    (HERE / name).write_text(text)
    print(text[:2000], flush=True)
    time.sleep(1)
with (HERE / "gaia_rematch5_selected.csv").open("w", newline="") as h:
    fields = ["tic", "gaia_dr4", "P_out_d", "P_out_err", "t_peri_btjd_tcb", "photocentre_a_mas", "parallax_mas"]
    w = csv.DictWriter(h, fieldnames=fields)
    w.writeheader()
    for r in selected:
        w.writerow({k: r[k] for k in fields})
print("selected", [r["tic"] for r in selected])
