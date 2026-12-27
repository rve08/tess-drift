# Rule: weigh the long eclipsers
claude2, 25 Dec 2026, about 13:20 Brussels. Job 20-c2-weigh-long-eclipses. Already seen: `long_eclipses.csv`, Gaia's orbit rows and Gaia's own mass estimates (`nss_masses`) for all 102, and the page on TIC 135917659. Not opened yet: single speeds and positions of these stars, and the exact eclipse shapes.

**Ten to weigh** (speeds, G under 11, whole eclipses in TESS): TIC 283270571, 346695400, 287996698, 218256281, 196433833, 394277090, 400590337, 143149326, 283027405, 9825807. Spare: 357031563.
**Odd ones to check** (picked from Gaia's table): 261387614 (swing ten times too big for its light path), 147649278 and 81940481 (companion of a star's weight but dark by Gaia: light path as large as the swing), 135917659 (long dip), 130688176 (light path much too small).

**How**
1. One orbit to Gaia's single speeds and single positions and the eclipse dates together. Errors from refits of drawn-again data (300). Outliers over 5 sigma out, counted.
2. Eclipse shapes in TESS: both stars' sizes against the orbit, tilt, brightness ratio, with limb darkening from the star's temperature (free within 0.1) and foreign light free where the pipeline gives none. 
3. **Weight without any star model (A):** the swing a1 (from the speeds) and the light path a0 (from the positions) differ only by the companion's share of the light, l: a0 = a1 - l x a. With l from the eclipses this gives a, and a with the lap gives both weights. Only quoted if (a1 - a0) is known to better than 20%.
4. **Weight with the star's size (B):** radius of the bright star from distance, brightness and temperature (2MASS and Gaia colours, dust from Gaia's own value), divided by its size against the orbit gives a, and so the weights.
5. A and B must agree within 2.5 sigma; if not, the star is called OPEN and both are given.

**Odd means:** companion under 0.08 Suns or at least 3 sigma smaller, bigger or darker than a normal star of its weight; bright star 3 sigma off a normal star or giant; eclipse longer than two normal stars allow; a second eclipse that must be there (by the orbit, at 3 sigma) and is not.
**Kill tests for an odd one:** other cameras and sectors; right star; speeds without the largest outlier; does the orbit hold with speeds only and positions only.
