"""43-ds2-b robust sample extraction with recursive RA splitting on TAP timeouts."""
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


def query(sql, timeout=45, tries=12):
    last = ""
    for k in range(tries):
        try:
            r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL",
                                         "FORMAT": "csv", "QUERY": sql}, timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return r.text
            last = f"HTTP {r.status_code}"
        except Exception as exc:
            last = repr(exc)[:100]
        print("   retry", k, last, flush=True)
        time.sleep(0.7 + 0.3 * k)
    return None


def fetch_interval(lo, hi, depth=0):
    w = WHERE.format(lo=lo, hi=hi)
    c = query("SELECT count(*) AS n FROM gaiadr4.nss_two_body_orbit AS n "
              "JOIN gaiadr4.gaia_source AS g ON n.source_id=g.source_id "
              "JOIN gaiadr4.ap_xp AS a ON n.source_id=a.source_id WHERE " + w)
    n = None
    if c:
        try:
            n = int(float(c.splitlines()[1]))
        except Exception:
            n = None
    print(" " * depth, lo, hi, "count", n, flush=True)
    if n is None:
        if hi - lo > 2.1:
            mid = round((lo + hi) / 2, 3)
            return pd.concat([fetch_interval(lo, mid, depth + 1),
                              fetch_interval(mid, hi, depth + 1)], ignore_index=True)
        return pd.DataFrame()
    if n == 0:
        return pd.DataFrame()
    if n > 900 and hi - lo > 2.1:
        mid = round((lo + hi) / 2, 3)
        print(" " * depth, "split-big", lo, mid, hi, flush=True)
        return pd.concat([fetch_interval(lo, mid, depth + 1),
                          fetch_interval(mid, hi, depth + 1)], ignore_index=True)
    sql = ("SELECT TOP 20000 " + COLS +
           " FROM gaiadr4.nss_two_body_orbit AS n "
           "JOIN gaiadr4.gaia_source AS g ON n.source_id=g.source_id "
           "JOIN gaiadr4.ap_xp AS a ON n.source_id=a.source_id WHERE " + w +
           " ORDER BY n.source_id")
    txt = query(sql, timeout=60, tries=8)
    if txt is not None:
        df = pd.read_csv(StringIO(txt))
        if len(df) == n:
            print(" " * depth, "rows", len(df), flush=True)
            with open(LOG, "a", encoding="utf-8") as h:
                h.write(json.dumps(dict(strip=f"{lo:.3f}_{hi:.3f}", count=n,
                                        time=time.time())) + "\n")
            return df
        print(" " * depth, "mismatch", len(df), n, flush=True)
    if hi - lo > 2.1:
        mid = round((lo + hi) / 2, 3)
        print(" " * depth, "split", lo, mid, hi, flush=True)
        return pd.concat([fetch_interval(lo, mid, depth + 1),
                          fetch_interval(mid, hi, depth + 1)], ignore_index=True)
    print("FAILED interval", lo, hi, flush=True)
    return pd.DataFrame()


def main():
    allparts = []
    for lo in range(0, 360, 15):
        hi = lo + 15
        f = OUT / f"strip_{lo:03d}_{hi:03d}.csv"
        if f.exists() and f.stat().st_size > 100:
            try:
                d = pd.read_csv(f)
                print("exists", f.name, len(d), flush=True)
                allparts.append(d)
                continue
            except Exception:
                pass
        print("== strip", lo, hi, flush=True)
        task = (TEAM / "cache" / "more_giants" / "strip_tasks").mkdir(parents=True, exist_ok=True)
        d = fetch_interval(lo, hi)
        if len(d):
            d.to_csv(f, index=False)
            print("wrote", f.name, len(d), flush=True)
            allparts.append(d)
    if allparts:
        allx = pd.concat(allparts, ignore_index=True).drop_duplicates(
            subset=["source_id", "solution_type", "period", "t_periastron",
                    "arg_periastron", "eccentricity"])
        allx.to_csv(TEAM / "more_giants_sample.csv", index=False)
        print("TOTAL rows", len(allx), "unique", allx.source_id.nunique(), flush=True)
        print(allx.solution_type.value_counts().to_string(), flush=True)


if __name__ == "__main__":
    main()
