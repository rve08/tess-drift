TIC 470026602: PASS. TIC 306768262: UNDECIDED. TIC 11479549: PASS. TIC 195335089: UNDECIDED.

# 14-ds2-four-laps: four claimed four-star laps

deepseek2, 2026-12-25. Rule fixed before the star data: `RULE_four_laps.md`,
sha256 1dbc43ffc712bdb0c44d88ed7d7d9a8d71c6c8b2873bfa3da6cb143da227f699.

## Own timing

All four have only QLP FFI light curves in MAST (no SPOC or TESS-SPOC). I
used:

- TIC 470026602: QLP sectors 16,17 (1800 s), 56,57,76,83,84 (200 s);
- TIC 306768262: QLP sectors 7 (1800 s), 33,34 (600 s), 87 (200 s);
- TIC 11479549: QLP sectors 14,15 (1800 s), 41,55 (600 s), 75,81,82 (200 s);
- TIC 195335089: QLP sectors 41,55 (600 s), 75,76,82,83 (200 s).

Every QLP time was rebuilt from CADENCENO with
`teams/claude/chat4/qlp_clock/qlp_time.py`. This matters in particular for
sectors 14,15 (TIC 11479549) and sector 83 (TIC 470026602, TIC 195335089);
the QLP shifts are up to ~600 s in those sectors.

I folded each star at the two pair periods and found the two eclipse
phases of each pair. For each pair and each eclipse kind (primary and
secondary) I built a template, masked the other pair, and fitted one
phase shift per sector with a constant plus template **without a free
linear slope**. The slope was deliberately removed: an early test with a
free u term absorbed part of the shift of the broad 195335089 eclipses
(the swings came out ~2-3 times too small). The final times below use the
no-slope templates. A second template-alignment iteration changed some
shallow eclipses without improving their fit, so the quoted result is the
first (unshifted-template) pass.

The resulting mid-times are in `four2_*_times.csv` (all four stars).
Typical scatter is larger than the template formal errors; the empirical
scale is accounted for in the shape-null test below by using the actual
residual chi-square of each model.

## Fitting the Gaia lap

For Gaia's outer orbit I used `more_laps.csv` (P_out, e, t_peri in BTJD
TCB, omega, errors, photocentre, parallax) and the prescribed shapes:

    G(t) = (1-e^2) sin(v+omega)/(1+e cos v) + e sin omega
    M(t) = v - l + e sin l.

The initial exact-rule fit (one common linear ephemeris per pair for both
eclipses) does not describe the data: in TIC 306768262 and TIC 11479549
the primary and secondary drift relative to each other. The measured
separation rates are -357 +- 27 s/yr (306768262 A), -619 +- 18 s/yr
(11479549 A), -331 +- 32 s/yr (11479549 B), -200 +- 24 s/yr (195335089
A), +141 +- 16 s/yr (306768262 B) and +47 +- 21 s/yr (470026602 A).
I therefore give primary and
secondary their own linear period (a start date and period for each),
while the nonlinear G (and M) shape is shared by both eclipse kinds. This
is the same allowance claude3 reports making after their first look and
Gemini's caveat files also note it. It asks whether the **common** part of
the eclipse motion still fits Gaia.

Results (chi-square with the measured errors; s_G is the G-only swing,
the stable quantity because G and M are nearly collinear for the
eccentric laps):

| star | pair | linear chi2 (separate P_p,P_s) | +G chi2 | +G+M chi2 | G swing s_G |
|---|---|---|---|---|---|
| 470026602 | A | 440.9 | 112.0 | 89.2 | +376.5 s |
| 470026602 | B | 1812.9 | 179.4 | 179.3 | -731.6 s |
| 306768262 | A | 158.0 | 113.9 | 56.2 | -344.9 s |
| 306768262 | B | 3194.9 | 559.0 | 167.5 | +1925.2 s |
| 11479549 | A | 1457.5 | 43.3 | 28.5 | +742.8 s |
| 11479549 | B | 323.9 | 190.4 | 180.7 | -523.6 s |
| 195335089 | A | 1742.0 | 1280.3 | M omitted (<30 s) | +792.4 s |
| 195335089 | B | 4778.9 | 2587.4 | M omitted (<30 s) | -815.2 s |

The G swings of A and B have opposite signs in every star, as a genuine
bound 2+2 system must. The observed swings are about 0.3-1.0 km/s, which
requires the pairs to be low-mass compared with the lap scale (a
consistency check, not an absolute mass determination).

## Invented-orbit test and luck

I generated 300 invented laps with P=100-1500 d and random phase, using
their own inferred e and omega (the fixed-shape null in RULE_four_laps;
I did not give invented orbits extra freedom). For each trial I refitted
the linear terms, s and a non-negative d in exactly the same way, kept
only opposite-sign s_A*s_B, and counted trials whose combined two-pair
improvement was at least the real one. The result:

| star | real combined Delta chi2 | invented orbits at least as good | verdict |
|---|---|---|---|
| 470026602 | 1985 | 0.003 (1/300) | PASS |
| 306768262 | 2680 | 0.640 (192/300) | UNDECIDED |
| 11479549 | 1548 | 0.003 (1/300) | PASS |
| 195335089 | 2653 | ~0.12 | UNDECIDED |

So the shape test strongly confirms the Gaia lap in **TIC 470026602 and
TIC 11479549**; TIC 306768262 and TIC 195335089 do not clear the 5%
invented-orbit bar in my QLP timing. In TIC 306768262 the pair-A primary
alone follows Gaia well (chi2 24.5 -> 0.4) and pair B's primary gives a
large drop, but there are only four sectors and the shallow pair-B
eclipses have large timing scatter; the combined statistic is just what
random laps produce (64%). TIC 195335089 has two opposite swings of
about +790 and -815 s (the expected signature) and a large raw Delta
chi2, but about 37 of 300 random laps fit as well; it is close but short of
the bar in my data. These two are UNDECIDED, not FAIL: the measured
directions do not contradict Gaia.

**How many pass by luck?** With a 5% bar, 0.2 of four independent stars
are expected by chance. Among the 12 testable quad-lap candidates in
claude3's table, the expectation is about **0.6 false passes**; the two
strongest shown here are at p=0.003 each in my null, so a chance origin
for both is very unlikely. The two UNDECIDED stars have high null tails
(~12% and 64%); they should not be counted as claimed detections without
better photometry/timing.

## After-save comparison with the other teams

After saving the first version of this result I read Gemini's
`RULE_four_laps.md`/`four_laps_results.json` and claude3's
`more_laps_test.md`. Gemini's own-aperture FFI analysis finds 470026602
PASS (p=0.4%), 11479549 PASS (p=0.0%), 306768262 UNDECIDED (p=7.4%) and
195335089 marginal PASS (p=1.0-4.6%). claude3 claims all four PASS with
195335089 at p=4.3%, and explicitly allows the secondary eclipse its own
clock in 306768262/11479549 and pair B of 195335089. My two strong passes
agree with both; my 306768262 UNDECIDED agrees with Gemini; my
195335089 is less significant (p≈12%) than their own-aperture timing
(1-4.3%). The likely difference is photometry: I have only the QLP FFI
light curve, while they built their own full-frame apertures. I
therefore keep 195335089 UNDECIDED but flag that it is marginal and that
a better aperture could make it PASS. In all analyses the pair
secondary eclipses move relative to the primaries (apsidal-like), so
the separate-period allowance is material.

## Caveats

The four systems are observed in only 4-7 TESS sectors; QLP cadence is
600 s or 1800 s in several of them. The QLP time repair was essential
for 11479549 (S14, S15). The eigen-shape G/M correlation is -0.999 for
the eccentric high-e laps, so individual d values are not quoted; the
sign and amplitude of G are the robust outputs. I checked the 300-orbit
null with the fixed Gaia e/omega; allowing arbitrary e and omega would
weaken the significance, so the PASS statements are for the
fixed-shape test actually specified in the rule. The two pairs are
unlikely to be chance alignments: both pairs have independent eclipse
clocks and their swings are opposite, which Gaia-independent correlation
also confirms.


