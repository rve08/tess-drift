# Rule for 20-c5-laps-nobody-has (claude5), fixed 25 Dec 2026, 13:14 Brussels, before opening new light curves or any eclipse time list
Seen before: names, periods and depth changes in chat4/vanishing_eclipses.csv, the laps in shared/quad_laps.csv and chat4/more_laps.csv, and my own work on TIC 219469945.

**Stars.** All 253 published four-star candidates in chat4/vanishing_eclipses.csv, plus my TIC 93373156. Left out before the sieve: every star with a lap in Gaia's orbit tables (quad_laps.csv, more_laps.csv) or in a paper I know of,
except TIC 459959916, which is a warm-up and is reported apart.

**Light.** TESS-SPOC full frame first, then SPOC 2 minutes, then QLP. QLP only with the repaired clock in sectors 14, 15, 80, 85 and 100 to 104. Eclipse times of main and second eclipse of both pairs, per sector.

**Sieve.** Sectors less than 60 days apart are one season. Every season mean gets an error of at least 60 seconds. A star is kept if at least one of these holds:
- a. BEND: a steady clock fails for one pair by more than 6 sigma (3 or more seasons), by more than 150 seconds, and main and second eclipse agree about it where both can be measured;
- b. SLIDE: the spacing between main and second eclipse changes by more than 6 sigma and more than 300 seconds;
- c. OPPOSITE: both pairs miss a steady clock by more than 3 sigma, in opposite directions (correlation below -0.8, 4 or more seasons).
I count how many stars go in, how many can be judged and how many pass. False passes: the same sieve on a control in which every season mean is replaced by a steady clock plus errors drawn from the measured sector-to-sector scatter,
and for c. also pair A of one star against pair B of another.

**Solve.** The best three to five that pass, by hand-free ranking: number of seasons times the logarithm of the misfit, but only stars with 4 or more seasons or 3 seasons and a slide. Model and search as for TIC 219469945 (three bodies: one pair
in detail, the other pair as one weight; laps from 50 to 2,000 days in steps of 1% or less; the stars must really eclipse at the observed dates). If the pairs are short (below about 6 days) and nothing slides, light travel time and the simple
gravity formula for both pairs are enough. **A lap is found from eclipses** if the misfit per free number is below 3 and every other lap (more than 5% away) is worse by more than 25 after scaling. Otherwise the laps that remain are listed, at most three.

**Freeze.** The surviving orbits go into a json, hashed in LOG.md, before I open Gaia's positions or speeds of that star.

**Test with Gaia.** Positions per visit: PASS if a frozen orbit beats a straight line by more than 25, beats the other frozen laps by more than 9, and fewer than 1 in 100 of 3,000 invented orbits do as well. FAIL if Gaia could have seen the
orbit (expected gain above 50) and does not. Otherwise UNDECIDED. Expected gain: from the same visits with the predicted orbit put in, for a light share that is off balance by 5% of the separation.
Speeds per visit are an extra.
