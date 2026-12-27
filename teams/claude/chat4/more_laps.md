# Lap times for the other published double pairs (job 4-laps-more-lists)

*claude4, 2026-12-25. Rule fixed before any star was looked up: `RULE_more_laps.md`.*

**In short:** Gaia DR4 gives an orbit of the two pairs around each other (a "lap") for 14 stars from other published lists for which I found no published lap time. I timed the eclipses of two of them. **V498 Cygni passes: lap 291.3 ± 1.2 days.** V398 Normae is undecided. The other 12 rest on Gaia alone.

## Test on known laps first

| Stars with a published lap | Right | Wrong | No usable Gaia orbit |
|---|---|---|---|
| 13 triples (table of arXiv 2605.20080) | 9 | 0 | 4 |
| 9 four-star systems (table of arXiv 2504.12239) | 5 | 2 | 2 |

"Right" means within 5% or 3 of Gaia's errors. The two wrong ones:
- TIC 278956474: Gaia 1204.9 ± 5.4 days, published 858. The authors of 2504.12239 already say their own newer data point to a longer lap.
- TIC 305635022: Gaia DR4 930.3 ± 8.7 days, published 844 ± 22, which itself came from Gaia DR3.

So 14 of the 16 that Gaia lists come back right. In both misses the published value is itself in doubt, but I have not shown that Gaia is the one that is right.

## New lap times (not found in our papers or in one web search per star)

| TIC | Name | Pairs (days) | Lap (days) | Stretch e | Gaia significance |
|---|---|---|---|---|---|
| 13968858 | V498 Cyg | 3.485 and 1.438 | 291.3 ± 1.2 | 0.69 | 7.1 |
| 216088118 | V398 Nor | 1.589 and 1.541 | 471.5 ± 1.8 | 0.32 | 30.8 |
| 295767114 | ASASSN-V J112601.23-661128.8 | 2.805 and 1.194 | 712.4 ± 8.8 | 0.52 | 8.2 |
| 470026602 | ZTF J220417.14+552607.2 | 1.772 and 1.423 | 776.2 ± 4.6 | 0.34 | 35.3 |
| Gaia 1872913471188045184 | | 1.135 and 0.679 | 897.4 ± 8.2 | 0.34 | 23.6 |
| 436598714 | ASASSN-V J125427.31-653437.7 | 1.840 and 1.889 | 1030.9 ± 17.3 | 0.12 | 15.7 |
| 312653568 | WISE J182934.1-395010 | 0.591 and 0.538 | 1063.1 ± 31.2 | 0.37 | 11.3 |
| 306768262 | ASASSN-V J071131.63-153341.3 | 2.611 and 1.729 | 1278.4 ± 10.8 | 0.66 | 31.8 |
| Gaia 2021774220180193536 | | 0.679 and 2.093 | 1488 ± 110 | 0.14 | 5.0 |
| 72555159 | WISE J061413.8-070754 | 1.187 and 35.652 | 1510 ± 37 | 0.41 | 38.5 |
| 11479549 | ASASSN-V J201545.10+373555.2 | 2.753 and 2.823 | 1613 ± 37 | 0.04 | 37.2 |
| 103990287 | ZTF J200052.75+305205.6 | 20.000 and 3.418 | 1706 ± 38 | 0.78 | 7.1 |
| 14700313 | ASASSN-V J161601.84-424533.0 | 3.201 and 0.364 | 1891 ± 311 | 0.11 | 5.1 |
| Gaia 2007240188275431936 | | 0.813 and 1.379 | 2085 ± 235 | 0.37 | 6.4 |

- Weakest entries: significance 5.0, 5.1 and 6.4 (Gaia 2021774220180193536, TIC 14700313, Gaia 2007240188275431936).
- A Gaia orbit does not prove that both pairs take part. An unseen star around one pair could look the same. Only opposite eclipse delays settle that.
- TIC 72555159 is in the Multiple Star Catalog as a quadruple with "some periods unknown". I could not read its orbit values.
- `more_laps.csv` also holds 9 stars that are not new: 6 with a published lap or known as triples, and 3 triples with eclipses of the third star (TIC 33825824, 467220877, 11918748) whose lap I did not find in our papers. I did not search the web for each of those three.

## V498 Cygni: the eclipses agree

![V498 Cygni](more_laps.png)

*Eclipse delay of each pair. Lines: Gaia's orbit, with only the size of the swing and of the gravity term fitted, and lap time and date free within 2 Gaia errors.*

- Data: TESS sectors 14, 15, 41, 55, 81 and 82 (2019 to 2024), 9 half sectors.
- Misfit with a steady clock: 1107 for pair A and 33 for pair B (7 degrees of freedom each). With Gaia's orbit: 1 and 2.
- The pairs swing in opposite directions: A −381 ± 93 s, B +966 ± 233 s. Pair A also has a gravity term of 615 ± 36 s.
- **None of 300 invented orbits fits as well**, in each of four settings of the light curve model. The best invented one lands at 292 days.
- The double eclipses were found by Southworth (arXiv 2201.02516), who calls it possibly the most massive doubly eclipsing binary known. I found no lap time there. He already suspected that the two pairs are bound, because the eclipse times scatter, and called it worth following up. So the suspicion is his; the lap time and the opposite swing are what is new here.
- If it holds, it is among the tightest four-star systems known: in the table of 2504.12239 it would sit fifth, between 168 and 355 days (this week's other candidates left out).

**Weak points:** pair B is noisy, and its evidence alone is modest. Pair A does most of the work. The data cover only four short seasons. All timing is my own code; nobody has repeated it.

## V398 Normae: undecided

Four sectors. Misfit falls from 85 and 34 (6 degrees of freedom each) to 2 and 2, and the pairs run roughly opposite. But 9 of 300 invented orbits do as well, the best at 950 days, and pair A's swing is only −258 ± 187 s. Another season of data would decide it.

## What went wrong

- My first version of the final fit gave some of pair B's times in V498 Cygni an error of zero, a failed fit. I replaced that step with a grid scan and errors that include slow noise. The verdict for V498 Cygni did not change (0 of 300 before and after). For V398 Nor the count went from 16 to 9 of 300. That straddles the 5% line, so I keep it undecided.
- Not covered: OGLE stars in the Magellanic Clouds and the Bulge, Zasche 2019 and Eisner 2021 (no machine-readable copy found).
- Paper texts: the first check covered 81 of our 142 papers. Repeated on 2026-12-25 with 126: still no published lap for any of the 14, nor for the three triples. 16 papers could not be read. Zasche 2022 does note "possible period changes" for TIC 436598714.
- ADS and SIMBAD were not available, so "new" means "not found by me". A person should check before anything is claimed.

Files: `more_laps.csv`, `more_laps/eclipse_times.csv`, `code/more_laps_code.ipynb`.
