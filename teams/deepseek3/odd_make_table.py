"""Assemble odd_long_eclipsers.csv: all 89 stars with TESS, Gaia-photometry and RV numbers."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent

L = pd.read_csv(TEAM.parent / "claude" / "chat2" / "long_eclipses.csv",
                dtype={"gaia_dr4": str, "tic": str})
L["tic_s"] = L["tic"].fillna("").str.replace(".0", "", regex=False)
WEIGHED = {"394277090", "357031563", "287996698", "283270571", "196433833",
           "143149326", "9825807", "283027405", "107947020", "100527598", "400590337"}
sub = L[~L["tic_s"].isin(WEIGHED)].reset_index(drop=True)

T = pd.read_csv(TEAM / "odd_tess_stars.csv", dtype={"tic": str})
G = pd.read_csv(TEAM / "odd_gaia_summary.csv", dtype={"tic": str})
F = pd.read_csv(TEAM / "odd_tess_fold_scan.csv", dtype={"tic": str}).rename(
    columns={"phase": "fold_phase", "depth": "fold_depth", "snr": "fold_snr", "base": "fold_base"})
H = pd.read_csv(TEAM / "odd_tess_halfphase.csv", dtype={"tic_s": str})
S = pd.read_csv(TEAM / "odd_tess_events_quality.csv", dtype={"tic_s": str})
D = pd.read_csv(TEAM / "odd_extra_dips_classified.csv", dtype={"tic": str})
GS = pd.read_csv(TEAM / "cache" / "odd" / "gaia" / "gaia_source_89.csv")
E = pd.read_csv(TEAM.parent / "claude" / "shared" / "check_long_eclipses_events.csv",
                dtype={"g": str, "tic": str})
E["g"] = E["g"].astype(str)
notes = (E[E.note.notna()].groupby("g").note.first().to_dict())
WEIGHED_ODD = {
    "135917659": "known dark-disc candidate (claude2 dark_disc_135917659.md); no TESS event in shared table",
    "218256281": "known OPEN in weigh_long_eclipses.md (18 Suns); TESS flat-bottom primary; shallow secondary at phase 0.50",
    "346695400": "known OPEN in weigh_long_eclipses.md (24 Suns); flat-bottom primary; secondary at phase 0.57 seen",
    "421786453": "claude1 noted a ~10-d fade filling half a sector; TESS/QLP fit is edge-limited; not new",
    "358743642": "claude1: ASAS-SN date weak; TESS shows no eclipse at the listed date",
    "103099031": "claude1: ASAS-SN date weak; TESS shows no eclipse at the listed date",
    "147649278": "claude2 explained: giant in front of a small bright star; our BP/RP ratio 2.47 follows",
}

# aggregate folded half-phase scan
if len(H):
    H["snr_ok"] = H["snr"].replace([np.inf, -np.inf], np.nan)
    hg = H.groupby("tic_s").agg(half_depth_max=("depth", "max"), half_snr_max=("snr_ok", "max"),
                                half_depth_med=("depth", "median"), half_n=("depth", "size")).reset_index()
else:
    hg = pd.DataFrame(columns=["tic_s", "half_depth_max", "half_snr_max", "half_depth_med", "half_n"])

# aggregate good-event depth range and count
good = S[S.good]
egd = good.groupby("tic_s").agg(good_n=("depth_fit", "size"), good_dmin=("depth_fit", "min"),
                                 good_dmax=("depth_fit", "max"), good_Tmin=("T14_d", "min"),
                                 good_Tmax=("T14_d", "max")).reset_index()

out = sub.copy()
out["gaia_dr4"] = out["gaia_dr4"].astype(str)
out["event_file_note"] = out["gaia_dr4"].map(notes)
for df in [T, G]:
    df["gaia_dr4"] = df["gaia_dr4"].astype(str)
GS["source_id"] = GS["source_id"].astype(str)
# merge by gaia id (some tic are blank)
ticmap = L[L["tic_s"] != ""].drop_duplicates("tic_s").set_index("tic_s")["gaia_dr4"].to_dict()
F["gaia_dr4"] = F["tic"].astype(str).map(ticmap)
for i, df in enumerate([T, G, F]):
    out = out.merge(df, on="gaia_dr4", how="left", suffixes=("", f"_{i}"))
for i, df in enumerate([hg, egd]):
    out = out.merge(df, on="tic_s", how="left", suffixes=("", f"_h{i}"))
out = out.merge(GS, left_on="gaia_dr4", right_on="source_id", how="left")

# extra dip count (all) and classification
if len(D):
    exn = D.groupby("tic").agg(extra_class_n=("tc", "size"), extra_unrelated_n=("related", lambda s: int((~s).sum())),
                               extra_max_snr=("snr", "max")).reset_index().rename(columns={"tic": "tic_s"})
    out = out.merge(exn, on="tic_s", how="left")

# flags
flags = []
for _, r in out.iterrows():
    f = []
    if pd.isna(r.get("tess_events")) or r.get("tess_events", 0) == 0:
        note = r.get("event_file_note")
        f.append("no light" if isinstance(note, str) else "no TESS event")
    if pd.notna(r.get("tess_good_events")) and r.get("tess_good_events", 0) > 0:
        if r.get("tess_q", 1) < 0.16:
            f.append("flat-bottom")
        if r.get("tess_T14", 0) > 2:
            f.append("long-eclipse")
        if abs(r.get("tess_asym", 0)) > 0.2:
            f.append("asym")
        if pd.notna(r.get("good_dmin")) and pd.notna(r.get("good_dmax")) and r.get("good_n", 0) >= 2:
            if (r["good_dmax"] - r["good_dmin"]) / max(r["tess_depth"], 1e-6) > 0.15:
                f.append("depth-varies")
    if pd.notna(r.get("fold_snr")) and r.get("fold_snr", 0) > 5:
        if r.get("tess_depth", 0) > 0 and r.get("fold_depth", 0) / r["tess_depth"] < 0.25:
            f.append("faint-2nd")
        else:
            f.append("2nd-eclipse")
    elif pd.notna(r.get("tess_good_events")) and r.get("tess_good_events", 0) > 0:
        f.append("no-2nd-in-fold")
    if pd.notna(r.get("extra_dips_n")) and r.get("extra_dips_n", 0) > 0:
        f.append("extra-dip")
    if pd.notna(r.get("bp_over_rp")):
        if r["bp_over_rp"] < 0.7 or r["bp_over_rp"] > 1.5:
            f.append("colour-extreme")
    if r["tic_s"] in WEIGHED_ODD:
        f.append("known/explained")
    flags.append("; ".join(f))
out["flags"] = flags
out["known_note"] = out["tic_s"].map(WEIGHED_ODD)

# select and order columns
keep = ["tic_s", "gaia_dr4", "name", "G", "lap_d", "lap_err", "eclipse_btjd", "date_err",
        "clock_from", "depth_pct", "length_d", "second_phase", "second_depth_pct",
        "tess_eclipses", "faint_laps", "covered_laps", "signal", "stretch", "tilt",
        "gaia_wrong_period_d",
        "tess_events", "tess_good_events", "tess_depth", "tess_depth_min", "tess_depth_max",
        "tess_T14", "tess_q", "tess_qin", "tess_qout", "tess_asym", "tess_chi2red",
        "good_n", "good_dmin", "good_dmax", "good_Tmin", "good_Tmax",
        "fold_phase", "fold_depth", "fold_snr", "half_depth_max", "half_snr_max", "half_depth_med", "half_n",
        "second_fits", "second_good", "second_covered", "second_depth_med", "second_snr_med",
        "extra_dips_n", "extra_dip_time", "extra_dip_depth", "extra_dip_width", "extra_class_n", "extra_unrelated_n",
        "n_phot", "g_depth", "bp_depth", "rp_depth", "bp_over_rp", "g_scan_snr", "g_low_outliers",
        "n_rv", "rv_median_err", "rv_std", "rv_ptp", "rv_wrms",
        "event_file_note", "flags", "known_note"]
keep = [k for k in keep if k in out.columns]
out[keep].to_csv(TEAM / "odd_long_eclipsers.csv", index=False)
# summary of flags
print("rows", len(out))
print(out["flags"].value_counts().head(30).to_string())
print("candidate flags", out[out["flags"].str.contains("flat-bottom|long-eclipse|asym|depth-varies|faint-2nd|no-2nd|extra-dip|colour-extreme", na=False)][["tic_s", "gaia_dr4", "flags"]].to_string(index=False))
