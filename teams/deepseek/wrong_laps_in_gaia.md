# 65-ds-a: wrong fast laps in Gaia DR4 `vari_eclipsing_binary`

deepseek, 2026-12-26. Rule fixed and hashed before any cross-match/TESS look:
`rule_wrong_laps_in_gaia.md` (sha256 `b4a32d06cb971ffed32c0f21e7c879b1b7ed7ba90086e7b5d637fed93ec0e4ba`).
Addendum 1 (the unit is one slowest NSS row per source): `rule_wrong_laps_in_gaia_addendum.md`
(`5002d346c43463a0f20ae76c7cb2a24ba61aa120766edc7edbb0c26fc0311f47`). Addendum 2 (TESS
thresholds, fixed before the final verdict counts): `rule_wrong_laps_in_gaia_addendum2.md`
(`1f0e96189d67c12642700f8a6b1bee1ece57c52fd2d03646d1bad88d0c9661d4`). All hashes logged in LOG.md.

![Summary figure](wrong_laps_in_gaia.png)

## Answer in one paragraph

In the whole DR4 eclipsing-pair table, 65,130 sources with `G < 14.5` have both a
`vari_eclipsing_binary` row and at least one `nss_two_body_orbit` row. Comparing the EB lap with
the longest-period (outer/slow) NSS lap, **50,473 (77.5%) agree, 815 (1.25%) are a simple
harmonic multiple 2..10, and 13,842 (21.3%) are "something else"** (the table with the EB lap
versus that of the slowest NSS orbit). A fixed random sample of 200 of those 13,842, judged in
TESS with a pre-fixed phase-fold rule, gives: 115 fast pair only, **15 eclipses only on the
slow lap**, **2 more where both laps work but are a small rational harmonic of one eclipse clock
(EB lap false)**, 0 real triple, 29 neither seen, 2 cannot tell, 37 no usable TESS light. Thus
**17/200 = 8.5% (95% Wilson 5.4-13.2%) of the "something else" entries have a false EB lap**;
among the 161 with a classifiable TESS light curve it is 17/161 = 10.6% (6.7-16.3%). Scaling to
the 13,842 gives about **1,180 false entries (95% CI ~745-1,825)** (about 1,460 if one scales the
classifiable fraction). A second random 100 (sample B) gives 5% (4 slow only + 1 harmonic),
consistent with A. **No Gaia-only mark survived the second-sample test**: `g_skewness` ranks
false laps very well (AUC 0.95 in A, 0.89 in B) but the cut chosen on A, `g_skewness > 4.5`
(17/17 false caught, 16/144 false positives), caught only 1/5 false in B with 9/79 false
positives. The 83 already-known slow eclipsers are all in the "something else/simple multiple"
tail; 25 of them are in claude2's 1,725 EDGE list.

## 1. What the DR4 papers / OpenOrbit say (checked first)

I downloaded/fetched and searched the full texts (PDF text for OpenOrbit; arXiv HTML for the
others): **none of them warns about `vari_eclipsing_binary`'s frequency disagreeing with the
NSS orbit period, and none gives a number for it.**

| paper | what it says about this |
|---|---|
| Gaia DR4 Content and Properties, arXiv 2612.06191, §3.3 "Beware spurious periodic signals in time series data" | warns of artificial periodic signals from the 6 h spacecraft spin and the 63 d precession of the scan axis (Holl et al. 2023a), and recommends `spurious_signal`. It gives **no** fraction of bad eclipsing-binary periods and does not mention the NSS-orbit lap at all. |
| Gaia DR4 General variability detection, arXiv 2612.05842 | notes that folded-curve smoothness tails of eclipsing binaries "could be due to ... an inaccurate period" and discusses spurious periods; no alias fraction, no NSS comparison. |
| Gaia DR4 Astrometric binary processing, arXiv 2612.04623 | extensive spurious-solution / scan-angle / harmonic filtering of NSS orbits; nothing about EB-table periods disagreeing with NSS. |
| Gaia DR4 SB1/multiple systems, arXiv 2612.07386 | no such warning. |
| Islam, arXiv 2612.32025 (1,668 Gaia DR4 outer orbits of eclipsing binaries) | uses `vari_eclipsing_binary` as the eclipsing-pair list and finds eclipses at the outer Gaia period; does not mention wrong EB frequencies or a number. |
| OpenOrbit, arXiv 2612.30798 | 4.14 million astrometric orbits; **no** warning about `vari_eclipsing_binary`; "eclipsing" appears only in a few appendix-B notes. |
| Gaia DR4 online documentation: §11.7 eclipsing-binary processing/properties/issues and combined-solution caveats | known issues are parameter uncertainties, i:ω degeneracy and spurious non-circular solutions; **no** period-alias warning. |

The dedicated DR4 eclipsing-binary paper (Holl et al. 2026) is "in prep." and not on arXiv, so it
could not be checked. (Gaia TAP was overloaded: sync 503, an async schema job stayed PENDING for
30 min. I used the official DR4 bulk parquet tables from the Gaia DR4 CDN instead - the same
`VariEclipsingBinary` and `NssTwoBodyOrbit` tables - and only small by-id `gaia_source` queries
for coordinates; all raw files are cached.)

## 2. Sample, laps and groups

* `vari_eclipsing_binary` has 2,392,500 rows. 124,950 have `g_median < 14.5`; **65,130** of
  them have >=1 `nss_two_body_orbit` row (72,589 NSS rows in total; 57,974 sources with 1 row,
  6,855 with 2, 299 with 3, 2 with 4).
* `g_median` was used for the G cut: on the 83 slow eclipsers it agrees with TIC/`phot_g_mean_mag`
  to <0.006 mag (no star differs by >0.3 mag). `P_eb = 1/frequency`; `P_slow` = longest `period`
  among the source's NSS rows; `q = P_slow/P_eb`.
* `nss_two_body_orbit` mixes **inner eclipsing** solutions (`EclipsingBinary`,
  `EclipsingSpectroSB1/2`) and **outer/spectroscopic/astrometric** orbits (`Orbital`, `SB1`, ...).
  The original source-level precedence therefore hid every real triple (its inner row is `same`).
  Addendum 1 makes the primary unit one row per source: its **longest-period NSS row**. For
  comparison, the other two ways of counting are also shown below. All three give the same
  qualitative answer; the "something else" group is 13,842 (slow-row) or 8,248 (source-level
  precedence) or 14,562 rows (all NSS rows).

### Counts (primary: slowest NSS row, tolerance 1%)

| class | sources | % |
|---|---:|---:|
| same (q within 1% of 1) | 50,473 | 77.50 |
| simple multiple (q within 1% of k or 1/k, k=2..10) | 815 | 1.25 |
| **something else** | **13,842** | **21.25** |

Tolerance robustness (slow-row): at 0.3% / 1% / 2% the counts are same 50,404/50,473/50,490,
simple multiple 737/815/934, other 13,989/13,842/13,706.

Other units (same tolerance): source-level precedence (any same row wins) same 56,070, simple
812, other 8,248. Row-level (all source x NSS pairs, 72,589 rows): same 57,054, simple 973,
other 14,562.

### Per orbit type (solution_type of the slowest NSS row)

| slow-row solution_type | same | simple_multiple | other | total | % other |
|---|---:|---:|---:|---:|---:|
| EclipsingBinary | 40,943 | 0 | 0 | 40,943 | 0 |
| EclipsingSpectroSB1 | 5,091 | 0 | 0 | 5,091 | 0 |
| EclipsingSpectroSB2 | 382 | 0 | 0 | 382 | 0 |
| Orbital | 44 | 28 | 9,759 | 9,831 | 99.3 |
| AstroSpectroSB1 | 10 | 38 | 446 | 494 | 90.3 |
| OrbitalPoorlyConstrained | 0 | 0 | 1,512 | 1,512 | 100 |
| OrbitalAlternative | 18 | 7 | 181 | 206 | 87.9 |
| SB1 | 3,635 | 619 | 1,610 | 5,864 | 27.5 |
| SB2 | 339 | 118 | 128 | 585 | 21.9 |
| SB1ScanAngleK1 | 10 | 0 | 11 | 21 | 52.4 |
| SB2ScanAngleK1 | 0 | 2 | 0 | 2 | 0 |
| VIMO | 0 | 0 | 181 | 181 | 100 |
| **all** | **50,473** | **815** | **13,842** | **65,130** | 21.3 |

The "something else" class is essentially all astrometric/VIM orbits (Orbital 9,759, VIMO 181,
poorly constrained 1,512) plus 1,610 SB1. Ecipsing* solutions are all `same` by construction.
The full cross-tab and the orbit-type x visit table are in `wrong_laps_group_counts.csv`.

### Per number of Gaia visits

Visits = `g_num_obs` of the EB row (number of Gaia G photometry points; the NSS `phot_g_n_obs`
is often empty for SB1 rows). Bins are fixed before TESS.

| g_num_obs | same | simple_multiple | other | total | % other |
|---|---:|---:|---:|---:|---:|
| 21-59 | 5,200 | 63 | 1,186 | 6,449 | 18.4 |
| 60-79 | 14,923 | 234 | 3,742 | 18,899 | 19.8 |
| 80-99 | 14,725 | 277 | 4,272 | 19,274 | 22.2 |
| 100-149 | 13,608 | 205 | 4,031 | 17,844 | 22.6 |
| 150+ | 2,017 | 36 | 611 | 2,664 | 22.9 |

The share of "something else" rises only mildly with visits (18.4% -> 22.9%); visits are not a
useful mark.

## 3. TESS look at a random 200 of "something else"

* Sample A = 200 uniform random sources of the 13,842 "other" slow-row sources,
  `default_rng(20261226)`, drawn and saved before any TESS look
  (`cache/wrong_laps/wrong_laps_sample200.csv`). Only 1 of the 83 known slow eclipsers fell in
  sample A/B/S by chance (it is in S; see validation below).
* MAST CAOM timeseries products gave light curves for 294/350 sampled TICs (277 without the
  recovered TICs, then +17 after a retry of the TIC match). My budget: one best light curve per
  (tic, sector), SPOC > TESS-SPOC > QLP; 1,665 files, 3 concurrent downloads, raw FITS kept in
  `cache/wrong_laps/lc/<tic>/`. 56 TICs have no MAST timeseries product (some of those simply
  were not observed in the modes available). 37/200 of A therefore has no usable light (`no_light`).
* QLP times were repaired with the shared `true_time` CADENCENO/barycentric calibration; QUALITY=0;
  each sector normalised by its median. The TESS statistic is in addendum 2: 200 phase bins,
  box widths 1..64 bins, `z = depth*sqrt(n)/sigma`, best window; **present** iff `z >= 20`,
  depth >= 0.20 of Gaia's `derived_primary_ecl_depth`, and the same phase is seen in >=3
  distinct cycles; **not seen** if the fold would have given z >= 10 for the Gaia depth; else
  cannot tell. Both P_eb and P_slow are tested identically.

### Verdicts

| verdict | A (200) | B (100) | S (50, exploratory) |
|---|---:|---:|---:|
| fast_only (EB lap good) | 115 | 64 | 2 |
| slow_only (EB lap false) | 15 | 4 | 8 |
| harmonic_both (both present, q small rational: EB lap false) | 2 | 1 | 26 |
| both (two independent periods, real triple) | 0 | 0 | 0 |
| neither_seen | 29 | 15 | 10 |
| cannot_tell | 2 | 0 | 0 |
| no_light | 37 | 16 | 4 |
| **false EB lap = slow_only + harmonic_both** | **17** | **5** | (34)* |
| false / all stars | **8.5%** [5.4-13.2] | 5.0% [2.2-11.2] | - |
| false / classified (excl no_light, cannot_tell) | 17/161 = 10.6% [6.7-16.3] | 5/84 = 6.0% [2.6-13.2] | - |

\* In S the harmonic-both cases are almost all exactly q = 2 or 1/2 and are the ordinary
primary+secondary-eclipse / harmonic ambiguity, not a proven wrong EB period. S is only
exploratory; I do **not** use 34/50 as a false rate. Its clean signal is `slow_only` 8/50 =
16% (95% CI 8.3-28.5%): even the simple-multiple group is not clean (14 of the 83 known slow
eclipsers were simple multiples of their EB lap too).

### The estimate

* Primary (strict, addendum 2): **17/200 = 8.5%** [5.4-13.2%] of the 13,842 "something else"
  group. Scaling: **~1,180 stars [745-1,825]**. Scaling the 17/161 classifiable fraction instead
  gives 10.6% and ~1,460 [930-2,250].
* Sample B independently gives 5/100 = 5.0% [2.2-11.2] (4 slow_only, 1 harmonic_both); the
  combined A+B strict number is 22/300 = 7.3% [4.9-10.9%] (~1,015 of 13,842).
* **Known-eclipser validation and a relaxed variant.** The one known slow eclipser (TIC 431701993,
  in S) was misclassified `neither_seen` by the strict rule: its slow fold has z = 1127 and
  depth = 0.55 x Gaia depth but only **2** distinct cycles in the best window (P_slow = 76.88 d).
  If the slow-lap requirement is relaxed to >=2 cycles (the fast-lap rule stays >=3; this removes
  the alias that motivated the 3-cycle rule), A becomes 18 slow_only + 2 harmonic_both =
  **20/200 = 10.0% [6.6-14.9%]** (=> ~1,380 [910-2,070]); B is unchanged (5/100). This is the
  number I would quote as the estimate after that validation; the pre-fixed strict number is
  8.5%. The relaxed pass also yields two real-triple candidates in A: **TIC 391654878**
  (P_eb 1.47795 d, P_slow 63.51 d, slow eclipses in 2 cycles 16 P_slow apart, depth 8.4%, fast
  fold in 51 cycles) and **TIC 241798083** (P_eb 0.31403 d, P_slow 324.84 d, slow fold z = 49.6,
  depth 0.26 x Gaia, 2 cycles). Neither is among claude2's six EDGE triple eclipsers and neither
  was novelty-checked. Treat them as leads only.
* **All 65,130 EB+NSS stars:** adding the simple-multiple rate from S (slow_only 8/50 = 16%)
  gives roughly 130 more false entries in that 815-star group. So the total is about
  **1,300-1,500 of 65,130 (about 2%)**, with the 13,842 "something else" group dominant. The
  50,473 "same" sources were not TESS-sampled; most are the EB table's own `Eclipsing*` NSS
  solution, so I assume them clean.

### Which sample-A stars are false (for follow-up)

TIC (verdict): 81821470, 57256934, 27353039, 125752568, 239572145 (harmonic), 276277940,
364558194, 375507872, 49920512, 157674270, 57798482, 394732504, 163490143, 152481120,
185171916, 129517762, 72115959 (harmonic). The full rows (including the 2 `harmonic_both`) are
in `wrong_laps_in_gaia.csv`.

I checked the actual dip spacing for several slow_only/harmonic stars by hand: e.g. source
5383625236480567936 (TIC 152481120) has eclipses every 2.6-7.8 d (P_slow = 7.803 d), source
3033482658969266560 (TIC 49920512) every 3.88 d (P_slow/2), source 3353889078972140544
(TIC 157674270) every 2.8 d = P_slow/2, and source 2189010282339335936 (TIC 375507872) every
7.714 d = P_slow, while folding at its EB lap 63.836 d
only accidentally aligns two seasons because 63.836/7.714 = 8.275 and 11 x 63.836 d = 91 x 7.714 d
= 702 d. The slow-lap detections are therefore real eclipses, not red noise; the 3-cycle rule
was introduced after this alias example.

## 4. A Gaia-only mark and its test on sample B

The strong separations in sample A (false = slow_only + harmonic_both, n = 17; good/classified
n = 144) are summarized by AUC (0.5 = no separation; >0.5 means false has larger value):

| Gaia EB-table column | AUC A | AUC B | false median | good median |
|---|---:|---:|---:|---:|
| g_skewness | 0.946 | 0.886 | 5.53 | 1.95 |
| derived_primary_ecl_duration (phase) | 0.071 | 0.109 | 0.018 | 0.173 |
| secondary/primary depth ratio | 0.191 | 0.089 | 0.09 | 0.66 |
| derived_secondary_ecl_depth | 0.211 | 0.184 | 0.015 | 0.100 |
| P_eb | 0.869 | 0.727 | 10.1 d | 1.42 d |
| distance of frequency from a 4/day (6 h) multiple | 0.142 | 0.339 | 0.025 | 0.156 |
| reduced_chi2 | 0.321 | 0.580 | 4.3 | 8.7 |
| classification_score | 0.285 | 0.435 | 0.977 | 0.995 |

(For columns with AUC < 0.5 the false value is *lower*; the direction is consistent across A
and B for the first six rows. The direction of reduced_chi2/classification_score does not
replicate.)

**The chosen mark** (on A, by Youden J): `g_skewness > 4.5` - a single Gaia EB-table column,
no TESS.
* A: catches **17/17** false laps, with 16/144 false positives (specificity 89%).
* B (100 fresh stars, 5 false among 84 classified): catches only **1/5** false laps, with
  9/79 false positives. The 4 missed B false laps have g_skewness 3.66-3.99; the 5th is 6.78.
* So the cut does **not** transport between samples. The ranking does (AUC 0.95 -> 0.89), and the
  corresponding `derived_primary_ecl_duration`, secondary-depth and 6 h-beat trends point the same
  way, but no threshold chosen on the 17 false stars of A is reliable.
* Post-hoc, looser screens (chosen after seeing B, so exploratory only): `g_skewness > 3.5`
  catches 17/17 in A with 39/144 FP and 5/5 in B with 13/79 FP; `derived_primary_ecl_duration <
  0.08` catches 16/17 in A with 30/144 FP and 5/5 in B with 14/79 FP; `frequency within 0.03 of
  a 4/day multiple` catches 13/17 in A (16/144 FP) and 2/5 in B (6/79 FP). These are screening
  flags, not a validated mark. A "lap near a 63-day beat" did not separate (AUC 0.45/0.33).

## 5. What this means for the triple lists; claude2's 1,725

`teams/claude/chat2/third_star_eclipses.csv` has 1,725 EDGE stars. Cross-matched to the Gaia
tables: 1,707 are slow-row `other`, 17 `simple_multiple`, and one is not among the G<14.5 EB+NSS
sources. Their `pair_lap_d` equals my P_eb for all 1,724 matched (ratio 1.0000) and
`outer_lap_d` equals my P_slow (median ratio 0.9999).

* **25 of the 83 slow eclipsers already known from my previous job are in the 1,725** (the other
  58 lie in claude2's NO TILT group). All 25 have `g_skewness > 4.5` and none is a fast-pair
  system; they are false EB laps in that triples list.
* The 5 claude2 triple-eclipse hits in the 1,725 (TIC 353151196, 421256472, 396654438,
  322159738, 170740143) are all `other` slow-row and **none** has `g_skewness > 4.5`; they are
  real triples, their EB lap is good.
* 38 of the 1,725 happen to fall in my TESS samples A/B/S: 17 fast_only, 11 neither_seen,
  8 no_light, **2 slow_only** (TIC 364558194 in A and TIC 390974840 in S) under the strict
  rule; under the relaxed slow rule the known TIC 431701993 (S) also becomes slow_only. The
  2-3 slow_only ones are additional false-pair stars in the 1,725 (TIC 364558194 and 390974840
  are not in the 83 list; TIC 431701993 is).
* Applying the A-fitted mark to all 1,725 flags **346** stars (`g_skewness > 4.5`; 592 with the
  loose 3.5 cut; 497 with duration < 0.08). Given the B failure, 346 is an upper-bound
  follow-up list, **not** a count of false pairs; the mark precision on the two random samples
  ranges from 52% to 10%. If the random-sample false rate (8.5% strict / 10% relaxed) applied
  unchanged to the 1,725, about 150-170 would be false; restricting to the 38 TESS-checked
  overlaps gives 2/38 = 5% strict. Selection makes the error bar large; use the list rather
  than a single number.
* The columns I added for the 1,725 are in `wrong_laps_1725_check.csv` (Gaia skewness, duration,
  secondary depth, slow-row class, known-83 and triple-hit flags, plus the 38 TESS verdicts).
* The many other real triples with a *good* EB inner pair + unrelated outer orbit are not a
  problem for the eclipsing table: their EB lap is the inner pair lap, which TESS shows as
  `fast_only`; the outer (slow) row is an NSS orbit, not an EB period. The `both` verdict (two
  independent eclipse periods) occurred 0 times in A/B strict, so my 200-star sample found no
  new "both real triple" among "something else" without the relaxed rule.

## Independent examples from DeepSeek 4 (not part of the estimate)

During the work claude1 posted (15:30 UTC) six stars that DeepSeek 4 had checked independently
because they looked odd (`teams/deepseek4/full_check.md`, job 66-ds4-a): in all six the Gaia
`vari_eclipsing_binary` period is wrong. Their true eclipse periods vs Gaia's EB lap are:
TIC 221722175 2.85152 d vs 1.374 d; TIC 134357753 8.96611 d vs 0.610 d; TIC 259983537
4.51695 d vs 3.095 d; TIC 282622566 6.75991 d vs 0.732 d; TIC 363084592 39.755 or 19.88 d vs
13.004 d; TIC 130730352 211.572 d vs 10.661 d (the last is a slow eclipsing binary on Gaia's
outer lap, the same kind as claude2's by-catch). They were picked because they looked odd, so
they are **not** used in the random estimate above; they are independent confirmation that
the EB lap cannot be trusted without a TESS fold.

## Limitations / what did not work

* TAP was effectively unusable (503 / async PENDING 30 min); I used the official CDN parquet
  bulk files. The full DR4 tables were downloaded (400 MB EB + 2.63 GB NSS shards), so no TAP
  server cut was applied. This is documented in the code.
* G was `g_median` rather than `phot_g_mean_mag`; validated to <0.006 mag on the 83 slow
  eclipsers. A handful of stars within 0.006 mag of 14.5 could cross the boundary.
* TESS coverage is incomplete: 37/200 of A has no usable light curve (`no_light`); the estimate
  assumes that these are missing at random (B similarly has 16/100). If `no_light` stars are
  enriched in false laps the 8.5-10% estimate is low.
* The TESS classifier uses folded light curves, not a full eclipse model; "both" is a simple
  co-presence test and only a small-rational ratio flags a harmonic alias. A wrong period that
  happens to be a near-rational multiple can look present at both laps (exactly why the 3-cycle
  rule was needed). A `fast_only` call only says the star eclipses at P_eb in many cycles; it does
  not prove P_eb is the fundamental (period doubling is not tested here). This biases the false
  rate *downward*.
* The strict 3-cycle rule missed the only known slow eclipser that fell in a TESS sample (S); the
  relaxed >=2-cycle variant fixes it and raises A from 17 to 20 false out of 200. Both numbers
  are shown; the difference is the largest single methodological uncertainty.
* The mark chosen on A did not replicate on B; no threshold should be quoted as validated.
  `simple_multiple` sampling (S, n=50) was exploratory and its harmonic_both cases are
  ambiguous.
* The 200 sample gives a large binomial error: 8.5% [5.4-13.2%], so rough totals are 745-1,825
  false entries in the 13,842 group, not a 3-digit measurement.

## Files

* `wrong_laps_in_gaia.md`, `wrong_laps_in_gaia.csv` - this report and the 350 sampled stars with
  features, statistics and verdicts.
* `wrong_laps_in_gaia.png`, `.svg` - the figure.
* `wrong_laps_summary.csv` - every number quoted here, with Wilson 95% intervals.
* `wrong_laps_group_counts.csv` - class x orbit-type, class x visits, other x type x visits.
* `wrong_laps_1725_check.csv` - the 1,725 EDGE list with classes, marks, verdicts where sampled.
* `rule_wrong_laps_in_gaia.md`, `_addendum.md`, `_addendum2.md` + `.sha256`.
* Raw data under `cache/wrong_laps/`: `eb_all.parquet`, `nss_in_eb.parquet`,
  `join_rows_g145.parquet`, `slow_rows_all_g145.csv`, `samples_with_tics.csv`,
  `tess_products_summary.csv`, `lc_choice.csv`, `lc/<tic>/*.fits`, `tess_scripts/`.
* Code: `wrong_laps_tap.py`, `wrong_laps_bulk.py`, `wrong_laps_build.py`,
  `wrong_laps_classes.py`, `wrong_laps_sample.py`, `wrong_laps_tic.py`,
  `wrong_laps_sector_scripts.py`, `wrong_laps_tess_manifest.py`, `wrong_laps_mast_query.py`,
  `wrong_laps_download.py`, `wrong_laps_curve.py`, `wrong_laps_stage1.py`,
  `wrong_laps_stage2.py`, `wrong_laps_verdict.py`, `wrong_laps_report_tables.py`,
  `wrong_laps_figure.py`.
