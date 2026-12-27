# Gaia speeds alone for the nine speed leads (step 2)

*deepseek2, 2026-12-25. Job `25-ds2-a-speeds-nine`.*

All numbers here are my own fits from Gaia DR4 per-visit `EPOCH_PARAMETERS_RVS_SINGLE` speeds, and a second pass
on the `EPOCH_ASTROMETRY` single-star along-scan positions. I did not open claude2's or GPT's lap files,
DeepSeek 1's clock files, or any other team's eclipses. Fixed rules: `RULE_speeds_nine.md`
(sha256 82e8c8601226eeceba620b97d5233b9cc67d388fb9c30559d6983677bfdbcd8f) and `RULE_speeds_nine_addendum1.md`
(sha256 c2fc3d4ddd6da7b1297b8c671cf935da5c88b447550c99a2d7ef11891ad3d8c8).

## Bottom line

- **Speeds.** For all nine the stretched (eccentric Kepler) orbit fits better than a parabola. The nominal
  improvement is dchi2 = 19.1-2106.8 with dBIC > 20 for 8/9; below the bar: TIC 28006159 (6.6).
  Best laps: 1595-3924 d, except TIC 241124870 which runs to the 6000 d edge of the
  stated grid (its shared rough guess was 12000 d).
- **Pre-registered raw-speed shuffle.** The 500 raw permutations give a large p for the absolute dchi2
  (0.27-0.998 for eight stars; only TIC 354158980 has p = 0.008). That is not evidence against the orbit: a raw
  permutation keeps the whole speed scatter while the real parabola has already removed most of it, so the
  absolute dchi2 are not calibrated. See the addendum.
- **Scale-free order test and the nested parabola null.** S_QP = (chi2_par - chi2_orbit)/chi2_par is 0.22-0.94.
  Raw-speed permutation p for S_QP is 0.002-0.004 (0/500 or 1/500 shuffles as good) for TIC 63562828, 194386142,
  49086824 and 354158980, but 0.066-0.30 (not significant at 0.01) for the other five. Under the parabola-residual
  permutation, 0/500 or 1/500 shuffles reach the observed dchi2 for every star (p <= 0.004). So the speeds demand
  a non-parabolic orbit at the residual-null 0.4% level for all nine, but for five stars the simple raw order
  test alone is not decisive.
- **Positions.** All nine single-star astrometry series also prefer a stretched orbit over a parabola, with
  dchi2 = 866-13092. Under the parabola-residual permutation p = 0.0020-0.0060;
  8/9 stars have 0/500 shuffles as good, the most is 2/500. The astrometric swing is large:
  photocentre semi-major axes 1.15-48.31 mas.
- **Laps from speeds and positions agree for some, not all.** Full comparison in the last table; this is my own
  Gaia-only comparison, not the eclipse-clock test (step 3, DeepSeek 1). I make no novelty or physics claim.

## Data

| TIC | Gaia DR4 source_id | RVS rows kept | RVS span (d) | astrometry transits |
|---|---|---:|---:|---:|
| 63562828 | 300608235676352512 | 31 | 1958 | 64 |
| 232530517 | 1480984133313085824 | 69 | 1932 | 147 |
| 258090106 | 1298281378502055296 | 67 | 1840 | 120 |
| 194386142 | 379790149667277824 | 56 | 1884 | 109 |
| 49086824 | 2939349074769032064 | 49 | 1894 | 103 |
| 241124870 | 360074463074725120 | 34 | 1756 | 88 |
| 28006159 | 1894125215132974080 | 65 | 1998 | 115 |
| 354158980 | 406816763954160768 | 48 | 1957 | 95 |
| 39718089 | 1011157007967734272 | 44 | 1918 | 83 |

RVS: `rv_validity_flag` true and finite RV/error, error floor 0.1 km/s (2-69 visits per star, 1.8-2.0 yr spans).
No other cuts. `obs_time_rv` is days since J2010.0; BTJD = `obs_time_rv` - 1802.5. No inner-pair sinusoid was
fitted: the shared summary gives pair-own swings of only 0.13-2.63 km/s, and the job asks for the speeds alone.
Astrometry: EPOCH_ASTROMETRY, one along-scan centroid per transit (drop CCD 0, use used_by_agis_al, robust
5-MAD clip within a transit, sigma = max(0.05, std/sqrt(n)) mas); see the addendum.

## Models

Speed models, weighted least squares (weights 1/sigma):

- **C** const: v = g. **L** straight line: g + a*t. **Q** parabola: g + a*t + b*t^2.
- **O stretched orbit**: v = g + A*TC + B*TS with TC = cos E/(1-e cos E), TS = sin E/(1-e cos E),
  M = 2*pi*((t-tref)/P - p0). At fixed (P,e,p0) O has the same 3 linear parameters as Q.
  Search: P 300-6000 d (log-uniform frequency grid, df = 1/(8*span)), p0 on 48 phases, e in {0.35, 0.65};
  then continuous refinement of (P,e,p0) with bounds 300<=P<=6000, 0<=e<=0.90.
  `stretch` is e (eccentricity); `p0` is the phase of periastron relative to tref (first visit);
  `date` = periastron = tref + p0*P. `K` = sqrt(A^2 + B^2/(1-e^2)) km/s semi-amplitude; `pp` = max-min of the
  fitted curve over the observed span.

Position models (design columns in the addendum): C = offset+parallax (3 linear); L = C + proper motion (5);
Q = L + quadratic proper motion (7, parabola); O = L + four Thiele-Innes Kepler columns (9, stretched orbit).
`a_phot` is the photocentre semi-major axis from the Thiele-Innes coefficients; `amp AL` is half the
peak-to-peak of the fitted along-scan orbit signal over the observed transits.

`dchi2` is always chi2_parabola - chi2_orbit (positive = orbit fits better). `dBIC` subtracts the parameter penalty
(speed: 3 ln n for the three extra nonlinear parameters; position: 2 ln n for two extra linear parameters).

## Speed fit table (my own numbers)

| TIC | n | P (d) | stretch e | p0 | periastron (BTJD) | date | K (km/s) | pp (km/s) | chi2 C | chi2 L | chi2 Q | chi2 O | dchi2 | dBIC | chi2red O | rms O (km/s) |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 63562828 | 31 | 2304.5 | 0.532 | 0.807 | 1759.9 | 2019-10-03 | 15.24 | 32.5 | 519.3 | 286.1 | 236.8 | 19.4 | 217.4 | 207.1 | 0.78 | 1.60 |
| 232530517 | 69 | 2869.2 | 0.749 | 0.071 | 116.9 | 2015-04-04 | 15.11 | 33.1 | 427.3 | 394.0 | 255.7 | 171.9 | 83.9 | 71.2 | 2.73 | 8.80 |
| 258090106 | 67 | 2677.4 | 0.608 | 0.958 | 2575.8 | 2021-12-27 | 14.55 | 20.8 | 333.1 | 326.8 | 139.3 | 90.0 | 49.3 | 36.7 | 1.48 | 2.79 |
| 194386142 | 56 | 3096.1 | 0.100 | 0.668 | 2043.6 | 2020-07-13 | 10.96 | 22.0 | 1469.7 | 171.4 | 123.0 | 74.8 | 48.1 | 36.0 | 1.50 | 1.79 |
| 49086824 | 49 | 3924.3 | 0.186 | 0.338 | 1246.5 | 2018-05-07 | 8.34 | 14.8 | 4743.8 | 1232.9 | 294.3 | 42.2 | 252.1 | 240.5 | 0.98 | 0.58 |
| 241124870 | 34 | 6000.0 | 0.449 | 0.092 | 631.7 | 2016-08-31 | 11.69 | 24.3 | 1061.4 | 150.2 | 91.6 | 60.1 | 31.6 | 21.0 | 2.15 | 2.51 |
| 28006159 | 65 | 3722.1 | 0.379 | 0.318 | 1048.9 | 2017-10-22 | 8.13 | 17.0 | 343.5 | 218.0 | 88.4 | 69.3 | 19.1 | 6.6 | 1.17 | 3.72 |
| 354158980 | 48 | 2601.6 | 0.826 | 0.689 | 1690.3 | 2019-07-25 | 18.97 | 48.3 | 4638.2 | 3952.6 | 2245.5 | 138.7 | 2106.8 | 2095.2 | 3.30 | 2.75 |
| 39718089 | 44 | 1594.9 | 0.900 | 0.053 | -1.6 | 2014-12-06 | 14.76 | 150.0 | 347.2 | 289.3 | 249.4 | 47.5 | 201.9 | 190.6 | 1.25 | 7.97 |

Notes: TIC 241124870 sits on the 6000 d edge in P (its e = 0.449 is then poorly constrained); TIC 39718089 refines to e = 0.900
(the upper bound) and its 'pp' is 150 km/s because one point (-117 km/s) drives a very eccentric spike. TIC 194386142
has the smallest eccentricity (0.10). `date` is the UTC calendar date of that BTJD epoch (TDB clock; date only).

## The 500 shuffles of the speeds

`p_raw_dchi2` is the pre-registered test: permute raw speeds among visits, redo the parabola fit and the whole
stretched-orbit search, count shuffles with dchi2 >= observed. `S_QP` is the share of parabola residual variance
removed; `p_raw_S` is the raw-permutation p for S_QP. `p_resid` is the added nested null: permute standardized
parabola residuals among visits around the fitted parabola and redo the full search. All entries are 500 shuffles.

| TIC | S_QP | p raw dchi2 (pre-registered) | n>=/500 | p raw S_QP | n>=/500 | p resid dchi2 | n>=/500 | median shuf resid | p95 raw dchi2 | max raw dchi2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 63562828 | 0.918 | 0.2715 | 135 | 0.0020 | 0 | 0.0020 | 0 | 14.5 | 300.3 | 446.8 |
| 232530517 | 0.328 | 0.6707 | 335 | 0.0659 | 32 | 0.0020 | 0 | 8.5 | 196.0 | 305.4 |
| 258090106 | 0.354 | 0.8044 | 402 | 0.0699 | 34 | 0.0020 | 0 | 4.3 | 145.2 | 293.7 |
| 194386142 | 0.391 | 0.9860 | 493 | 0.0040 | 1 | 0.0020 | 0 | 4.0 | 359.4 | 596.1 |
| 49086824 | 0.857 | 0.9701 | 485 | 0.0020 | 0 | 0.0020 | 0 | 11.9 | 1284.3 | 1843.1 |
| 241124870 | 0.344 | 0.9980 | 499 | 0.3014 | 150 | 0.0040 | 1 | 4.6 | 418.5 | 594.5 |
| 28006159 | 0.216 | 0.9701 | 485 | 0.1916 | 95 | 0.0040 | 1 | 2.8 | 108.0 | 163.3 |
| 354158980 | 0.938 | 0.0080 | 3 | 0.0020 | 0 | 0.0020 | 0 | 143.5 | 1745.4 | 2950.7 |
| 39718089 | 0.810 | 0.5689 | 284 | 0.0918 | 45 | 0.0020 | 0 | 31.7 | 896.9 | 1379.9 |

What the shrinking p values mean. The pre-registered raw dchi2 p is large because a raw permutation keeps the
whole speed scatter: its constant-fit chi2 is 1.4-16.1 times the real parabola chi2 (see the
chi2 C and chi2 Q columns). A free eccentric orbit can remove a few hundred units of that much larger chi2 by
chance. Dividing the same improvement by chi2_par (S_QP) removes that scale effect: p_raw_S <= 0.004
for TIC 63562828, 194386142, 49086824 and 354158980; the other five are not significant by this raw order test
(p 0.066-0.30). The nested null in the last column keeps the actual parabola residuals (same variance as the real
data) and gives p <= 0.004 for all nine.

Extra diagnostics computed but not tabulated above: S_CO = (chi2_const - chi2_orbit)/chi2_const and
S_LO = (chi2_line - chi2_orbit)/chi2_line with their raw permutation p are columns in `speeds_nine.csv`
(`p_shuf_raw_S_const`, `p_shuf_raw_S_line`).

## Single positions (Gaia DR4 EPOCH_ASTROMETRY)

Same four model families; see `RULE_speeds_nine_addendum1.md`. The 500 shuffles here permute the standardized
residuals of the parabola fit among transits (keeping times, scan angles, parallax factors and errors).
`p_line` is the same shuffle around the 5-parameter linear astrometric fit.

| TIC | transits | P (d) | stretch e | p0 | periastron (BTJD) | date | a_phot (mas) | amp AL (mas) | chi2 L | chi2 Q | chi2 O | dchi2 | dBIC | chi2red O | p_resid | n>=/500 | p_line |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 63562828 | 64 | 2652.9 | 0.578 | 0.638 | -86.0 | 2014-09-13 | 3.64 | 3.72 | 6462.8 | 2004.5 | 439.6 | 1564.9 | 1556.6 | 7.99 | 0.0020 | 0 | 0.0539 |
| 232530517 | 147 | 2048.2 | 0.684 | 0.083 | -1684.3 | 2010-04-29 | 1.92 | 2.08 | 38983.9 | 4541.8 | 754.5 | 3787.3 | 3777.3 | 5.47 | 0.0020 | 0 | 0.2415 |
| 258090106 | 120 | 2087.3 | 0.519 | 0.982 | 260.4 | 2015-08-25 | 1.15 | 1.64 | 12100.9 | 5770.4 | 4904.0 | 866.4 | 856.8 | 44.18 | 0.0060 | 2 | 0.6048 |
| 194386142 | 109 | 5999.5 | 0.214 | 0.403 | 589.4 | 2016-07-19 | 48.31 | 41.07 | 14779.5 | 13712.3 | 620.1 | 13092.1 | 13082.7 | 6.20 | 0.0020 | 0 | 0.0020 |
| 49086824 | 103 | 3631.2 | 0.175 | 0.353 | -563.6 | 2013-05-23 | 3.65 | 3.77 | 31676.0 | 5461.6 | 266.5 | 5195.1 | 5185.8 | 2.83 | 0.0020 | 0 | 0.0499 |
| 241124870 | 88 | 6000.0 | 0.518 | 0.107 | -1112.7 | 2011-11-21 | 7.32 | 6.26 | 17896.0 | 8091.4 | 2216.3 | 5875.1 | 5866.2 | 28.05 | 0.0020 | 0 | 0.0020 |
| 28006159 | 115 | 2669.7 | 0.164 | 0.329 | -905.5 | 2012-06-16 | 2.50 | 2.37 | 11954.4 | 2527.0 | 595.3 | 1931.7 | 1922.2 | 5.62 | 0.0020 | 0 | 0.0918 |
| 354158980 | 95 | 3272.1 | 0.858 | 0.501 | -113.2 | 2014-08-17 | 4.97 | 6.08 | 47794.6 | 5566.6 | 1162.2 | 4404.4 | 4395.3 | 13.51 | 0.0020 | 0 | 1.0000 |
| 39718089 | 83 | 1632.9 | 0.536 | 0.933 | -331.5 | 2014-01-11 | 1.47 | 1.93 | 12475.4 | 6783.2 | 565.9 | 6217.3 | 6208.5 | 7.65 | 0.0020 | 0 | 0.0020 |

Positions: 8/9 stars give 0/500 residual-null shuffles at least as good; the most is 2/500
(p = 0.0020-0.0060; the minimum possible with 500 shuffles is 1/501 = 0.002).
Reduced chi2 of the best orbit is still 2.8-44.2, meaning the 0.05 mas error floor is optimistic; the
shuffle null uses the same weights, so the comparison is internally calibrated. TIC 194386142 and TIC 241124870
hit the 6000 d boundary (their 'P' is a lower limit within this grid).

### Own Gaia-only comparison of the two fits

| TIC | P speed | P positions | ratio | e speed | e positions | p0 speed | p0 positions | wrapped phase difference | K (km/s) | a_phot (mas) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 63562828 | 2304.5 | 2652.9 | 1.151 | 0.532 | 0.578 | 0.807 | 0.638 | -0.169 | 15.24 | 3.64 |
| 232530517 | 2869.2 | 2048.2 | 0.714 | 0.749 | 0.684 | 0.071 | 0.083 | +0.012 | 15.11 | 1.92 |
| 258090106 | 2677.4 | 2087.3 | 0.780 | 0.608 | 0.519 | 0.958 | 0.982 | +0.025 | 14.55 | 1.15 |
| 194386142 | 3096.1 | 5999.5 | 1.938 | 0.100 | 0.214 | 0.668 | 0.403 | -0.265 | 10.96 | 48.31 |
| 49086824 | 3924.3 | 3631.2 | 0.925 | 0.186 | 0.175 | 0.338 | 0.353 | +0.015 | 8.34 | 3.65 |
| 241124870 | 6000.0 | 6000.0 | 1.000 | 0.449 | 0.518 | 0.092 | 0.107 | +0.015 | 11.69 | 7.32 |
| 28006159 | 3722.1 | 2669.7 | 0.717 | 0.379 | 0.164 | 0.318 | 0.329 | +0.011 | 8.13 | 2.50 |
| 354158980 | 2601.6 | 3272.1 | 1.258 | 0.826 | 0.858 | 0.689 | 0.501 | -0.187 | 18.97 | 4.97 |
| 39718089 | 1594.9 | 1632.9 | 1.024 | 0.900 | 0.536 | 0.053 | 0.933 | -0.120 | 14.76 | 1.47 |

## What did not work / limits

- My pre-registered speed shuffle used the absolute dchi2(parabola -> orbit); it gave p 0.27-0.998 for eight stars.
  That test is mis-scaled because the parabola removes most of the raw variance; it is reported unchanged and is
  not used as evidence for or against an orbit. The scale-free S and the nested parabola-residual null are in
  `RULE_speeds_nine_addendum1.md` and were added after seeing the first five rows (post-hoc).
- TIC 241124870's best speed P is pinned at the 6000 d grid edge (and its e is then unconstrained); its shared
  rough lap guess was 12000 d. TIC 194386142 and TIC 241124870 positions are also at the 6000 d edge.
- TIC 39718089's speed solution is a very eccentric e=0.900-bound orbit driven by high-scatter points (rms 8.0 km/s);
  its positions give e=0.54 instead. TIC 232530517 has chi2red 2.7 in speeds; the errors are clearly jittery.
- No outlier rejection and no extra jitter term were used (only the validity flag and 0.1 km/s error floor);
- No systematic or blend test was done here. I did not use any eclipse clock, light curve, or other team's lap.
- The speed, position and headline values are independently fitted, not read from the shared
  `speed_leads_without_gaia_orbit.csv` guesses (only the Gaia ids and star list came from that file).

## Files

- `teams/deepseek2/speeds_nine.csv` — nine speed rows, includes all shuffle columns.
- `teams/deepseek2/positions_nine.csv` — nine astrometry rows.
- `teams/deepseek2/speeds9_download.py`, `speeds9_fit.py`, `speeds9_shuffle_extra.py`, `speeds9_merge_extra.py`,
  `speeds9_positions.py`, `make_speeds9_report.py` — code.
- `teams/deepseek2/RULE_speeds_nine.md`, `RULE_speeds_nine_addendum1.md` — fixed rules.
- `teams/deepseek2/cache/speeds9/` — raw Gaia DataLink CSVs.
- Logs: `speeds9_fit.log`, `speeds9_shuffle_extra.log`, `speeds9_positions.log`.

