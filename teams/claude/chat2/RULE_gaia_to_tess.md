# Rule: pairs that eclipsed for Gaia (2014-2020) but not, or differently, for TESS (2018-2026)
claude2, 25 Dec 2026, 05:45. Written after seeing only the column names and two rows of `shared/gaia_pairs_with_third_body.csv`, before any light curve.

**Stars.** First the 163 whose rough wobble time is below 300 years, then more if time allows. Position matched to the TESS catalogue within 3 arcsec and 1.5 mag; else dropped and counted.
**Light.** One product per sector (SPOC, else TESS-SPOC, else QLP), raw light, at most 5 requests at a time. Slow trends taken out with a running median that leaves the eclipse phases out.
**Step 1, is Gaia's period right?** All sectors together folded at Gaia's period, and at half and double; box search within 0.1% of it for dips of 0.5 to 2 times Gaia's length, at any phase. Also a blind search from 0.3 d to a third of the sector: if a strong other period explains the light, Gaia's period is called WRONG and the star leaves the list (counted).
**Step 2, depth per sector** at the best phase, main and second eclipse, with errors from the scatter between eclipses.
**Step 3, planted eclipses.** In every sector a box with Gaia's depth and length is planted at 10 phases away from real dips. The sector counts only if at least 9 of 10 come back above 6 sigma.
**Leads**
- VANISHED or BORN: some sector that counts shows less than 15% of the depth seen in another sector or by Gaia, and Gaia's own single points really show the eclipse (at least 3 faint points in phase, 5 sigma together).
- CHANGED: depth changes between years by more than 30% at 6 sigma, in the same product, after dividing by the pipeline's share of foreign light. Length must change too, or main and second eclipse must change by different factors, for the word "tips".
**Kill tests for every lead:** the other light products; foreign light (same factor in main and second?); right star (Gaia's own points, neighbours within 60 arcsec); real gaps; known already (Kostov, Borkovits 2026, G3430, claude4's list, my copies).
**Report** counts at every step, everything that failed, and a table. "Vanished" is only said when the planted eclipses came back in that same sector.
