"""Gaia parameters and normal-eclipse duration ceiling for the top ten.

Queries tentative_parallax_bias, astrophysical radii/masses, and nss_masses
for the ten stars selected by old_asas_discs_followup.py.  Writes
followup/top10_duration.csv and top10_params_raw.csv.
"""
from __future__ import annotations

import pathlib
import time
from io import StringIO

import numpy as np
import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
FOLLOW = CACHE / "followup"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
RSUN_PER_AU = 215.032
YR_DAYS = 365.25


def query(sql, timeout=300, tries=20):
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
        print("retry", k, last, flush=True)
        time.sleep(min(60, 5 + 4 * k))
    raise RuntimeError(last)


def main():
    top = pd.read_csv(FOLLOW / "top10_selected.csv")
    ids = ",".join(str(int(x)) for x in top.source_id)
    sql = ("SELECT gs.source_id, gs.phot_g_mean_mag, gs.bp_rp, gs.parallax, "
           "gs.parallax_error, gs.tentative_parallax_bias, "
           "a.radius_gspphot, a.radius_flame, a.mass_gspphot, a.mass_flame, "
           "a.lum_flame, a.teff_gspphot, a.logg_gspphot, a.distance_gspphot, "
           "a.absmag_g_gspphot "
           "FROM gaiadr4.gaia_source gs LEFT JOIN gaiadr4.ap_xp a "
           "ON a.source_id=gs.source_id WHERE gs.source_id IN (" + ids + ")")
    raw = query(sql)
    (FOLLOW / "top10_gaia_params_raw.csv").write_text(raw, encoding="utf-8")
    gp = pd.read_csv(StringIO(raw))
    # nss_masses; tolerate absence
    try:
        msql = ("SELECT source_id, m1, m1_lower, m1_upper, m2, m2_lower, m2_upper, "
                "fluxratio, fluxratio_lower, fluxratio_upper, combination_method "
                "FROM gaiadr4.nss_masses WHERE source_id IN (" + ids + ")")
        mraw = query(msql)
        (FOLLOW / "top10_nss_masses_raw.csv").write_text(mraw, encoding="utf-8")
        mm = pd.read_csv(StringIO(mraw))
        # multiple rows per source? choose by largest m1 if duplicates: keep first
        mm = mm.drop_duplicates("source_id", keep="first")
    except Exception as exc:
        print("nss_masses failed", repr(exc)[:200], flush=True)
        mm = pd.DataFrame(columns=["source_id", "m1", "m2", "fluxratio"])
    d = gp.merge(mm, on="source_id", how="left")
    keepcols = ["source_id", "P0", "sigma_P", "p", "p_date", "p_lap", "S_obs",
                "depth_mag", "depth_flux_pct", "n_in", "n_out", "n_laps_in",
                "n_laps_positive"]
    d = top[keepcols].merge(d, on="source_id", how="left")
    d["parallax_corrected"] = d["parallax"] - d.tentative_parallax_bias
    # total mass: Gaia NSS mass sum; else 2x primary estimate; else 1 Msun total
    m1 = pd.to_numeric(d.get("m1"), errors="coerce")
    m2 = pd.to_numeric(d.get("m2"), errors="coerce")
    mp = pd.to_numeric(d.get("mass_gspphot"), errors="coerce")
    mf = pd.to_numeric(d.get("mass_flame"), errors="coerce")
    mprim = mp.where(mp.notna() & (mp > 0), mf)
    mtot = m1 + m2
    mtot = mtot.where(mtot.notna() & (mtot > 0), 2.0 * mprim)
    mtot = mtot.fillna(2.0)
    d["Mtot_used_Msun"] = mtot
    d["Mtot_source"] = np.where(m1.notna() & m2.notna() & ((m1 + m2) > 0),
                                "nss_masses", np.where(mprim.notna(), "2x primary", "assumed 2 Msun"))
    P = pd.to_numeric(d.P0, errors="coerce")
    a_au = (mtot * (P / YR_DAYS) ** 2) ** (1.0 / 3.0)
    d["a_AU"] = a_au
    d["a_Rsun"] = a_au * RSUN_PER_AU
    R1 = pd.to_numeric(d.get("radius_gspphot"), errors="coerce")
    R1 = R1.where(R1.notna() & (R1 > 0), pd.to_numeric(d.get("radius_flame"), errors="coerce"))
    d["R1_used_Rsun"] = R1
    # approximate main-sequence R2 from m2; if no m2, assume 1 Rsun
    R2 = np.where(np.isfinite(m2) & (m2 > 0), np.maximum(m2, 0.1) ** 0.8, 1.0)
    d["R2_ms_approx_Rsun"] = R2
    # durations in days
    x_ms = np.clip((R1 + R2) / d.a_Rsun, 0, 0.999)
    x_pt = np.clip(R1 / d.a_Rsun, 0, 0.999)
    d["T_normal_MS_days"] = (P / np.pi) * np.arcsin(x_ms)
    d["T_point_companion_days"] = (P / np.pi) * np.arcsin(x_pt)
    d["T_contact_ceiling_days"] = (P / np.pi) * np.arcsin(0.76)
    d["rule_window_days"] = np.clip(0.10 * P, 3.0, 40.0)
    d["R_occultor_at_rule_window_Rsun"] = np.pi * d.a_Rsun * d.rule_window_days / P
    d["R_occ_over_R1"] = d.R_occultor_at_rule_window_Rsun / R1
    d["rule_window_over_T_MS"] = d.rule_window_days / d.T_normal_MS_days
    d.to_csv(FOLLOW / "top10_duration.csv", index=False)
    print(d[["source_id", "P0", "parallax_corrected", "R1_used_Rsun",
             "Mtot_used_Msun", "a_AU", "T_normal_MS_days", "T_contact_ceiling_days",
             "rule_window_days", "R_occultor_at_rule_window_Rsun",
             "rule_window_over_T_MS"]].to_string())


if __name__ == "__main__":
    main()
