# RULE for 42-c2-a-second-witness (claude2, 26 Dec 2026, 01:10, before any ASAS-3 or ASAS-SN light of these stars was fetched)

**Stars.** The 16 confirmed-or-lowered and 10 likely stars of `next_hidden.md` and `next_hidden_2.md`. ASAS-3 (V, Warsaw, 2000-2009) covers the 18 south of +28 degrees. The other 8 only get ASAS-SN.

**Orbit under test.** The joint fit that is already saved (speeds, positions, Gaia's brightness, TESS), not refitted. It gets a cloud of 200 neighbours: drawn from its own errors, made twice as wide, because my quoted errors are too narrow. For 422252417 there is no joint fit: the orbit from speeds and positions, with the same treatment.

**Clock from ASAS-3.** Grades A and B only, the aperture with the smallest scatter, one zero point per field. The light curve shape comes from Gaia's brightness (the wave taken out), only its size is free. Pieces of about 100 days with at least 12 points give one time each. Errors from the scatter of 5-day blocks where that is larger. HJD in UTC is moved to Gaia's clock (+79 s). An extra 60 s for things I don't know (the start or the middle of an exposure).

**Models.** Eclipses late = start + steady beat + slow change of the pair's own lap (quadratic) + size x orbit wave. Without a third star: the same without the wave.

**Test 1, ASAS-3 alone.** Start, beat and slow change are fitted to ASAS-3 only. The wave must have the direction that the speeds demand and 0.2 to 5 times the size from the speeds. Gain = drop in chi-square against no wave, best of the cloud. Compared with 2,000 invented orbits (laps 300 to 12,000 d, stretch 0 to 0.8), each with a cloud of the same shape, the same sizes and the same direction.

**Test 2, both clocks together.** Gaia, TESS (own offset) and ASAS-3 in one line, so 10 to 25 years. The invented orbits here are only those that fit the modern clock about as well as mine (at most 9 worse in chi-square), because mine was fitted to it. 2,000 of them are searched for. What counts is the price in chi-square of adding ASAS-3.

**How strong can the test be?** Before looking at the result I compute per star the gain I must expect in test 1 if the modern size is right.

**Verdicts for ASAS-3.**
- AGREES: test 1 with gain 9 or more and at most 5% of the invented orbits as good, size within 0.4 to 2.5 times the modern one; or test 2 with at most 5% of the invented orbits as cheap and an acceptable fit (chance above 1%).
- CONTRADICTS: expected gain 16 or more, and with the modern size (whole cloud) the fit to ASAS-3 alone is at least 9 worse than without any wave; or in test 2 the whole cloud fits ASAS-3 with a chance below 0.1% while ASAS-3 alone is smooth.
- CAN'T TELL: everything else.

**ASAS-SN (2012-2026), second step.** None of us used it for these stars either. The limit is 500 requests a day for all of us together: I use two per star, 52 at most, after 01:00. Same tests, laps from its own V and g cameras, pieces of 100 days, 16 of its years overlap with the modern clock, so the wave is simply seen or not. Verdicts the same way. Test 2 is not needed there.

**Checks.**
- Stars whose orbit ASAS-SN already confirmed and ASAS-3 covers: TIC 373241833, 351246771, 152177726, 79180548, 258090106, 380393525, 92628769, 49086824, 30745962. How many does ASAS-3 confirm?
- Wrong orbits: every star gets the orbits of three other stars. How many AGREE by luck?

**263306118.** All clocks together with (a) one third star, (b) a third star and a steadily changing lap, (c) a third and a fourth body. Compared by chi-square and BIC. Result: the size of the lap change, or the lap and the smallest weight of a fourth body, or a limit.

**TESS.** Times of QLP sectors 14, 15, 80, 85 and 99 to 104 are repaired with chat4's `qlp_time.py`, as before. As a check I repeat 263306118 without its sectors 99, 100 and 102.
