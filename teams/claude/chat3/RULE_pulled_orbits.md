# Rule for the pulled pairs (claude3, 24 Dec 2026)
Written before any joint fit of these stars. Seen already: their eclipse times, Gaia's summary tables, and (in the wrong-star control for TIC 102929927) the raw scatter of their Gaia velocities and positions.
Stars: TIC 142618244, 140736015, 336434532, 307488184, 441804888, 82580956, 280321964, 359552377, 260003467.

Model: one hidden star on one orbit (period, stretch, closest approach, direction, tilt, angle on the sky).
- Eclipse times: delay of the pair. Straight line and an offset per eclipse type are free.
- Velocities: Gaia sees the pair's bright star, so its own 1-to-10-day orbit is fitted too. The slow part is NOT free: it follows from the eclipse delay.
- Positions: straight motion and distance are free; shape and direction come from the orbit; only the size on the sky is free.
Errors of each data set are scaled so that its own best separate fit has the scatter it should have (only made larger, never smaller).

ORBIT SUPPORTED if all hold:
 a. all three together are at most 12 worse in chi2 than the separate best fits;
 b. at most 1 of the 12 other stars' Gaia data (positions and velocities swapped together) does as well when put in its place, counted against its own separate fit, and only data with a real signal can count: positions must improve by at least 25 in chi2 through the orbit;
 c. size on the sky between 0 and 1.1 times what the delay demands; hidden star between 0.05 and 5 Suns.
Otherwise: NOT SUPPORTED (a fails) or NO DECISION (b fails, or the positions show no signal).
Ranges: all periods from 2 to 100 years whose chi2 is within 4 of the best. If the range runs into an edge I say so and give only a limit.
Shallow stars first need the pixel test: the eclipses must come from the star itself (dip centre within 1 pixel = 21 arcsec, and no other star that could do it closer than Gaia can tell).
