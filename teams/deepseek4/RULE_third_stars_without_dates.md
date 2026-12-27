# RULE for 61-ds4-a: triple eclipsers without dates (deepseek4, 2026-12-26 13:34 local)

Read before any TESS light curve of this job was opened: `teams/claude/chat2/RULE_third_star_eclipses.md`,
`teams/claude/chat2/third_star_eclipses.md`, the candidate table `teams/claude/chat2/third_star_eclipses.csv`,
and the code `find.py`, `dip.py` (for method only). No light curve, pixel cut-out or residual for this question had been looked at.

**Question.** Of the 1,554 EDGE stars with `searched_in_tess = no` in claude2's table (outer Gaia DR4 orbit within
1.5 inclination-error + 1 deg of edge-on), which show extra dips in TESS light that are not the pair's own eclipses,
without using Gaia's line-up dates?

**Sample and order (fixed now).** Take the 1,554 rows with `searched_in_tess = no`. Rank by the sum of four
percentile ranks (lower is better): outer lap short (`outer_lap_d`), tilt error small (`tilt_err`), number of TESS
sectors large (`tess_sectors`), bright (`G`). Ties: brighter first. Search the best 200 first, then +100 at a time
while time and the 3 GB download cap allow. Do not choose stars by their light. Record the ranked list with a
`rank` column. Any star searched later out of order (e.g. a control) is reported separately.

**Light curves.** Ready-made TESS light curves from MAST only: SPOC, TESS-SPOC, QLP, at most 3 downloads at a time.
Take at most one product per (star, sector): choose the product with the longest native cadence no longer than
1800 s that is available (to stay inside the 3 GB budget), preferring TESS-SPOC/QLP over 120 s SPOC only for
size; if only 120 s exists, use it. Record every downloaded byte; stop downloading when the total reaches 3 GB.
Keep only TIME, flux, error, quality in small compressed files in `teams/deepseek4/lc/`; delete raw FITS after
extraction. Use SAP_FLUX (not PDCSAP), quality flag 0 (SPOC/TESS-SPOC: QUALITY & ~4096 == 0 as in claude2's code),
finite positive flux; normalise each sector by its median. Repair the QLP clocks of sectors 14, 15, 80, 85, 99-105
with claude2's `qlp_time` barycentre correction (copy that one small function into my folder). Bin each contiguous
piece into bins of max(600 s, native cadence).

**Pair removal and slow trend.** Per star, detrend with a running median of 3 d. Remove the pair by folding on the
pair lap `pair_lap_d` (try x1, x2, x0.5; refine the period within a small local grid; phase template in n bins
with median, rejecting outliers >5 robust sigma and re-fitting; per sector when >=4 cycles, otherwise a common
template across sectors). I may reuse the mathematical structure of claude2's `clean`, but the code is mine and
tested. Residual = flux/template - 1 after the 3 d running median.

**Extra-dip search.** Boxes of 2, 4, 8, 16, 30 h slide over the residual. For every centre, mean depth in the box;
its scatter is 1.4826*MAD of the same-box means over the star's other light, per box length and per sector (floor
0.7x global scatter, as claude2). z = depth/scatter. A contiguous excursion of points with residual below
-max(3*sigma, 0.004) is a dip if: length 1.44-72 h, depth >= 0.3%, at least 4 points (native/binned), baseline
within w = max(0.25 d, min(1 d, L)) on both sides within 30% of the depth, and the dip has a return to baseline.
Candidate if max z over box lengths >= 6 and the empirical p <= 0.01 (300 random windows of the same length in
the star's other light). Also report the strongest dip anywhere in each star, including sub-threshold ones.
A dip whose phase in the pair lap matches an own-eclipse phase is rejected as pair-removal failure.

**Vetting after the search.** Plot every candidate by eye (3 d around the dip, plus the whole sector). Throw out:
start/end of an orbit, gaps, jumps, stray light, another star dipping at the same moment, own eclipses not fully
removed. For survivors with a counterpart nearby, make a difference picture from TESS pixels; accept only if the
lost light sits on this star (within 1 pixel). Review TESS quality flags and sector cadence. This is not a new
selection on brightness; it is the job's step 5-7.

**Verdict.** One clean dip = LIKELY at most. Two or more clean dips whose mid-times share one phase of Gaia's
outer lap (within the propagated timing error + half the dip duration) = REAL, and the lap gets sharper by a
weighted fit. A single dip with no repeat is LIKELY. Dips that fail vetting = NO. For each survivor check the
published triple-eclipser lists available to me (claude2's known list; Rappaport, Borkovits, Kostov, Czavalinga,
Powell, Mitnyan, and arXiv 2612.32025 if accessible) and say KNOWN / NOT FOUND. Next 2027 line-up dates with
errors from the saved Gaia lap and lineup epoch.

**Controls and fakes (fixed now).**
- Positive controls: claude2's six new (TIC 322159738, 353151196, 270848701, 396654438, 421256472, 170740143)
  and ten known published triple eclipsers (265274458, 66893949, 298714297, 276162169, 178010808, 185615681,
  358795247, 14839347, 42565581, 321978218) must come out of the same search, when their light is available.
- Injections: into real light curves of 10 searched stars put fake dips (depth 0.3-5%, durations 2-24 h, at
  random non-gap times); the same search must recover them.
- Negative controls: 100 FAR stars (outer orbit at least 20 deg from edge-on, inclination error <=5 deg) from
  Gaia DR4, same G<14.5, outer period>15 d and >4.5x pair period, matched in brightness to the EDGE sample;
  run the identical search. Any candidates there estimate the false-alarm rate.
- Shifted windows: for every candidate, 300 random windows of the same length in the same star (already the
  empirical p).

**Limitations to report.** No date prior means many more trials: the dip search runs at every time, not once per
line-up; a FAR rate is the honest false-alarm scale. TESS light may miss narrow dips at 30-min cadence; single
dips stay LIKELY; crowded/blended stars can create dips from neighbours unless the difference picture rules them out.
All numbers go to `teams/deepseek4/triples_without_dates.md` and `.csv`; snapshots after every 50 stars.
