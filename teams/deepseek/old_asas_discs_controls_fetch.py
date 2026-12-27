"""Fetch Gaia DR4 orbit rows for the three forced controls (no selection cuts).

Rule: rule_old_asas_discs.md; controls are included whether or not they pass
the G / inclination / period cuts.  Writes controls_raw.csv.
"""
from __future__ import annotations

import pathlib
import time
from io import StringIO

import pandas as pd
import requests

from old_asas_discs_sample import COLS, TAP

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
IDS = ["5593826360487373696", "5404908173836312448", "427087807010098048"]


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
    cols = " ".join(COLS.split())
    sql = ("SELECT " + cols + " FROM gaiadr4.nss_two_body_orbit AS n "
           "JOIN gaiadr4.gaia_source AS gs ON gs.source_id = n.source_id "
           "WHERE n.source_id IN (" + ",".join(IDS) + ") ORDER BY n.source_id")
    txt = query(sql)
    d = pd.read_csv(StringIO(txt), low_memory=False)
    d.to_csv(CACHE / "controls_raw.csv", index=False)
    print(d[["source_id", "solution_type", "period", "period_error", "inclination",
             "gs_dec", "phot_g_mean_mag", "significance"]].to_string())
    # also fetch the gaia_source rows without any orbit (so we can say why not)
    gsql = ("SELECT gs.source_id, gs.ra, gs.dec, gs.phot_g_mean_mag, gs.parallax, "
            "gs.bp_rp, gs.phot_variable_best_class FROM gaiadr4.gaia_source AS gs "
            "WHERE gs.source_id IN (" + ",".join(IDS) + ") ORDER BY gs.source_id")
    txt2 = query(gsql)
    (CACHE / "controls_gaia_source.csv").write_text(txt2, encoding="utf-8")
    print(txt2[:1000])


if __name__ == "__main__":
    main()
