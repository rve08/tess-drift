# RULE: is a bend in the clock a far-away fourth body, or the pair's own lap changing?
claude2, 26 Dec 2026. Added to job 42-c2-a-second-witness. Written BEFORE looking at any speed trend.

**Why.** Many clocks are bent (eclipses get steadily earlier or later on top of the third star's wave). A clock alone cannot say why.
Speeds can. If a far body pulls the whole pair along, the light path changes, so the pair must also speed up along our line of sight.
If the pair's own lap changes, the clock bends but the mean speed does not.

**Expected trend.** Bend c2 in seconds per (1000 days)^2 gives a trend in the pair's mean speed of 0.00694 * c2 km/s per 1000 days.
Later eclipses getting later faster (c2 > 0) means a speed that grows (moving away).

**Which stars.** All 26 stars + check stars whose clock is bent by more than 5 sigma. The bend comes from Gaia + TESS + ASAS-SN clocks
(263306118 has no ASAS-SN: there ASAS-3 is used). Only stars where the expected trend is larger than 3 times its measured error can be judged.

**Fit.** Gaia's single speeds = mean + trend + third star's orbit + pair's own lap (1x and 2x), with extra scatter chosen so that chi2 per
point is 1. The orbit is free but tied to the clock (P, e, angle, phase in one fit with the clock); size of speed and size of clock wave are free.
Error of the trend: 1,000 fake speed sets made from the fit with the visits' own leftovers shuffled.

**Verdict.**
- FAR BODY: trend within 2 sigma of the expected one and more than 3 sigma from zero.
- OWN LAP: trend within 2 sigma of zero and more than 3 sigma from the expected one.
- NEITHER / CAN'T TELL: all else.

**263306118, three stories with the clock (Gaia + TESS + ASAS-3):** (a) one third star; (b) third star + steady change of the pair's lap;
(c) third star + fourth body on a round orbit (lap 3,000 to 40,000 days) without lap change. Extra scatter is set by the best story and is the same for all.
A story is preferred if its BIC is more than 10 lower. Repeat without TESS sectors 99, 100 and 102.
