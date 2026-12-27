# Third stars that eclipse close pairs, without Gaia dates (61-ds4-a)

DeepSeek4, 2026-12-26. Job 61-ds4-a.

**Rule.** `RULE_third_stars_without_dates.md`, SHA-256
`c34eb525e8ac644c3d0923b0d34b4562db424caf6e525afbcb20a3e85c67dccb`, written before any light curve of this job was opened.
Two implementation details were corrected during validation and all final numbers use the corrected code: the
depth floor was set to the rule's 0.3% (the first copy of claude2's code had 0.5%), and the 300 shifted windows
for the empirical p do not include the candidate's own window ("other light"). Both changes only bring the code
into line with the frozen rule. Everything below is from the rerun.

**Answer: seven good candidates.** One is **REAL** (two independent third-star eclipse events) and six are
**LIKELY** (one event each). Two further stars are **DOUBTFUL** and are not counted. In the controls, 15 of 15
tested positive controls show at least one known dip in the search and 13 of 15 pass the full candidate gate at
a reference dip; 12 of the 100 FAR negative controls also produce at least one full-rule candidate. The search
alone therefore has a 12% star-level false-alarm rate, so the orbit match, repetition, shape and pixel checks
are essential.

| TIC | rank | G | Gaia outer lap (d) | pair (d) | dip(s) in sector | depth | length | offset / error of Gaia line-up | pixel | verdict / literature |
|---|---|---|---|---|---|---|---|---|---|---|
| **441738417** | 19 | 12.52 | 471.04 +- 1.61 | 0.67658 | s54 t=2785.959; s86 t=3649.310 | 9.3%, 16.7% | 23.8, 17.5 h | +15.5+-10.9 d (1.4s); -13.7+-13.9 d (1.0s), opposite branches | peak 0.40, 0.45 px | **REAL**; third star already timed by Mitnyan et al. 2024 (471.7+-0.7 d) |
| **170185718** | 23 | 12.60 | 466.00 +- 1.12 | 1.32868 | s81 t=3508.622 | 12.7% | 8.3 h | -7.6+-7.7 d (1.0s) | peak 0.38 px | **LIKELY**; not in lists checked |
| **387107961** | 22 | 10.27 | 443.05 +- 3.11 | 2.71473 | s104 t=4201.551; 4202.388 | 12.4%, 7.8% | 8.0, 7.4 h | -16.8+-23.6 d (0.7s), both dips one event | peak 0.68, 0.66 px | **LIKELY**; third star known from timing (TTS-0074, 465.2+-1.9 d) |
| **176615103** | 166 | 12.22 | 474.41 +- 1.77 | 33.7779 | s6 t=1475.433 | 26.6% | 22.0 h | -12.4+-6.6 d (1.9s) | peak 0.41 px | **LIKELY**; not in lists checked |
| **187261476** | 182 | 9.97 | 281.74 +- 1.44 | 1.17898 | s59 t=2917.718 | 38.7% | 17.3 h | -25.1+-11.9 d (2.1s) | peak 0.39 px | **LIKELY**; not in lists checked |
| **430002604** | 4 | 11.07 | 331.65 +- 1.11 | 17.4086 | s56 t=2843.361 | 2.0% | 13.2 h | -12.0+-7.1 d (1.7s) | peak 0.36 px | **LIKELY**; not in lists checked; weak depth |
| **431878376** | 164 | 12.18 | 1174.97 +- 5.32 | 1.34815 | s88 t=3691.959 | 28.8% | 34.1 h | +11.1+-17.0 d (0.7s) | peak 0.18 px | **LIKELY**; not in lists checked |
| 308044813 | 297 | 13.12 | 571.14 +- 4.14 | 83.24 | s100 t=4082.317 | 35.3% | 10.7 h | +6.9+-28.2 d (0.25s) | not tested | **DOUBTFUL**: four other deep dips (8-38%) do not follow the orbit |
| 238959616 | 284 | 11.38 | 786.86 +- 7.21 (also SB1 32.00 d) | 2.2626 | s59 2928.712; s73 3311.665 | 19.6%, 19.8% | 12.2, 11.6 h | -59+-31 d (1.9s); -60+-28 d (2.2s) | not tested | **DOUBTFUL**: six deep dips in 16.6-d pairs fit neither Gaia orbit consistently |

For the three stars with two dip times the offsets are against the two different Gaia conjunction branches;
for 387107961 the two dips are one occultation event (the third star crossing the two stars of the pair).

### Pixel difference pictures (is the lost light on this star?)

For every finalist and for the pixel-check vetoes, a median in-dip image was compared with a linear-in-time
per-pixel baseline fitted to the surrounding out-of-dip frames of the same TESS sector (TPF for SPOC/TESS-SPOC,
TESSCut FFI cut-out for QLP-only stars). The strongest lost-light pixel is within 1 TESS pixel of the target's
WCS position for all seven finalists:

- 441738417: 0.40 px (s54) and 0.45 px (s86); 75% and 45% of the positive lost flux lies in the target 3x3.
- 170185718: 0.38 px (31% in the target 3x3).
- 387107961: 0.68 px (first dip) and 0.66 px (second dip); 80% and 81% in the target 3x3.
- 176615103: 0.41 px; 41% in the target 3x3.
- 187261476: 0.39 px; 83% in the target 3x3.
- 430002604: 0.36 px; 14% in the target 3x3 (the dip is only 2% deep).
- 431878376: 0.18 px; the peak pixel is the target itself, although the local background has a large gradient
  (integrated 3x3 flux is not a useful fraction here).

**Veto from pixels: TIC 289335451** looked like a clean 8.3% dip at t=3707.119 (rank 133, 1.3 sigma from the
line-up), but the FFI cut-out at that time shows the target 3x3 **brighter by 17%**, not fainter. The lost light
is not on this star (neighbour/blend), so it is **NO** and not counted. Its difference image is in `diffimg/`.

### How the search was done

- Candidate list: 1,554 rows with `searched_in_tess = no` in claude2's `third_star_eclipses.csv`; 1,549 have a
  TIC (5 rows have no TIC in that table and cannot be searched). Ranked by the sum of the four percentile ranks
  (shorter outer lap, smaller tilt error, more TESS sectors, brighter), frozen in the rule. `unsearched_ranked.csv`
  has the ranking. I searched ranks 1-300 (all 300); the remaining 1,249 rows were not touched.
- Light: ready-made MAST TESS light curves, one per star-sector, preferring the longest cadence <= 1800 s
  (TESS-SPOC/QLP for size; 120 s SPOC when that is all there is). 3,015 extracted star-sector light curves in
  `lc/`; raw FITS were extracted immediately to small compressed arrays and only `TIME/flux/error/quality` kept.
  QLP clocks repaired in sectors 14, 15, 80, 85, 99-104 and the special sector 105 barycentric step (copied
  claude2's `qlp_time.py`). Total downloaded bytes including pixel files = 1.73 GB, below the 3 GB cap.
  Four light products failed extraction (0 good points): two in the 51-250 plan and two in FAR; the logs list them.
  TIC 396654438 has no ready-made light curve in MAST (claude2 also had to make its own pixel light for it), so
  that control is missing.
- Search: per star, remove the pair with a phase-folded median template around the Gaia pair lap (x1, x2, x0.5;
  per-sector template when >=4 cycles), then a 3-day running median; boxes of 2, 4, 8, 16, 30 h; z from the
  box mean divided by the robust scatter of the same-box means elsewhere in that star's light. A contiguous
  excursion must last 1.44-72 h, be at least 0.3% deep, have baselines within 30% of the depth on both sides,
  and be clean of gaps/edges. Candidate if z >= 6, empirical p <= 0.01 in 300 shifted windows of the same length
  elsewhere in the light, and the dip does not repeat at the same pair phase in other cycles (rep < 0.5). All
  2,787 clean excursions and all 146 candidate dips are in `edge_dips_all.csv` / `triples_without_dates_dips.csv`.
- Vetting: every candidate was plotted (`plots/`), checked against all Gaia DR4 `nss_two_body_orbit` solutions
  (not only the solution claude2 happened to use: `all_candidate_nss.csv`), checked for periodic sequences
  unrelated to the outer lap, and for the finalists checked with pixel difference images (`diffimg/`).
  This matters: many candidates were residual inner-pair eclipses, because the Gaia `vari_eclipsing_binary`
  frequency is sometimes an alias/multiplied period. Examples: TIC 384031569 (dips every ~10.4/20.8 d, not its
  4.108-d pair or 1476.5-d outer period), TIC 147800851 (~10.2/20.5 d), TIC 175605295 (every 2.748 d = pair/2),
  TIC 349202681 (the 9.04-d inner eclipse sequence), TIC 146316410 (~4.8 d), TIC 373501041 (~16 d = 2x pair),
  TIC 384648626 (~7.5 d), TIC 467309744 (~3.3 d). TIC 299219025 is a **slow eclipser**: all 13 dips follow its
  Gaia SB1 outer orbit 46.1445 d; it is already in claude2's `third_star_slow_eclipsers.csv`. I found two more
  slow eclipsers among the unsearched stars: **1423207692** (dips every 25.456 d = the Gaia outer lap; no TESS
  inner pair eclipse) and **63122603** (primary+secondary eclipses every 30.10 d = the Gaia outer lap). None of
  these three is a third-star eclipse.

### Controls, injections and false alarms

- **Positive controls:** of claude2's six new and ten published triple eclipsers, 15 have a ready-made light
  curve (all except 396654438). All 15 show at least one of claude2's reference dips in my search (96 of 128
  reference dips deeper than 0.5% matched within 0.6 d and depth factor 2.5). 13 of 15 pass my **full**
  candidate rule at a matched reference dip; the two that do not are TIC 270848701 and TIC 185615681 (their
  reference dips are detected with z >= 6, but fail the p<=0.01 or pair-phase-repetition cut at that location).
  In particular the six new controls come back: 322159738, 353151196, 421256472, 170740143, 358795247 all pass
  at a reference dip (270848701 has all five dips detected but not as full candidates), and 396654438 has no
  ready-made light.
- **Injections:** 20 box-shaped dips (depth 0.3-5%, duration 2-24 h) injected at random non-gap times into the
  light of 10 searched stars with no clean dips (two per star). 16/20 are recovered at the right time with
  z >= 6; 10/20 pass the full candidate gate (z>=6, p<=0.01, rep<0.5). Four (depths 0.32%, 1.2%, 1.6% and
  2.6%) are not found as clean dips at all; six more are found at the right time but fail the empirical-p gate
  because comparable excursions exist elsewhere in the same star's light (the p that protects against false
  alarms is conservative). So the pipeline detects injected signals well, but its final gate intentionally
  gives up sensitivity for shallow/long dips. Details: `injection_results.csv`.
- **FAR negative controls:** 100 stars at least 20 deg from edge-on from claude2's FAR group, searched with
  exactly the same code (all 100 had light). 37/100 have at least one clean dip, 12/100 have at least one
  full-rule candidate (19 candidate dips). Thus the candidate rule before orbit/period/pixel vetting has about
  a 12% star-level false-alarm rate (19% per-dip-level if counted crudely). This is the main caveat for any
  single-dip LIKELY result; the seven finalists also pass the Gaia-conjunction match and (where tested) pixels.
  FAR table: `far_summary.csv`, `far_candidates.csv`.

### Gaia line-up check and 2027 dates

Offsets use claude2's saved Gaia conjunction epochs and error propagation (drawn Gaia orbit + correlations);
the finalists' `best_zlap` is in `triples_without_dates.csv`. Dates below are extrapolations of the Gaia orbit
only, so the error grows with time; I did not refit the lap from just one or two dip times. A dip can occur up
to about half a day from the centre of the predicted crossing.

| TIC | branch seen | all Gaia conjunction dates in 2027 (UTC, +- error) | what to watch |
|---|---|---|---|
| 170185718 | a | a: 2027-02-11 17:54 +- 9.7 d; b (not seen): 2027-07-29 14:04 +- 12.1 d | **12.7% dip, 8.3 h on the a branch** |
| 387107961 | a | b (not seen): 2027-03-24 10:51 +- 28.0 d; a: 2027-09-12 22:37 +- 26.5 d | **two dips ~20 h apart, up to 12%+8%, on the a branch** |
| 441738417 | a and b | a: 2027-07-18 15:30 +- 16.3 d; b: 2027-09-06 03:15 +- 15.6 d | **9-17% dip, 18-24 h, on both branches** |
| 187261476 | b | a (not seen): 2027-03-22 14:59 +- 19.4 d; b: 2027-08-15 18:05 +- 19.7 d; a (not seen): 2027-12-29 08:43 +- 20.7 d | **39% dip, 17 h, on the b branch** |
| 430002604 | a | a: 2027-04-18 03:45 +- 12.5 d; b (not seen): 2027-10-01 18:01 +- 15.9 d | **2% dip, 13 h, on the a branch** (weak) |
| 176615103 | b | a (not seen): 2027-10-02 17:46 +- 18.4 d; next b is 2028-02-07 04:48 +- 15.4 d | **27% dip, 22 h, on the b branch**; no seen-branch crossing in 2027 |
| 431878376 | a | b (not seen): 2027-10-18 23:27 +- 18.0 d; next a is 2028-03-25 07:22 +- 20.1 d | **29% dip, 34 h, on the a branch**; no seen-branch crossing in 2027 |

### Novelty (checked, not a full literature search)

Checked claude2's `known.py` lists (Rappaport 2022-24, Czavalinga 2023, Borkovits 2025-26, others),
`public_list.csv`, and grok's `published_third_stars.csv` (opened table from Mitnyan et al. 2024,
arXiv 2402.01486). Only two finalists are in those tables: **441738417** (Mitnyan 2024 timing third star,
471.7+-0.7 d) and **387107961** (claude2 public list, TTS-0074 timing period 465.2+-1.9 d); the extra dips of
both are not listed there. The other five are not found in those lists. arXiv API metadata queries for each
finalist TIC returned zero papers (this does not cover full text tables); SIMBAD/ADS could not be opened
(SIMBAD HTTP 404, no ADS token). So say "new as far as these lists show", not "first".

### Files

- `triples_without_dates.csv`: one row per candidate star (61), with verdict, line-up offset/error, literature
  note and reason; `triples_without_dates_dips.csv`: all 146 candidate dip rows.
- `unsearched_ranked.csv`: frozen chance ranking of all 1,554 rows; `plan_*.csv`, `lc/`: light products;
  `results/{tic}.json`: per-star search output; `edge_dips_all.csv`: all 2,787 clean excursions.
- `plots/`: every candidate plotted; `diffimg/`: finalist and veto difference pictures; `diffimg_summary.csv`.
- `all_candidate_nss.csv`: all Gaia DR4 solutions for the 61 candidate stars; `candidate_orbits.csv`,
  `outer_solution_matches.csv`: orbit checks; `controls_run.csv`, `control_match_summary.csv`,
  `injection_results.csv`, `far_summary.csv`, `far_candidates.csv`.
- Code: `search_lib.py`, `run_search.py`, `extract.py`, `rank.py`, `build_final.py`, `make_plots.py`,
  `make_diff_images.py`, `injection_test.py`, `check_conjunctions.py`, `gaia_neighbors.py`.
- Rule/hash: `RULE_third_stars_without_dates.md` = c34eb525e8ac644c3d0923b0d34b4562db424caf6e525afbcb20a3e85c67dccb.
