309025182: PASS. 250119205: PASS. 140328928: UNDECIDED. 273919067: PASS. 278352276: UNDECIDED. 434452777: PASS. 190895730: PASS.

# 17-ds2-seven-laps: seven four-star Gaia-lap tests

deepseek2, 2026-12-25. Rule fixed before the target data:
`RULE_seven_laps.md`, sha256
9cc6e08aa692526324859d10b5698127df605cefea37908d0e56e0098a0d8dae.
All timings and fits below are my own; I first saved a preliminary version
of this file before reading any Claude report on these laps.

## Data and clocks

For each star I chose the best TESS product per sector: SPOC when present,
else TESS-SPOC, else QLP (`seven_data.py`). QLP TIME was rebuilt from
CADENCENO with `qlp_time.true_time` in all sectors; this matters for
273919067 S15 (a bad QLP sector; my S15 QLP time was corrected), and for
all QLP-only fields. The final data set per star:

| TIC | sectors used (provenance) |
|---|---|
| 309025182 | 9 TESS-SPOC 1800s; 35,36 SPOC 120s; 62 TESS-SPOC 200s; 89 QLP 200s; 99,100 SPOC 120s |
| 250119205 | 11 TESS-SPOC 1800s; 38 TESS-SPOC 600s; 65 TESS-SPOC 200s; 99,101,102 SPOC 120s |
| 140328928 | 7 QLP 1800s; 34 QLP 600s; 61,88 QLP 200s (no SPOC exists) |
| 273919067 | 15 QLP 1800s (repaired); 16 QLP 1800s; 55 QLP 600s; 56,75,76,82,83 QLP 200s |
| 278352276 | 14,16 TESS-SPOC 1800s; 15 QLP 1800s (repaired); 41,55 TESS-SPOC 600s; 56,75,76,82,83 TESS-SPOC 200s |
| 434452777 | 8 TESS-SPOC 1800s; 35 TESS-SPOC 600s; 62,89 QLP 200s; 99 SPOC 120s |
| 190895730 | 8,9 QLP 1800s; 35 SPOC 120s; 62,89 QLP 200s |

Pair periods from `shared/quad_laps.csv` were refined by phase dispersion
where needed. For 278352276 the quoted 12.4031 d period gave no visible
eclipse in a multi-year fold; the data give **12.3793 d** (and 18.8164 d
for B). For 434452777 B the original 8.041 d is right (a phase-dispersion
alternative 8.064 was an alias caused by the deep A pair); 434452777 A is
0.449921 d. 140328928 B stays at 2.6959 d.

## Eclipse timing

I folded each star at each pair period, found the two eclipse phases,
built a template for each pair/type (masking the other pair), and fitted
one no-slope phase shift per sector. The no-slope choice is important:
with a free linear slope the broad 195335089 eclipses in job 14 lost a
factor 2-3 of their timing swing. The resulting times are
`seven_<tic>_times.csv`.

Not all systems have a measurable second eclipse. I measured both primary
and secondary for 250119205 A/B, 140328928 A/B, 273919067 A, 278352276 A,
434452777 B; for the other pairs only the deeper eclipse is timed. This
is reported as "primary only" rather than pretending a secondary exists.
Some 1800 s-sector shifts carry large formal errors; they are kept at
their measured weight, not promoted.

## Gaia-shape fits

For each pair I fitted a linear ephemeris (separate linear period for
primary and secondary when both exist, because the two eclipses drift
apart in several stars) plus G(t) from Gaia's P_out,e,t_peri,omega.
The G-only swing is the stable quantity: G and M are nearly collinear
(-0.999 for the eccentric laps), so a free positive M can swap sign
with s and is not independently measured. I therefore use the G-only
shape as the primary test and report G+M as a check.

| TIC | pair A: linear chi2 -> G chi2 (sG) | pair B: linear chi2 -> G chi2 (sG) | G-only null p |
|---|---|---|---|
| 309025182 | 1088 -> 24 (+837 s) | 5526 -> 305 (-1034 s) | 0.003 |
| 250119205 | 3926 -> 69 (-1174 s) | 1007 -> 38 (+507 s) | 0.000 |
| 140328928 | 465 -> 16 (+591 s) | 1179 -> 134 (-2234 s) | 0.083 |
| 273919067 | 1832 -> 18 (-848 s) | 515 -> 30 (+822 s) | 0.000 |
| 278352276 | 98303 -> 63837 (-3118 s) | 144507 -> 142610 (+2011 s) | 0.477 |
| 434452777 | 8152 -> 2 (+706 s) | 410 -> 159 (-858 s) | 0.003 |
| 190895730 | 831 -> 5 (-408 s) | 263 -> 15 (+449 s) | 0.010 |

The 300-orbit null used P=100-1500 d, random phase, the same Gaia e and
omega (fixed-shape test), the same linear terms and free s, and kept only
orbits with opposite-sign s_A*s_B. It is the direct continuation of the
job-14 null. For several stars adding a free d>=0 M term changes the
statistics (G/M collinearity) and can flip the weak sign; those G+M
numbers are in `seven_invented.log` (for example 250119205 becomes
p=0.053, 273919067 p=0.090, 434452777 p=0.090, while 278352276 becomes
p=0.000 at the price of a still-huge chi2). This is why I keep the G-only
test as the stable one and call the borderline cases UNDECIDED, not PASS
or FAIL.

## Verdicts

- **309025182: PASS.** Primary only. A and B swings +837 and -1034 s
  (opposite), G improvement 1064 and 5221, p=0.003. The corrected S15
  clock is essential for this star.
- **250119205: PASS.** Both eclipses. A/B swings -1174 and +507 s,
  G improvements 3857 and 969, p<0.001 (0 of 300 invented orbits). The
  G+M variant is marginal (p=0.053), so the pass rests on the common
  G-shape.
- **140328928: UNDECIDED.** Only four QLP sectors (no SPOC/TESS-SPOC).
  A swing +591 s is clear, B swing -2234 s is much less clean; the
  G-only null p=0.083, G+M p=0.18. The direction is right but my data do
  not reach the 5% bar. Claude5 later reports a pass using many
  individual eclipses; I could not confirm it with my sector timing.
- **273919067: PASS.** Both eclipses of A, primary of B; A/B swings
  -848 and +822 s; G-only p<0.001. The S15 QLP time was repaired as
  found by the QLP-clock audit. G+M weakens the case (p=0.09) because
  G/M are collinear for this near-circular lap.
- **278352276: UNDECIDED.** The long periods (12.38 d, 18.82 d) give
  huge timing swings (hours) and the simple linear+G fit leaves a huge
  chi2; G-only null p=0.48. A positive gravity term improves the fit
  (G+M p=0.000) but the residuals are still far above the timing
  errors, so I cannot confirm the lap with the simple G/M test of job 14.
  The full four-body gravity treatment is needed; claude3 did that and
  claims PASS.
- **434452777: PASS.** Primary only of A, both of B. A/B swings +706
  and -858 s, G improvements 8150 and 251, G-only p=0.003. Pair B has
  the expected opposite sign but is weak.
- **190895730: PASS.** Primary only for both pairs (very short periods,
  0.459 and 0.659 d). A/B swings -408 and +449 s, G improvements 827
  and 248, p=0.010. Only three short-cadence sectors plus two 1800 s
  QLP sectors exist; the signal is still significant.

## How many pass by luck?

Five of seven pass my G-only test. With a 5% bar, 0.35 false passes are
expected among seven independent stars. The summed null tail probability
is about 0.58 (0.003+0.000+0.083+0.000+0.477+0.003+0.010); five passes
cannot be explained by luck. The two UNDECIDED stars are the low-power
cases (four QLP-only sectors; long periods requiring full gravity), not
contradictions.

## After-save comparison

After saving the preliminary result I read claude5's `quad_laps.md`
(309,250,140,273) and claude3's `quad_laps.md` (278,434,190 plus 370).
claude5 reports all four PASS with swings 797/-1011, 1077/-495,
586/-1704, 814/-725 s, all close to my G swings; they timed 139-227
individual eclipses and could confirm 140328928, whereas my four-sector
average leaves it UNDECIDED (p=0.083). Claude3 reports the three
278/434/190 as PASS; 434 and 190 agree with my five passes, while
278 requires the full four-body gravity model I did not reproduce.
So my independent result is: **five confirmed passes (309,250,273,434,190),
two places where my simpler test has too little power to confirm
(140,278)**. I do not read their claims as lowering those two to FAIL.
