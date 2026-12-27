"""Job 66-ds4-a: merge Gaia nss_masses weights, add verdicts and 2027 dates."""
import os
import numpy as np
import pandas as pd
import datetime

TEAM = os.path.dirname(os.path.abspath(__file__))
TICS = ["130730352", "221722175", "134357753", "259983537", "363084592", "282622566"]
BTJD_2027 = 2461406.5 - 2457000.0
BTJD_2028 = BTJD_2027 + 365.0


def btjd_to_str(x):
    dt = datetime.datetime(2000, 1, 1, 12, 0) + datetime.timedelta(days=float(x) + 2457000.0 - 2451545.0)
    return dt.strftime("%Y-%m-%d %H:%M")


def next_dates(t0, P, nd=2):
    n0 = int(np.ceil((BTJD_2027 - t0) / P))
    return "; ".join("%s (n=%d, BTJD %.2f)" % (btjd_to_str(t0 + n * P), n, t0 + n * P)
                     for n in range(n0, n0 + nd))


def overlap_frac(d, k):
    """Fraction of a unit-radius disc covered by a disc of radius k at separation d."""
    if d >= 1 + k:
        return 0.0
    if d <= abs(1 - k):
        return min(1.0, k * k)
    t1 = k * k * np.arccos(np.clip((d * d + k * k - 1) / (2 * d * k), -1, 1))
    t2 = np.arccos(np.clip((d * d + 1 - k * k) / (2 * d), -1, 1))
    t3 = 0.5 * np.sqrt(np.clip((-d + k + 1) * (d + k - 1) * (d - k + 1) * (d + k + 1), 0, None))
    return float((t1 + t2 - t3) / np.pi)


def main():
    d = pd.read_csv(os.path.join(TEAM, "full_check.csv"), dtype={"tic": str}).set_index("tic")
    ms = pd.read_csv(os.path.join(TEAM, "full_check_gaia_masses.csv"))
    info = pd.read_csv(os.path.join(TEAM, "next_400_info.csv"), dtype={"tic": str}).set_index("tic")
    nss = pd.read_csv(os.path.join(TEAM, "full_check_gaia_nss_raw.csv"))
    extra = {}
    for tic in TICS:
        r = d.loc[tic]
        sid = int(info.loc[tic, "gaia_dr4"])
        mm = ms[(ms.source_id == sid) & (ms.combination_method.astype(str).str.startswith("ORBITAL"))]
        if len(mm) == 0:
            continue
        mm = mm.iloc[0]
        orb = nss[(nss.source_id == sid) & (nss.solution_type == "Orbital")].sort_values("period").iloc[-1]
        m1 = float(mm.m1); m2 = float(mm.m2) if np.isfinite(mm.m2) else np.nan
        fl = float(mm.fluxratio) if np.isfinite(mm.fluxratio) else np.nan
        e = float(orb.eccentricity); om = np.radians(float(orb.arg_periastron))
        P = float(orb.period)
        rec = dict(m1_gaia=m1, m1_lo=float(mm.m1_lower), m1_hi=float(mm.m1_upper),
                   m2_gaia=m2, m2_lo=float(mm.m2_lower),
                   m2_hi=float(mm.m2_upper) if np.isfinite(mm.m2_upper) else np.nan,
                   fluxratio_gaia=fl,
                   fluxratio_lo=float(mm.fluxratio_lower) if np.isfinite(mm.fluxratio_lower) else np.nan,
                   fluxratio_hi=float(mm.fluxratio_upper) if np.isfinite(mm.fluxratio_upper) else np.nan,
                   mass_method=str(mm.combination_method), mass_flag=str(mm.flag))
        # geometry with the Gaia masses (only when m2 is a value)
        if np.isfinite(m2) and np.isfinite(fl):
            mt = m1 + m2
            a = (mt * (P / 365.25) ** 2) ** (1.0 / 3.0)
            # use the branch nearest the dip (u from row), nu = u - omega
            u = float(r.lineup_branch_u)
            nu = np.radians(u) - om
            v = 2 * np.pi * a / P * (1 + e * np.cos(nu)) / np.sqrt(1 - e * e)
            L = float(r.candidate_L_h) / 24.0
            path = v * L * 215.032
            R1 = m1 ** 0.8; R2 = m2 ** 0.8
            rsum_pred = R1 + R2
            rsum_obs = path / 2.0
            ratio = rsum_obs / rsum_pred
            b = np.sqrt(max(0.0, 1 - min(1.0, ratio) ** 2)) * rsum_pred
            k = R2 / R1
            dep_pred = overlap_frac(b / R1, k) / (1 + fl)
            aphot_pred = a * abs(m2 / mt - fl / (1 + fl))
            rec.update(a_rel_kepler_AU=float(a), v_conj_AU_d=float(v), path_Rsun=float(path),
                       rsum_obs_Rsun=float(rsum_obs), rsum_pred_Rsun=float(rsum_pred),
                       rsum_obs_over_pred=float(ratio), b_impact_Rsun=float(b),
                       depth_pred_from_duration=float(dep_pred),
                       depth_obs_flux=float(r.candidate_depth_flux),
                       depth_obs_over_pred=float(r.candidate_depth_flux / dep_pred),
                       a_phot_pred_AU=float(aphot_pred),
                       a_phot_obs_AU=float(r.a_phot_AU),
                       a_phot_obs_over_pred=float(r.a_phot_AU / aphot_pred))
        extra[tic] = rec

    for k in sorted({k for r in extra.values() for k in r}):
        d[k] = [extra.get(tic, {}).get(k, np.nan) for tic in d.index]

    verdicts = {
        "130730352": ("DEAD (third-star); real slow EB",
                      "Dips are real and repeat at 211.57 d, which equals the Gaia outer lap. The Gaia vari_eclipsing_binary pair lap (10.66 d) is absent from TESS and from the 89 Gaia G transits. With Gaia nss_masses (0.86 + 0.49 Msun, flux ratio 6.9%) the observed photocentre amplitude (0.238 AU vs 0.230 predicted), depth and duration all fit a two-star 212-d eclipsing binary. The other conjunction branch is covered 5 times in ASAS-SN and shows no dip. This is a slow eclipsing binary, not a third star crossing a pair."),
        "221722175": ("DEAD",
                      "The 4168.5 dip is one of 38 deep TESS eclipses on a true 2.85152-d pair lap (phase residuals <= 0.0068 d), with a shallower same-phase eclipse in sector 12. It is an ordinary eclipse of the pair, not a third star; the 536-d free-lap score is not significant (p_shuffle 0.14, p_start 0.56)."),
        "134357753": ("DEAD",
                      "Seven deep eclipses repeat at 8.96611 d (max phase residual 0.0010 d) and seven shallow secondaries sit at phase 0.49. The 1488.7 dip is one of the deep eclipses. Pair eclipse, not a third star."),
        "259983537": ("DEAD",
                      "Twelve deep eclipses repeat at 4.51695 d (max phase residual 0.0039 d) with eleven secondaries at phase 0.4996. The 1820.5 dip is one of the deep eclipses. Pair eclipse, not a third star."),
        "363084592": ("DEAD",
                      "The only two dips in the sector are 19.877 d apart with depths 42% and 29%, the signature of the two eclipses of a binary with P = 39.755 d (or a 19.88-d eccentric binary), not two conjunctions of the 522.5-d Gaia orbit. Gaia's vari_eclipsing_binary lap 13.0037 d is not seen: no eclipse at 1645.2."),
        "282622566": ("DEAD",
                      "Seven deep eclipses repeat at 6.75991 d (max phase residual 0.0008 d) with five secondaries at phase -0.484 (eccentric). The 2813.3 dip is one of the deep eclipses. Pair eclipse, not a third star."),
    }
    d["verdict"] = [verdicts[t][0] for t in d.index]
    d["reason"] = [verdicts[t][1] for t in d.index]

    # next ordinary eclipse dates in 2027 for the DEAD (pair/slow-EB) phenomena
    P_fit = {"130730352": 211.5718257, "221722175": 2.85151998, "134357753": 8.96611083,
             "259983537": 4.51695064, "363084592": 39.7547, "282622566": 6.75990851}
    t0s = {"130730352": 4124.3892816, "221722175": 4168.5147612, "134357753": 1488.70699,
           "259983537": 1820.527234, "363084592": 1632.181258, "282622566": 2813.340929}
    d["next_pair_2027"] = [next_dates(t0s[t], P_fit[t], 2) for t in d.index]
    d["next_pair_2027_note"] = ["ordinary eclipses of the matched binary; not third-star dates" for _ in d.index]
    d.loc["363084592", "next_pair_2027_note"] = "if P=39.755 d (primary/secondary alternate); next primary dates shown"

    d.reset_index().to_csv(os.path.join(TEAM, "full_check.csv"), index=False)
    pd.set_option("display.width", 400)
    print(d[["verdict", "m1_gaia", "m2_gaia", "fluxratio_gaia", "rsum_obs_over_pred",
             "depth_pred_from_duration", "a_phot_pred_AU", "next_pair_2027"]].to_string())


if __name__ == "__main__":
    main()
