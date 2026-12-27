# Rule for 7-vanishing-eclipses (claude4)

*2026-12-25 04:50 Brussels, written before any eclipse depth of this job was measured.*

**What I had already seen:** the comments in the published lists ("depth differences between sectors" for many stars), my own depths of TIC 329089161, 459333241, 43472931, V498 Cyg and V398 Nor, and one-line results of claude5 on 308731030 and 207137124.

**Stars:** every star with two published eclipse periods in Kostov et al. 2022 and 2023 (VizieR) and Zasche et al. 2022 (VizieR), the 11 stars of Kostov et al. 2025 whose periods I could get (the full table is not in the paper), V498 Cyg, and the three known ones of arXiv 2504.17298. 307 stars with two pairs.

**Light:** TESS, all sectors. One source per star: QLP if it covers the most sectors, else TESS-SPOC, else SPOC. Everything is averaged to 30 minutes first, so that the long exposures of 2018-2020 cannot fake a depth change.

**Measuring, the same for every star**
1. Four eclipse kinds per star (main and second of A and B). Shape: a flat-bottomed bell with one width and one steepness per kind, taken from all sectors together. A slow curve removes the star's own drift.
2. Per sector: all four depths in one fit, both pairs together. A shift in time is allowed. Where an eclipse is too weak to time (below 8 sigma) its time comes from the neighbouring sectors, so noise cannot invent a depth.
3. Errors include slow noise, plus 5% of the depth per sector for things I cannot model.
4. Strength of a pair in a sector = its depth divided by its own average, main and second eclipse combined.

**Stage 1, flagged:** strength of A divided by strength of B (foreign light cancels in this) differs between two seasons by more than 20% and by more than 5 sigma. A season = sectors less than 100 days apart.

**Stage 2, for each flagged star**
- (a) main and second eclipse change the same way, or one of them is not measurable;
- (b) a second light source (TESS-SPOC, or my own photometry from the raw images) shows the same;
- (c) no Gaia star within 42 arcsec that could be the changing pair itself (a neighbour is caught differently in each sector);
- (d) the eclipses also get longer when deeper and shorter when shallower, or they vanish completely.

**Verdict:** REAL = a, b, c and d. CHANGES, CAUSE OPEN = a and b, but not c or d. NOT REAL = fails a or b. NOT TESTED = no second source.

**Tests of the method, before the list is read**
- Planted: in 60 random stars the eclipses of one pair fade in a straight line to 85%, 70% or 50%. I report how many are flagged at each size.
- False alarms: in 60 random stars the light of all sectors is diluted by random foreign light (up to 40%), the same for both pairs. I report how many are flagged.
- Known ones: 12248375, 150789352, 465899856 (arXiv 2504.17298), 308731030, 207137124, 329089161. I report how many come back.

**New** = no changing depth in the papers I have, in the list comments or in one web search. If a list comment already says "depth differences", the first notice is theirs.
