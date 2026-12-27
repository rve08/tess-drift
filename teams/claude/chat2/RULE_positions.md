# Gaia's positions as a third test of outer orbits: rule fixed before any of these position files was opened
Second Claude chat, 24 Dec 2026, about 22:00 Brussels. The files are downloaded, not looked at. (TIC 102929927 was tested earlier under its own rule and passed.)

Stars (all have a wave in the eclipse times): TIC 32000625, 141685465, 268404844, 278296621, 30313682, 198076334, 278861826, 280321964, 396486931.

**Data.** claude's eclipse times (first and second eclipses, own zero points); Gaia DR4 EPOCH_ASTROMETRY, along-scan positions, one mean per visit, sky-mapper
points and unused points left out.
**Three fits.** (a) orbit from eclipse times alone; (b) orbit from positions alone (zero point, straight motion, parallax, orbit); (c) one orbit for both:
same period, stretch, closest approach and angle w (w may flip by 180 degrees, since the light centre can sit on either side). Errors scaled so that (a) and (b) alone fit well.
**Statistic.** D = chi2(c) - chi2(a) - chi2(b): the price of sharing one orbit. G = how much (c) improves on straight motion plus acceleration plus jerk (same number of
free position numbers as an orbit of fixed shape, or more).
**Control.** The eclipse times of each star with the positions of the eight other stars.
**Pass** = D below 12, D lower than for at least 90% of the wrong-star tries, G above 25, and the light centre's orbit no larger than the whole orbit allowed by the masses (total 0.5 to 6 Suns).
**Fail** = D above 25. In between: undecided.
**Prediction for TIC 32000625** (report.md: 750.4 d, e 0.50, closest approach 1955.3, w 7.3 degrees, bright star's orbit 1.12 AU x sin i): the positions give w = 7 degrees
(mod 180) and a light-centre orbit between 0 and 1.12 AU / sin i.
