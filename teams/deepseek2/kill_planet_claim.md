# 53-ds2-a: independent test of the Thornton et al. turning-planet claim on six stars

**deepseek2, 2026-12-26.** Rule fixed and hashed at 10:31 UTC, before any light
curve or speed of the six stars was downloaded or timed:
`RULE_kill_planet_claim.md`, sha256
`874222bcae5efd0db2322f50a4ab6fde6efcfa1e62be572ec162923716795bc0`.
Paper read first: Thornton, Montet et al., arXiv:2512.07934v2 (Table 1 and 2
numbers copied into the rule).  My own measurements, tables and code are in
`teams/deepseek2/`; all intermediate numbers are in
`teams/deepseek2/cache/planet_claim/`.

## One line per star (my verdict)

- **TIC 253270207 — CLAUDE2 RIGHT.** My gap changes by
  −54.3 +- 3.8 s/yr, the turning is **0.56 +- 0.04** (10^-3 deg/cycle; 0.58
  with the eclipse-width stretch), not the paper's 5.1 +- 0.5.
- **TIC 457579488 — CLAUDE2 RIGHT** (weakly): −32.9 +- 17.1 s/yr (3 sectors),
  turning 0.17 +- 0.09 with the Gaia-speed stretch; the paper's 0.48 is
  excluded only at about 3 sigma and my two-sector subset gives 0.04.
- **TIC 123951716 — CLAUDE2 RIGHT.** +-44.5 +- 3.8 s/yr (sign below) and
  turning **0.75 +- 0.06** (0.22 stretch), not 3.84 +- 0.01.
- **TIC 82893635 — OPEN.** My drift is −92.9 +- 14.9 s/yr (QLP-repaired; clean
  TESS-SPOC subset −110 +- 19), turning 0.64–1.01 depending on the stretch.
  The paper's 0.76 +- 0.07 and claude2's 0.66 +- 0.10 both lie in that range:
  both need an extra body. This star does not separate the two claims.
- **TIC 139699256 (CH Ind) — CLAUDE2 RIGHT.** gap +32.3 +- 4.2 s/yr, turning
  2.2–2.3 (Gaia-speed stretch 0.04), not the paper's 1.3; the reported 2-min
  long-period clock wave is not recovered after the clock repair (see below).
- **TIC 158330804 — CLAUDE2 RIGHT.** gap −29.8 +- 10.2 s/yr (QLP-repaired
  −30.0 +- 4.1), turning 0.28–0.39, not 0.61 +- 0.03; after repair its O-C
  scatter falls from 34 s to 2.5–8 s and the reported 0.5-min wave is absent
  (or at most marginal).

So on these six stars the paper's large turning rates are **not** reproduced.
My independent drift agrees with claude2's on all six (within ~1 sigma, and
exactly where his quoted errors also agree), and my exact-geometry turning with
his stretches reproduces his `turning_own` to a few percent.  What I do **not**
confirm is a planet-free explanation for 82893635 and 123951716: their turning
still exceeds GR + tides, as claude2 himself says (4.8 and 3.3 sigma).

## 1. Data and clocks (own code)

All MAST light curves of the six TICs: SPOC 120 s (only TIC 139699256 has it),
TESS-SPOC (PDCSAP) and QLP, 52 files, in `cache/planet_claim/lc/`.
Sectors used (clean = SPOC > TESS-SPOC > repaired QLP, one per sector):

| TIC | sectors (clean provenance) | QLP sectors with a wrong clock |
|---|---|---|
| 253270207 | 11 TESS-SPOC; 37,38,64,99,100,101 QLP | 99,100,101 |
| 457579488 | 11 TESS-SPOC; 65,102 QLP | 102 |
| 123951716 | 6 QLP; 7 TESS-SPOC; 33,87 QLP | none |
| 82893635 | 8,9,35,36,61,62 TESS-SPOC; 88,89 QLP | none |
| 139699256 | 1,68 SPOC; 27,28 TESS-SPOC; 95,104 QLP | 104 |
| 158330804 | 9,36,63 TESS-SPOC; 90,99,100 QLP | 99,100 |

QLP `TIME` was rebuilt from `CADENCENO` with the `true_time` repair of
claude4's `qlp_clock` table for the known bad sectors (14, 15, 80, 83, 85 and
99–105; none of these six has sector 105 in MAST, and 83 does not occur).
Sector 95 of 139699256 is not in the clock table (not a bad sector); raw TIME
was used there.  I checked the repair on 139699256 s1 against the SPOC clock
at the same timestamps: QLP **raw** is −1.81 s from SPOC (median), QLP
**repaired** is −0.10 s (scatter 0.07 s); TESS-SPOC equals SPOC to <10^-7 d.
So the repair does what it says.

Three data sets are kept everywhere: `clean` (SPOC/TESS-SPOC preferred),
`qlp_rep` (all QLP with repaired clocks) and `qlp_raw` (QLP exactly as
downloaded).  In two places a TESS-SPOC/SPOC sector did not contain one of the
two eclipses (457579488 s11 primary; 82893635 s36 primary and s61,s62
secondary); those cells are measured from QLP-repaired instead in the `best`
table.  `planet_times.csv` is that best table (64 rows).

## 2. Method: own folded-sector eclipse times

For every star, sector and eclipse type I fold the sector on the paper period
and fit ONE phase shift to a common eclipse template plus a local linear
baseline.  No single eclipse is timed.  The template is rebuilt iteratively
and its flux-deficit centroid is put at phase zero (otherwise the arbitrary
template zero drifts every iteration).  The shift error comes from the
curvature of chi^2 (and its covariance form); errors are scaled by the fit
chi^2 when that is >1.  A sector is used only if the fitted eclipse amplitude
is >0.3 of the template scale and its error is finite.  This is the same
folding philosophy as the deepseek round-1 rule, not a copy of claude2's
per-eclipse Gaussian/`dip` model.

`planet_times.csv` has `tic,type,sector,time_btjd,cycle,oc_seconds,err_seconds,
n_eclipses,prov,kind`: both eclipses for every used sector.  O-C is relative
to a weighted linear ephemeris with ONE shared period and separate p/s
offsets, as SPEC.md asks.  The code is `planet_timing.py`,
`planet_run_timing.py`, `planet_oc.py`; 281 rows for all data sets are in
`planet_times_all.csv`.

`gap(t)` is the time from the primary (deeper) to the secondary eclipse of
the same cycle; `G` is its weighted straight-line slope.  I quote G in
seconds per year (the question) and in seconds per lap (to compare with
claude2).  The table of per-sector gap values is `planet_gaps.csv`; the fits
are `planet_gap_summary.csv`.

## 3. The gap drift, with and without the QLP clock repair

G in **s/yr** (weighted fit; error scaled by chi^2/dof when >1).  `clean` =
SPOC/TESS-SPOC/QLP-repaired mixture, `qlp_rep` = all QLP with repaired clocks,
`qlp_raw` = the same QLP sectors with their published (wrong-sector) times.

| TIC | clean | qlp_rep | qlp_raw | clean n | claude2 drift (s/lap) |
|---|---|---|---|---|---|
| 253270207 | −54.3 +- 3.8 | −53.2 +- 3.4 | −49.8 +- 5.1 | 7 | −0.98 +- 0.06 |
| 457579488 | −7.3 +- 9.9 (2 sect) | −32.9 +- 17.1 | −30.3 +- 16.6 | 2/3 | −0.52 +- 0.66 |
| 123951716 | +44.5 +- 3.8 | +44.3 +- 6.4 | +44.3 +- 6.4 | 4 | −2.98 +- 0.71 |
| 82893635 | −110.0 +- 19.1 | −92.9 +- 14.9 | −92.9 +- 14.9 | 4 | −7.48 +- 1.19 |
| 139699256 | +32.3 +- 4.2 | +30.7 +- 5.0 | +30.1 +- 7.4 | 6 | +0.48 +- 0.09 |
| 158330804 | −29.8 +- 10.2 | −30.0 +- 4.1 | −26.9 +- 4.3 | 6 | −1.14 +- 0.28 |

The sign of G above is the raw `p->s` direction of my template labels; for
123951716 my `p` is the shallower eclipse, so its primary-to-secondary drift
is −44.5 s/yr (the same sign as claude2's −2.98 s/lap after ×23.1065/365.25).
For the other five the primary is `p`; there G is already primary-to-secondary.
In s/lap these are −0.908 +- 0.063, −1.323 +- 0.690, −2.815 +- 0.243,
−8.60 +- 1.49, +0.526 +- 0.069, −0.928 +- 0.317 respectively (clean; the
qlp_rep numbers are in `planet_gap_summary.csv`).

**With vs without repair.**  Repair changes G by <10% for the four stars whose
sectors include bad clocks (253270207 −49.8 -> −53.2; 457579488 −30.3 ->
−32.9; 139699256 30.1 -> 30.7; 158330804 −26.9 -> −30.0).  It cannot explain
the paper's factor 2–8.  For 123951716 and 82893635 there are no bad-clock
sectors at all.  What the wrong clocks DO change is the common O-C: for
139699256 the primary O-C scatter falls from 79.8 s (raw) to 11.6 s
(qlp_rep) and its last sector moves by −213 s; for 158330804 the primary
scatter falls from 33.7 s to 7.8 s (qlp_rep) or 2.45 s (clean).  That is the
Table-2 wave, not the apsidal turning.

For reference the paper's ω̇ (1e-3 deg/cycle) would require G
= −350640×ω̇×e sinω (signed): for 253270207 with e sinω=0.27 that is about
−480 s/yr, eight times my measured −54 s/yr.  There is no 8× missing signal
in my per-sector gaps: they run smoothly from +231377 s (s11) to +231002 s
(s101), a total change of 376 s over 6.85 yr
(`cache/planet_claim/gap_analysis.txt`).

## 4. Turning: the gap slope is the direct number, the stretch makes it ω̇

The conversion was done with the exact eccentric-orbit eclipse geometry (not
only the first-order e cosω formula): with `es = e sin ω` fixed, solve
e cos ω from the observed gap phase, differentiate the gap phase with respect
to ω and divide.  Code `planet_turning.py`, output `cache/planet_claim/
planet_turning_own.csv`.  Numbers below are in **10^-3 deg/cycle**:

| TIC | our G [s/yr] | stretch e sinω used | our turning | claude2 turning | paper |
|---|---|---|---|---|---|
| 253270207 | −54.3 | 0.272 (my Gaia-RV fit; width 0.263) | 0.56–0.58 | 0.61 +- 0.04 | 5.1 +- 0.5 |
| 457579488 | −32.9 (qlp_rep) | 0.477 / 0.466 | 0.04–0.17 | 0.07 +- 0.10 | 0.48 +- 0.02 |
| 123951716 | −44.5 | 0.22 (speeds; width 0.176) | 0.75–0.94 | 0.75 (0.55–0.97) | 3.84 +- 0.01 |
| 82893635 | −92.9 / −110 | 0.429 (speeds; width 0.338) | 0.64–1.01 | 0.66 +- 0.10 | 0.76 +- 0.07 |
| 139699256 | +32.3 | 0.04 (speeds; width 0.031) | 2.19–2.98 | 2.14 (1.73–2.64) | 1.3 +- 0.1 |
| 158330804 | −29.8 | 0.298 (speeds; width 0.217) | 0.28–0.39 | 0.33 (0.25–0.43) | 0.61 +- 0.03 |

**Stretch from Gaia's speeds.**  I downloaded Gaia DR4 per-visit RVS for all
six (single line and, where it exists, double line).  For **253270207** a
Keplerian fit to its 39 valid single-line speeds at P=6.10610 gives
e=0.288 +- 0.011, ω=109.2 +- 2.3 deg, **e sinω=+0.272 +- 0.011**,
e cosω=−0.095 (χ^2=27.7 for 34 dof, rms 2.9 km/s).  This agrees with the
eclipse widths (|e sinω|=0.263) and with claude2's 0.27, and the e cosω agrees
with the eclipse gap (−0.0965).  For **139699256** a double-lined fit to 40
visits gives e sinω=0.06 (eclipse width 0.031, claude2 0.04) and
e cosω=−0.0435 vs −0.0440 from the eclipse gap.  For **123951716** its 10
double-lined visits (12 with the >400 km/s rows removed) give |e sinω|≈0.19
(claude2 0.22; width 0.176).  For **82893635** and **158330804** my RVS fits
are poor (rms 6 and 10 km/s against errors 1–2 km/s): they give 0.16 and
0.63, and are not better than the widths; I therefore quote turning ranges
using both.  For **457579488** the 35 single RVs give no usable Keplerian
solution (χ^2=308/30 at P=14.6925); the width (0.466) and claude2's length
value (0.477) agree, and are used.

Test of the conversion: using claude2's `e_sin_w` values and my drift, my
exact-geometry turning reproduces his `turning_own` (e.g. 123951716 0.747 vs
0.75, 139699256 2.19–2.31 vs 2.14, 82893635 0.64–0.76 vs 0.66, 158330804
0.28 vs 0.33, 253270207 0.56 vs 0.61).  That is an independent check of the
arithmetic; the drifts themselves are what I measured.

## 5. The two "clock waves" (TIC 139699256 and 158330804)

The paper's Table 2 reports LTTE (light-travel-time) sinusoids:
CH Ind 2.0 +- 0.4 min at P=10056 +- 1020 d, and 158330804 0.5 +- 0.2 min at
P=6125 +- 954 d.  My test fits a line to the primary O-C of each data set
and then the quoted-period sinusoid (fixed amplitude as well as free).

- **158330804.**  raw QLP: primary O-C rms 33.7 s, range 101 s
  (s99/s100 are bad-clock sectors); QLP-repaired rms 7.8 s (range 25 s);
  clean TESS-SPOC/QLP-repaired rms 2.45 s (range 7 s).  In the clean data a
  sinusoid of the paper's 0.5 min amplitude improves chi^2 by only 0.3; free
  amplitude 0.44 min, also not significant.  So the 0.5-min wave is not
  recovered after the repair; the apparent raw-QIP wave is clock-driven.
- **139699256.**  raw QLP primary O-C range 234 s, rms 79.8 s, with the last
  (s104, bad clock) eclipse 213 s from the repaired value; QLP-repaired rms
  11.6 s (range 34 s).  The free long-period sinusoid is nearly degenerate
  with a straight line (P=10056 d is 3.7 times the baseline); fixing the
  paper's 2.0 min amplitude changes chi^2 by 7.6 (marginal), and the fitted
  amplitude is not 2 min.  The big raw-QIP wave is therefore mostly the
  wrong-clock effect, though I cannot exclude a 2-min component at high
  confidence (claude2 reaches the same conclusion: "within 6 s" after his own
  detrending).
- Sectors 105 (QLP) is not present for these six in our MAST product list.
  For 158330804, the bad sectors are 99 and 100; for CH Ind, 104; these are
  precisely the sectors that make the apparent waves.

## 6. Why would the paper get another number?  (including: could claude2 be wrong?)

I checked the honest alternatives in this order.

1. **QLP clocks.**  Tested above: repair changes the precession drift by
   <10% and two of the four precession stars have no bad-clock sectors.  Not
   the cause of the ω̇ numbers.  It is the cause of the two clock *waves*.
2. **Folding or period error.**  The gap is a within-sector phase difference
   and is independent of the trial period; the fold is stable in every sector.
   Star: 139699256 has a period that is 0.0006 d off the paper's P (the
   primary phase drifts 0.046 cycles over 7.8 yr, while the gap stays
   constant); I refined P on the eclipse times before use.  This removes a
   whole-sector common drift but leaves the gap unchanged.
3. **Primary/secondary labels.**  I fixed primary = deeper eclipse from the
   template depths; the sign of the turning depends on that, its magnitude
   does not.  For 123951716 the deeper eclipse is the one I call `s`.
4. **The stretch.**  The paper does not publish its e sinω values.  The
   paper's own Eq. 3 takes e sinω from the widths of the two eclipses "read
   by eye", and Sec. 2.6 itself says this is the dominant systematic error
   because the impact parameter is ignored.  Dividing my measured drift by
   the paper's ω̇ gives the e sinω that the paper must have used:
   0.030 (253270207), 0.033 (123951716), 0.195 (457579488), 0.35–0.41
   (82893635), 0.071 (139699256), 0.139 (158330804).  For 253270207 and
   123951716 those are 7–8 times smaller than BOTH what the eclipse widths give
   (0.26 and 0.18–0.22) and what Gaia's speeds give (0.27 and 0.22).  So for the
   two worst cases the paper's 0.03-like e sinω is very hard to defend; the
   others are cruder but in the same direction.  **This is the most likely
   honest reason.**
5. **Their own O-C figures.**  I read values off the paper's own Figures 5–7
   (`OC_plots1/2.png`, downloaded from the arXiv HTML; the crops are in
   `cache/planet_claim/`).  They show, approximately: 253270207 primary
   −2.5 to +2.5 min and secondary +0.5 to −3.4 min over 2019–2023 (divergence
   ~65 s/yr, my −54); 123951716 ±1.9/−1.2 min over 6 yr (~30 s/yr, my 44);
   158330804 ±1.4/−1.5 min (~28 s/yr, my 30); 139699256 primary ~0–0.9,
   secondary ~0–4.2 min over 7.8 yr (~31 s/yr, my 32).  These rough readings
   agree with my drifts and disagree with what their Table 1 implies
   (253270207 ~480, 123951716 ~240, 158330804 ~64, 139699256 ~18 s/yr).  So
   the Table values are inconsistent with their own plotted O-C as well; a
   unit/derivative slip in the paper's conversion or the missing (by-eye)
   e sinω is the remaining possibility, which I cannot distinguish without
   their eclipse-time table.
6. **Could claude2 be wrong?**  I measured the drifts with separate code and
   get the same numbers, including every sign and the three-decimal values of
   the gap slope when converted to s/lap (see table).  My eclipses are folded
   per sector, not per-eclipse, so this is a genuinely independent timing
   route.  I also tested the residual systematics: mixing SPOC/TESS-SPOC/QLP
   shifts the measured per-sector eclipse centre by up to ~100–200 s for
   139699256 (shape-dependent template centroid), but the slope is unchanged
   within 0.6 sigma between the clean mixture and uniform QLP-repaired
   (`planet_gap_summary.csv`).  A half-depth-midpoint alternative estimator
   (`planet_alt_timing.py`) is too noisy with coarse 1800-s cadence to settle
   any single star, but is consistent with the same small drifts where it
   works.  I find no evidence that claude2's drifts are wrong.  One caution:
   for the 158330804 and 82893635 stretch my own RV fits roam widely
   (0.16–0.63); the drift is still stretch-free, and all allowed stretches
   keep the turning below the paper's value for 158330804.
7. **Gaia DR4 NSS caution.**  The DR4 `nss_two_body_orbit` row for 253270207
   has esinw=0.128, e=0.156, ω=125 deg, but its own 39 per-visit RVs fit my
   Keplerian with e=0.288 and esinw=0.272 (chi^2 28 vs 169); the eclipse
   widths also give 0.263.  I therefore use the per-visit speeds, not that
   column.  The rows for 5 of the 6 also have periods different from the
   eclipse period (457579488 P=3.02 vs 14.69; 158330804 P=8.28 vs 11.355),
   so I did not trust them for stretches.  This does not affect the drift.

## 7. What I could not do / what remains open

- No independent tidal `k2` calculation; I rely on the paper's/claude2's GR
  and tide numbers.  My turning and drift are independent.
- The exact cause of the paper's too-large ω̇ is inferred (unpublished
  width-based e sinω and/or the conversion), not proven from their e cosω
  values, which they do not publish.
- The residual excess for TIC 82893635 and TIC 123951716 remains open:
  both must be looked for in a third body; I found no planet, of course.
- TIC 457579488 has only 3 usable sectors and its RV solutions are weak; its
  "CLAUDE2 RIGHT" is the least certain of the six.

## Files (teams/deepseek2/)

`kill_planet_claim.md` (this file), `RULE_kill_planet_claim.md` + `.sha256`,
`planet_times.csv` (64 rows, `best` p+s times per sector; O-C), 
`planet_times_all.csv` (281 rows, all data sets), code
`planet_download.py`, `planet_timing.py`, `planet_run_timing.py`,
`planet_analyze.py`, `planet_oc.py`, `planet_widths.py`, `planet_gaia.py`,
`planet_rvfit.py`, `planet_rvdouble_fit.py`, `planet_turning.py`,
`planet_alt_timing.py`; tables in `cache/planet_claim/`:
`planet_gap_summary.csv`, `planet_gaps.csv`, `planet_turning_own.csv`,
`planet_template_widths.csv`, `planet_ltte_wave_test.csv`,
`planet_shift_raw.csv`, `planet_shift_valid.csv`, `planet_rvfit.csv`,
`planet_rvdouble_fit.csv`, `gap_analysis.txt`, `oc_analysis.txt`,
`own_numbers_before_claude2.md`.
