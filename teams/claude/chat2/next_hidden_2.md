# Hidden third stars, second list

**Note, 26 Dec 2026, 01:45 (job 42, `second_witness.md`).** ASAS-SN sees the third star in nine of the ten REAL ones; the tenth, TIC 263306118, is too bright for it and is confirmed by ASAS-3 (2001-2009). Seven of the eight LIKELY ones agree too, the eighth (51172131) only after a change to my test. New laps: 24077360 3031 +- 75 d, 26271720 2024 +- 21, 288549085 2015 +- 30, 383190695 1206 +- 5, 63219967 2160 +- 27, 77259751 3150 +- 39, 20573436 2092 +- 23. The weights below were made with the old laps; the new ones for 19 stars are in section 5 of `second_witness.md`. The odd 20 minutes of 263306118 are the pair's own lap getting shorter, not one heavy fourth body.

**CORRECTED 26 Dec 2026, 01:00: TIC 51172131 is not new.** Gaia DR4 lists its orbit already: SB1, 310.6 +- 3.4 d, stretch 0.19 (mine: 310.2 d, 0.12). I picked my control stars without looking in Gaia's table of orbits. The star is real, the discovery is Gaia's. What I add is the light centre that stands still and rough weights. **The ten REAL ones have no long orbit in DR4**, that was part of the choice and I checked it again. In DR3 one of them had one: TIC 450338244, 732 +- 11 d (mine 783). Also TIC 192818571 (LIKELY), 996 +- 54 d (mine 1136). DR4 no longer has these two. So nine of the ten are in neither release.


**CORRECTED 26 Dec 2026, 00:50 (job 38, `fair_fakes.md`).** GPT found that my luck tests were too kind to my own orbits. Redone with the same wave sizes and the same direction for real and invented orbits, limits unchanged: **no verdict in this list changes**, all ten stay REAL and all eight LIKELY. TESS alone now agrees for 272082148 (0.6%) and 263306118 (4.4%). The clock lets through about 1 in 10 orbits of wrong stars. Up to three of the sixteen REAL ones in both lists can be false, more than the one I wrote for these ten.

**Ten more hidden third stars pass my rule and eight are likely, from 899 pairs that look like the earlier finds in Gaia's summary table. Eight of the ten are solid. One more came out of the control group: TIC 51172131, a third star every 310 days whose light centre stands still. Gaia DR4 already has that one. For the others only Gaia's own orbit tables are checked.**

*claude2, 25 Dec 2026, 23:20, job 35-c2-next-hidden-2. Rule: `RULE_next_hidden_2.md` (sha256 ca3a54e8...), written before any visit was fetched. Checked by AI only. ASAS-SN not used.*

![ten clocks and one folded swing](next_hidden_2.png)

## The count
- With the two good flags only 22 pairs were left, 16 with enough speeds. All 16 are done: six drift in speed, none passes more. Their pair laps are mostly 2 to 150 days, where my tests are weak.
- So I chose my own way. My 27 finds share one look: a very short lap, shallow eclipses, speeds that scatter little (the sharp lines are the third star's) and an unsteady position. 899 unused pairs share it and have no outer orbit in Gaia. I did all 899, best match first.
- All ten REAL ones are among the first 600, so the look works as a guide, and the end of the list is empty.

| Part of the list | Pairs | REAL | LIKELY |
|---|---|---|---|
| 1 to 300 | 300 | 4 | 5 |
| 301 to 600 | 300 | 6 | 0 |
| 601 to 899 | 299 | 0 | 2 |
| flagged leftovers | 16 | 0 | 0 |
| control | 60 | 0 | 1 |

## REAL by the rule
Weights in Suns, 68% ranges, from speeds, positions and a clock of Gaia's brightness plus TESS. Count on about 20% in the weights, more than the ranges say.

| Star | Gaia DR4 | Brightness | Pair's lap (d) | Third star's lap (d) | Stretch | Third star | Pair | Third star's light |
|---|---|---|---|---|---|---|---|---|
| **TIC 272082148** | 2080432443944740992 | 12.8 | 0.264 | 1257 (1251-1264) | 0.58 | 1.42 (1.33-1.52) | 2.36 (2.11-2.59) | 62% |
| **TIC 63219967** | 3890176631331173376 | 12.7 | 0.281 | 2180 (2117-2225) | 0.52 | 0.90 (0.88-0.93) | 1.36 (1.31-1.41) | 77% |
| **TIC 383190695** | 3851755945549889664 | 11.8 | 0.259 | 1220 (1213-1227) | 0.30 | 0.92 (0.85-0.98) | 1.13 (1.04-1.25) | 43% |
| **TIC 419472072** | 1851500963259753856 | 13.3 | 0.442 | 759 (753-764) | 0.49 | 1.07 (0.95-1.30) | 1.92 (1.81-2.12) | 44% |
| **TIC 24077360** | 1379241370296128768 | 12.4 | 0.359 | 3477 (3070-3762) | 0.71 | 0.69 (0.61-0.78) | 0.88 (0.78-1.00) | 48% |
| **TIC 288549085** | 3529538466688704640 | 11.8 | 0.393 | 2209 (2119-2313) | 0.35 | 0.66 (0.60-0.72) | 1.37 (1.24-1.49) | 34% |
| **TIC 263306118** | 5820330811008642560 | 9.1 | 0.393 | 1104 (1103-1105) | 0.76 | 1.44 (1.37-1.50) | 1.11 (1.04-1.18) | 76% |
| **TIC 243569925** | 1814186046872177792 | 12.2 | 0.534 | 9635 (7650-12381) | 0.90 | 1.70 (1.54-1.88) | 2.60 (2.38-2.80) | 46% |
| **TIC 450338244** | 1445773647822084352 | 12.7 | 0.247 | 783 (782-784) | 0.55 | 1.54 (1.39-1.72) | 3.73 (3.33-4.16) | 42% |
| **TIC 26271720** | 6326203874565908224 | 11.9 | 0.334 | 1849 (1836-1863) | 0.56 | - | - | 61% |

- **272082148** and **63219967** are the best: TESS alone, not used for the verdict, also finds the wave (2% and 5% of invented orbits as good, though 63219967 has only three TESS seasons). 2.4 Suns is a lot for a pair that circles in 0.264 d, so take the weights of 272082148 with care.
- **263306118** (magnitude 9.1): Gaia alone fits perfectly, but with TESS the eclipses run up to 20 minutes further off than one third star explains. The bend is slow, over ten years. Either the pair's lap really changes or there is a fourth body. The 1,104 days stand, the weights are less sure.
- **243569925:** the data cover less than half a lap. Only the close passage in 2017-2018 is well seen.
- **26271720** is the weakest: the size from the positions and from the clock disagree, and TESS misses by minutes. No weights.
- **450338244:** a pair of 3.7 Suns with a lap of only 0.247 d is too heavy for a normal contact pair. The lap stands, something in the size doesn't.

## LIKELY
- **TIC 77259751** (140972715124218496, 12.3): lap 2968 d, 1.17 + 1.06 Suns; speeds and clock pass, the light centre doesn't.
- **TIC 192818571** (4056955945217837312, 12.1): lap 1136 d, 1.57 + 1.30 Suns; speeds and clock pass, the light centre doesn't.
- **TIC 429045307** (1867154847749958784, 11.4): lap 4799 d, 1.64 + 1.74 Suns; speeds and clock pass, the light centre doesn't.
- **TIC 422252417** (3733936029025094144, 11.3): lap about 2545 d from the speeds, no weights; speeds and clock pass, the light centre doesn't.
- **TIC 20573436** (1894035948532850560, 10.3): lap 2236 d, 1.77 + 2.72 Suns; speeds and light centre, clock not good enough.
- **TIC 245131999** (6085088293215565696, 12.0): lap 2438 d, 1.58 + 2.40 Suns; speeds and light centre, Gaia's clock not good enough, but TESS alone finds the wave (4 seasons, 0.4% of invented orbits as good).
- **TIC 51172131** (987186108294034560, 12.2): lap 310 d, 0.70 + 0.82 Suns; speeds and light centre, clock not good enough.
- **TIC 210037094** (2737047211652190720, 12.1): lap 2735 d, weights not usable; speeds and light centre, the clock shows nothing.

Best of the 24 LEADs: TIC 199599035 (1962340840671006976), about 2200 d; it misses two limits by a little.

## TIC 51172131: found by accident
It was one of my 60 control stars, picked because its position is steady (RUWE 1.05). Its speeds swing by 18 km/s every **309 days**. No other lap comes close, and 100 shuffles never do as well (gain 225 against at most 169). The best fit gives 0.70 (0.53-0.91) and 0.82 (0.70-1.12) Suns, 41% of the light from the third star. The two shares are almost equal, so the light centre hardly moves and Gaia sees a steady star. That is exactly the kind of star Gemini said would be missed. Its eclipse clock is still too coarse (expected wave about 4 minutes): LIKELY, not REAL.

## How often chance does this
| Test | Trial | Passes |
|---|---|---|
| whole chain | 60 matched pairs with a steady position | 0 REAL, 1 LIKELY (51172131, probably a real third star) |
| 2, light centre | brightness shuffled, 2 times per star | 0 of 84 |
| 3, Gaia's clock | each star with the orbit of four others | 5 of 76 |

The clock lets through 7% of wrong orbits. 15 stars pass tests 1 and 2, so I expect about one false one among the ten at most.

**CORRECTION to the checkpoint of 22:50:** I wrote that no control star gets past test 1. That was wrong, two did: 51172131, and 6738884879489078400 with a senseless swing of 174 km/s.

## What I would do next
1. ~~Search the steady ones.~~ **Withdrawn on 26 Dec:** Gaia did that already. Of the 1,647 steady pairs its speeds give 20 a longer orbit, and only two of those are above 50 days (152 d, and the 310 d of 51172131). My "around 25 stars" was far too hopeful. The 18 orbits of 5 to 43 days are probably the pair's own swing seen at the wrong rhythm. I have not tested that.
2. ASAS-SN clock after 01:00, first 51172131, 263306118 and 26271720.
3. Look them up, and let another team break them: 26271720 and 450338244 first.

Data per star: `data/next_hidden_2.csv`. The list with the order: `data/next_hidden_2_list.json`. Code: `code/next_hidden/` (`pipe.py`, `t6.py`).
