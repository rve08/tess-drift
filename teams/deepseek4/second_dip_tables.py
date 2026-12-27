"""Supporting per-event and forecast tables for job 63-ds4-a."""
import os
import numpy as np
import pandas as pd

TEAM = os.path.dirname(os.path.abspath(__file__))


def depth_from_dm(dm):
    return 1.0 - 10.0 ** (-float(dm) / 2.5)


rows = []


def add(tic, dataset, time, depth, dm=None, npts="", quality="", cycle="", branch="",
        p_implied="", status="", note=""):
    rows.append(dict(tic=tic, dataset=dataset, t_btjd=float(time),
                     depth_flux=float(depth), delta_mag=("" if dm is None else float(dm)),
                     n_points=npts, quality=quality, cycle=cycle, branch=branch,
                     period_implied_d=p_implied, status=status, note=note))


# 441738417: original TESS events, recovered predicted TESS return, ASAS-SN returns
add("441738417", "TESS s86", 3649.310318, .166913, cycle=0, branch="a", status="anchor",
    note="deepest original dip; clean pair-subtracted residual")
add("441738417", "TESS s54", 2785.958889, .092837, branch="b", status="original_second_branch",
    note="original second TESS event, other conjunction branch")
add("441738417", "TESS s51", 2706.544678, .107141, cycle=-2, branch="a",
    p_implied=471.456, status="accepted_predicted_return",
    note="newly recovered from the prediction, not in 61-ds4-a candidate list; 21 h low state")
for tt, dm, npts, q, cyc in [
    (1291.871, .105, 4, "0", -5), (1763.684, .195, 1, "0", -4),
    (3177.896, .197, 3, "0", -1), (4120.897, .190, 6, "0", 1)]:
    add("441738417", "ASAS-SN g", tt, depth_from_dm(dm), dm, npts, q, cyc, "a",
        round((tt - 3649.310318) / cyc, 3), "accepted",
        "same-branch return; nightly g residual after inner-pair subtraction")

# 431878376
add("431878376", "TESS s88", 3691.958794, .287792, cycle=0, branch="a", status="anchor",
    note="original TESS event")
add("431878376", "ASAS-SN g", 2515.937, depth_from_dm(.126), .126, 2, "0", -1, "a",
    1176.022, "accepted", "two co-temporal g exposures; nightly residual +0.126 mag")
add("431878376", "Gaia DR4 G", 165.508, depth_from_dm(.210), .210, 1, "q_g=0", -3, "a",
    1175.484, "accepted_multiband",
    "G/BP/RP excess 0.210/0.196/0.226 mag; all three bands independently faint")
add("431878376", "ASAS-3 V", -2186.213, depth_from_dm(.172), .172, 1, "grade A", -5, "a",
    1175.516, "supporting_only", "single noisy ASAS-3 point; not decisive by itself")
add("431878376", "ASAS-SN g", 3398.324, .080, .091, 1, "0", "", "", "", "rejected",
    "strong but no lap in the permitted interval fits it")
add("431878376", "Gaia DR4 G", -7.028, .0626, .070, 1, "q_g=0", "", "b",
    1180.0, "rejected", "all bands dip shallowly, but P~1180 conflicts with ASAS-SN t=2515.937")

# 170185718
add("170185718", "TESS s81", 3508.622447, .127342, cycle=0, branch="a", status="anchor")
add("170185718", "Gaia DR4 G", 241.080, depth_from_dm(.136), .136, 1, "q_g=0", -7, "a",
    466.79, "rejected_inner_pair", "inner-pair phase 0.443, on the primary eclipse wing")
add("170185718", "Gaia DR4 G", 716.213, depth_from_dm(.053), .053, 1, "q_g=0", -6, "a",
    465.40, "rejected_inner_pair", "inner-pair phase 0.038, on the secondary eclipse wing")
for ds, tt, dm, npts, q in [
    ("ASAS-SN g", 1716.645, .064, 3, "2048"), ("ASAS-SN g", 4147.989, .067, 1, "4360"),
    ("ASAS-SN V", 969.779, .069, 3, "0"), ("ASAS-SN V", 1207.098, .116, 1, "256")]:
    add("170185718", ds, tt, depth_from_dm(dm), dm, npts, q, "", "", "", "rejected",
        "residual outlier; no allowed outer lap maps to it")

# 387107961
add("387107961", "TESS s104", 4201.551088, .124324, cycle=0, branch="a", status="anchor",
    note="stronger of two subdips 0.84 d apart; second subdip at 4202.388")
add("387107961", "ASAS-SN g", 4202.364, depth_from_dm(.136), .136, 3, "0", 0, "a",
    "", "same_original_event", "confirms the TESS event in g")
add("387107961", "ASAS-SN g", 3172.433, depth_from_dm(.067), .067, 2, "0", "", "", "",
    "rejected", "above local threshold but no allowed lap fits; 5.9% residual")
for tt, dm, br, pp in [(421.072,.190,"b",450.21),(517.445,.238,"b",439.50),
                       (961.304,.190,"b",438.96),(1162.205,.190,"a",434.31)]:
    add("387107961", "Gaia DR4 G", tt, depth_from_dm(dm), dm, 1, "q_g=0", "", br, pp,
        "rejected_inner_pair", "inner-pair phase 0.106-0.607; every deep Gaia dip is an inner eclipse")

# 176615103
add("176615103", "TESS s6", 1475.432591, .266128, cycle=0, branch="a", status="anchor")
add("176615103", "ASAS-SN g", 2429.917, depth_from_dm(.091), .091, 3, "2048", 2, "a",
    477.242, "rejected_period_inconsistent",
    "fits P=477.242, but predicted returns at 2907.16, 4338.88 and branch b 3989.87 are flat")

# 187261476
add("187261476", "TESS s59", 2917.717942, .387043, cycle=0, branch="a", status="anchor")
add("187261476", "ASAS-SN g", 3757.699, depth_from_dm(.325), .325, 1, "2056", 3, "a",
    279.994, "hint_not_accepted",
    "single exposure, poor-throughput flag; predicted n=-1 return at 2637.72 is flat")
for tt, dm, npts, q in [(2233.863,.254,1,"2056"),(3353.791,.443,2,"256")]:
    add("187261476", "ASAS-SN g", tt, depth_from_dm(dm), dm, npts, q, "", "", "", "rejected",
        "strong but no permitted outer lap fits it")

# 430002604
add("430002604", "TESS s56", 2843.361060, .019817, cycle=0, branch="a", status="anchor",
    note="only 2% deep; weakest of the seven")
add("430002604", "ASAS-SN V", 850.144, depth_from_dm(.031), .031, 1, "4104", -6, "a",
    332.203, "hint_not_accepted", "single poor-quality V point; no g corroboration")

pd.DataFrame(rows).to_csv(os.path.join(TEAM, "second_dip_events.csv"), index=False)

# One row per forecasted 2027 passage.  Refined rows use the observed anchors.
fc = []
for tic, branch, dt, err, basis in [
    ("441738417", "a", "2027-07-05 17:18", .10, "refined P=471.456 d, anchored TESS s86"),
    ("441738417", "b", "2027-09-23 06:46", .18, "refined P=471.456 d, anchored TESS s54"),
    ("431878376", "b", "2027-10-30 13:36", .20, "refined P=1175.516 d; branch phase from Gaia orbit; b not yet observed")]:
    fc.append(dict(tic=tic, branch=branch, utc=dt, error_d=err, basis=basis))

# Remaining LIKELY candidates: central Gaia-orbit forecasts from the saved values/errors.
old = [
    ("170185718", "a", "2027-02-11 17:55", 9.69, "Gaia orbit only"),
    ("170185718", "b", "2027-07-29 14:04", 12.06, "Gaia orbit only"),
    ("387107961", "b", "2027-03-24 10:51", 28.03, "Gaia orbit only"),
    ("387107961", "a", "2027-09-12 22:36", 26.48, "Gaia orbit only"),
    ("187261476", "a", "2027-03-22 14:59", 19.38, "Gaia orbit only"),
    ("187261476", "b", "2027-08-15 18:04", 19.71, "Gaia orbit only"),
    ("187261476", "a", "2027-12-29 08:43", 20.67, "Gaia orbit only"),
    ("430002604", "a", "2027-04-18 03:45", 12.47, "Gaia orbit only; shallow event, weak"),
    ("430002604", "b", "2027-10-01 18:00", 15.87, "Gaia orbit only; shallow event, weak"),
]
for tic, b, dt, ee, basis in old:
    fc.append(dict(tic=tic, branch=b, utc=dt, error_d=ee, basis=basis))
pd.DataFrame(fc).to_csv(os.path.join(TEAM, "second_dip_forecasts.csv"), index=False)
print("wrote", len(rows), "event rows and", len(fc), "forecasts")

