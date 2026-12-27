"""Fetch the frozen Gaia DR4 nss_two_body_orbit sample for 46-ds-a-old-asas-discs.

Rule: teams/deepseek/rule_old_asas_discs.md (sha256 in rule_old_asas_discs.sha256).
Sync ESA TAP in 24 RA strips, at most 3 requests at a time, saved strip by strip.
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import pathlib
import threading
import time
from io import StringIO

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "old_asas_discs"
PARTS = OUT / "sample_parts"
PARTS.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
LOG = OUT / "sample_counts.jsonl"
LOCK = threading.Lock()

WHERE = (" FROM gaiadr4.nss_two_body_orbit AS n "
         "JOIN gaiadr4.gaia_source AS gs ON gs.source_id = n.source_id "
         "WHERE n.period BETWEEN 50 AND 2000 "
         "AND n.inclination BETWEEN 80 AND 100 "
         "AND gs.phot_g_mean_mag BETWEEN 8.0 AND 12.5 "
         "AND gs.dec < 28.0 AND n.ra BETWEEN {lo} AND {hi}")

COLS = """
n.source_id, n.solution_type, n.original_solution_types, n.subtype, n.bit_index,
n.obj_func_value, n.gof, n.significance, n.efficiency, n.bic, n.flags,
n.astrometric_n_obs_al, n.astrometric_n_good_obs_al, n.ra AS nss_ra, n.ra_error AS nss_ra_error,
n.dec AS nss_dec, n.dec_error AS nss_dec_error, n.parallax AS nss_parallax,
n.parallax_error AS nss_parallax_error, n.pmra AS nss_pmra, n.pmra_error AS nss_pmra_error,
n.pmdec AS nss_pmdec, n.pmdec_error AS nss_pmdec_error,
n.period, n.period_error, n.t_periastron, n.t_periastron_error, n.eccentricity,
n.eccentricity_error, n.inclination, n.inclination_error, n.arg_periastron,
n.arg_periastron_error, n.pos_ascending_node, n.pos_ascending_node_error,
n.semi_major_axis, n.semi_major_axis_error, n.a_thiele_innes, n.a_thiele_innes_error,
n.b_thiele_innes, n.b_thiele_innes_error, n.f_thiele_innes, n.f_thiele_innes_error,
n.g_thiele_innes, n.g_thiele_innes_error, n.astrometric_jitter, n.astrometric_jitter_error,
n.ref_flux_g, n.flux_factor_cms_vim, n.flux_factor_cms_vim_error,
n.tuwe_uncertainty_rescaled, n.tuwe, n.rv_used, n.rv_used_in_astrometry,
n.rv_n_obs_primary, n.rv_n_good_obs_primary, n.rv_n_obs_secondary, n.rv_n_good_obs_secondary,
n.center_of_mass_velocity, n.center_of_mass_velocity_error,
n.semi_amplitude_primary, n.semi_amplitude_primary_error,
n.semi_amplitude_secondary, n.semi_amplitude_secondary_error,
n.largest_gap_in_phase, n.conf_spectro_period, n.f_statistics, n.mass_function,
n.sb2_orth_corr_coeff, n.n_sucessive_empty_bins, n.n_edge_observations,
n.n_significant_periods, n.highest_peaks_ratio, n.bootstrap_probability,
n.phot_g_n_obs, n.phot_g_n_good_obs, n.esinw, n.esinw_error, n.ecosw, n.ecosw_error,
n.mass_ratio, n.mass_ratio_error, n.fill_factor_primary, n.fill_factor_primary_error,
n.fill_factor_secondary, n.fill_factor_secondary_error,
n.temperature_primary, n.temperature_primary_error,
n.temperature_secondary, n.temperature_secondary_error,
n.temperature_ratio, n.temperature_ratio_error, n.temperature_ratio_definition,
n.r_pole_sum, n.r_l1_point_sum, n.r_sphere_sum, n.eclipse_time_primary,
n.eclipse_time_secondary, n.eclipse_duration_primary, n.eclipse_duration_secondary,
n.g_luminosity_ratio, n.g_rank, n.bp_rank, n.rp_rank,
gs.ra AS gs_ra, gs.dec AS gs_dec, gs.parallax, gs.parallax_error,
gs.pmra, gs.pmra_error, gs.pmdec, gs.pmdec_error,
gs.phot_g_mean_mag, gs.phot_g_mean_flux, gs.phot_g_mean_flux_error,
gs.phot_bp_mean_mag, gs.phot_bp_mean_flux, gs.phot_rp_mean_mag, gs.phot_rp_mean_flux,
gs.bp_rp, gs.phot_variable_best_class, gs.ruwe, gs.astrometric_excess_noise,
gs.radial_velocity, gs.radial_velocity_error, gs.rv_nb_transits
"""


def query(sql, timeout=300, tries=40):
    last = ""
    for k in range(tries):
        try:
            r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL",
                                         "FORMAT": "csv", "QUERY": sql},
                              timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return r.text
            last = f"HTTP {r.status_code} {r.text[:100]!r}"
        except Exception as exc:
            last = repr(exc)[:200]
        with LOCK:
            print("  retry", k, last, flush=True)
        time.sleep(min(60, 5 + 4 * k))
    raise RuntimeError(last)


def one_strip(lo):
    hi = lo + 15
    tag = f"{lo:03d}_{hi:03d}"
    cf_path = PARTS / f"count_{tag}.csv"
    rf = PARTS / f"rows_{tag}.csv"
    if rf.exists() and rf.stat().st_size > 100:
        d = pd.read_csv(rf, low_memory=False)
        print(tag, "cached rows", len(d), flush=True)
        return len(d)
    w = WHERE.format(lo=lo, hi=hi)
    t0 = time.time()
    if cf_path.exists() and cf_path.stat().st_size > 5:
        c = cf_path.read_text(encoding="utf-8")
    else:
        c = query("SELECT COUNT(*) AS n" + w)
        cf_path.write_text(c, encoding="utf-8")
    try:
        n = int(float(c.splitlines()[1]))
    except Exception:
        n = None
    print(tag, "count", n, "time %.1f" % (time.time() - t0), flush=True)
    with open(LOG, "a", encoding="utf-8") as h:
        h.write(json.dumps(dict(strip=tag, count=n, time=time.time())) + "\n")
    if n == 0:
        pd.DataFrame().to_csv(rf, index=False)
        return 0
    cols = " ".join(COLS.split())
    sql = ("SELECT TOP 50000 " + cols + w + " ORDER BY n.source_id")
    txt = query(sql, timeout=600)
    d = pd.read_csv(StringIO(txt), low_memory=False)
    if n is not None and len(d) != n:
        print("  WARNING", tag, "count mismatch", n, len(d), flush=True)
    d.to_csv(rf, index=False)
    print(tag, "rows", len(d), "elapsed %.1f s" % (time.time() - t0), flush=True)
    return len(d)


def main():
    rule = (TEAM / "rule_old_asas_discs.md").read_bytes()
    print("rule sha256", hashlib.sha256(rule).hexdigest(), flush=True)
    los = list(range(0, 360, 15))
    counts = {}
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(one_strip, lo): lo for lo in los}
        for f in cf.as_completed(futs):
            lo = futs[f]
            try:
                counts[f"{lo:03d}_{lo+15:03d}"] = f.result()
            except Exception as exc:
                print("strip failed", lo, repr(exc)[:300], flush=True)
    parts = sorted(PARTS.glob("rows_*.csv"))
    ds = []
    for f in parts:
        try:
            d = pd.read_csv(f, low_memory=False)
            if len(d):
                ds.append(d)
        except Exception as exc:
            print("bad part", f, exc, flush=True)
    allx = pd.concat(ds, ignore_index=True)
    allx.to_csv(OUT / "sample_raw.csv", index=False)
    print("TOTAL rows", len(allx), "unique", allx.source_id.nunique(), flush=True)
    print(allx.solution_type.value_counts().to_string(), flush=True)
    summary = {
        "raw_rows": int(len(allx)),
        "unique_sources": int(allx.source_id.nunique()),
        "solution_types": {str(k): int(v) for k, v in
                           allx.solution_type.value_counts().items()},
        "rule_sha256": hashlib.sha256(rule).hexdigest(),
        "strip_counts": counts,
        "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    (OUT / "sample_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("wrote sample_raw.csv summary", flush=True)


if __name__ == "__main__":
    main()
