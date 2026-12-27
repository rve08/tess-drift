"""43-ds2-b: retrieve the luminous Gaia DR4 NSS-two-body-orbit sample in 24 RA strips.

Counts and rows are saved strip by strip so the query can resume.
"""
import pathlib, time, json
import requests
import pandas as pd
from io import StringIO

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "more_giants" / "sample_parts"
OUT.mkdir(parents=True, exist_ok=True)
LOG = TEAM / "cache" / "more_giants" / "sample_counts.jsonl"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

COLS = """n.source_id, n.solution_type, n.original_solution_types, n.subtype,
n.period, n.period_error, n.t_periastron, n.t_periastron_error,
n.eccentricity, n.eccentricity_error, n.inclination, n.inclination_error,
n.arg_periastron, n.arg_periastron_error, n.pos_ascending_node,
n.semi_major_axis, n.semi_major_axis_error, n.significance, n.bic, n.gof,
n.phot_g_n_obs, n.rv_n_obs_primary, n.rv_n_good_obs_primary,
n.rv_n_obs_secondary, n.rv_n_good_obs_secondary, n.center_of_mass_velocity,
n.semi_amplitude_primary, n.semi_amplitude_primary_error,
n.semi_amplitude_secondary, n.semi_amplitude_secondary_error,
n.mass_function, n.ra, n.dec, n.flux_factor_cms_vim,
g.phot_g_mean_mag, g.parallax, g.parallax_error, g.bp_rp, g.teff, g.logg,
g.phot_variable_flag, g.phot_variable_best_class, g.phot_variable_score,
g.radial_velocity, g.radial_velocity_error, g.rv_nb_transits, g.ruwe,
g.astrometric_excess_noise, g.phot_g_n_obs,
a.absmag_g_gspphot, a.distance_gspphot, a.distance_gspphot_lower,
a.distance_gspphot_upper, a.ag_gspphot, a.radius_gspphot, a.radius_flame,
a.lum_flame, a.mass_gspphot, a.mass_flame, a.teff_gspphot,
a.ew_espels_halpha, a.ew_espels_halpha_uncertainty,
a.ew_espels_halpha_probability"""

WHERE = ("n.period BETWEEN 50 AND 2000 AND n.ra BETWEEN {lo} AND {hi} "
         "AND g.phot_g_mean_mag < 14 AND a.absmag_g_gspphot < -1.5")


def query(sql, timeout=180, tries=30):
    last = ""
    for k in range(tries):
        try:
            r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL",
                                         "FORMAT": "csv", "QUERY": sql}, timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return r.text
            last = f"HTTP {r.status_code} {r.text[:80]!r}"
        except Exception as exc:
            last = repr(exc)[:150]
        print("retry", k, last, flush=True)
        time.sleep(min(120, 5 + 4 * k))
    raise RuntimeError(last)


def main():
    done = []
    for lo in range(0, 360, 15):
        hi = lo + 15
        tag = f"{lo:03d}_{hi:03d}"
        f = OUT / f"strip_{tag}.csv"
        if f.exists() and f.stat().st_size > 100:
            try:
                d = pd.read_csv(f)
                print("exists", tag, len(d), flush=True)
                continue
            except Exception:
                pass
        w = WHERE.format(lo=lo, hi=hi)
        print("==", tag, "count", flush=True)
        c = query("SELECT count(*) AS n FROM gaiadr4.nss_two_body_orbit AS n "
                  "JOIN gaiadr4.gaia_source AS g ON n.source_id=g.source_id "
                  "JOIN gaiadr4.ap_xp AS a ON n.source_id=a.source_id WHERE " + w)
        try:
            n = int(float(c.splitlines()[1]))
        except Exception:
            print("bad count", c[:200]); n = None
        print("  count", n, flush=True)
        with open(LOG, "a", encoding="utf-8") as h:
            h.write(json.dumps(dict(strip=tag, count=n, time=time.time())) + "\n")
        if n == 0:
            pd.DataFrame().to_csv(f, index=False)
            continue
        sql = ("SELECT TOP 20000 " + COLS +
               " FROM gaiadr4.nss_two_body_orbit AS n "
               "JOIN gaiadr4.gaia_source AS g ON n.source_id=g.source_id "
               "JOIN gaiadr4.ap_xp AS a ON n.source_id=a.source_id WHERE " + w +
               " ORDER BY n.source_id")
        txt = query(sql, timeout=300)
        df = pd.read_csv(StringIO(txt))
        print("  rows", len(df), "unique", df.source_id.nunique(), flush=True)
        if n is not None and len(df) != n:
            print("  WARNING count mismatch", n, len(df), flush=True)
        df.to_csv(f, index=False)
    parts = sorted(OUT.glob("strip_*.csv"))
    ds = []
    for f in parts:
        try:
            d = pd.read_csv(f)
            if len(d): ds.append(d)
        except Exception as e:
            print("bad part", f, e)
    if ds:
        allx = pd.concat(ds, ignore_index=True)
        allx.to_csv(TEAM / "more_giants_sample.csv", index=False)
        print("TOTAL rows", len(allx), "unique", allx.source_id.nunique(), flush=True)
        print(allx.solution_type.value_counts().to_string(), flush=True)


if __name__ == "__main__":
    main()
