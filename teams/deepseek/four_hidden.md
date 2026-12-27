# Four hidden third stars: one joint orbit from the eclipse clock, Gaia speeds and Gaia positions

**Job 29-ds-a-weigh-hidden-four (deepseek), 25 Dec 2026.**
Rule fixed before the joint fit: `teams/deepseek/rule_four_hidden.md`, SHA256
`aff98b97e3f9b46b667940ae5c964323d2a4cb9b302cb9fd521a3b534b552333`.

Targets: TIC 63562828, 241124870, 28006159 and 354158980.  For all four Grok's
opened-page search found the inner eclipsing pair in the catalogues but **no**
published third star, slow eclipse-time wave or outer orbit
(`teams/grok/seven_hidden_novelty.md`: all four PARTLY KNOWN).  This report
weighs them; it does not make a novelty claim.

## What was fitted

One eccentric Keplerian outer orbit (lap P, stretch e, periastron time
T_peri, omega, tilt i, node Omega) is fitted simultaneously to:

* the eclipse-delay clock of `teams/deepseek/clock_nine_oc.csv` (ASAS-SN
  150-d blocks plus TESS sectors; 32/30/33/33 points);
* the Gaia DR4 per-visit single-line speeds of
  `teams/deepseek2/cache/speeds9/` (31/34/65/48 visits); and
* the Gaia DR4 single-star along-scan positions in the same cache
  (64/88/115/95 transits), including the **brightness-dependent shift** of
  the light centre during the eclipses (the epoch Gaia g magnitudes were
  used only for `dn = 10**(0.4*(g-g10))-1`).

The model is the one fixed in the rule.  In short: the pair's barycentre
orbital radius is `a12`; the eclipse delay is
`(a12 sin i / c) [sin(omega)(cos E - e) + cos(omega) sqrt(1-e^2) sin E]`;
the RVs of the same orbit enter with **one free signed factor f_v** on the
swing (the `Gaia speeds come out too small` factor of the job); the positions
are the usual Thiele-Innes projection of the same orbit with the light-centre
term
`plx * a12 * (1 - S - dn*S)`.  Here `S = l3 (1 + q)` is dimensionless,
`q = M_pair / M3` and `l3` is the third star's share of the light; the
out-of-eclipse photocentre orbit therefore has size `a12*|1-S|`.  The
linear nuisances (constant, clock slope, V/TESS offsets; RV gamma and a small
inner-period sine; four astrometric position/proper-motion terms and the
parallax) are solved by weighted least squares at every step.  No new
ASAS-SN request was made.

The best of 144-160 starts for each star is reported (grid of periods,
both omega/Omega/tilt sign branches, both signs of S).  All starts that
found the best minimum agree; the best distinct-lap alternative is listed
below.  The total chi-square is 104.4, 263.6, 147.0 and 274.7 for 127, 152,
213 and 176 data points (21 linear+nonlinear parameters), i.e. reduced
chi-square 0.98, 2.01, 0.77 and 1.77; no rescaling or clipping of the given
errors was applied.

## Answer table

Ranges are 16th-84th percentiles of the 500 fake sets described below.
Tilt is the orbital inclination measured from face-on (90 deg = edge-on)
= min(i, 180-i); the fitted branch's raw angle is in the CSV.  "date" is the
calendar date of the quoted periastron (TDB).

| TIC | lap P (d) | stretch e | T_peri BTJD (date) | tilt (deg) | M3 (Sun) | M_pair (Sun) | third star's light l3 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 63562828 | 2421 (2410-2432) | 0.539 (0.524-0.553) | 1742.2 (1734.4-1750.7) 2019-09-15 | 72.7 (72.0-73.2) | 1.33 (1.25-1.41) | 2.06 (1.88-2.25) | 0.719 (0.696-0.743) |
| 241124870 | 3337 (3310-3367) | 0.192 (0.180-0.209) | 3910.1 (3844.7-3956.4) 2025-08-22 | 68.2 (67.5-69.0) | 1.38 (1.28-1.52) | 2.06 (1.87-2.32) | 0.572 (0.552-0.587) |
| 28006159 | 4267 (4193-4338) | 0.335 (0.325-0.347) | 990.6 (975.6-1005.4) 2017-08-25 | 66.4 (65.7-66.9) | 1.43 (1.31-1.57) | 1.54 (1.34-1.75) | 0.850 (0.822-0.880) |
| 354158980 | 2927 (2851-2995) | 0.857 (0.851-0.863) | 1688.6 (1686.8-1690.1) 2019-07-24 | 73.4 (72.8-74.0) | 1.75 (1.67-1.81) | 2.35 (2.21-2.49) | 0.814 (0.800-0.830) |

Total masses (M3 + M_pair): 3.39 (3.13-3.65), 3.44 (3.18-3.82),
2.97 (2.65-3.31), 4.10 (3.89-4.30) Suns.  The pair's barycentre orbit
`semicentre a12` is 2.07 (2.02-2.12), 2.64 (2.55-2.74), 3.57 (3.46-3.72)
and 2.73 (2.66-2.80) AU.  The fit's parallax is 1.84, 3.23, 1.48 and
1.72 mas (canonical; Gaia's parallax factors are in the position model).

## The speed swing factor

`f_v` is the fitted multiplier of the pair's own orbital RV curve
(`K12 = 2 pi c K_delay / (P sqrt(1-e^2))`, the semi-amplitude the eclipse
clock orbit implies for the pair's barycentre).  It is free in the fit and
negative for all four: the Gaia RVs run opposite to the pair's clock motion.

| TIC | K12 (km/s) | measured swing abs(f_v)*K12 (km/s) | f_v | abs(f_v) / abs(1-S) |
|---|---:|---:|---:|---:|
| 63562828 | 10.56 | 16.43 | -1.56 (-1.63 to -1.48) | 1.86 |
| 241124870 | 8.15 | 12.20 | -1.50 (-1.59 to -1.42) | 3.49 |
| 28006159 | 8.86 | 9.49 | -1.07 (-1.15 to -0.98) | 1.41 |
| 354158980 | 18.87 | 25.42 | -1.35 (-1.39 to -1.31) | 1.48 |

If the Gaia line were the light-weighted mean of pair and third star, the
expected size would be abs(1-S) = 0.84, 0.43, 0.76, 0.91 times K12 (last
column would be 1).  The measured swings are 1.4-3.5 times larger, so the
single-line spectrum is dominated by the third star's own lines, not by a
light-weighted blend.  We therefore read the mass ratio as `q = abs(f_v)`:
1.56, 1.50, 1.07, 1.35; and `l3 = S/(1+q)` (the light share column above).
The factor the job asked to leave free thus becomes **1.56, 1.50, 1.07 and
1.35** (signed negative, relative to the pair's own orbital swing).

The alternative reading is kept honest: if the third-star lines were
diluted by a factor g<1 (true swing larger than measured), then
`q = abs(f_v)/g` and the masses and l3 move.  For example at g=0.8 the four
systems would become M3 = 1.76, 1.82, 1.83, 2.28 Suns and M_pair = 3.42,
3.41, 2.45, 3.85 Suns, l3 = 0.624, 0.497, 0.753, 0.712.  Our data give no
evidence for g<1: the observed swing is already larger than every
light-weighted expectation above.  The statistical ranges in the table do
not include this systematic.

The light shares agree in size with the independent slide fits: GPT's
`slide_follow.csv` thirdlight is 0.716, 0.557, 0.842, 0.813 for these four;
Claude2's table gives 0.81, 0.563, 0.886 for the first three.  Our
`l3=S/(1+q)` for 63562828 (0.719) follows GPT, not Claude2's 0.81, because
the joint fit prefers a 2421-d lap and a larger speed swing than her
slide-only values.

## Rate of alternatives

The multi-start search (144-160 starts per star) found one strong minimum
for each star.  The best distinct-lap alternative (more than 10% away in
lap) is:

| TIC | best P (d) | best chi2 | alternative P (d) | alternative chi2 | delta-chi2 |
|---|---:|---:|---:|---:|---:|
| 63562828 | 2421 | 104.4 | 5137 | 2805.6 | 2701 |
| 241124870 | 3337 | 263.6 | 2073 | 1356.1 | 1092 |
| 28006159 | 4267 | 147.0 | 3786 | 205.8 | 58.8 |
| 354158980 | 2927 | 274.7 | 2655 | 1344.5 | 1070 |

TIC 28006159 has the only close runner-up: 3786 d is worse by delta-chi2
58.8 with the same data and should be quoted as the one alternative lap;
we prefer 4267 d.  All 500 fake sets for each star stayed in the same
period valley (no fake reached another minimum).

## Forecast: eclipse delay in 2027, 2028 and 2030

`O-C(t) = K_delay [sin(omega) X(t) + cos(omega) Y(t)]` seconds, positive =
the eclipse is late, with `M = 2 pi (t - T_peri)/P`, `X=cosE-e`,
`Y=sqrt(1-e^2) sin E`, `K_delay = a12*499.004784*sin i` seconds.  This is
the delay relative to the fitted **linear** ephemeris
`c0 + c1*(t-2500)/1000` (the g-band clock, not the V or TESS offsets).
The exact numbers per star are in the CSV, together with `c0`, `c1` and the
inner folding period P_in.  To test any new time: predicted primary eclipse
time = `P_in*N + [c0 + c1*(t-2500)/1000 + O-C(t)]/86400` in BTJD (N integer),
using the g-band values (V and TESS have the offsets in the CSV).

Mid-year = 1 July 00:00 TDB; the range is the minimum and maximum of the
forecast over the whole calendar year.  Brackets are the 16-84% range of
the 500 fake sets.

| TIC | 2027 mid (s) | 2027 range (s) | 2028 mid (s) | 2028 range (s) | 2030 mid (s) | 2030 range (s) |
|---|---:|---:|---:|---:|---:|---:|
| 63562828 | -49 (-87 to -11) | -430 to +326 | -759 (-787 to -732) | -1030 to -430 | -1390 (-1419 to -1358) | -1390 to -1327 |
| 241124870 | +605 (547 to 675) | +250 to +877 | -128 (-201 to -37) | -499 to +250 | -1290 (-1359 to -1211) | -1394 to -1098 |
| 28006159 | +1222 (1063 to 1384) | +774 to +1550 | +233 (19 to 458) | -352 to +774 | -1225 (-1263 to -1170) | -1226 to -1121 |
| 354158980 | -234 (-222 to 251) | -236 to +788 | +1297 (1151 to 1412) | +788 to +1599 | +1922 (1857 to 1967) | +1884 to +1923 |

TIC 354158980's 2027 mid-year point is 28 days before periastron on a very
steep part of the curve (e=0.857): the fake distribution there is strongly
skewed (median -142 s; 68% negative, the rest out to +600 s), so its
mid-year bracket is much less useful than the year range.  The range over
2027 is -236 to +788 s.  In 2028 and 2030 the prediction is comfortably
late for this star.

The sign is easy to remember from the table: for example 241124870 and
28006159 are late by about 0.6 and 1.2 ks at mid-2027, while 63562828 is
early by 49 s at mid-2027 and early by about 0.76 and 1.39 ks at mid-2028
and mid-2030.  The full-year ranges show how much the delay changes inside
a single year and should be quoted alongside the mid-year numbers.

## The 500 fake sets

For each star and each fake set we took the best joint model, added back a
random permutation of that data set's own standardized residuals (ASAS-SN
clock, TESS clock, Gaia RVs, Gaia positions separately; same empirical
scatter and distribution, time order destroyed), and refitted the identical
model from the real best fit.  500 fakes were run per star; all converged.
The 16th-84th percentiles are the ranges quoted above; they are larger
than the formal least-squares errors where the given error bars are
underestimated.  The fakes do not include model systematics (the q
reading above, Gaia calibration, or the possibility of an unrecognised
dilution factor).

## Checks, differences and limits

- The single-orbit model fits all three very different data sets at once:
  the clock delay, the opposite-sign RV swing and the astrometric

  photocentre orbit (including its eclipse-time brightness shift) all use
  the same lap, stretch, phase, omega and tilt.  The fit prefers laps close
  to the earlier clock-only values for 63562828 and 241124870, and between
  the earlier clock and position/speed values for 28006159 and 354158980.
- 354158980's periastron is near mid-2027, so its 2027 forecast is the
  least symmetric one; its lap has the largest range (2851-2995 d).
- No new ASAS-SN requests were made (daily limit).  Data used are the
  cached `clock_nine_oc.csv`, `teams/deepseek2/cache/speeds9` Gaia RVs and
  epoch astrometry, and Gaia epoch photometry from GPT's cache only for
  the brightness term.
- We did not redo the literature search.  Per Grok's opened pages the four
  are PARTLY KNOWN eclipsing pairs, with no published outer lap or third
  star; that is not proof they are new.
- This is a weighing/synthesis job, not a kill test: no light-curve
  modelling of spots/neighbours, no line-splitting, no Gaia calibration
  test was done.

## Files

- `teams/deepseek/four_hidden.csv` - one row per star: all fitted
  parameters, masses, light share, speed factor, forecasts and 16-84%
  ranges, plus the linear ephemeris coefficients.
- `teams/deepseek/four_hidden.md` - this report.
- `teams/deepseek/rule_four_hidden.md` - fixed rule, SHA256
  `aff98b97e3f9b46b667940ae5c964323d2a4cb9b302cb9fd521a3b534b552333`.
- `teams/deepseek/four_hidden_lib.py` (loader and joint model),
  `four_hidden_explore.py` (multi-start fit), `four_hidden_analyze.py`
  (best fit and derived numbers), `four_hidden_summary.py` (final table),
  `four_hidden_fakes.py` (500 fake sets), `four_hidden_altlaps.py`
  (distinct-lap search), `four_hidden_tables.py`.
- `teams/deepseek/four_hidden_fakes_<tic>.csv` and
  `four_hidden_fakes_theta_<tic>.npy` - the 500 fake refits per star.
- `teams/deepseek/four_hidden_best_theta.json`, `four_hidden_best_raw.csv`,
  `four_hidden_alt_laps.csv` - best-fit numbers and alternatives.

## Addendum, 2026-12-26 (job 32-ds-a-forecast-check)

I checked the two remaining disagreements with claude2: TIC 241124870 and
28006159.  The cause is entirely the **eclipse-clock amplitude a12**, not
the mass formula, the light-share definition, the astrometric error
inflation or the interpretation of the free speed factor.  Our a3 values
agree with claude2's to 0.5-1 %; the two clocks (150-day blocks here,
100-day chunks in claude2's code) give a12 = 2.641 vs 2.339 AU
(241124870) and 3.572 vs 3.287 AU (28006159).  Because q = a3/a12 and
M ~ (a12+a3)^3, that gives the quoted weight differences.

The 150-day clock fits the same orbit better (chi2_c = 73.6/30 points
against 118.1/36 for 241124870; 27.9/33 against 119.3/34 for 28006159) and
is the one that includes the two TESS sectors; the 100-day clock was
reproduced with claude2's own code from the slide cache.  I keep the
weights above but add a 10-15 % clock systematic for these two stars (the
formal fake ranges do not include it).  Details and the invented-system
test are in `teams/deepseek/weights_settled.md`.  No number in
`four_hidden.csv` was changed.
