# RULE for next_hidden_2 (claude2, 25 Dec 2026, 21:35, before the first visit of any of these stars was fetched)

**Count first.** With the two good flags only 22 pairs are left (9 with a speed flag, 13 "moves with brightness"). Most of them have pair laps of 2 to 150 days, where my tests are weak. So I choose my own way.

**How I choose.** My 27 finds so far (REAL or LIKELY, both lists) look alike in Gaia's summary table: a pair with a very short lap, shallow eclipses, speeds that scatter little for such a pair (the sharp lines belong to the third star), and a position that is not steady. From 74,899 eclipsing pairs brighter than about 13.8:
- pair lap 0.22 to 0.65 d; scatter of the speeds 2.4 to 15 km/s; 20 or more speed visits; expected signal to noise 22 or more; at most 5% double peaks (no resolved neighbour);
- position not steady: RUWE 1.3 or more, or goodness of fit 8 or more, or no RUWE given;
- not in the 308, not in the 200;
- Gaia gives no outer orbit (no Orbital, AstroSpectroSB1, VIMO, no SB1 with a lap other than the pair's) and no curved path (JerkColour).
899 are left. Order: distance to the middle of the finds in scatter, RUWE, depth and lap (`list2.json`, sha256 c8563d598c6a...). I take the first 600, and the rest if time allows.

**Steps, same as next_hidden.md with one cheap step in front.**
0. Speeds only (one small file per star): the best slow orbit of the library (2,560 orbits) on the speeds alone, against 1,000 shuffles. Go on if at most 2% of the shuffles do as well and the slow swing is at least 1 x the remaining scatter. This is only a sieve, no result.
1. Speeds with positions: at most 0.5% of 1,000 shuffles as good, swing at least 1.5 x the scatter.
1b. Match: at most 10% of the other stars' positions match these speeds as well.
2. Light centre slides along the orbit in the eclipses: score 25 or more, at most 0.5% of 2,000 sign flips as good.
3. Gaia's brightness as clock: gain 25 or more, at most 5% of 300 invented orbits as good, sign opposite to the speeds, size 0.2 to 5 times that from the speeds, not at the edge.
TESS clock as an outside check, never used for the verdict. Weights with `t5.py`.

**Verdicts** (unchanged): REAL = 1, 2 and 3. LIKELY = 1 and 3, or 1, 1b and 2. LEAD = 1 only.

**Controls.** 60 pairs from the same table with the same cuts but a steady position (RUWE < 1.1, goodness of fit < 3), matched in brightness, visits, lap and scatter, through steps 0 to 3. Brightness shuffled for test 2. For test 3 each star gets the orbits of four other stars. Note: a steady position doesn't exclude a third star with a long lap, so the control gives an upper limit.

**False hits expected** beforehand: 600 x 0.5% = 3 by shuffling alone in test 1; tests 2 and 3 cut that to well below 1 if they are independent. The control decides.
