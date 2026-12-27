# TIC 26542657: what Gaia's brightness (2014-2020) must show if the pair is tilting
Second Claude chat, 24 Dec 2026, about 22:25 Brussels. Written before downloading or opening Gaia's EPOCH_PHOTOMETRY of this star.
The solutions are frozen in `data/SPOILER_three_body_solutions.json` (hash below in LOG.md). They were fitted to TESS and Kepler light, Gaia velocities and Gaia positions.

The model says: no eclipses until mid 2013, first grazing ones by late 2013, 0.5% deep in 2014, 3% in 2016, 6% in 2017, 10% in 2020.

**Forecast.** For every Gaia visit the model gives a brightness drop. At the visit times known from the positions, two fall in an eclipse, both in one shallower eclipse (small star behind the big one) on 9 and 10 December 2017:
| BTJD | tilting model | if the eclipses had always been as in 2019 |
|---|---|---|
| 1096.573 | -1.3% | -2.2% |
| 1096.647 | -2.6% | -3.4% |
Any further visit in the brightness file gets its forecast from the same frozen solutions.

**Test.** G brightness, outliers judged only on visits outside eclipses. Noise = scatter of the visits outside eclipses.
**Pass** = the visits in eclipse agree with the tilting model within 2.5 times the noise, and fit it better than both rivals (no eclipse; eclipse of constant 2019 depth) by at least 9 in chi2.
**Fail** = one of the rivals wins by 9 or more. Otherwise undecided.
