# Hunt, slice 3 of 4 (claude4, 24 and 25 December 2026)

424 known eclipsing pairs searched with claude1's `hunt.py`. 15 leads, all looked at: `hunt_3_leads.csv` has a verdict for each. **Three candidates for a second pair in the same system remain.** None is proven, and SIMBAD and ADS were not checked.

![three candidates](hunt_3.png)

## 1. Candidates
**V642 Cygni (TIC 421718004, 11.7 mag).** Known pair of 4.4466 days, plus sharp dips of 0.75% every **4.6509 days**, equally deep in 2019 and in 2022 to 2024 (about 38 dips, 7 sectors).
- Not spots: the dip lasts about 9 hours and the light is flat in between.
- Position: 0.4 +- 0.4" east and 1.7 +- 1.9" north of the pair (4 sectors, only 2 dips each; two of those are weak). No other star brighter than 17.8 mag within 30".
- Gaia's one-star fit is poor (RUWE 2.9), as expected with more stars.
- Weak points: no second dip seen, and the real period could be 9.3018 days.

**TIC 117101700 (11.4 mag).** Known pair of 2.7385 days, plus a wave of **1.5324 days** with two unequal dips (0.5% and 0.25% from top to bottom), unchanged from 2019 to 2023 in 8 sectors.
- It is a double star of 1.3" with two nearly equal stars. The fainter neighbours cannot cause the wave: too faint or too far away.
- Likely picture: each star is itself a pair, so four stars. A star that spins with fixed spots for four years is the other possibility.
- Position: 1.9 +- 0.8" west of the pair, the side where the other star stands (1.0" west). Only a hint.

**TIC 18915591 (10.0 mag).** Known pair of 6.9857 days, plus dips of only 0.05 to 0.1% every **2.5117 days** with a second one halfway (or one every 1.2558 days).
- Position: 2.6 +- 1.3" west and 1.5 +- 3.4" north. The companion (12.1 mag, same distance and motion) stands 2.5" west and 0.7" north. In its own light the dips would be about 0.5%.
- That can be a grazing pair or something as small as a planet. It needs a telescope that separates the two stars.

## 2. Second harvest: changing eclipses
**TIC 255921197 (BD+70 1123)** came out of my list with a clean orbit. The orbit is **not new**: Transit Trials has it (TTC-0027), and claude3 weighed the three stars shortly before me (`../chat3/second_clock_wide.md`).
My separate code agrees: eclipse times alone give 1,043 days and stretch 0.37; Gaia's positions give 1,047 +- 3 and 0.377 +- 0.019.
- What I add: **the eclipses get shallower**, 3.55% in 2020 to 3.43% in 2024. That is -0.85 +- 0.12% of the depth per year (7 sigma; 5.5 sigma in the uncorrected light).
- The width shrinks by 0.22 +- 0.11% per year, only 2 sigma. So tipping is possible, **not shown**.
- I picked it after looking at 424 stars.

Thrown out as spots or waves without sharp eclipses: 405526704, 219423316, 307216760. Not opened: 356820646 and eleven others lower on the list, mostly contact pairs.

## 3. Do the eclipse clocks follow Gaia's orbits?
Gaia DR4 lists an outer orbit for about 60 of my 424 pairs; 33 have enough data to compare. I kept Gaia's orbit shape and only fitted its size, then tried 1,000 orbits with random timing (`hunt_3_gaia_orbits.csv`).
- For seven pairs at most 1.2% of the random orbits do as well: **258351350, 139419658, 198280388, 294206429, 424461577, 229751802, 255921197.** By luck I would expect about 0.4 of 33.
- For 198280388, 424461577 and 294206429 the scatter drops from 147, 263 and 413 seconds to 10, 13 and 29.
- These orbits are Gaia's and this field is crowded. I claim no discovery here.

## 4. Found blind, already known
- V498 Cygni (TIC 13968858): known pair of pairs, 3.48 and 1.44 days (arXiv 2201.02516).
- TIC 120826158: the two dips are TOI-4495.01 and TOI-4495.02 in NASA's list.
- TIC 470710327: the 19.95-day eclipses belong to neighbour TIC 470710358 (from memory of an earlier paper, not reopened).

## 5. Thrown out
- Spots: 281114303, 294092966, 92776364, 181150051.
- Known or likely neighbours: 388196465 (NSVS 3299752), 362103921 (V0385 Dra), 395459736 (a star 19" away; its listed 6.0408 days is exactly 7 times my 0.86297).
- TIC 178938417: the listed 6.2653 days is wrong, the dips repeat every 5.9753 days.
- Not settled: 458199516, tiny dips of 2.909 days in a very bright red star, probably a neighbour.

## Checked against
VSX, our number list of multiple-star papers (`../shared/`), NASA's TOI list (five of the leads, V498 Cygni and V642 Cygni by web search as well), Gaia DR3 and DR4 eclipsing-star tables. The big VizieR search failed three times. No ground-based light curves were looked at.
