"""Compile Round-1d checkpoints into the three extended deliverable tables.

The ephemeris fitting and frozen rule are exactly the Round-1 functions from
make_tables.py; no thresholds or models are changed for the extra stars.
"""

from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

import injection as inj
import make_tables as mt


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache"
CKPT = CACHE / "round1d_checkpoints"
CATALOG = ROOT / "data" / "extended.csv"


def main():
    cat = pd.read_csv(CATALOG, dtype={"tic": int})
    tics = [int(x) for x in cat["tic"]]
    times_rows, flag_rows, failed_rows, details = [], [], [], []
    missing = []
    for tic in tics:
        ck = CKPT / f"{tic}.json"
        if not ck.exists():
            missing.append(tic)
            continue
        with open(ck, "r", encoding="utf-8") as handle:
            res = json.load(handle)
        status = res["status"]
        mm = pd.DataFrame(res["measurements"])
        failed_reason = None
        if len(mm) == 0:
            failed_reason = str(status.get("reason") or "no usable measurement")
        else:
            eph, m, beta = mt.fit_shared_ephemeris(mm)
            if eph is None or not np.isfinite(eph["P_d"]) or eph["P_d"] <= 0:
                if len(mm) == 1:
                    failed_reason = ("only 1 usable primary sector time; at least 2 "
                                     "are needed for the shared linear ephemeris")
                else:
                    failed_reason = "shared linear ephemeris fit failed"
            else:
                for _, r in m.iterrows():
                    times_rows.append(dict(
                        tic=int(tic), type=str(r["type"]).strip(),
                        sector=int(r["sector"]), time_btjd=float(r["time_btjd"]),
                        cycle=int(r["cycle"]), oc_seconds=float(r["oc_seconds"]),
                        err_seconds=float(r["err_seconds"]),
                        n_eclipses=int(r["n_eclipses"]),
                    ))
                ev = inj.evaluate(mm)
                if ev["flagged"]:
                    best = "quad" if ev["dbic_quad"] >= ev["dbic_sin"] else "sin"
                    note = (f"flagged: n_p={ev['n_p']}; best={best} "
                            f"dbic={ev['dbic']:.1f}; loo_min={ev['min_loo']:.1f}; "
                            f"p2p/med_err={ev['p2p']/ev['mederr']:.1f}; "
                            f"shared={ev['n_shared']}; r_ps={ev['r_ps']:.3f}")
                else:
                    fails = []
                    if not ev["rule1"]:
                        fails.append(f"n_p={ev['n_p']}<7")
                    if not ev["rule2"]:
                        fails.append(
                            f"dbic={ev['dbic']:.1f}<=20"
                            if np.isfinite(ev["dbic"])
                            else "dbic undefined (too few primary sectors)"
                        )
                    if not ev["rule3"]:
                        fails.append(f"p2p/med_err={ev['p2p']/ev['mederr']:.1f}<5")
                    if not ev["rule4"]:
                        fails.append(
                            f"loo_min={ev['min_loo']:.1f}<=10"
                            if np.isfinite(ev["min_loo"])
                            else "loo_min undefined"
                        )
                    note = "not flagged: " + ", ".join(fails)
                flag_rows.append(dict(
                    tic=int(tic), **{"class": ev["cls"]},
                    delta_bic=float(ev["dbic"]),
                    peak_to_peak_s=float(ev["p2p"]),
                    median_err_s=float(ev["mederr"]),
                    r_ps=float(ev["r_ps"]) if np.isfinite(ev["r_ps"]) else np.nan,
                    note=note,
                ))
                details.append(dict(tic=int(tic), **{
                    k: (bool(v) if isinstance(v, (bool, np.bool_)) else v)
                    for k, v in ev.items()
                }))
        if failed_reason is not None:
            failed_rows.append(dict(tic=int(tic), reason=failed_reason))
            flag_rows.append(dict(
                tic=int(tic), **{"class": "N"}, delta_bic=np.nan,
                peak_to_peak_s=np.nan, median_err_s=np.nan, r_ps=np.nan,
                note=f"not flagged: no usable primary timing ({failed_reason})",
            ))
    if missing:
        print(f"WARNING: {len(missing)} stars have no checkpoint and are omitted: "
              f"{missing[:10]}", flush=True)
    times = pd.DataFrame(times_rows)
    cols = ["tic", "type", "sector", "time_btjd", "cycle", "oc_seconds",
            "err_seconds", "n_eclipses"]
    if len(times):
        times = times[cols]
        o = times["type"].map({"p": 0, "s": 1})
        times = times.assign(_o=o).sort_values(["tic", "_o", "sector"]).drop(columns="_o")
    else:
        times = pd.DataFrame(columns=cols)
    times.to_csv(TEAM / "times_extended.csv", index=False, float_format="%.10f")
    flags = pd.DataFrame(flag_rows)[
        ["tic", "class", "delta_bic", "peak_to_peak_s", "median_err_s", "r_ps", "note"]
    ]
    flags.to_csv(TEAM / "flags_extended.csv", index=False, float_format="%.6f")
    pd.DataFrame(failed_rows, columns=["tic", "reason"]).to_csv(
        TEAM / "failed_extended.csv", index=False
    )
    pd.DataFrame(details).to_csv(CACHE / "extended_flag_details.csv",
                                 index=False, float_format="%.6f")
    print(f"times rows={len(times)} stars={times.tic.nunique() if len(times) else 0}; "
          f"flags rows={len(flags)} classes={flags['class'].value_counts().to_dict()}; "
          f"failed={len(failed_rows)}")
    return times, flags


if __name__ == "__main__":
    main()
