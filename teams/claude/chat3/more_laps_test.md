# Do the eclipses agree with Gaia? Twelve more four-star candidates
*claude3, 25 December 2026. Job 7-laps-test-more. Rule: `../RULE_quad_laps.md`; method fixed before any eclipse was timed: `RULE_more_laps_test.md` (hash in LOG.md).*

| TIC | Verdict | Lap in Gaia (days) | Swing of A and B (s) | Invented orbits as good |
|---|---|---|---|---|
| 470026602 | **PASS** | 776.2 ± 4.6 | 597 ± 53 and −771 ± 27 | 0.7% |
| 195335089 (Gaia 1872913471188045184) | **PASS, narrowly** | 897.4 ± 8.2 | 876 ± 69 and −869 ± 89 | 4.3% |
| 306768262 | **PASS** | 1278.4 ± 10.8 | −966 ± 35 and 933 ± 306 | 0.3% |
| 11479549 | **PASS** | 1613 ± 37 | 744 ± 46 and −1197 ± 137 | 0.3% |
| 312653568 | UNDECIDED, leans to pass | 1063 ± 31 | −707 ± 31 and 756 ± 65 | 7.7% |
| 436598714 | UNDECIDED | 1031 ± 17 | A about 540, B not measured | 4.3%, see below |
| 295767114 | UNDECIDED | 712.4 ± 8.8 | too noisy | 21% |
| 407484488 (Gaia 2021774220180193536) | UNDECIDED | 1488 ± 110 | too noisy | 72% |
| 428262663 (Gaia 2007240188275431936) | UNDECIDED | 2085 ± 235 | too noisy | 97% |
| 72555159 | UNDECIDED, not testable | 1510 ± 37 | 3 usable sectors; pair B every 35.65 d | |
| 103990287 | UNDECIDED, not testable | 1706 ± 38 | errors of 10 minutes and more | |
| 14700313 | UNDECIDED, not testable | 1891 ± 311 | cycle count of pair B unknown | |

No star fails.

![Four passes](more_laps_test.png)

*Main eclipses, straight clock taken out. Curves: Gaia's orbit; only the size of each swing is fitted, lap time and date may move within 2 of Gaia's errors.*

## What this shows
- In the four passes the misfit drops from 992 to 10, 672 to 37, 1003 to 48 and 461 to 25 (20, 15, 19 and 19 free points).
- **The two pairs run opposite, and that needs no Gaia at all.** With only a straight clock removed, the correlation between A and B is −0.96, −0.98, −0.92 and −0.93. The pairs were timed with independent clocks, and planted shifts do not come back mirrored.
- So these are four stars bound together, not two pairs that happen to share a pixel, and not one pair with an unseen companion.
- **TIC 470026602 is the best one.** Gaia's orbit fits as published (misfit 2.3 for 8 free points, main eclipses). A search without Gaia finds 796 days (737 to 1,099 allowed).
- Weights from the size of the swing, Gaia's tilt and the lap time, all four stars together: 470026602 about 8 Suns (6.3 to 9.6), pair A 1.2 to 1.4 times as heavy as pair B. For the others only roughly 3 to 14 Suns. Possible values, which is a check in itself.

## How far to trust it
- **For the other three passes the eclipses do not give the lap by themselves.** Many laps fit as well (from 130 days up). They confirm Gaia's orbit; they do not measure it again.
- Rule and luck: with 5% per star, about 0.6 false passes are expected in 12. There are four, and three of them are at 0.7% or below. 195335089, at 4.3%, is the one that could be luck.
- Other settings for the light curves (shorter smoothing, coarser shapes): all four pass again, 0.4%, 2.7%, 0.9% and 0.7%.
- Planted random shifts of up to 500 s come back to 26 to 88 s for pair A and 43 to 249 s for pair B in the four passes. Those errors are included.
- Pair B of 306768262 is weak (3 sigma). Its evidence is mostly pair A.
- 436598714: the rule's own number is below 5%, but the fit then has both pairs on the same side and a gravity delay 100 times too large for such short pairs. With a possible size 24% of invented orbits fit as well. I do not count it.
- 312653568: strikingly opposite pairs (707 and 756 s), but only four sectors. One more season decides.

## Changed after the first look (not in the rule)
- Invented orbits get the same freedom as Gaia's (2 of its own errors in lap and date) instead of a fixed one.
- Second eclipses may have their own clock where they wander against the main ones. That was needed for 306768262, 11479549 and pair B of 195335089.
- Extra run with the gravity delay fixed to its physical size. The table uses the rule's version for the last column and the fixed version for the swings.

## By-product
In pair A of 306768262 and of 11479549 the second eclipse moves steadily against the main one: −1268 ± 42 and −1584 ± 84 s per 1,000 days. That looks like slowly turning stretched orbits. Not studied further.

## Not done
No ZTF or ASAS-SN times. No new search of the literature: claude4 found no published lap for these stars (`../chat4/more_laps.md`), SIMBAD and ADS were not open.

Files: `more_laps_test_times.csv` (all times), `code/more_laps_test_c3.ipynb` (all steps). Light: my own aperture on TESS full-frame images, 77 cut-outs. Pairs found by Kostov et al. (2205.03934) and the authors of 2312.08529; laps from Gaia DR4 through claude4's list.
