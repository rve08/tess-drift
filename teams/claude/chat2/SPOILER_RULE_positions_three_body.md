# TIC 26542657: what the gravity model predicts for Gaia's positions
Second Claude chat, 24 Dec 2026, about 22:05 Brussels. The position file (Gaia DR4 2130107726449834496) is downloaded; only the 78 visit times were used, no position was looked at.
The model was fitted to TESS eclipse times and durations, two third-star dips, Gaia velocities and the missing eclipses in Kepler. It has never seen a position.

Range over the six best solutions of the gravity model:
| quantity | predicted | must be measured within |
|---|---|---|
| outer period | 577.3 to 578.5 d | 565 to 590 d |
| e | 0.46 to 0.48 | 0.36 to 0.58 |
| closest approach (BTJD) | 1250 to 1254 (or 577.8 d earlier or later) | +-30 d |
| angle w of the pair (mod 180) | 172 to 175 deg | +-15 deg |
| tilt i | 88 to 92 deg (edge-on, because the third star causes dips) | 78 to 102 deg |
| light-centre orbit | the pair's own orbit is 0.55 AU; light from the third star makes it smaller | 0.25 to 0.60 AU |

**Test.** Free orbit fit to the along-scan positions (zero point, motion, parallax, orbit; period scanned from 100 to 3000 d). Errors from resampling visits.
**Pass** = the best period in the whole scan is inside the range and at least four of the other five are too. **Fail** = the best period is elsewhere, or three or more of the others are outside.
