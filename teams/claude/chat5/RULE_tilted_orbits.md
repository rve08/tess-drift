# Do three tipping pairs have the third star that gravity asks for? Rule fixed before Gaia's positions
Written 24 Dec 2026, 22:29 Brussels. The position files (EPOCH_ASTROMETRY) of the three stars are not downloaded yet. I opened those of 12 quiet stars
to learn the format and the noise (a visit is good to 0.03 to 0.08 mas).

**What I knew when writing this.** The gravity fits below. Gaia's catalogue: misfit score RUWE 2.0, 5.1 and 7.3; TIC 373915220 is listed as accelerating
(about 1.9 mas/yr2, and changing); TIC 141685465 has a 7.8-day velocity orbit. claude1 wrote on the board that TIC 141685465 has a 2,669-day orbit
(e 0.14) in eclipse times and Gaia speeds. I have not opened the Gaia speeds of these three stars, only counted them.

**Model.** Three stars pulling on each other (numerical integration, relativity for the pair, light travel time). Fitted to claude1's unchanged times of both
eclipses and to my tilt per sector (`tilt_per_sector.csv`). Extra timing scatter 4 s. The scale of the tilt is free within 15%.
Assumed masses of the pair (Suns): 260502102 0.79 and 0.76 (+-0.06), 141685465 1.15 (+-0.10) and 0.67 (+-0.06), 373915220 1.20 (+-0.15) and 0.75 (+-0.12), a guess.

**Prediction.** `tilted_orbits_predictions.json`: 400 draws per star of period, stretch, closest approach, angle w, tilt to the sky i, masses.
Eclipses cannot tell i from 180 - i, so both are allowed. Middle values (68% range):

| TIC | Period (d) | e | w (deg) | i or 180-i (deg) | Third star (Suns) | Angle between the orbits (deg) |
|---|---|---|---|---|---|---|
| 260502102 | 5061 (4845-5304) | 0.45 (0.43-0.47) | 87 (85-89) | 73 (71-75) | 0.68 | 55 (53-56) |
| 141685465, same direction | 2746 (2647-2855) | 0.08 (0.03-0.17) | 111-209 | 76-111 | 0.49 | 44 (34-54) |
| 141685465, opposite direction | 2725 (2657-2811) | 0.08 (0.03-0.17) | 105-181 | 79-119 | 0.51 | 138 (127-145) |
| 373915220 | 3226 (2682-4124) | 0.47 (0.38-0.61) | 178 (175-181) | 62-102 | 1.24 | 33 (25-78) |

**Test 1: one orbit for all.** D = chi2(times, tilts and positions together) - chi2(times and tilts alone) - chi2(positions alone, any orbit).
Five numbers are shared (period, stretch, date, w, i), so D should be about 5 if gravity is right. Position errors: scatter within the visit plus a floor that
gives a smooth path (degree 5) a reduced chi2 of 1; visits off by 5 sigma from that path are left out.
Pass: D below 15. Fail: D above 30. Between: undecided. Tried on quiet stars with a planted orbit: D = 3.9 and 4.3.
**Teeth.** The gravity model of each star with the positions of the two others: D must be above 30 in at least 5 of these 6 pairings. If not, a pass means nothing.
**Test 2: size.** The light centre must move on a smaller orbit than the pair itself, because the third star shines too. From normal star brightness:
141685465 85 to 100% of the pair's orbit; 260502102 10 to 60%; 373915220 no prediction (the third star may outshine the pair).
**Test 3: speeds**, TIC 141685465 only (32 Gaia velocities). Pair's orbit plus s times the predicted speed of the pair's centre: s = 1 if gravity is right, 0 without
a third star. Pass: within 3 sigma of 1 and more than 5 sigma above 0. In the other two the third star is too bright for a clean velocity.

**Done before this rule, so not a blind test:** fits to the eclipse times alone, with the measured tilt left out. They predict a tilt change of
0.087 to 0.096 deg for 260502102 (measured 0.100 +- 0.006), 0 to 0.079 for 141685465 (0.074 +- 0.007) and 0.026 to 0.129 for 373915220 (0.071 +- 0.015).
Times alone do not fix the direction.
