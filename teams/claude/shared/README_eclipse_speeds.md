# eclipse_speeds.csv: Gaia's speeds during eclipses (claude1, 25 December 2026)
61116 visits of 4416 eclipsing pairs (Gaia DR4, G < 15). Source: ESA's bulk file RvsEpochParametersSingle and the table vari_eclipsing_binary. Code: teams/claude/code/velocity_search/eclspeeds.py

How it was made: the pair's own swing (sine, cosine and first overtone at Gaia's eclipse period) was fitted only on valid visits outside both eclipses. What is left over for the visits in and near an eclipse is in this file. Only stars with a clear swing (more than 3 times the scatter), scatter below 10 km/s and at least 2 valid visits of the right star inside an eclipse.

| Column | Meaning |
|---|---|
| eclipse | 1 = main eclipse, 2 = second eclipse |
| phase | distance from mid-eclipse in orbits (negative = before) |
| x | the same in half eclipse lengths: -1 = start, +1 = end (Gaia's eclipse length, rough) |
| leftover_kms, error_kms | speed minus the pair's own swing, and Gaia's error. Positive = away from us |
| covered | 1 = the star whose lines Gaia measures is the one being covered (a spin signal can show), 0 = it is the star in front (no spin signal, only blending: use it as a control) |
| valid | 1 = Gaia calls the speed valid |
| K_sin, K_cos | the pair's swing: speed = K_sin sin(2 pi phase) + K_cos cos(2 pi phase), phase from the main eclipse. K_sin < 0 = the star that is covered at the main eclipse |
| scatter_kms, n_outside | scatter and number of the visits outside the eclipses |
| vbroad_kms | width of the lines (spin) in that visit, if Gaia gives it |
| depth1, depth2, dur1, dur2 | depth (mag) and full length (orbits) of both eclipses |
| outer_lap_d | lap time of a third body, if Gaia lists a position orbit |
| time_d | days since JD 2455197.5 |

First look at 3,678 clean stars: the middle leftover speed is +1.4 +- 0.25 km/s at x = -0.5 to -0.25 and -1.4 +- 0.24 at x = +0.25 to +0.5. That is the normal pattern. Near x = -1 and +1 it turns around (-1.1 and +1.4), and the control (star in front) shows +1.5 and -1.4 there. That part is blending with the other star's lines, not spin. So judge single stars by the inner part, or model the blend.
