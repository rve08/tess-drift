"""Round 2: re-time the shortlist with SAP_FLUX instead of PDCSAP_FLUX.

The timing pipeline and frozen rule are unchanged; only the flux/error
columns read from each cached SPOC 120-s light curve are switched to
SAP_FLUX/SAP_FLUX_ERR.  Writes sap_times.csv, sap_flags.csv and support
tables under cache/.
"""

from __future__ import annotations

import pathlib
import time

import numpy as np
import pandas as pd

import injection as inj
import make_tables as mt
import run_measure as rm


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache"


def main():
    sl = pd.read_csv(ROOT / "shortlist.csv", dtype={"tic": int})
    tics = sl["tic"].tolist()
    t0 = time.monotonic()
    statuses, measurements, diagnostics = [], [], []
    for i, tic in enumerate(tics):
        res = rm.process_star(int(tic), flux_column="SAP_FLUX",
                              err_column="SAP_FLUX_ERR")
        statuses.append(res["status"])
        measurements.extend(res["measurements"])
        diagnostics.extend(res["diagnostics"])
        print(f"[{i+1}/{len(tics)}] {tic} p={res['status'].get('n_primary', 0)} "
              f"s={res['status'].get('n_secondary', 0)} "
              f"({time.monotonic()-t0:.0f}s)", flush=True)
    st = pd.DataFrame(statuses)
    st.to_csv(CACHE / "sap_status.csv", index=False)
    mmall = pd.DataFrame(measurements)
    mmall.to_csv(CACHE / "sap_measurements.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(CACHE / "sap_diagnostics.csv", index=False)

    times_rows, flag_rows, detail_rows = [], [], []
    for tic in tics:
        mm = mmall[mmall["tic"] == tic].copy() if len(mmall) else mmall.copy()
        ev = inj.evaluate(mm)
        # Also get full ephemeris and convert measured rows to deliverable form
        if len(mm) and np.isfinite(ev.get("P_d", np.nan)):
            eph, m, beta = mt.fit_shared_ephemeris(mm)
            for _, r in m.iterrows():
                times_rows.append(dict(
                    tic=int(tic), type=str(r["type"]).strip(),
                    sector=int(r["sector"]), time_btjd=float(r["time_btjd"]),
                    cycle=int(r["cycle"]), oc_seconds=float(r["oc_seconds"]),
                    err_seconds=float(r["err_seconds"]),
                    n_eclipses=int(r["n_eclipses"]),
                ))
        flag_rows.append(dict(
            tic=int(tic), **{"class": ev["cls"]},
            delta_bic=ev["dbic"], peak_to_peak_s=ev["p2p"],
            median_err_s=ev["mederr"], r_ps=ev["r_ps"],
            note=(f"SAP_FLUX; flagged={ev['flagged']}; n_p={ev['n_p']}; "
                  f"n_s={ev['n_s']}; n_shared={ev['n_shared']}; "
                  f"min_loo={ev['min_loo']:.3f}; rule1={ev['rule1']}; "
                  f"rule2={ev['rule2']}; rule3={ev['rule3']}; rule4={ev['rule4']}"),
        ))
        detail_rows.append(dict(
            tic=int(tic), **{k: (v if not isinstance(v, (np.bool_,))
                                 else bool(v)) for k, v in ev.items()},
        ))
    times = pd.DataFrame(times_rows)
    cols = ["tic", "type", "sector", "time_btjd", "cycle", "oc_seconds",
            "err_seconds", "n_eclipses"]
    if len(times):
        times = times[cols]
        o = times["type"].map({"p": 0, "s": 1})
        times = times.assign(_o=o).sort_values(["tic", "_o", "sector"]).drop(columns="_o")
    else:
        times = pd.DataFrame(columns=cols)
    times.to_csv(TEAM / "sap_times.csv", index=False, float_format="%.10f")
    flags = pd.DataFrame(flag_rows)[
        ["tic", "class", "delta_bic", "peak_to_peak_s", "median_err_s", "r_ps", "note"]
    ]
    flags.to_csv(TEAM / "sap_flags.csv", index=False, float_format="%.6f")
    pd.DataFrame(detail_rows).to_csv(CACHE / "sap_flag_details.csv", index=False,
                                     float_format="%.6f")
    print("SAP times rows", len(times), "stars", times.tic.nunique() if len(times) else 0)
    print(flags[["tic", "class", "delta_bic", "peak_to_peak_s",
                 "median_err_s", "r_ps"]].to_string(index=False))


if __name__ == "__main__":
    main()
