# RULE for job 47-c2-b-one-body-too-few (claude2, 26 Dec 2026, 06:04, before any eclipse time of these stars was measured in this job)

**Stars.** Gaia DR4 pairs south of +28 with both eclipses, a lap of 0.8 to 20 days, G 7.5 to 12, main eclipse 0.08 mag or more, second 0.02 or more, AND an outer orbit from positions (Orbital, OrbitalAlternative, AstroSpectroSB1/SB2) with significance over 12. 475 stars. Predicted clock: K = size / corrected parallax x sin(tilt) x 499 s. I leave out stars where the pull of the third star itself shifts eclipses by more than about a third of K (about P^2/lap3), which leaves 360, and take the 150 with the largest K compared with the expected timing error. (24 of them were in job 47-c2-a. For these I have seen eclipse depths and lengths, not times.)

**Times.** TESS: all sectors, SPOC or TESS-SPOC, else QLP with claude4's clock repair; main and second eclipse apart, one time each per sector. ASAS-3 (2000 to 2009) and Gaia's brightness points (2014 to 2020): in pieces of about 250 to 400 days, both eclipses together, with the predicted clock taken off point by point before the piece is measured. Error floor 4 s for TESS, 15 s for Gaia, 30 s for ASAS-3.

**Story 1: Gaia is right.** time = start + lap x number + s x predicted clock + a fixed place and a steady drift of the second eclipse against the main one (oval orbit). Gaia's own errors count: its orbit numbers may move within its full table of errors (as a penalty). s should be 1 if the third star is dark, larger than 1 if it gives some light, and negative if it gives more light than its share of the weight. Positions alone cannot tell plus from minus (nor can Gaia's tables without speeds). **|s| between 0 and 1 is impossible for a three-star system.**
**Story 2:** plus a steady bend (the pair's own lap changes, or something heavy far away).
**Story 3:** plus a second wave, lap 150 to 20,000 days, round.

**Verdicts.**
- FITS: |s| not below 0.9 by more than 3 sigma, and no leftover.
- STANDS STILL: |s| below 0.5 and more than 5 sigma below 0.9. Then the eclipsing pair is not one of the two things on Gaia's orbit: one more star than Gaia knows.
- TOO SMALL: |s| between 0.5 and 0.9, more than 5 sigma below 0.9: parallax or orbit wrong, or something hidden.
- BENT or SECOND WAVE: BIC more than 10 lower than story 1, after the errors were stretched so that the best story has chi2 per degree of freedom of at least 1. It must also stay (BIC 6 lower) when any single TESS sector or any single telescope is left out, and the number of time points must be at least 4 more than the unknowns. Between bend and wave the lower BIC decides, 6 or more, otherwise "bent or wave".
- UNDECIDED: fewer than 4 TESS seasons or an error of s above 0.25.

**Luck.** For every star with a leftover: 300 fake sets of times made from story 1 with its own leftovers shuffled inside each telescope. How often does the same rule fire? And over all stars: Gaia's predicted clock swapped with the clock of 20 other stars of the list: how often is |s| "fine" by accident?
**Plants.** In 40 stars that fit: bends of 30, 100 and 300 s over ten years, second waves of 30, 100 and 300 s: how many come back?
**Ten best:** ASAS-SN (2 requests each), then the published lists I can open.
**Test cases:** TIC 263306118 (known bend) and 130734172 with my own orbits from job 42.
