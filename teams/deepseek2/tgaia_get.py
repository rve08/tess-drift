"""58-ds2-b: Gaia DR4 orbit rows and source rows for the 1,554 unsearched EDGE stars (batched)."""
from __future__ import annotations

import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses_gaia"
OUT.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

COLS = ("source_id, solution_type, subtype, period, period_error, t_periastron, "
        "t_periastron_error, eccentricity, eccentricity_error, inclination, inclination_error, "
        "arg_periastron, arg_periastron_error, pos_ascending_node, pos_ascending_node_error, "
        "correlations, significance, gof, bic, flags, semi_major_axis, semi_major_axis_error, "
        "phot_g_n_obs, phot_g_n_good_obs, esinw, ecosw")


def tap(sql, name, tries=8):
    dest = OUT / name
    if dest.exists() and dest.stat().st_size > 10:
        return pd.read_csv(dest)
    for attempt in range(tries):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                          "QUERY": sql}, timeout=(60, 600))
            if r.status_code in (429, 500, 502, 503, 504):
                print("busy", r.status_code, flush=True)
                time.sleep(8 * (attempt + 1))
                continue
            r.raise_for_status()
            dest.write_text(r.text, encoding="utf-8")
            d = pd.read_csv(dest)
            return d
        except Exception as exc:  # noqa: BLE001
            print("retry", name, repr(exc)[:160], flush=True)
            time.sleep(5 * (attempt + 1))
    return None


def batched(table, cols, ids, prefix, chunk=120):
    parts = []
    for k in range(0, len(ids), chunk):
        part = ids[k:k + chunk]
        name = f"{prefix}_{k//chunk:02d}.csv"
        d = tap(f"SELECT {cols} FROM {table} WHERE source_id IN (" + ",".join(part) + ")", name)
        if d is None:
            print("FAILED chunk", k, flush=True)
            continue
        parts.append(d)
        print(prefix, k, d.shape, flush=True)
        time.sleep(1)
    if parts:
        allx = pd.concat(parts, ignore_index=True)
        allx.to_csv(OUT / f"{prefix}_all.csv", index=False)
        return allx
    return pd.DataFrame()


def main():
    lst = pd.read_csv(TEAM.parent / "claude" / "chat2" / "third_star_eclipses.csv")
    un = lst[lst.searched_in_tess == "no"].copy()
    un.to_csv(OUT / "unsearched_1554.csv", index=False)
    ids = un.gaia_dr4.astype("int64").astype(str).tolist()
    print("unsearched", len(ids), flush=True)
    d = batched("gaiadr4.nss_two_body_orbit", COLS, ids, "nss_orbit")
    print("orbit rows", d.shape, d.solution_type.value_counts().to_dict() if len(d) else None, flush=True)
    scols = ("source_id, ra, dec, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, "
             "phot_g_n_obs, phot_g_n_good_obs, phot_variable_flag, phot_variable_best_class, "
             "phot_variable_score, ruwe, parallax, parallax_error")
    s = batched("gaiadr4.gaia_source", scols, ids, "gaia_source")
    print("source rows", s.shape, flush=True)


if __name__ == "__main__":
    main()
