"""51-ds3-a: fetch the extra Gaia DR4 columns needed for the all-194 right-measure job.

Only fetches data; no analysis.  Inputs are deepseek1's 194 VIMO source ids.
"""
from __future__ import annotations

import pathlib
import time

import pandas as pd
import requests

TEAM = pathlib.Path(__file__).resolve().parent
D = TEAM / "cache" / "right_measure_194"
D.mkdir(parents=True, exist_ok=True)
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"


def tap(sql, name):
    dest = D / name
    if dest.exists() and dest.stat().st_size > 50:
        print("cached", name, dest.stat().st_size, flush=True)
        return
    for k in range(5):
        try:
            r = requests.get(TAP, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                          "FORMAT": "csv", "QUERY": sql},
                             timeout=(30, 300))
            print(name, r.status_code, len(r.content), flush=True)
            if r.status_code == 200 and len(r.content) > 50:
                dest.write_text(r.text, encoding="utf-8")
                return
            print(r.text[:300])
        except Exception as exc:
            print("retry", name, repr(exc)[:200], flush=True)
        time.sleep(5 * (k + 1))
    raise SystemExit("TAP failed " + name)


def main():
    g = pd.read_csv(TEAM.parent / "deepseek" / "gaia_194.csv", dtype={"source_id": str})
    ids = ",".join(g.source_id)
    tap("SELECT source_id, tentative_parallax_bias, phot_g_mean_mag, "
        "phot_g_mean_flux, phot_g_mean_flux_error, phot_bp_mean_mag, "
        "phot_bp_mean_flux, phot_bp_mean_flux_error, phot_rp_mean_mag, "
        "phot_rp_mean_flux, phot_rp_mean_flux_error, bp_rp, ebpminrp, ag, teff, "
        "parallax, parallax_error, logg, mh, ruwe, astrometric_gof_al "
        "FROM gaiadr4.gaia_source WHERE source_id IN (" + ids + ")",
        "extra_gaia_source.csv")
    tap("SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN (" + ids + ")",
        "vari_eclipsing_binary_all.csv")
    a = pd.read_csv(D / "extra_gaia_source.csv")
    b = pd.read_csv(D / "vari_eclipsing_binary_all.csv")
    print("rows gaia_source", len(a), "vari_eb", len(b), flush=True)


if __name__ == "__main__":
    main()
