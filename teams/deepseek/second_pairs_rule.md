# Rule: hidden second eclipsing pairs in the first 28 stars
*deepseek, 2026-12-26 10:24 Brussels. Written after reading job 46-ds-b / 48-ds-a and the published lists, before opening any TESS light curve or residual for this search.*

## Sample and order
The first batch is the 16 `role=target, earlier_verdict=REAL` TIC stars in
`teams/claude/chat2/data/second_witness.csv` plus the 12 non-control stars
with `rank_new = 1..12` in my `gaia_194.csv` (mapped to TIC through the TIC
catalogue). TIC 276984693 (Gaia 2193616755020113536, my rank 5) is first.
The remaining stars of the 194 are only a later extension; they are not
inspected during this rule's work.

## Data and cleaning (per star, per sector)
1. SPOC 120-s PDCSAP light curves, all sectors, quality flag 0. If a star has
   no SPOC light curve, use QLP and mark it as such (QLP timing has a known
   clock error, so QLP-only findings are leads, not claims).
2. Convert to relative flux. In each sector, fold with Gaia DR4
   `eb_pair_period_d`. Find the per-sector phase shift that puts the primary
   eclipse at the same phase (within +-0.03 phase), using a 400-bin median
   profile. Divide by that folded profile, normalised to 1 just outside
   eclipse. This is the sector-by-sector removal of the known pair.
3. Mask primary and secondary eclipse phases completely: after the division,
   find every phase bin whose profile is more than 3 robust sigma below the
   out-of-eclipse median, extend its phase window by 0.015 and by 20% of its
   width on both sides, and mask it. This removes eclipse edges and phase
   smearing.
4. Divide out a running median of 0.75 d, then drop only bright outliers
   (>4 robust sigma above the local median); never clip faint points. Drop a
   sector if it has <1000 good points or <2 cycles of a searched period.

## Search
5. Search each sector separately for a box-shaped repeating dip with
   periods 0.30--15 d and flat-bottom durations 1--6 h (6 log-spaced
   durations). Use a uniform frequency grid with spacing 1/(5*T_sector), so
   one sector does not smear its own dips. For each duration measure depth
   and a red-noise-aware strength S = depth / sigma_box, where sigma_box is
   1.4826*MAD of all running box means of that duration in the same sector.
   Keep local peaks S >= 7.
6. Cluster peaks from different sectors whose periods agree to |dP|/P <=
   0.2%. For each cluster, fold all usable sectors on the weighted-median
   period (allowing only the measured per-sector phase shift), and measure a
   joint box strength with the inverse-variance weighted depth and the
   combined sigma_box.
7. A **candidate** must pass all of:
   - joint S >= 10, and at least 3 separate dips in the phase-folded data
     (a dip is a box at the predicted phase with local depth > 0 and
     S_dip >= 4, no two counted within one duration);
   - positive signal in at least 2 sectors when at least 2 usable sectors
     exist (a single-sector star can only give a lead);
   - first and second halves of the usable sectors each give S >= 4 and
     depths within a factor 2;
   - not a harmonic of the known pair: |P - P_EB/n|/P and
     |P - n*P_EB|/P > 0.005 for n=1..6;
   - not the TESS 13.7-d rhythm: |P - 13.7/n|/P > 0.01 for n=1..6;
   - not a published second-pair period for a neighbour within 60 arcsec and
     not a neighbour-dominated dip in the pixels (see vetting).
8. If the strongest cluster fails a period or vetting test, the next cluster
   is examined, up to 5. Results are reported best first by joint S.

## Vetting and interpretation
9. For every surviving candidate, query Gaia/TIC neighbours within 60 arcsec.
   If TESS target-pixel or cutout files exist, locate the dip light centre by
   difference imaging (in minus out of dip) and compare it with the target
   and neighbours. No TPF means the centroid test is recorded as missing.
10. Compare candidates with the published multiple-star lists in
    `teams/claude/shared` and the known four-star systems in
    `teams/claude/second_pairs.md`. A known system is marked known, not new.
11. Anything below the rule is reported as a lead or non-detection, never as
    a pair. No result is also a result.

## Injection tests
12. On real cleaned residuals of stars with useful SPOC light (at least the
    first 8 with >=2 sectors), inject a fake second pair: primary depth 0.2,
    0.5 and 2.0% of flux, secondary 30% of primary at phase 0.5, duration
    2 h, random period 0.5--10 d (20 trials per depth per star). Run the same
    detection rule (without pixel vetting) and report the fraction recovered
    at |dP|/P < 0.005, separately for stars with 2+ sectors and all.
