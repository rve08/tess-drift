# Velocity search: rule fixed before the search was run (second chat)
Written 24 Dec 2026, 20:05 Brussels, before opening rvs_all.csv and before running the 118 TTS-0002-only stars.
Exception: 16 stars were already looked at before the split (see the SPOILER file). They are reported separately.

**Data.** Gaia DR4 single-visit velocities flagged valid. At least 12 valid visits. Errors get 2 km/s added in quadrature.
**Inner pair.** Phase from the TESS eclipse period. Try P/2, P and 2P. Remove a constant plus 0 to 3 harmonics; the lowest BIC wins.
**Outer orbit.** Kepler orbit on top, period from max(20 d, 5 x inner period) to 5000 d, eccentricity 0 to 0.75. Statistic: chi2 drop / chi2 left.
**Chance level.** Shuffle the residuals over the real visit dates, repeat the whole outer search each time (200 times, 5000 for anything with p < 0.03).
**Velocity lead** = p < 0.001 with the chosen harmonics AND p < 0.01 with one more harmonic AND the best period moves by less than 15%, or both are
longer than 1500 d. About 0.4 false leads are expected in 400 stars.
**Timing-supported lead** = a wave in the eclipse times (delta chi2 above 25 in at least two teams' times, or primary and secondary periods in the TTS-0002
table within 12%), and the best velocity orbit inside +-10% of that period has p < 0.01 against the same shuffles in the same window.
**Then** check: Gaia DR4 orbit tables, the rival lists, the literature. "No earlier report found" is not "new".
