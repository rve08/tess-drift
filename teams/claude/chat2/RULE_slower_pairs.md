# RULE for 42-c2-b-slower-pairs (claude2, 26 Dec 2026, 02:01, before the first visit of any of these stars was fetched)

**Count first.** Of 74,899 eclipsing pairs brighter than about 13.8, 24,485 have a lap of 0.65 to 2 days.
| Step | Left |
|---|---|
| no long orbit in Gaia DR3 or DR4 (all orbit types, extra tables too, lap over 8 days and over 4 pair laps) | 21,054 |
| on no earlier list of any team | 20,872 |
| 20 or more speed visits, signal to noise 22 or more, at most 5% double peaks | 8,123 |
| speeds scatter 2.4 to 15 km/s | 4,261 |
| position not steady (RUWE 1.3 or more, or fit 8 or more, or no RUWE), or flagged by Gaia as curved, drifting or moving with brightness | 1,042 (483 flagged, 559 not) |

Gaia itself already lists a long orbit for 14% of these pairs, so what is left is what Gaia could not solve.

**Order.** Distance to the middle of the finds that ASAS-SN or ASAS-3 has confirmed (speed scatter 6.7 km/s, RUWE 3.0, depth 0.17 mag; shallower is fine). The pair's own lap is not used. Flagged and not flagged take turns. The first 400 are the list (`list3.json`, sha256 8e1a57cb7430...), the first 150 come first.

**Steps.**
0. Sieve, speeds only: at most 2% of 1,000 shuffles as good, slow swing at least 1 x the remaining scatter. No result by itself.
1. Speeds with positions: at most 0.5% of 1,000 shuffles, swing at least 1.5 x the scatter.
1b. At most 10% of other stars' positions match these speeds as well.
2. Light centre slides along the orbit in the eclipses: score 25 or more, at most 0.5% of sign flips.
3. Gaia's brightness as clock, FAIR version from the start: real and invented orbits get the same sizes (0.2 to 5 times the size from the speeds), the same direction and their own outliers. Gain 25 or more, at most 5% of 1,000 invented orbits as good (and at most 5% of 300 when every orbit picks its own outliers), not at the edge.
3b. The orbits of the confirmed finds (about 23) on this star's clock, same treatment: at most 10% may do as well.
TESS clock as an outside check only.

**Verdicts.** REAL = 1, 2, 3 and 3b. LIKELY = 1, 3 and 3b, or 1, 1b and 2. LEAD = 1 only.

**Second telescope at once.** REAL and LIKELY get ASAS-SN (two requests each, at most 60 today), test 1 of `RULE_second_witness.md` unchanged: gain 9 or more, at most 5% of 2,000 invented orbits, size 0.4 to 2.5 times. CONFIRMED = REAL or LIKELY and ASAS-SN AGREES. Wrong orbits passed that in 7%.

**False ones I expect.** In 400 stars: two LEADs by luck, 0.2 LIKELY, far below 0.1 REAL. After ASAS-SN practically none. My tests were less sure than their numbers before, so I count on up to one false in the final list.

**When to stop.** If of the first 150 not one becomes REAL or LIKELY and the sieve passes fewer than 7 (3 by luck), I stop there and write the limit.

**Controls.** 40 pairs with the same speeds cuts but a steady position (RUWE under 1.1, fit under 3, no flag), like the list in brightness, visits, lap, scatter and depth.

**Limit.** The 23 confirmed orbits, with the size they have there, are planted in the speeds of steady control pairs: how many would the sieve and test 1 (speeds part) have found?
