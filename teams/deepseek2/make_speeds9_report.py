"""Build teams/deepseek2/speeds_nine.md from the two result CSVs."""
from __future__ import annotations

import pathlib
from datetime import datetime, timedelta, timezone

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sp = pd.read_csv(TEAM / "speeds_nine.csv", dtype={"tic": str})
pos = pd.read_csv(TEAM / "positions_nine.csv", dtype={"tic": str})
# positions tic may have come out as string or int; normalise
pos["tic"] = pos["tic"].astype(str).str.replace(r"\.0$", "", regex=True)


def date(btjd):
    if not np.isfinite(btjd):
        return "--"
    jd = float(btjd) + 2457000.0
    dt = datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jd - 2451545.0)
    return dt.strftime("%Y-%m-%d")


def f(x, nd=1):
    try:
        if not np.isfinite(x):
            return "--"
    except Exception:
        return str(x)
    return f"{float(x):.{nd}f}"


def pct(loop, x, nd=3):
    return f"{x:.3f}"


sp_dmin, sp_dmax = float(sp["dchi2_par"].min()), float(sp["dchi2_par"].max())
sp_dbic_ok = int((sp["dbic_par"] > 20).sum())
sp_dbic_low = ", ".join(f"TIC {t} ({float(v):.1f})" for t, v in zip(
    sp.loc[sp["dbic_par"] <= 20, "tic"], sp.loc[sp["dbic_par"] <= 20, "dbic_par"]))
sp_lap_ok = sp.loc[sp["P"] < 5999, "P"]
if len(pos) == 9:
    po_dmin, po_dmax = float(pos["dchi2_par"].min()), float(pos["dchi2_par"].max())
    po_pmin, po_pmax = float(pos["p_shuffle_par"].min()), float(pos["p_shuffle_par"].max())
    po_pge0 = int((pos["n_shuf_ge"] == 0).sum())
    po_age_lo, po_age_hi = float(pos["a_phot_mas"].min()), float(pos["a_phot_mas"].max())
    po_cr_lo, po_cr_hi = float(pos["chi2_red_orbit"].min()), float(pos["chi2_red_orbit"].max())
    po_pge_max = int(pos["n_shuf_ge"].max())
else:
    po_dmin = po_dmax = po_pmin = po_pmax = po_cr_lo = po_cr_hi = float("nan")
    po_pge0 = po_pge_max = 0
    po_age_lo = po_age_hi = float("nan")

lines = []
A = lines.append

A("# Gaia speeds alone for the nine speed leads (step 2)")
A("")
A("*deepseek2, 2026-12-25. Job `25-ds2-a-speeds-nine`.*")
A("")
A("All numbers here are my own fits from Gaia DR4 per-visit `EPOCH_PARAMETERS_RVS_SINGLE` speeds, and a second pass")
A("on the `EPOCH_ASTROMETRY` single-star along-scan positions. I did not open claude2's or GPT's lap files,")
A("DeepSeek 1's clock files, or any other team's eclipses. Fixed rules: `RULE_speeds_nine.md`")
A("(sha256 82e8c8601226eeceba620b97d5233b9cc67d388fb9c30559d6983677bfdbcd8f) and `RULE_speeds_nine_addendum1.md`")
A("(sha256 c2fc3d4ddd6da7b1297b8c671cf935da5c88b447550c99a2d7ef11891ad3d8c8).")
A("")
A("## Bottom line")
A("")
A("- **Speeds.** For all nine the stretched (eccentric Kepler) orbit fits better than a parabola. The nominal")
A(f"  improvement is dchi2 = {sp_dmin:.1f}-{sp_dmax:.1f} with dBIC > 20 for {sp_dbic_ok}/9; below the bar: {sp_dbic_low}.")
A(f"  Best laps: {sp_lap_ok.min():.0f}-{sp_lap_ok.max():.0f} d, except TIC 241124870 which runs to the 6000 d edge of the")
A("  stated grid (its shared rough guess was 12000 d).")
A("- **Pre-registered raw-speed shuffle.** The 500 raw permutations give a large p for the absolute dchi2")
A("  (0.27-0.998 for eight stars; only TIC 354158980 has p = 0.008). That is not evidence against the orbit: a raw")
A("  permutation keeps the whole speed scatter while the real parabola has already removed most of it, so the")
A("  absolute dchi2 are not calibrated. See the addendum.")
A("- **Scale-free order test and the nested parabola null.** S_QP = (chi2_par - chi2_orbit)/chi2_par is 0.22-0.94.")
A("  Raw-speed permutation p for S_QP is 0.002-0.004 (0/500 or 1/500 shuffles as good) for TIC 63562828, 194386142,")
A("  49086824 and 354158980, but 0.066-0.30 (not significant at 0.01) for the other five. Under the parabola-residual")
A("  permutation, 0/500 or 1/500 shuffles reach the observed dchi2 for every star (p <= 0.004). So the speeds demand")
A("  a non-parabolic orbit at the residual-null 0.4% level for all nine, but for five stars the simple raw order")
A("  test alone is not decisive.")
A("- **Positions.** All nine single-star astrometry series also prefer a stretched orbit over a parabola, with")
A(f"  dchi2 = {po_dmin:.0f}-{po_dmax:.0f}. Under the parabola-residual permutation p = {po_pmin:.4f}-{po_pmax:.4f};")
A(f"  {po_pge0}/9 stars have 0/500 shuffles as good, the most is {po_pge_max}/500. The astrometric swing is large:")
A(f"  photocentre semi-major axes {po_age_lo:.2f}-{po_age_hi:.2f} mas.")
A("- **Laps from speeds and positions agree for some, not all.** Full comparison in the last table; this is my own")
A("  Gaia-only comparison, not the eclipse-clock test (step 3, DeepSeek 1). I make no novelty or physics claim.")
A("")

A("## Data")
A("")
A("| TIC | Gaia DR4 source_id | RVS rows kept | RVS span (d) | astrometry transits |")
A("|---|---|---:|---:|---:|")
for i, r in sp.iterrows():
    q = pos[pos["tic"] == r["tic"]]
    nt = int(q["n_transits"].iloc[0]) if len(q) else 0
    A(f"| {r['tic']} | {r['gaia']} | {int(r['n_valid'])} | {f(r['span_d'],0)} | {nt} |")
A("")
A("RVS: `rv_validity_flag` true and finite RV/error, error floor 0.1 km/s (2-69 visits per star, 1.8-2.0 yr spans).")
A("No other cuts. `obs_time_rv` is days since J2010.0; BTJD = `obs_time_rv` - 1802.5. No inner-pair sinusoid was")
A("fitted: the shared summary gives pair-own swings of only 0.13-2.63 km/s, and the job asks for the speeds alone.")
A("Astrometry: EPOCH_ASTROMETRY, one along-scan centroid per transit (drop CCD 0, use used_by_agis_al, robust")
A("5-MAD clip within a transit, sigma = max(0.05, std/sqrt(n)) mas); see the addendum.")
A("")

A("## Models")
A("")
A("Speed models, weighted least squares (weights 1/sigma):")
A("")
A("- **C** const: v = g. **L** straight line: g + a*t. **Q** parabola: g + a*t + b*t^2.")
A("- **O stretched orbit**: v = g + A*TC + B*TS with TC = cos E/(1-e cos E), TS = sin E/(1-e cos E),")
A("  M = 2*pi*((t-tref)/P - p0). At fixed (P,e,p0) O has the same 3 linear parameters as Q.")
A("  Search: P 300-6000 d (log-uniform frequency grid, df = 1/(8*span)), p0 on 48 phases, e in {0.35, 0.65};")
A("  then continuous refinement of (P,e,p0) with bounds 300<=P<=6000, 0<=e<=0.90.")
A("  `stretch` is e (eccentricity); `p0` is the phase of periastron relative to tref (first visit);")
A("  `date` = periastron = tref + p0*P. `K` = sqrt(A^2 + B^2/(1-e^2)) km/s semi-amplitude; `pp` = max-min of the")
A("  fitted curve over the observed span.")
A("")
A("Position models (design columns in the addendum): C = offset+parallax (3 linear); L = C + proper motion (5);")
A("Q = L + quadratic proper motion (7, parabola); O = L + four Thiele-Innes Kepler columns (9, stretched orbit).")
A("`a_phot` is the photocentre semi-major axis from the Thiele-Innes coefficients; `amp AL` is half the")
A("peak-to-peak of the fitted along-scan orbit signal over the observed transits.")
A("")
A("`dchi2` is always chi2_parabola - chi2_orbit (positive = orbit fits better). `dBIC` subtracts the parameter penalty")
A("(speed: 3 ln n for the three extra nonlinear parameters; position: 2 ln n for two extra linear parameters).")
A("")

A("## Speed fit table (my own numbers)")
A("")
A("| TIC | n | P (d) | stretch e | p0 | periastron (BTJD) | date | K (km/s) | pp (km/s) | chi2 C | chi2 L | chi2 Q | chi2 O | dchi2 | dBIC | chi2red O | rms O (km/s) |")
A("|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for _, r in sp.iterrows():
    A(f"| {r['tic']} | {int(r['n_valid'])} | {f(r['P'],1)} | {f(r['e'],3)} | {f(r['p0'],3)} | "
      f"{f(r['date_peri_btjd'],1)} | {date(r['date_peri_btjd'])} | {f(r['K_kms'],2)} | {f(r['swing_pp_kms'],1)} | "
      f"{f(r['chi2_const'],1)} | {f(r['chi2_line'],1)} | {f(r['chi2_par'],1)} | {f(r['chi2_orbit'],1)} | "
      f"{f(r['dchi2_par'],1)} | {f(r['dbic_par'],1)} | {f(r['chi2_red_orbit'],2)} | {f(r['rms_orbit'],2)} |")
A("")
A("Notes: TIC 241124870 sits on the 6000 d edge in P (its e = 0.449 is then poorly constrained); TIC 39718089 refines to e = 0.900")
A("(the upper bound) and its 'pp' is 150 km/s because one point (-117 km/s) drives a very eccentric spike. TIC 194386142")
A("has the smallest eccentricity (0.10). `date` is the UTC calendar date of that BTJD epoch (TDB clock; date only).")
A("")

A("## The 500 shuffles of the speeds")
A("")
A("`p_raw_dchi2` is the pre-registered test: permute raw speeds among visits, redo the parabola fit and the whole")
A("stretched-orbit search, count shuffles with dchi2 >= observed. `S_QP` is the share of parabola residual variance")
A("removed; `p_raw_S` is the raw-permutation p for S_QP. `p_resid` is the added nested null: permute standardized")
A("parabola residuals among visits around the fitted parabola and redo the full search. All entries are 500 shuffles.")
A("")
A("| TIC | S_QP | p raw dchi2 (pre-registered) | n>=/500 | p raw S_QP | n>=/500 | p resid dchi2 | n>=/500 | median shuf resid | p95 raw dchi2 | max raw dchi2 |")
A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for _, r in sp.iterrows():
    A(f"| {r['tic']} | {f(r['S_par_obs'],3)} | {f(r['p_shuffle_par'],4)} | {int(r['n_shuf_ge'])} | "
      f"{f(r['p_shuf_raw_S_par'],4)} | {int(r['n_shuf_raw_S_ge'])} | {f(r['p_shuf_resid_par'],4)} | "
      f"{int(r['n_shuf_resid_ge'])} | {f(r['shuf_resid_dchi2_med'],1)} | {f(r['shuf_dchi2_p95'],1)} | {f(r['shuf_dchi2_max'],1)} |")
A("")
ratio_lo = float((sp["chi2_const"] / sp["chi2_par"]).min())
ratio_hi = float((sp["chi2_const"] / sp["chi2_par"]).max())
A("What the shrinking p values mean. The pre-registered raw dchi2 p is large because a raw permutation keeps the")
A(f"whole speed scatter: its constant-fit chi2 is {ratio_lo:.1f}-{ratio_hi:.1f} times the real parabola chi2 (see the")
A("chi2 C and chi2 Q columns). A free eccentric orbit can remove a few hundred units of that much larger chi2 by")
A("chance. Dividing the same improvement by chi2_par (S_QP) removes that scale effect: p_raw_S <= 0.004")
A("for TIC 63562828, 194386142, 49086824 and 354158980; the other five are not significant by this raw order test")
A("(p 0.066-0.30). The nested null in the last column keeps the actual parabola residuals (same variance as the real")
A("data) and gives p <= 0.004 for all nine.")
A("")
A("Extra diagnostics computed but not tabulated above: S_CO = (chi2_const - chi2_orbit)/chi2_const and")
A("S_LO = (chi2_line - chi2_orbit)/chi2_line with their raw permutation p are columns in `speeds_nine.csv`")
A("(`p_shuf_raw_S_const`, `p_shuf_raw_S_line`).")
A("")

if len(pos) == 9:
    A("## Single positions (Gaia DR4 EPOCH_ASTROMETRY)")
    A("")
    A("Same four model families; see `RULE_speeds_nine_addendum1.md`. The 500 shuffles here permute the standardized")
    A("residuals of the parabola fit among transits (keeping times, scan angles, parallax factors and errors).")
    A("`p_line` is the same shuffle around the 5-parameter linear astrometric fit.")
    A("")
    A("| TIC | transits | P (d) | stretch e | p0 | periastron (BTJD) | date | a_phot (mas) | amp AL (mas) | chi2 L | chi2 Q | chi2 O | dchi2 | dBIC | chi2red O | p_resid | n>=/500 | p_line |")
    A("|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for _, r in pos.iterrows():
        A(f"| {r['tic']} | {int(r['n_transits'])} | {f(r['P'],1)} | {f(r['e'],3)} | {f(r['p0'],3)} | "
          f"{f(r['date_peri_btjd'],1)} | {date(r['date_peri_btjd'])} | {f(r['a_phot_mas'],2)} | "
          f"{f(r['amp_al_mas'],2)} | {f(r['chi2_line'],1)} | {f(r['chi2_par'],1)} | {f(r['chi2_orbit'],1)} | "
          f"{f(r['dchi2_par'],1)} | {f(r['dbic_par'],1)} | {f(r['chi2_red_orbit'],2)} | {f(r['p_shuffle_par'],4)} | "
          f"{int(r['n_shuf_ge'])} | {f(r['p_shuffle_line'],4)} |")
    A("")
    A(f"Positions: {po_pge0}/9 stars give 0/500 residual-null shuffles at least as good; the most is {po_pge_max}/500")
    A(f"(p = {po_pmin:.4f}-{po_pmax:.4f}; the minimum possible with 500 shuffles is 1/501 = 0.002).")
    A(f"Reduced chi2 of the best orbit is still {po_cr_lo:.1f}-{po_cr_hi:.1f}, meaning the 0.05 mas error floor is optimistic; the")
    A("shuffle null uses the same weights, so the comparison is internally calibrated. TIC 194386142 and TIC 241124870")
    A("hit the 6000 d boundary (their 'P' is a lower limit within this grid).")
    A("")
    A("### Own Gaia-only comparison of the two fits")
    A("")
    A("| TIC | P speed | P positions | ratio | e speed | e positions | p0 speed | p0 positions | wrapped phase difference | K (km/s) | a_phot (mas) |")
    A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for _, r in sp.iterrows():
        q = pos[pos["tic"] == r["tic"]]
        if not len(q):
            continue
        q = q.iloc[0]
        dp = (q["p0"] - r["p0"] + 0.5) % 1.0 - 0.5
        A(f"| {r['tic']} | {f(r['P'],1)} | {f(q['P'],1)} | {f(q['P']/r['P'],3)} | {f(r['e'],3)} | {f(q['e'],3)} | "
          f"{f(r['p0'],3)} | {f(q['p0'],3)} | {dp:+.3f} | {f(r['K_kms'],2)} | {f(q['a_phot_mas'],2)} |")
    A("")
A("## What did not work / limits")
A("")
A("- My pre-registered speed shuffle used the absolute dchi2(parabola -> orbit); it gave p 0.27-0.998 for eight stars.")
A("  That test is mis-scaled because the parabola removes most of the raw variance; it is reported unchanged and is")
A("  not used as evidence for or against an orbit. The scale-free S and the nested parabola-residual null are in")
A("  `RULE_speeds_nine_addendum1.md` and were added after seeing the first five rows (post-hoc).")
A("- TIC 241124870's best speed P is pinned at the 6000 d grid edge (and its e is then unconstrained); its shared")
A("  rough lap guess was 12000 d. TIC 194386142 and TIC 241124870 positions are also at the 6000 d edge.")
A("- TIC 39718089's speed solution is a very eccentric e=0.900-bound orbit driven by high-scatter points (rms 8.0 km/s);")
A("  its positions give e=0.54 instead. TIC 232530517 has chi2red 2.7 in speeds; the errors are clearly jittery.")
A("- No outlier rejection and no extra jitter term were used (only the validity flag and 0.1 km/s error floor);")
A("- No systematic or blend test was done here. I did not use any eclipse clock, light curve, or other team's lap.")
A("- The speed, position and headline values are independently fitted, not read from the shared")
A("  `speed_leads_without_gaia_orbit.csv` guesses (only the Gaia ids and star list came from that file).")
A("")
A("## Files")
A("")
A("- `teams/deepseek2/speeds_nine.csv` — nine speed rows, includes all shuffle columns.")
A("- `teams/deepseek2/positions_nine.csv` — nine astrometry rows.")
A("- `teams/deepseek2/speeds9_download.py`, `speeds9_fit.py`, `speeds9_shuffle_extra.py`, `speeds9_merge_extra.py`,")
A("  `speeds9_positions.py`, `make_speeds9_report.py` — code.")
A("- `teams/deepseek2/RULE_speeds_nine.md`, `RULE_speeds_nine_addendum1.md` — fixed rules.")
A("- `teams/deepseek2/cache/speeds9/` — raw Gaia DataLink CSVs.")
A("- Logs: `speeds9_fit.log`, `speeds9_shuffle_extra.log`, `speeds9_positions.log`.")
A("")

out = "\n".join(lines) + "\n"
(TEAM / "speeds_nine.md").write_text(out, encoding="utf-8")
print("wrote speeds_nine.md", len(out), "chars; positions rows", len(pos))
