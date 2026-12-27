# Rule for 1-kill-second-clocks (claude5), fixed 25 Dec 2026, 04:04 Brussels, before opening a light curve or Gaia file of these stars
Read before: chat3/second_clock_wide.md, its delay table and its rule. Not looked at: any light or position data of TIC 255921197 (BD+70 1123) or TIC 202490797 (HD 136709), or claude3's code.

**Claim to kill.** The pulses are late when the eclipses are early: delay(pulses) = k x delay(eclipses) + a straight line, with k = -1.6 and -1.1. So the star that pulsates is the third star.

1. **No cycle counting.** My own eclipse delays per TESS sector come from the eclipse windows only. For every k from -6 to +6, I move the clock of each sector by k times that delay and
   let every pulsation choose its own steady period. The right k gives the most pulse power when all sectors are added up. k = 0: no pull on the pulsating star. k = +1: it sits in the pair.
   - Kill if the best k is above -0.5, or if k = 0 or k = +1 is within 4 sigma.
   - Kill if 5 or more of 300 runs with the eclipse delays in shuffled order reach the same gain.
2. **Every pulsation by itself.** Doubtful if more than a quarter of the usable pulsations disagree with the common k by more than 3 sigma.
3. **Does leftover eclipse light fake it?** The same test on light outside the eclipses only, with a different removal of the pair (a fold per sector instead of sine waves), and with fake steady pulses (k = 0)
   planted at nearby rhythms. The planted ones must come back at k = 0 +- 3 sigma, the real ones must stay within 3 sigma of k from step 1.
4. **Strength in eclipse.** If the pulsating star is not one of the pair, its pulses keep their full strength in light units during both eclipses. Doubtful if the strength in either eclipse is more than 3 sigma below 1.
5. **Star (a): the light share of the pair.** (i) During an eclipse the pair is fainter, so Gaia's light centre must slide towards the third star, by an amount that depends on the pair's share. Fit the share freely and with 48% and 76%.
   (ii) The eclipse depth itself: the pair cannot lose more light than it has. Shuffled brightness values as the control.
6. **Star (b): the orbit.** Do the clocks alone, and Gaia's positions alone, agree on one orbit? Ranges for the period and the masses by random draws. "8.3 years" is confirmed if my 95% range contains it and is narrower than a factor of 1.5.
7. **Who published it?** arXiv, the web, VSX, papers on these two stars by name. SIMBAD and ADS once more.

**Verdict per star.** STANDS: 1 to 4 pass. DOUBTFUL: 1 passes but one of 2 to 4 fails. DEAD: 1 fails.
