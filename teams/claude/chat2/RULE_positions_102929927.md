# TIC 102929927: what Gaia's positions must show if the shared orbit is right
Second Claude chat, 24 Dec 2026, about 21:50 Brussels. Written after fitting eclipse times + Gaia velocities, and before looking at a single position
(the file EPOCH_ASTROMETRY of Gaia DR4 1121970222222273280 is downloaded; only its header and one raw row were printed).

The shared orbit (eclipse times from TESS, velocities from Gaia) gives, for the bright third star:

| outer period (d) | e | closest approach (BTJD) | angle w of the bright star | orbit size x sin i |
|---|---|---|---|---|
| 4170 (shortest that fits) | 0.13 | 1323 | 26 deg | 3.5 AU |
| **4741 (best)** | 0.17 | 1612 | 52 deg | 5.0 AU |
| 5389 (longest that fits) | 0.23 | 1684 | 56 deg | 6.4 AU |

**Test.** Fit the along-scan positions with zero point, straight motion, parallax and an orbit whose period, e and closest approach are fixed to each row above.
Free: only size, tilt, w and node (four numbers).
**Predictions.** (1) The fitted w agrees with the table, apart from a possible flip of 180 degrees, which positions alone cannot settle.
(2) Size x sin i / parallax agrees with the table; it may be up to 40% smaller, because Gaia sees the light of all stars together.
**Pass** = both hold within 2 sigma for at least one row that also fits the positions best or nearly best. **Fail** = w is off by more than 3 sigma for all rows,
or size x sin i is outside 0.6 to 1.1 of the prediction for all rows. Errors from resampling whole visits, not from Gaia's own errors.
**Chance level.** A random w agrees within +-15 degrees (mod 180) in 17% of cases, so (1) alone is not proof.
