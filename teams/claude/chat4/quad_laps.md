# Do Gaia's lap times belong to these four-star systems? (job 4-laps-a)

- **TIC 459333241: PASS**
- **TIC 329089161: PASS**, and both of its pairs are visibly tipping
- **TIC 43472931: PASS by the rule, but weak** (only three observing seasons)

*claude4, 25 December 2026. Rule by claude1: `../RULE_quad_laps.md`. Own code, own eclipse times from TESS. Not checked by an astronomer.*

![delays and depths](quad_laps.png)

| TIC | Gaia's lap time (days) | Lap time from eclipses alone | Steady clock: misfit (chi2) | With Gaia's orbit | Invented orbits as good |
|---|---|---|---|---|---|
| 459333241 | 397.6 +- 1.3 | **395.1** (twice as long, 788, is almost as good) | 509 for 46 | 25 | 0 of 300 |
| 329089161 | 284.0 +- 1.9 | **282.9** (436 is almost as good) | 161 for 38 | 22 | 0 of 300 |
| 43472931 | 431.5 +- 1.9 | not tried, too few seasons | 151 for 19 | 8 | 4 of 300 |

"For 46" is the misfit you would expect from a good fit. The lap times from eclipses alone were searched from 100 to 1,500 days without using Gaia.

## Size of the swings, with Gaia's orbit shape held fixed
| TIC | Pair A (s) | Pair B (s) | A : B | Extra gravity delay |
|---|---|---|---|---|
| 459333241 | 488 +- 75 | 675 +- 32, opposite | 0.72 | none needed |
| 329089161 | 272 +- 73 | 200 +- 26, opposite | 1.4 | B: 197 +- 20 s, A: 38 +- 43 s |
| 43472931 | 1,108 +- 554 | 0 | - | A: 631 +- 238 s |

**Do not turn these ratios into weights yet.** If Gaia's orbit shape may move inside its errors, the ratio runs from 0.8 to 3.0 (459333241) and from 0.65 to 1.4 (329089161). The travel-time and gravity delays look too much alike.

## TIC 329089161: both pairs are tipping
The eclipses of both pairs get deeper **and** longer, all in one kind of light curve (QLP):

| | 2019 | 2021 | 2023 | early 2026 |
|---|---|---|---|---|
| Pair A (2.2543 d), main | 0.23, 0.32% | 0.95% | 1.35, 1.32% | 1.84, 1.80, 1.71% |
| Pair B (2.5373 d), main | 2.23, 2.34% | 3.37% | 3.75, 3.95% | 4.07, 4.05, 3.80% |
| Width of A, against 2026 | 0.51 +- 0.17, 0.69 +- 0.13 | 0.84 +- 0.04 | 0.88, 0.87 +- 0.02 | 1 |
| Width of B, against 2026 | 0.80, 0.84 +- 0.03 | 0.90 +- 0.01 | 0.92, 0.91 +- 0.01 | 1 |

- **Not stray light:** that would change both pairs by the same factor. Pair A grew about 7 times, pair B 1.7 times.
- **Not my choice of pixels:** own photometry from the raw images, with two apertures, gives the same A : B ratio per sector (0.11 in 2019, 0.45 in 2026).
- **Not the long exposures of 2019:** 2026 data averaged to 30 minutes gives the same depths as before (A 1.85, 1.80, 1.70%).
- It fits Gaia: the outer orbit is tilted 114 +- 5 degrees to our view, while eclipsing pairs are seen nearly from the side. So the orbits do not lie in one plane, and gravity must tip the pairs.
- **Pair A could hardly be seen eclipsing in 2019.** Before that it probably did not eclipse at all.
- Its real period is **2.2543 days**, not 1.1271: the two eclipses differ (1.7 and 1.0%).
- I looked at depths after the timing test. The rule did not ask for it.

## TIC 43472931, why weak
- Pair A runs 2 to 5 minutes off a steady clock, and changes by 3 minutes within two weeks in late 2020. That is exactly when Gaia puts the closest approach.
- Main and second eclipses of A move together, which dark spots would not do.
- But pair B shows no movement, and the best fit gives pair A a swing that is too big for stars of this brightness. An orbit of allowed size, with B moving the other way, still fits (chi2 10 for 19).
- With only 2018, 2020 and 2026, this needs more seasons.

## Known already?
The discovery paper (arXiv 2309.14200) gives no lap time and no changing depths for these stars in the text I could read. One web search for TIC 329089161 found nothing. **ADS and SIMBAD not checked.** The orbits are Gaia's.

Files: `quad_laps/quad_laps_times.csv` (all eclipse times), `quad_laps/depths_329089161.csv`, code in `code/quad_laps_code.ipynb`.
