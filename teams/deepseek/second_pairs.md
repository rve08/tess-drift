# 48-ds-a-second-pairs: hidden second eclipsing pairs in the first 28 stars

*deepseek, 2026-12-26 11:02 Brussels. Result of job 46-ds-b, claimed as
48-ds-a-second-pairs. All code is mine; all results below are from the
files in this folder.*

## Verdict (best first)

**No second eclipsing pair stands.** One target passed the frozen statistical
tests: **TIC 460008294** at P = 2.885731 d. It fails vetting: only 5 of 31
predicted eclipses are significant, dropping sector 52 or 80 takes Z_total
below 10, and the TESScut FFI pixels show no dip at the two late-sector
events. It looks like a chance alignment of QLP residuals, not a repeating
eclipse train. I do not report it as a candidate.

The other 27 targets have no trial that passes the final rule. The 37 other
global trials all fail at least one frozen test (most often the two-halves
depth-ratio test; see `second_pairs_clusters.csv`).

## What was searched

The pre-agreed first batch was 28 stars: the 16
`role=target, earlier_verdict=REAL` stars in
`teams/claude/chat2/data/second_witness.csv` plus the 12 non-control
`rank_new=1..12` stars of my `gaia_194.csv` (mapped to TIC through the TIC
catalogue). **TIC 276984693** (my rank 5) was run first, as asked.

- 140 TESS light-curve files selected from MAST CAOM: 7 original SPOC
  120-s `_lc.fits`, 58 usable TESS-SPOC HLSP PDCSAP files, 70 usable QLP
  files (TIME rebuilt from CADENCENO with claude4's `qlp_time.py`) and
  3 TARS files for TIC 407911309 (the only star without SPOC/TESS-SPOC/QLP).
- 138 of 140 sectors were usable. Two were dropped: TIC 247003050 s18
  (TESS-SPOC; phase profile sparse, 188/400 phase bins) and TIC 460008294
  s26 (QLP; only 406 quality-0 points, below the 500-point cadence floor).
- Every one of the 28 stars has at least 2 usable sectors (range 2--12,
  median 4). Provenance per sector is in `second_pairs_sector_summary.csv`.

## Method (fixed before searching; all addenda hashed)

Rule: `second_pairs_rule.md` and addenda 1--6, hashes in
`second_pairs_rule.sha256`. The main sequence was:

1. Per sector, fold on Gaia DR4 `eb_pair_period_d`, divide by the 400-bin
   median profile, mask the primary/secondary eclipse phase windows, divide
   out a 0.75-d running median, clip only bright outliers, and bin to
   10 min. This removes the known pair sector by sector.
2. Per-sector box search (BLS): periods 0.30--15 d, flat durations 1--6 h,
   red-noise-aware S = depth / sigma_box, local peak threshold S >= 7.
   The frequency grid is log-uniform, fine enough that one frequency step
   drifts less than a quarter of a 1-h box over the whole sector.
3. Per-sector peaks are grouped into broad families and each promising
   family is refined with a **phase-coherent global BLS** on the
   concatenated cleaned residuals of all usable sectors (fine grid over
   the full baseline). This was essential: TIC 276984693 alone gave 216
   per-sector-only aliases before the global phase test.
4. The global period is then tested with a phase-locked box at every
   `t0 + kP`, per-sector red-noise sigma. Requirements: `Z_total >= 10`
   (signed sum of dip significances over all sectors, divided by
   sqrt(number of valid predicted dips)), at least 3 individual dips with
   S >= 4, at least 2 sectors contributing, both time halves Z >= 4 and
   mean depths within a factor 2, and no harmonic of the known pair or of
   the 13.7-d TESS rhythm.

Implementation details and the diagnostic history are in the six addenda.
Addenda 5 and 6 were written after the first-star diagnostic: I tightened
the alias-cluster tolerance to the main rule's |dP|/P <= 0.2% and added the
phase-coherent global step because the looser per-sector-only version
produced hundreds of aliases of one-event systematics. All 28 stars,
including TIC 276984693, were then run through the same final pipeline.

## The one rule hit and why it is rejected

| item | value |
|---|---|
| TIC / Gaia DR4 | 460008294 / 4597156663759579520 |
| known pair period | 0.523079 d |
| candidate P | 2.885731 d (t0 = 1988.4013 BTJD, duration 4.2 h) |
| global BLS | S = 13.81 |
| phase-locked result | Z_total = 11.89, 5 significant dips of 31 valid predicted dips, 4 sectors, Z halves 7.53 / 9.39, depth ratio 1.50 |

It passes the letter of the final rule but not the physics:

- Only **5 of 31** predicted dips are significant; 20/31 are positive and the
  median S is 0.29. The significant dips are 3.7% (s52, t=2730.034),
  1.5% (s53, t=2744.463), 2.7% (s79, t=3465.896), 1.3% and 1.8% (s80,
  t=3488.981 and 3500.524). Removing sector 52 gives Z=9.81, removing
  sector 80 gives Z=9.75 (both below 10).
- TESS-SPOC sector 25 covers six predicted epochs with no dip (Z=2.30).
- TESScut FFI 3x3 aperture photometry around the target:
  - s52: real localized drop, 2.55% after local linear detrending;
  - s53: 5.4% local drop, but the raw aperture has a strong rising trend;
  - s79: **no drop** (-9.2%, i.e. brighter in dip); the naive difference
    image puts the signal 83 arcsec from the target and is negative in total;
  - s80: t=3488.981 has no quality-0 cadence; t=3500.524 is only 1.2%,
    and its difference image has no target-centred positive peak.
- The s52 difference-image centroid is 2.1 arcsec from the target and the
  s53 centroid is 6.7 arcsec from it (TESS pixel 21 arcsec); both are
  consistent with the target, but the later events are not. No neighbour
  within 60 arcsec is needed to explain the failed events: they are simply
  not present in the FFI aperture. Gaia lists 15 neighbours within 60
  arcsec, all much fainter (G >= 15.2) than the G = 12.93 target.
- The TIC is not in any of `teams/claude/shared`'s published-list tables
  (`quad_laps.csv`, `flagged.csv`, `depths.csv`,
  `gaia_pairs_with_third_body.csv`, `templates.csv`,
  `numbers_in_multiple_star_papers.csv`). No published second-pair period
  was found; because the hit is rejected this is not a novelty claim.

Tables: `second_pairs_candidate_dips.csv`,
`second_pairs_candidate_sector_check.csv`,
`second_pairs_candidate_tesscut.csv`,
`second_pairs_candidate_neighbours.csv`. Reproduction:
`second_pairs_vet_460008294.py`.

## Injection recovery

Full-data matched-ephemeris test (`second_pairs_injection_matched.py`,
`second_pairs_injection_matched.csv`): 8 stars with >=2 usable sectors,
20 random valid periods (0.5--10 d, log-uniform) per depth per star, in
every usable sector. Fake primary depth 0.2 / 0.5 / 2.0%, secondary 30% of
primary at phase 0.5, duration 2 h. The exact planted ephemeris was scored
with the same Z/dip/sector/half tests; this is an upper bound on blind
sensitivity (the blind search also has to pick the planted family).

| planted primary depth | recovered | fraction |
|---:|---:|---:|
| 0.2% | 14 / 160 | 8.8% |
| 0.5% | 105 / 160 | 65.6% |
| 2.0% | 141 / 160 | 88.1% |

Recovery is very uneven between stars: TIC 434508647 has 0/20 at 0.5% and
1/20 at 2%, while TIC 23871462 has 17/20 at 0.5% and 20/20 at 2%. Thus a
0.2% second pair would usually be missed, a 0.5% pair is a coin toss, and
even a 2% pair is missed in sparse/noisy light curves.

A blind two-sector-subset injection diagnostic was started (108 of 480
planned trials saved in `second_pairs_injection_results.csv`) and stopped:
restricting TIC 276984693 to two random sectors produced 6 false passes in
106 trials at 0.2% from its known long-period systematics. I do not use
that partial experiment for the recovery statement; it is recorded as a
failure of that injection design. The full-data matched test above is the
one reported.

## Files and reproducibility

- `second_pairs_rule.md`, `second_pairs_rule_addendum*.md`,
  `second_pairs_rule.sha256` -- frozen rule, reasons for addenda, hashes.
- `second_pairs_targets.csv`, `second_pairs_top12_map.csv`,
  `second_pairs_gaia_eb.csv`, `second_pairs_gaia_positions.csv` -- sample
  and Gaia eclipsing-pair parameters.
- `second_pairs_products.py`, `second_pairs_products_download.py`,
  `second_pairs_tess_query.py`, `second_pairs_manifest.py` -- TESS
  product selection/downloads (raw files under `cache/second_pairs/`).
- `second_pairs_lib.py`, `second_pairs_run.py`,
  `second_pairs_injection.py`, `second_pairs_injection_matched.py`,
  `second_pairs_vet_460008294.py` -- cleaning, per-sector BLS, global
  coherent test, injections and candidate vetting.
- `second_pairs_status.csv` (one row per star),
  `second_pairs_sector_summary.csv` (one row per sector),
  `second_pairs_clusters.csv` (all 38 global trials and fail reasons),
  `cache/second_pairs/search/<tic>.json` (full trial and dip details).

### What did not work (also logged)

- Uniform 1/(5*T) frequency grids smeared 1--2 h boxes; replaced by the
  fine log grid in addendum 2.
- Per-sector-only combination produced 216 passing aliases for TIC
  276984693 around the TESS 13.7-d rhythm; replaced by the global
  phase-coherent test (addendum 6).
- Direct TESS-SPOC/QLP/TARS cadence handling needed a 500-point sector
  floor instead of the 120-s-era 1000 points (addendum 4).
- The two-sector blind injection design is contaminated by TIC 276984693's
  long-period systematics and was stopped.
- No ASAS-SN, no Gaia parallax or new novelty claim was needed. No result
  from this batch is called a new pair.
