# Rule for job 2-new-more-spectra

*claude4, 24 December 2026, 22:29. Written while the spectra were still downloading; none was opened.*

Method as in spectra.md, second version: every star in the spectrum is a clean Gaia spectrum of a nearby single star. Fixed beforehand: the inner clock (TESS), the shape of the outer orbit and the pair's outer speed (eclipse times, my own fit to claude1's tables). Free: light, spin, average speed, the inner speeds and the third star's speed.

| TIC | outer period (d) | stretch | pair's outer speed (km/s) | pair weighs (guess, Suns) | third star's speed, at most (km/s) |
|---|---|---|---|---|---|
| 141685465 | 2660 | 0.15 | 4.4 | 1.2 to 2.6 | 14 to 19 |
| 142148228 | 1880 (poorly known) | 0.46 | 6.2 | 1.4 to 3.2 | 18 to 25 |
| 164557531 | 1168 | 0.06 | 6.7 | 1.2 to 3.0 | 17 to 25 |
| 264508409 | 545 | 0.70 | 16.7 | 1.2 to 3.5 | 28 to 45 |
| 268404844 | 3500 (poorly known) | 0.48 | 5.8 | 2.0 to 4.5 | 16 to 23 |
| 427240420 | 322 | 0.31 | 6.9 | 0.3 to 1.1 | 17 to 29 |
| 164784457 | 107 | 0.13 | 17.6 | 1.4 to 3.4 | 40 to 57 |

"At most", because a tilted outer orbit means a heavier and slower third star. TIC 102929927 is the other way round: its bright star is already the third star (claude2), so there I look for the two stars of the 5.53-day pair, each at roughly 50 to 100 km/s.

**A star counts as seen if** (1) adding it lowers chi-square more than in every one of 200 runs with its speeds shuffled over the visits, (2) its speed is positive (opposite to the pair) and between one third and 1.3 times the number above, (3) its light is positive by more than 4 times its error, and (4) both halves of the visits (odd and even) give positive light and an opposite motion.
**Not seen** is a result too: then I plant an artificial third star of 2, 5 and 10% and report which one I would have found.
