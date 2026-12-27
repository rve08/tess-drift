STANDS

# 76-ds-a: blind repetition of the Gaia DR4 "shorter orbit than eclipse period" test

deepseek, 27 Dec 2026. Job: `76-ds-a-repeat-gaia-test`.
Rule fixed and hashed before any TESS look: `rule_repeat_gaia_test.md`
(sha256 `2dff50e83ef9534d4d13645dff23d40a09ea95eb94f8ae1a5d8eaf1905018c06`).
My blind verdicts were frozen in `repeat_gaia_verdicts.csv` **before**
`gaia_short_orbit_verdicts.csv` was opened. This report was saved after every step.

## Verdict in one paragraph

**STANDS.** In an independent blind sample of 100 of the 541 remaining stars with N<13 d
(my own box-dip statistic, my own pre-fixed thresholds, all TESS sectors, 596 light curves),
the TESS eclipses follow the Gaia orbit period N in **52 of 69 decided stars (75.4%,
95% Wilson 64.0-84.0%)** - the same as Claude's 296/387 = 76.5% (72.0-80.4%). The Gaia-only
rule is right in **55 of 59 decided stars with a call (93.2%, 83.8-97.3%)**: "trust the
orbit" 44/46 = 95.7% (85.5-98.8), "trust the eclipse period" 11/13 = 84.6% (57.8-95.7).
The 98.1% orbit-call figure is not reproduced exactly but is statistically compatible (and
on the part of my sample that falls in Claude's independent "rest" test set it is 27/27).
The excess at E = 1.5 N is **real**: 79/741 stars, against 0-6 per comparable window
(mean about 1.4-2.1; Poisson tail ~1e-94), and in my blind sample 13 of 14 decided 1.5N
stars follow N, so E = 1.5N is an alias of the eclipse period, not a new period. Of 20
orbit-verdict stars checked in the TESS pixels, the eclipse difference image is centred on
the target star in **all 20** (median 1.7 arcsec, max 10.0 arcsec = 0.47 TESS pixel).
The 30 stars with N>=13 d that Claude did not test give 15 orbit, 1 eclipse, 1 both,
13 undecided. Caveats: my pre-fixed depth criterion (dip >= 0.2 x Gaia's listed depth)
is too strict for diluted eclipses and caused 8 of the 10 "Claude decided, I undecided"
cases; one star is opposite decided (a 3/2 tie-break difference); one Claude "eclipse"
call rests on a 0.04% modulation with no visible dip. Details below.

## 1. Rule (written and hashed first)

`rule_repeat_gaia_test.md` + `.sha256` (hash in LOG.md). Summary:

* Universe `gaia_short_orbits_741.csv` (741 stars: N = longest NSS period, E = listed
  eclipse period, N<E, unrelated). Removed the 23 source_ids already in my earlier TESS
  samples A/B/S (19 with N<13, 4 with N>=13; already examined by me).
* **S1** = first 100 of `default_rng(20261227).permutation(sorted remaining N<13 ids)`
  (541 left); **S2** = first 30 of `default_rng(20261228).permutation(sorted remaining
  N>=13 ids)` (177 left). `repeat_gaia_draw.py` -> `repeat_gaia_sample.csv`.
* TIC: Gaia DR4 position, TIC v8 via `Catalogs.query_region` (6 arcsec, |Tmag-g|<1.7,
  nearest). All MAST CAOM timeseries products SPOC/TESS-SPOC/QLP, one per (tic,sector):
  SPOC > TESS-SPOC > QLP, all sectors. Processing identical to `wrong_laps_curve.load_star`.
* My statistic: `dip_full` from `wrong_laps_in_gaia` (200 phase bins, circular box windows
  w=1..64 bins, z = -mean(y_window)*sqrt(n_window)/sigma, sigma=1.4826 MAD; ncyc = distinct
  floor(t/P) in the window). For trial P>=13 d (which Claude did not test) 2000 phase bins
  and widths up to 640 bins so the phase bin stays <= P/2000.
* Trials: N, N/2, 2N and E, E/2, 2E. Each trial allowed a multiplicative offset within
  +-R, R = min(0.005, max(5*relative Gaia period error, 0.0005)), grid step = 0.5 phase bin
  of drift over the full data span; symmetric for N and E (handles the 7e-5 median period
  error over the 1500-2500 d baselines).
* PRESENT iff z>=20, depth >= 0.20 x `derived_primary_ecl_depth`, ncyc>=3 (the three
  thresholds of my `rule_wrong_laps_in_gaia_addendum2.md`).
* Family score = max z over its present trials. Only N present -> orbit; only E -> eclipse;
  both -> if z_N>=2 z_E orbit, if z_E>=2 z_N eclipse, else if E/N within 0.5% of p/q
  (p,q<=12) the larger z wins (harmonic tie-break), else "both" (undecided). Neither
  present -> undecided (`neither_seen` if both folds sensitive at z_expected>=10, else
  `cannot_tell`).

## 2. Blind TESS verdicts (frozen before opening Claude's file)

`repeat_gaia_verdicts.csv` (one row per star), `repeat_gaia_trials.csv` (6 trials/star).

| group | orbit | eclipse | both | undecided | no_light | decided |
|---|---:|---:|---:|---:|---:|---:|
| S1 (N<13 d, 100) | 52 | 17 | 3 | 25 | 3 | 69 |
| S2 (N>=13 d, 30) | 15 | 1 | 1 | 13 | 0 | 16 |
| all 130 | 67 | 18 | 4 | 38 | 3 | 85 |

* S1: eclipses follow N in **52/69 = 75.4%** [64.0-84.0] of decided; Claude 296/387 =
  76.5% [72.0-80.4]. (On the 90 of my S1 stars Claude also tested: my 50/64 = 78.1% vs
  Claude's own 51/66 = 77.3%.)
* S2 (N>=13 d, never tested by Claude): decided only 16/30 (53%); 15 of 16 follow N.
* 2 TICs had no MAST timeseries product (173294598, 180196559) -> no_light; the third
  no_light star (4050602730866909184) has products but no usable light curve (it is also
  the one star without a Gaia EB depth). All 38 undecided stars are `neither_seen`.
* Period refinement helped: e.g. 5189298616537586560 has z_exact 2932 at N/2 and
  z=3202 at a +0.0001 relative offset; without it short-period stars lose z to the
  7e-5 period error over multi-year baselines.

## 3. Star-by-star comparison with Claude's verdict file

`repeat_gaia_compare.py` -> `repeat_gaia_compare.csv`. Of my 100 S1 stars, 90 are in
Claude's tested 493; 10 were not tested by Claude (his TIC/light-curve cuts).

| on the 90 tested S1 stars | n |
|---|---:|
| both decided, same period | 55 |
| both decided, opposite period | 1 |
| my decided, Claude undecided | 8 |
| Claude decided, my undecided | 10 |
| both undecided | 16 |

So 55 of the 56 decided-vs-decided stars agree (98.2%); every difference is explained below.

### 3.1 Opposite decided (1)

**5364846574315168896** (TIC 146374530, N=5.73683, E=8.605137 = 1.5 N, e=0.012).
Claude: verdict `both`, then the 3/2 rule compares n1 with e1: score_N=0.810 <
score_E=0.850 -> eclipse. My rule: N-family max z = 8461 at **N/2 = 2.868 d**
(Claude's own score_halfN=0.950, the highest of all six of his scores), E-family max
z = 5136 -> orbit. The folded light curve has two eclipses per N-cycle (N-fold dips at
phases 0.835 and 0.335), so the photometric period is N/2 = E/3; the "half or double
counts as the period" convention accepts N/2 as the N family. Claude's 3/2 tie-break
ignores his own highest score. My orbit reading is the better one; this is a flaw in
the 3/2 tie-break, not in the paper's main result.

### 3.2 My decided, Claude undecided (8)

* **5 untestable by Claude's per-sector rule** because N is 9.7-12.8 d, so a 27 d sector
  holds fewer than 3 cycles: 323769684338404608 (N=12.77, my z=576, ncyc=6),
  1955599563080439296 (11.64, z=1309, ncyc=8), 4286218864247851392 (9.91, z=68, ncyc=3),
  4932052924732957952 (11.56, z=512, ncyc=11), 5436115058297930624 (9.73, z=398, ncyc=15).
  My all-sector fold has the cycles from the full multi-year baseline (and all pass the
  depth/ncyc tests). Claude's own score_N is high in all five (0.52-0.89). Not a
  contradiction: his rule simply did not test them.
* **2 harmonic-both cases.** 764197934635524224 (N=4.6905, E=11.7264 = 2.5 N, e=0.016):
  both families present, Claude verdict `both` (only 3/2 gets his tie-break) -> undecided;
  my small-rational tie-break picks N (z 618 vs 291; the true photometric period is
  N/2=2.345 d, Claude score_halfN=0.920 highest).
  2036453799916151936 (N=4.5427, E=8.7308, e=0.252): my E-family z=476 (depth 3.3%,
  width 6.4% of phase) vs N-family z=339 with only broad shallow (<=1.6%) dips that fail
  the depth test -> eclipse. Claude has 2N=9.085 score 0.658 and E score 0.885 -> `both`.
  My all-baseline fold keeps the 8.73-d eclipse coherent over 1849 d while 2N=9.085 d
  smears, so eclipse E is the better reading.
* **1 Claude none.** 212111396618749568 (N=3.7548, E=7.1897, e=0.050): Claude's scores are
  all <=0 (N -0.256, 2N -1.14, halfN -0.082, E -0.666, halfE -0.446). My box-dip finds
  z_N=185 at P=3.7551, depth 25%, width 3% of phase, ncyc=20 in 4 sectors; the N-fold
  shows one deep eclipse at phase 0.785 (per-cycle depths -0.15 to -0.49 in all 20
  cycles, odd/even means -0.265/-0.248); the E fold has only <=6.6% shallow structure.
  N is clearly the eclipse period. Claude's odd/even template fails here, most likely
  because the eclipse is narrow (~0.075 d) relative to the 60-bin (0.063 d) bins, so
  odd and even cycles put the eclipse in different bins. My 200-bin box scan catches it.

### 3.3 Claude decided, my undecided (10) - my depth threshold is the reason for 8

Eight of these have a very large z at Claude's period but my frozen depth test
`depth >= 0.20 x derived_primary_ecl_depth` rejected the dip because Gaia's listed
depth is much larger than the TESS dip (TESS dilution and/or a Gaia model depth > 1).
The ninth row (6481993131642771584) passes the depth test but is `both`; the tenth is
the tiny-modulation star below:

| source_id | TIC | N | E | e | Claude | my N z | my depth | 0.2 x Gaia depth |
|---|---|---|---|---:|---:|---:|---:|
| 245208861279862912 | 432045539 | 4.786 | 40.13 | 0.039 | orbit | 136.7 | 2.83% | 4.0% |
| 292710855970749184 | 26778639 | 5.086 | 15.48 | 0.017 | orbit | 224.0 | 9.24% | 10.9% |
| 2192285349519859200 | 265391129 | 2.970 | 7.93 | 0.114 | orbit | 639.8 | 5.09% | 15.8% |
| 3053340324307339776 | 168631274 | 1.941 | 2.017 | 0.089 | orbit | 976.3 | 4.95% | 21.0% |
| 5189298616537586560 | 461738926 | 7.249 | 10.04 | 0.026 | orbit | 3201.7 | 21.6% | 52.0% |
| 5586613156194172544 | 173756888 | 11.34 | 14.82 | 0.262 | orbit | 507.2 | 15.8% | 19.8% |
| 5662898338074675712 | 408291918 | 5.471 | 111.19 | 0.209 | orbit | 48.4 | 0.84% | 3.7% |
| 5743483499483896576 | 20041722 | 7.618 | 8.94 | 0.164 | orbit | 114.9 | 2.89% | 3.2% |
| 6481993131642771584 | 100766660 | 7.467 | 62.37 | 0.117 | orbit | 938.8 | 26.1% | 7.4% |

For 6481993131642771584 the depth test passes; my verdict is `both`: N (z 939) and
E/2=31.18 d (z 495, depth 19%, ncyc=3) are both present. E/2 / N = 4.176 = 25/6 within
0.23%, i.e. a harmonic alias with numerator 25, outside my pre-fixed p,q<=12 tie-break
(see 3.4). Claude's orbit is supported: N is the fundamental.

**The 10th, 3414392588210823296** (TIC 6139593, N=2.1223, E=2.2242, e=0.068), is
different: Claude eclipse (score_E=0.986, score_N=0.111), my undecided. My best box-dip
is z=7.1, depth 0.03-0.06% (sigma 0.20%), i.e. the TESS folded curve at E is flat to
~0.0004 in relative flux, while Gaia lists a 4.66% eclipse depth. Claude's template score
can be high for a tiny but phase-coherent modulation; it has no depth check. I do not
confirm an eclipse here. This is a caution for the template method, not for the
population result.

**Post-hoc sensitivity (not the frozen rule, reported only as a check):** if I drop only
the depth>=0.2*Gaia-depth condition (keep z>=20 and ncyc>=3), S1 becomes 65 orbit,
14 eclipse, 10 both, 8 undecided, 3 no_light. Against Claude: 6 of the 9 above become
orbit (agree), 3 become both (5586613156194172544, 5662898338074675712,
6481993131642771584; z_N/z_E = 1.99, 1.94, 1.90, just short of my factor-2 rule).
The depth criterion is the single largest sensitivity loss of my rule.

### 3.4 My `both` verdicts in S1 (3) and S2 (1)

2923502668370767744 (N=12.24, E=35.66; z_N 1205, z_E 713; Claude untestable),
5719092625031254400 (N=9.238, E=33.19; z_N 1399, z_E 837; Claude untestable),
6481993131642771584 (see above; Claude orbit), 6177792520896205568 (S2; N=16.08,
E=17.03, z_N 250, z_E 133). In the first three the E-family dip is a near-rational
alias of N with numerator >12 (E/N = 2.913 ~ 35/12 or 29/10, 3.593 ~ 18/5, 4.176 = 25/6),
which my pre-fixed p,q<=12 harmonic tie-break does not resolve; the N z is 1.7-1.9x
higher in each. Extending the tie-break to p,q<=30 would turn them into orbit (N).
So they are conservative "undecided", not counter-evidence.

### 3.5 The 10 S1 stars Claude did not test

My verdicts: 2 orbit (191968652835072768, 3545462831034890112), 3 eclipse
(2024957370735580160, 5307941865434407808, 5869271070023208576), 2 undecided
(1732290572541527296, 4051598338728259072), 3 no_light (4050602730866909184,
4257762850510642304, 4368964501572821376). 5307941865434407808 is a marginal 1.5N star
where my frozen rule says eclipse only because the N fold's 0.60% depth is just below
the 0.79% threshold (N z 37.8 > E z 28.8); dropping the depth criterion gives orbit
(N, 3/2 harmonic). Not a contradiction with Claude (not tested).

## 4. Pixel check: 20 orbit-verdict stars

Rule: `default_rng(20261229)` permutation of the 67 orbit verdicts, first 20
(`repeat_gaia_pixels.csv`). For each: best N-family trial, sector with the most
in-window points, TESScut 13x13 FFI cutout, in-eclipse minus out-of-eclipse difference
image; centroid of the positive signal within 1.5 px of the target, frame bootstrap.
Per-frame background (median of quiet pixels >2 px from the target) subtracted; without
that 2/20 failed (background systematics dominated the raw cutout aperture).

**All 20 OK.** Difference-image centroid offset from the Gaia/TIC target position:
median 1.74 arcsec, max 9.96 arcsec (=0.47 TESS pixel, 21 arcsec/px); bootstrap sx,sy
0.00-0.18 px; peak/noise 8.6-654. All difference images are positive and centred on the
target. So the TESS eclipses come from this star in all 20 (a companion within a few
arcsec could not be excluded by TESS pixels alone).

## 5. Is the excess at E = 1.5 N real?

Yes, as a feature of the Gaia table, and it is an alias of N.

* `|E/(1.5N)-1| < 0.002`: **79 of 741 (10.7%)**. Ten windows of the same width 0.006
  spaced by 0.02 in E/N across [1.40,1.60]: counts 5,2,1,6,2,1,1,1,0,2 -> mean 2.1
  (placing the windows 0.002 further gives mean 1.4; Claude's 1.6 is the same order).
  Poisson tail for 79 vs mean ~2.0: log10 p = -94. (see `repeat_gaia_ratio_windows.csv`,
  `repeat_gaia_ratio.py`).
* Near-1.5 stars are mostly SB1 (67), 8 SB2, 2 Orbital, 1 AstroSpectroSB1, 1
  OrbitalAlternative; median e=0.059 (others 0.176), median N=5.0 d (others 6.9 d).
* Blind TESS test: 18 of my 130 stars are near 1.5N: 13 orbit (all `harmonic_N_3/2`),
  1 eclipse, 3 undecided, 1 no_light -> **13/14 decided follow N = 92.9%** [68.5-98.7],
  matching Claude's 51/54 = 94.4% [84.9-98.1]. So E=1.5N is the listed eclipse period
  being 3/2 of the orbit period (the fold on E still catches every other eclipse), not
  evidence for a second period. The one eclipse verdict is the marginal 5307941865434407808
  above.

## 6. Is the Gaia-only rule still >= 90% in my sample?

Rule: trust N if N>=2 d and e<0.2 (missing e = 0); trust E if N<2 d; no call otherwise.
Applied to my blind verdicts (`repeat_gaia_rule_test.csv`, `repeat_gaia_compare.csv`):

| sample | call | correct / decided | % [95% Wilson] |
|---|---|---:|---|
| S1 (N<13) | trust orbit | 44/46 | 95.7 [85.5-98.8] |
| S1 | trust eclipse | 11/13 | 84.6 [57.8-95.7] |
| S1 | both calls | 55/59 | 93.2 [83.8-97.3] |
| S1+S2 | trust orbit | 50/52 | 96.2 [87.0-98.9] |
| S1+S2 | trust eclipse | 11/13 | 84.6 [57.8-95.7] |
| S1+S2 | both calls | 61/65 | 93.8 [85.2-97.6] |
| S1, Claude's "rest" subset | both calls | 30/32 | 93.8 [79.9-98.3] (orbit 27/27) |

With Claude's own verdicts on the same 90 stars: 53/59 = 89.8% [79.5-95.3] (orbit
42/45=93.3%, eclipse 11/14=78.6%); on his "rest" subset 30/33=90.9% (orbit 27/27).
Post-hoc depth-dropped variant: 63/68 = 92.6% [83.9-96.8], orbit 53/54 = 98.1%
[90.2-99.7], eclipse 10/14 = 71.4% [45.4-88.3].

**Answer: yes.** Overall 93.2% (my verdicts) / 93.8% on S1+S2, and the "trust the orbit"
call is 95.7% (frozen) to 98.1% (post-hoc). The paper's 98.1% orbit-call number is
compatible (CI includes it; 27/27 on the rest subset).

The 4 decided stars where the rule fails (2 each way):

* 737974651032299776 (N=1.359<2, call eclipse) - my orbit, 3/2 harmonic; true
  photometric period N/2=0.6795=E/3; z_N(half)=1481 > z_E=875.
* 5582503624103209984 (N=1.905<2, call eclipse) - my orbit, z_N=401 > 2 z_E=88.
* 3056791966177875200 (N=2.213, e=0.157, call orbit) - my eclipse: E=8.43 d fold has
  depth 28-41% (z 1103-1645), the N folds only shallow 3-5% (below 0.2 x Gaia depth
  15.9%). Eclipses follow E (or E/2=4.215 d).
* 5307941865434407808 (N=8.163, e=0.033, call orbit) - marginal 3/2 star, my eclipse
  only through the depth threshold (see 3.5); post-hoc it is orbit.

## 7. What did not work / caveats

* `multiprocessing.Pool` is blocked in this sandbox (WinError 5 on its named pipes), so
  the 130-star scan ran serially: 285,832 dip-statistic evaluations, 1291 s.
* The first MAST CAOM query returned empty chunks transiently; retried and got 854
  products for 128 TICs. Two TICs (173294598, 180196559) have no product -> no_light.
* A merge initially dropped the 13 coordinates that were already in `join_rows_g145`;
  restored them and fetched the other 117 from Gaia DR4 TAP (`repeat_gaia_coords.py`).
* My frozen depth criterion is too strict for diluted/over-deep Gaia models (9 of the 10
  Claude-decided/mine-undecided cases). Without it the agreement is much better; the
  pre-fixed number is the one reported as my blind verdict.
* My harmonic tie-break is limited to p,q<=12, so near-rational aliases with numerator
  13-35 become "both" (4 stars).
* Claude's template score has no depth cut: one of his eclipse calls
  (3414392588210823296) is a ~0.04% modulation while Gaia lists a 4.66% eclipse.
* Claude's 3/2 tie-break compares only n1 vs e1; in 5364846574315168896 his own
  score_halfN=0.950 is the highest and makes N the right family.
* TESS pixels are 21 arcsec; the centroid test excludes a contaminant at >~10 arcsec,
  not a companion within a few arcsec. 2 of 20 cutouts needed per-frame background
  subtraction before the difference image became positive.
* N>=13 d: only 16/30 decided (53%); the 15 orbit results are consistent with the rule
  but the sample is small. I did not test any N>=13 star against Claude (he did not).

## Files

* `rule_repeat_gaia_test.md`, `.sha256` - rule, hash in LOG.md
* `repeat_gaia_draw.py`, `repeat_gaia_sample.csv` - blind draws S1/S2
* `repeat_gaia_coords.py`, `repeat_gaia_tic.py`, `repeat_gaia_mast.py`,
  `repeat_gaia_download.py`, `repeat_gaia_curve.py`, `repeat_gaia_analyze.py` - data/code
* `repeat_gaia_verdicts.csv` - blind verdicts (130 stars, all trial stats, family scores)
* `repeat_gaia_trials.csv` - the 6 trials per star (z, depth, nwin, ncyc, present, ...)
* `repeat_gaia_finalize.py`, `repeat_gaia_rule_test.csv`, `repeat_gaia_ratio.py`,
  `repeat_gaia_ratio_windows.csv`
* `repeat_gaia_compare.py`, `repeat_gaia_compare.csv` - star-by-star comparison
* `repeat_gaia_pixels.py`, `repeat_gaia_pixels.csv` - 20-star pixel check
* raw light curves `cache/repeat_gaia/lc/<tic>/`, cutouts `cache/repeat_gaia/cutouts/`,
  MAST products `cache/repeat_gaia/tess_products_summary.csv`, `lc_choice.csv`
