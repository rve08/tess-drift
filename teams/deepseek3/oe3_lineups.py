"""63-ds3-a: own Gaia DR4 outer-orbit line-up dates (u=90,270) for seven dip targets."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
C = TEAM / "cache" / "odd_eclipses" / "seven_dips"
NSS = TEAM.parent / "deepseek2" / "cache" / "triple_eclipses_gaia" / "nss_orbit_all.csv"
GD = TEAM.parent / "deepseek2" / "cache" / "triple_eclipses_gaia" / "gaia_dates_1554.csv"
IDS = {
    "441738417": 1655316649698547456, "170185718": 2071793203160079488,
    "387107961": 6439558201924841600, "176615103": 3218288096622787712,
    "187261476": 200346136869087616, "430002604": 2179412645344498944,
    "431878376": 5714116987015726464,
}
DIPS = {"441738417": [2785.96, 3649.31], "170185718": [3508.62],
        "387107961": [4201.55, 4202.39], "176615103": [1475.43],
        "187261476": [2917.72], "430002604": [2843.36], "431878376": [3691.96]}
TID = {v: k for k, v in IDS.items()}


def lineup_times_for_branch(P, e, om_deg, tp_gaia, t_center):
    """Times of u=om+nu=90,270 nearest t_center: (u0, time, n)."""
    om = np.radians(om_deg)
    tp = tp_gaia + 936.875
    out = []
    for u0 in (90.0, 270.0):
        nu0 = np.radians(u0 - om_deg)
        E0 = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu0 / 2), np.sqrt(1 + e) * np.cos(nu0 / 2))
        if E0 < 0:
            E0 += 2 * np.pi
        M0 = (E0 - e * np.sin(E0)) % (2 * np.pi)
        tbase = tp + M0 / (2 * np.pi) * P
        n = round((t_center - tbase) / P)
        out.append((u0, tbase + n * P, n))
    return out


def main():
    a = pd.read_csv(NSS, dtype={"source_id": str})
    for col in ["period", "period_error", "eccentricity", "eccentricity_error",
                "arg_periastron", "arg_periastron_error", "t_periastron", "t_periastron_error",
                "significance", "inclination"]:
        a[col] = pd.to_numeric(a[col], errors="coerce")
    a = a[a.source_id.isin([str(x) for x in IDS.values()]) & (a.solution_type == "Orbital")].copy()
    a = a.sort_values("period").drop_duplicates("source_id", keep="last")
    gd = pd.read_csv(GD)
    rows = []
    for tic, sid in IDS.items():
        orb = a[a.source_id == str(sid)].iloc[0]
        P, e, om, tp = orb.period, orb.eccentricity, orb.arg_periastron, orb.t_periastron
        # sample distribution for error by MC
        rng = np.random.default_rng(12345)
        nsim = 5000
        Ps = rng.normal(P, orb.period_error, nsim)
        es = rng.normal(e, orb.eccentricity_error, nsim)
        es = np.clip(es, 1e-4, 0.97)
        oms = rng.normal(om, orb.arg_periastron_error, nsim)
        tps = rng.normal(tp, orb.t_periastron_error, nsim)
        for dip in DIPS[tic]:
            branch = lineup_times_for_branch(P, e, om, tp, dip)
            for u0, t_nom, n_nom in branch:
                # MC times near same branch: solve target true anomaly for samples, then add n_nom*P
                oms_r = np.radians(oms)
                nu0 = np.radians(u0) - oms_r
                E0 = 2 * np.arctan2(np.sqrt(1 - es) * np.sin(nu0 / 2), np.sqrt(1 + es) * np.cos(nu0 / 2))
                E0 = np.where(E0 < 0, E0 + 2 * np.pi, E0)
                M0 = (E0 - es * np.sin(E0)) % (2 * np.pi)
                tsamp = (tps + 936.875) + M0 / (2 * np.pi) * Ps + n_nom * Ps
                # if sample near a different branch due to large errors, leave as is (small)
                sig = float(np.std(tsamp, ddof=1))
                dt = float(dip - t_nom)
                z = dt / sig if sig > 0 else np.nan
                p_rand = min(1.0, 4 * abs(dt) / P)
                p_rand3 = min(1.0, 4 * 3 * sig / P)
                rows.append(dict(tic=tic, source_id=str(sid), u=u0, dip_btjd=dip,
                                 lineup_btjd=float(t_nom), lineup_sigma_d=sig,
                                 P_outer=float(P), e=float(e),
                                 dt_days=dt, z=float(z), p_rand=float(p_rand),
                                 p_rand_3sigma=float(p_rand3), n_cycle=int(n_nom)))
    out = pd.DataFrame(rows)
    out["abs_dt"] = out.dt_days.abs()
    # nearest line-up per dip (could be any of the two u branches)
    near = out.sort_values("abs_dt").groupby(["tic", "dip_btjd"]).first().reset_index()
    out.to_csv(C / "lineups_all.csv", index=False)
    near.to_csv(C / "lineups_nearest.csv", index=False)
    pd.set_option("display.width", 300)
    print(near[["tic", "dip_btjd", "u", "lineup_btjd", "lineup_sigma_d", "dt_days", "z",
                "p_rand", "p_rand_3sigma", "P_outer"]].to_string(index=False))
    print("\nall branches close to dips:")
    print(out.sort_values(["tic", "dip_btjd", "abs_dt"]).groupby(["tic", "dip_btjd"]).head(4)[
        ["tic", "dip_btjd", "u", "lineup_btjd", "lineup_sigma_d", "dt_days", "z", "p_rand"]].to_string(index=False))


if __name__ == "__main__":
    main()
