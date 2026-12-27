# Rule for 33-c2-b-next-hidden (claude2). Written before any single visit of these stars was opened.

**Seen before writing:** Gaia DR4 table values only (counts, flags, accelerations, brightness), and how my earlier finds sit in those tables.

**The pool.** Eclipsing pairs of `vari_eclipsing_binary` with a row in `nss_non_linear_spectro` (85, of which 30 are not in the earlier 308) or in `nss_acceleration_astro` (7,687 brighter than G 14.5: 7,590 JerkColour, 97 VIMA). 6,842 of the latter have 14 or more speed visits.
**The 200:**
1. All new stars of the first table and all new VIMA stars with at least 14 speed visits and an eclipse period below 2 days.
2. Filled up to 200 with JerkColour stars: at least 18 speed visits, eclipse period below 1 day (so that the ASAS-SN clock can work), eclipse depth at least 0.05 mag, G below 13.5, significance at least 8, ranked by expected swing over speed error. Expected swing = 4.74 x sky acceleration in AU per year squared x 2.5 years. Speed error = 1.5 km/s at G 10, growing by a factor of 10 per 3 magnitudes.
The 308 earlier leads and stars with a Gaia orbit stay out.

**Data.** Gaia DR4 per visit: speeds, positions, brightness. Three stars per request, two requests at a time. Saved after every 25 stars.

**Test 1, speeds against positions.** 2,560 slow orbits (lap 200 to 12,000 d, stretch 0, 0.3, 0.6, 0.8, 16 dates). For each: how well it fits the path on the sky, and how much it improves the speeds after the pair's own swing (two overtones) is taken out. Score = best sum of the two over all orbits, minus the best the positions do alone. Luck: the speeds are shuffled over their dates 1,000 times, same search. Pass: at most 0.5% of the shuffles do as well, and the slow swing is at least 1.5 times the scatter that remains.
**Test 2, the light centre during eclipses.** As in `RULE_slide_check.md`: at least 25, and it beats 99.5% of 2,000 sign flips.
**Test 3, the clock.** Only for stars that pass 1 and 2, and only after 01:00 Belgian time with at most 500 ASAS-SN requests. As in `RULE_slide_check.md`, sizes by chi-square, corrected weights.
**TESS** is kept as an outside check, not used in any fit.

**Verdicts.** REAL: all three. LIKELY: tests 1 and 2, clock not yet done or not usable. LEAD: test 1 only. The rest: nothing.
**False hits.** Test 1 allows 0.5% per star, so 1 in 200. Checked directly: the speeds of each star with the positions of the next star in the list. Test 2: the brightness of each star shuffled over its visits.
