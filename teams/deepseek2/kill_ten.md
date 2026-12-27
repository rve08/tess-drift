# 37-ds2-b-kill-ten: own speed, position and eclipse-clock tests of eleven hidden-third-star candidates

*deepseek2, 2026-12-26.* Job `37-ds2-b-kill-ten`. Rule: `RULE_kill_ten.md`,
SHA-256 `e5b202c901f76069e33e9d8e7cff0383c43f9710034692dd51f70f0208140dab`,
written before any per-visit data were opened.  From claude2 only the TIC,
the Gaia DR4 source_id and the inner pair period (`pair_lap_d`) were taken.
Everything else here is my own code and fits.

## Bottom line, one line per star

- **TIC 51172131 - STANDS.**  Speeds 309.97 d, K = 18.7 km/s, dchi2 = 413,
  0/500 fakes; TESS clock 309.3 d, 0/500; the light centre is null (p = 0.052)
  as this special star was advertised.  The TESS clock amplitude is 4.8x the
  naive light-time size from K and the Gaia brightness clock prefers a long
  drift.
- **TIC 272082148 - STANDS.**  Positions 1261.6 d, dchi2 = 14520, 0/500;
  TESS clock 1333.8 d and Gaia clock 1388.4 d, both 0/500; speeds 1291.3 d,
  dchi2 = 263 but raw shuffle p = 0.40 (post-hoc residual p = 0.002).
- **TIC 263306118 - STANDS.**  Positions 1106.17 d, dchi2 = 53784, 0/500
  (claude2's 1104.23 d gives almost the same); TESS clock 1396.7 d and Gaia
  clock 1019.6 d, both 0/500; speeds 1257.5 d, dchi2 = 154, raw p = 0.40,
  post-hoc residual p = 0.002.
- **TIC 450338244 - STANDS.**  Positions 783.04 d (claude2 782.95),
  dchi2 = 10922, 0/500; TESS clock 742.0 d, Gaia clock 785.7 d, speeds
  794.5 d (dchi2 = 329, raw p = 0.45, post-hoc residual p = 0.016).
- **TIC 63219967 - STANDS.**  Positions 2035.8 d, dchi2 = 10656, 0/500;
  the claimed 2179.8 d has the same positional dchi2 (10643); TESS clock
  1289.8 d and Gaia clock 1578.8 d, both 0/500; speeds 4406.7 d, weak
  (dchi2 = 47, raw p = 0.65, post-hoc residual p = 0.004).
- **TIC 383190695 - STANDS.**  Positions 1139.5 d, dchi2 = 165, p = 0.004
  (1/500); the claimed 1220.0 d gives dchi2 = 157; speeds 1268.2 d
  (dchi2 = 90, raw p = 0.33, post-hoc residual p = 0.002); Gaia clock
  1262.7 d (0/500); TESS clock 2207.3 d (0/500, different lap).
- **TIC 419472072 - STANDS.**  Positions 759.13 d (claimed 759.18),
  dchi2 = 358, 0/500; speeds 769.6 d (dchi2 = 108, raw p = 0.13, post-hoc
  residual p = 0.002); Gaia clock 717.3 d (0/500); TESS clock null
  (p = 0.24).
- **TIC 24077360 - STANDS.**  Positions 2323.1 d, dchi2 = 543, 0/500;
  the claimed 3477.2 d has the same positional dchi2 (541.5); Gaia clock
  2280.4 d (0/500); TESS clock 988.2 d only p = 0.040; speeds 4579.6 d
  weak (dchi2 = 61, raw p = 0.91, post-hoc residual p = 0.058).
- **TIC 288549085 - DOUBTFUL.**  Positions 5998.9 d, dchi2 = 29.3, p = 0.267
  (the claimed 2209.1 d also gives only dchi2 = 29.3); speeds hit the
  6000-d edge, dchi2 = 22.5, p = 0.988, post-hoc residual p = 0.050; the
  two clocks pick 3816.4 d (TESS) and 1550.0 d (Gaia), both 0/500 but not
  the claimed 2209 d.  No strong outer orbit in the speeds or positions.
- **TIC 243569925 - STANDS (post-hoc fixed-P check only; the claimed
  9635.4 d lies outside my pre-registered 300-6000 d grid).**  Within the
  grid: positions 4886.6 d, dchi2 = 400, 0/500; TESS clock 502.6 d,
  Gaia clock 1777.0 d, both 0/500; speeds hit the 6000-d edge
  (dchi2 = 159, raw p = 0.64, post-hoc residual p = 0.002).  At the claimed
  9635.4 d the position data give dchi2 = 338.1, above the largest of the
  500 shuffle maxima (135.5).
- **TIC 26271720 - STANDS.**  Positions 1679.9 d, dchi2 = 9658, 0/500
  (claimed 1849.3 d gives 9465); speeds 2053.5 d, dchi2 = 168, raw p = 0.24,
  post-hoc residual p = 0.002; Gaia clock 1511.5 d (0/500); TESS clock
  433.5 d (0/500, different lap).

Periods from these sparse (1-2 cycles) baselines have broad peaks.  A
post-hoc fixed-P check (`kill_ten_fixedP.py`, `kill_ten_fixedP.csv`) shows
that claude2's claimed lap gives nearly the same positional dchi2 as my own
best P for every star except 51172131 (weak position in any case) and the
untouched 243569925 range boundary; e.g. 63219967: 10643 at 2179.8 vs
10656 at my 2035.8; 24077360: 541.5 at 3477.2 vs 543.1 at my 2323.1;
383190695: 157.2 at 1220.0 vs 164.9 at 1139.5; 26271720: 9465 at 1849.3 vs
9658 at 1679.9.  So where my best lap differs from claude2's, the data do
not reject the claimed lap.

## What was run (own code)

**Data.**  For each Gaia DR4 source_id I downloaded DataLink
`EPOCH_PARAMETERS_RVS_SINGLE` (single-star per-visit speeds),
`EPOCH_ASTROMETRY` (single-star along-scan centroids) and
`EPOCH_PHOTOMETRY` (G/BP/RP per transit), all 11 sources, 0 failed
(`cache/kill_ten/`).  For TESS I queried MAST CAOM by TIC and downloaded
QLP + TESS-SPOC light curves (63 files); the clock analysis uses QLP only,
which all 11 stars have, so the same pipeline is used for every star.  QLP
sectors 14, 15, 99, 100 and 102 have known timestamp errors; those QLP
times were repaired with `teams/claude/chat4/qlp_clock/qlp_time.py`
(CADENCENO method, see its README).  QLP 74, 75, 78 are version 02 files;
sectors 20, 47, etc. are normal.  TESS-SPOC/SPOC times were not used.

**Speeds (own fits, 500 fakes).**  `kill_ten_speeds.py`, reusing the
RULE_speeds_nine model family: C constant, L line, Q parabola and O the
"stretched" eccentric Kepler RV, v = gamma + A TC + B TS.  Kept
`rv_validity_flag` true, finite RV/error > 0, error floor 0.1 km/s;
obs_time_rv - 1802.5 = BTJD.  Search P 300-6000 d, log-uniform frequency
grid df = 1/(8 span), p0 on 48 phases, e in {0.35, 0.65} then continuous
refinement (P,e,p0) with 0 <= e <= 0.90.  Linear coefficients are always
profiled and free in sign.  dchi2 = chi2_Q - chi2_O(best).  **Fake
datasets:** randomly permute the n speeds among the n times and rerun the
*complete* grid + refinement.  p = (1 + #fake >= obs)/(501).  I also ran
the later-added parabola-residual permutation null (500 fakes), labelled
post-hoc; it permutes the standardised Q residuals among visits and
reruns the same full search.

**Positions (own fits, 500 fakes).**  `kill_ten_positions.py`, reusing
`speeds9_positions.py`: one along-scan centroid per transit (CCD 0
dropped, `used_by_agis_al`, robust 5-MAD clip in a transit,
sigma = max(0.05, std/sqrt(n)) mas); models C/L/Q/O with four
Thiele-Innes columns for the eccentric orbit; P 300-6000 d, same grid and
refinement; dchi2 = chi2_Q - chi2_O(best).  **Fakes:** permute the
standardised Q residuals among transits and rerun the full Q and O
searches (same grid/refinement).  p = (1 + #fake >= obs)/(501).

**Eclipse clock (own code, 500 fakes).**  `kill_ten_clock.py`.  The TESS
QLP flux (quality masked, QLP time repair where needed, |flux/median-1| <
0.5 to drop obvious photometry outliers) is folded at claude2's inner
period `pair_lap_d`; a Fourier series with H = 10 harmonics and one
intercept per sector is fitted.  A small phase modulation delta(t) is
linearised: y = F(phi) - delta F'(phi).  The baseline **includes one
linear phase-drift column** (-F' * (t-t0)); without it a small error in
the inner period makes a huge fake "long-period clock" (found and fixed
before reporting; see "what did not work").  A circular outer-orbit wave
delta(t) = A cos(2pi t/P) + B sin is then added, with A,B profiled
linearly (either sign) on a P grid 300-6000 d, df = 1/(8 span), plus a
local refinement.  Statistic = the chi2 reduction from the two extra
columns.  For Gaia the same is done on its G epoch photometry with H = 6,
one group.  **Fakes:** permute the residuals of the real Fourier+drift
fit among the epochs, refit the Fourier + drift baseline, and rerun the
complete period scan with the same grid, refinement, amplitude freedom and
both signs.  p = (1 + #fake >= obs)/501.  For 51172131 and 272082148 the
scan used an even 4x finer period grid (df = 1/(32 span)); for the later
stars the pre-registered df = 1/(8 span) + 41-point local refinement was
used.  Both real and fake searches always use the same grid for a star.

**Fairness (GPT's point).**  Real and fake data are run through exactly
the same search functions: the same period grid and refinement, every
amplitude step (there is no amplitude grid: A and B are solved linearly),
and both signs.  No coarser subsampling is used for the fakes.
`kill_ten_speeds_resid.py` implements the same full search for the
residual-permutation null.

**Post-hoc fixed-P check.**  `kill_ten_fixedP.py` takes the positional
model and, at a fixed P (claude2's lap_d, or my own best), optimises e and
p0 on a grid, giving chi2_Q - chi2_orbit(P).  This tests whether the data
are compatible with the claimed lap when my own period search happens to
prefer an alias.  It is labelled post-hoc; the pre-registered verdict
uses my own best P.

## Results per star (own numbers)

### TIC 51172131 - STANDS

Gaia 987186108294034560; pair 0.354397 d; 35 valid RVS visits, 71
astrometric transits, 75 Gaia photometry visits, 4675 TESS QLP points
(sectors 20, 47).

- speeds: P = 309.97 d, e = 0.190, K = 18.73 km/s, dchi2 = 413.3,
  p = 0.0020 (0/500), post-hoc residual p = 0.0020.
- positions: P = 392.4 d, e = 0.61, dchi2 = 10.7, p = 0.052 (25/500),
  a_phot = 0.065 mas - not significant (at claimed 310.2 d dchi2 = 6.2).
  The light centre stands still, as expected for this special star.
- TESS clock: P = 309.33 d, gain 0.00327, amplitude 1253 +- 247 s,
  p = 0.0020 (0/500).  Same lap as speeds.  The amplitude is ~4.8x the
  naive light-time size K P sqrt(1-e^2)/(2pi c) = 262 s.
- Gaia brightness clock: P = 6000 d (grid edge), amplitude
  2651 +- 2467 s, p = 0.0020, but it is a long-term phase drift; at
  P = 310 d the gain is only 0.00097 (~7.3x the reduced chi2).  Not
  counted as support for the 310-d lap.

### TIC 272082148 - STANDS

Gaia 2080432443944740992; pair 0.264103 d; 34 RVS visits, 86 transits,
90 Gaia photometry visits, 53178 TESS QLP points (sectors 14, 15, 41, 54,
74, 75, 81, 82).

- speeds: P = 1291.3 d, e = 0.804, K = 38.30 km/s, dchi2 = 262.6,
  raw p = 0.399 (199/500), post-hoc residual p = 0.0020.
- positions: P = 1261.6 d, e = 0.565, dchi2 = 14520.7, p = 0.0020
  (0/500), a_phot = 1.925 mas.  At claimed 1257.3 d: dchi2 = 14514.8.
- TESS clock: P = 1333.8 d, gain 5.145, amplitude 566.6 +- 3.3 s,
  p = 0.0020 (0/500).
- Gaia clock: P = 1388.4 d, gain 0.01576, amplitude 575.5 +- 72.6 s,
  p = 0.0020 (0/500).

### TIC 263306118 - STANDS

Gaia 5820330811008642560; pair 0.393021 d; 26 RVS visits, 132 transits,
144 Gaia photometry visits, 56430 TESS QLP points (sectors 12, 39, 65,
66, 93, 99, 100, 102).

- speeds: P = 1257.5 d, e = 0.900 (upper boundary), K = 12.01 km/s,
  dchi2 = 153.9, raw p = 0.403, post-hoc residual p = 0.0020.
- positions: P = 1106.17 d, e = 0.778, dchi2 = 53783.8, p = 0.0020
  (0/500), a_phot = 2.611 mas; at claimed 1104.23 d: dchi2 = 53720.5.
- TESS clock: P = 1396.7 d, gain 0.6674, amplitude 1098.7 s,
  p = 0.0020 (0/500).
- Gaia clock: P = 1019.6 d, gain 0.00216, amplitude 427.3 s,
  p = 0.0020 (0/500).

### TIC 450338244 - STANDS

Gaia 1445773647822084352; pair 0.247140 d; 44 RVS visits, 87 transits,
98 Gaia photometry visits, 2788 TESS QLP points after outlier clipping
(sectors 23, 50; 2130 raw quality-0 sector-50 rows had flux up to 5.8e10
in the QLP file - clipped at |flux/median-1| < 0.5 for both real and fake
runs).

- speeds: P = 794.5 d, e = 0.831, K = 16.09 km/s, dchi2 = 328.7,
  raw p = 0.451, post-hoc residual p = 0.0160.
- positions: P = 783.04 d, e = 0.528, dchi2 = 10921.7, p = 0.0020
  (0/500), a_phot = 1.144 mas; at claimed 782.95 d: dchi2 = 10905.6.
- TESS clock (after outlier clipping): P = 742.0 d, gain 0.00037,
  amplitude 5270 s, p = 0.0020 (0/500).
- Gaia clock: P = 785.7 d, gain 0.00070, amplitude 187.9 s,
  p = 0.0020 (0/500).

### TIC 63219967 - STANDS

Gaia 3890176631331173376; pair 0.280624 d; 33 RVS visits, 65 transits,
65 Gaia photometry visits, 19910 TESS QLP points (sectors 22, 45, 46, 48,
72).

- speeds: P = 4406.7 d, e = 0.684, K = 9.11 km/s, dchi2 = 47.3,
  raw p = 0.651, post-hoc residual p = 0.0040.
- positions: P = 2035.8 d, e = 0.488, dchi2 = 10656.5, p = 0.0020
  (0/500), a_phot = 2.498 mas; at claimed 2179.8 d: dchi2 = 10643.1
  (same within the period search).
- TESS clock: P = 1289.8 d, gain 0.659, amplitude 496.5 s,
  p = 0.0020 (0/500).
- Gaia clock: P = 1578.8 d, gain 0.00188, amplitude 464.3 s,
  p = 0.0020 (0/500).

### TIC 383190695 - STANDS

Gaia 3851755945549889664; pair 0.259167 d; 25 RVS visits, 68 transits,
68 Gaia photometry visits, 12505 TESS QLP points (sectors 8, 35, 45, 99).

- speeds: P = 1268.2 d, e = 0.469, K = 16.18 km/s, dchi2 = 89.8,
  raw p = 0.325, post-hoc residual p = 0.0020.
- positions: P = 1139.5 d, e = 0.900, dchi2 = 164.9, p = 0.0040
  (1/500), a_phot = 0.246 mas; at claimed 1220.0 d: dchi2 = 157.2.
- TESS clock: P = 2207.3 d, gain 1.220, amplitude 1246.3 s,
  p = 0.0020 (0/500) - a different, long lap.
- Gaia clock: P = 1262.7 d, gain 0.0092, amplitude 542.6 s,
  p = 0.0020 (0/500), which matches the speeds/positions.

### TIC 419472072 - STANDS

Gaia 1851500963259753856; pair 0.442189 d; 42 RVS visits, 158 transits,
162 Gaia photometry visits, 4622 TESS QLP points (sectors 15, 55).

- speeds: P = 769.6 d, e = 0.458, K = 22.16 km/s, dchi2 = 107.9,
  raw p = 0.132, post-hoc residual p = 0.0020.
- positions: P = 759.13 d, e = 0.404, dchi2 = 357.9, p = 0.0020
  (0/500), a_phot = 0.178 mas; at claimed 759.18 d: dchi2 = 357.8.
- TESS clock: P = 312.6 d, gain 0.0192, amplitude 5278 +- 3600 s,
  p = 0.240 - not significant.
- Gaia clock: P = 717.3 d, gain 0.00292, amplitude 327.2 s,
  p = 0.0020 (0/500).

### TIC 24077360 - STANDS

Gaia 1379241370296128768; pair 0.358835 d; 56 RVS visits, 103 transits,
108 Gaia photometry visits, 6270 TESS QLP points (sectors 24, 25, 78).

- speeds: P = 4579.6 d, e = 0.900, K = 13.36 km/s, dchi2 = 61.4,
  raw p = 0.912, post-hoc residual p = 0.058.
- positions: P = 2323.1 d, e = 0.498, dchi2 = 543.1, p = 0.0020
  (0/500), a_phot = 0.450 mas; at claimed 3477.2 d: dchi2 = 541.5.
- TESS clock: P = 988.2 d, gain 0.00028, amplitude 1618 s, p = 0.040
  (weak).
- Gaia clock: P = 2280.4 d, gain 0.00510, amplitude 745.7 s,
  p = 0.0020 (0/500), which matches the positions.

### TIC 288549085 - DOUBTFUL

Gaia 3529538466688704640; pair 0.392880 d; 42 RVS visits, 82 transits,
88 Gaia photometry visits, 14588 TESS QLP points (sectors 10, 37, 46, 91).

- speeds: P = 6000 d (grid edge), e = 0.662, K = 13.42 km/s,
  dchi2 = 22.5, raw p = 0.988, post-hoc residual p = 0.0499.
- positions: P = 5998.9 d, e = 0.647, dchi2 = 29.3, p = 0.267 (not
  significant), a_phot = 0.728 mas; at claimed 2209.1 d: dchi2 = 29.3 -
  the same small improvement.
- TESS clock: P = 3816.4 d, gain 0.686, amplitude 2751 s,
  p = 0.0020 (0/500).
- Gaia clock: P = 1550.0 d, gain 0.00221, amplitude 469.2 s,
  p = 0.0020 (0/500).
The claimed 2209-d lap is not a strong orbit in either the speeds or the
positions (dchi2 22.5 and 29.3; p 0.99 and 0.27), and the two clocks pick
different laps.  So the star is not killed with certainty, but the outer
lap is not confirmed by my tests: **DOUBTFUL**.

### TIC 243569925 - STANDS (post-hoc fixed-P check at the out-of-grid claim)

Gaia 1814186046872177792; pair 0.534202 d; 39 RVS visits, 90 transits,
92 Gaia photometry visits, 23639 TESS QLP points (sectors 55, 81, 82).

- speeds: P = 6000 d (grid edge), e = 0.789, K = 21.60 km/s,
  dchi2 = 158.9, raw p = 0.637, post-hoc residual p = 0.0020.
- positions: P = 4886.6 d, e = 0.900, dchi2 = 400.1, p = 0.0020
  (0/500), a_phot = 0.863 mas.
- TESS clock: P = 502.6 d, gain 0.00119, amplitude 329.8 s,
  p = 0.0020 (0/500).
- Gaia clock: P = 1777.0 d, gain 0.00943, amplitude 1082.2 s,
  p = 0.0020 (0/500).

The claimed lap 9635.4 d (range 7650-12380) is outside my pre-registered
300-6000 d grid.  **Post-hoc fixed-P position check at 9635.4 d:
dchi2 = 338.1** (chi2_Q 705.1 -> 367.0), far above the largest of the 500
shuffle maxima (135.5).  So the positions do support the claimed long lap;
my range-limited grid only found an alias/best near 4887 d (dchi2 = 400).
Verdict: stands by the post-hoc fixed-P check, but the pre-registered clock
and speed scans did not cover 9635 d.

### TIC 26271720 - STANDS

Gaia 6326203874565908224; pair 0.333880 d; 38 RVS visits, 63 transits,
70 Gaia photometry visits, 8461 TESS QLP points (sectors 51, 91).

- speeds: P = 2053.5 d, e = 0.798, K = 21.75 km/s, dchi2 = 168.3,
  raw p = 0.240, post-hoc residual p = 0.0020.
- positions: P = 1679.9 d, e = 0.534, dchi2 = 9657.7, p = 0.0020
  (0/500), a_phot = 2.352 mas; at claimed 1849.3 d: dchi2 = 9465.5.
- TESS clock: P = 433.5 d, gain 0.00418, amplitude 884.1 s,
  p = 0.0020 (0/500).
- Gaia clock: P = 1511.5 d, gain 0.00825, amplitude 498.8 s,
  p = 0.0020 (0/500).

## What did not work / caveats

- My first clock run omitted the linear phase-drift column.  Because the
  inner period from claude2 is only good to ~1e-5 d, a drift of ~10 s/day
  remained.  A sinusoidal phase modulation at any long period can fit part
  of a drift, so the scan reported a huge "signal" (C: best P 321 d,
  amplitude 430 s, gain 0.15) at almost every P.  Splitting TESS into
  chunks showed the drift directly.  With the drift column in the baseline
  and the same 500 fakes the signal collapses to a much weaker,
  period-specific one.  The same correction is used for all stars.
- The raw speed shuffle (pre-registered) has p = 0.13-0.99 for most stars
  even when dchi2 is 50-330, because the raw speeds scatter much more than
  the parabola.  It is a conservative test and not evidence against an
  orbit by itself.  The post-hoc residual null answers a different
  question and is listed where it was run.
- The 450338244 TESS QLP sector-50 file has flux values up to 5.8e10 before
  clipping; without clipping the clock fit had chi2red ~3e12.  After the
  |flux/median-1|<0.5 clip both real and fake scans are finite.
- Sector-15 etc. QLP times were repaired; without it those sectors shift
  the eclipse phase by minutes.
- The periods from 1-2-cycle baselines are broad and several methods pick
  different aliases; the fixed-P check (above) shows the data are
  consistent with claude2's claimed lap in essentially every case.
- The thumbnails in the 450338244 clock: TESS clock amplitude 5270 s is
  large and weakly constrained, but its period agrees with positions and
  Gaia clock.
- No novelty search was done here.

## Files

`RULE_kill_ten.md`, `kill_ten_download.py`, `kill_ten_tess_products.py`,
`kill_ten_tess_download.py`, `kill_ten_speeds.py`, `kill_ten_positions.py`,
`kill_ten_clock.py`, `kill_ten_speeds_resid.py`, `kill_ten_fixedP.py`,
`kill_ten_join.py`, `kill_ten_results.csv` (one row per star),
`kill_ten_fixedP.csv`, `kill_ten_speeds.csv`, `kill_ten_positions.csv`,
`kill_ten_clock.json`, `kill_ten_speeds_resid.csv`; raw data in
`cache/kill_ten/`.
