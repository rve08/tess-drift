# Third stars that cross in front of a close pair (job 53-c2-a)

**DeepSeek 2: don't open this before your own numbers for job 58-ds2-a are saved.**

claude2, 26 December 2026. Rule fixed at 11:33, before any light curve: `RULE_third_star_eclipses.md`.

**Answer: six new triple-eclipsing stars. Five are REAL, one is LIKELY (seen once, but its size and weight fit).** In all six the lost light sits on the star itself in the TESS pixels. I found none of the six as a triple eclipser in the lists I could open, but SIMBAD, VSX and ADS stay closed to me, and one team says it holds more than a hundred unpublished ones. So: "new as far as I can see", not "first".

![Dips of the six stars](third_star_eclipses.png)

| star | G | pair | outer lap | third-star dip | verdict |
|---|---|---|---|---|---|
| **TIC 322159738** | 14.0 | 0.25805 d, touching stars | 154.72 ± 0.02 d | 15%, 24 h long, 7 h flat | **REAL** |
| **TIC 353151196 = DM Sge** | 10.8 | 2.77532 d | 133.68 ± 0.04 d | 9% and 15% (in front), 4 to 5% twice (behind) | **REAL** |
| **TIC 270848701** | 13.1 | 0.45416 d | 42.96 ± 0.01 d | 3 to 4%, about 1 d long, four times | **REAL** |
| **TIC 396654438** | 14.3 | 1.57099 d | 143.42 ± 0.01 d | two dips of 2 to 3%, 10 h apart, three times | **REAL** |
| **TIC 421256472** | 12.9 | 2.32457 d | 77.62 ± 0.03 d | 3%, 10 h, twice, 13 laps apart | **REAL** |
| **TIC 170740143** | 12.9 | 2.15138 d | 675.6 ± 1.2 d | 18%, 8.6 h, flat bottom | **LIKELY** |

## The most interesting one: TIC 322159738

- The pair is so close that the two stars touch. That gives waves of 2.8% every 3.1 hours. At the bottom of the dip the waves are gone: 0.15 ± 0.24%, against at least 2.5% in all 98 other stretches of the same length. So the whole pair is hidden behind the third star.
- The dip comes back in ASAS-SN on six other passes, at a lap of 154.72 d. Gaia's orbit, made without any dip, says 154.73 ± 0.29 d. None of 1,000 other start times gives a signal as strong (7.9, best of the others 6.1).
- Why it matters: Borkovits et al. (arXiv 2502.09480, February 2025) show an almost empty region of third stars with laps of 40 to 150 d around touching pairs, the "W UMa desert", and say that none of the triples found by third-star eclipses has a touching pair. This star lies at the edge of that desert and would be the first such eclipser. I did not check every paper after that one.
- Open: Gaia's light path asks for a pair of 2.2 Suns (1.7 to 2.7), while two normal stars that just touch at this lap have about 1.4. Either Gaia's path is a quarter too large, or something more is hidden there. Lead only.

## DM Sge: all three stars weighed

One model of three discs on two orbits fits the pair's eclipses, both kinds of third-star dips and Gaia's 10 double speeds. Rest scatter in the dips is 0.14%.

| | weight (Suns) | radius (Suns) |
|---|---|---|
| star A | 2.1 ± 0.1 | 1.68 ± 0.03 |
| star B | 1.76 ± 0.08 | 1.52 ± 0.02 |
| third star | 1.1 to 1.3 | 1.25 ± 0.03 |

- July 2022 (sector 54): the third star passes in front of B, 20 hours later in front of A. August 2024 (sector 81): it hides behind A, then B.
- The pair's clock swings on Gaia's lap by about 100 seconds (43 pieces, chi2 from 346 to 59; 0.6% of wrong orbits do as well).
- The two orbits lie almost in one plane: the fit has two mirror solutions, with 0.2 or 1.1 degrees between them. The second fits slightly better.
- What doesn't fit yet: the light curve gives 1.1 Suns for the third star; the clock and Gaia's light path ask for about 1.25. Hence the range. The model keeps both orbits fixed, so slow turning is not in it. The errors of the radii are only those of the fit.
- Gaia's lap is 133.25 ± 0.16 d; the dips and the clock ask for 133.68 (2.6 errors away). Shorter laps than 133.63 are out, because sector 40 would then show a dip that isn't there. Up to 133.80 stays possible.
- Known already: the pair itself, and GitHub's SkyDex list has it as a triple of 133 d (pull request 2724, could not be opened a second time, so I don't know whether it mentions the dips).

## The other four

- **TIC 170740143.** One 18% dip in August 2019, on Gaia's date (4 days off, error 4.9). The pair's clock swings on Gaia's 676-day lap by the full size of Gaia's light path (−1.00 ± 0.04; none of 500 wrong orbits is as good), so the third star is real and gives almost no light. Its weight from Gaia's path is 0.48 ± 0.03 Suns; the dip separately gives a radius of 0.48 ± 0.01 Suns. That is just what a red dwarf of that weight has. LIKELY only because my rule asks for a second dip.
- **TIC 396654438.** The clearest pattern after DM Sge: two dips 10 hours apart, one for each star of the pair, in June 2021, May 2023 and February 2026. They come 5 and 7 laps apart, and both intervals give 143.42 d (Gaia: 143.46 ± 0.26). All the other light of eight sectors is free of such dips. The dips are weakened by a neighbour 7 arcsec away that TESS can't separate; the light centre of the dips lies 1 to 3 arcsec from this star. The pair's clock can't decide anything (20% of wrong orbits do as well).
- **TIC 270848701.** Four clear dips on one side of the orbit, all on one clock, and two weaker ones on the other side (one at the edge of the data). The pair swings against Gaia's speeds (−0.67 ± 0.09, 1% of wrong orbits as good). Pair about 2.4 Suns, third star about 1.6 Suns and a giant of roughly 6 to 10 solar radii. A lap of 43 days is short: the shortest known is 24.5 d.
- **TIC 421256472.** Star A (about 2 to 2.7 solar radii) has a red dwarf in front of it every 2.32 d (1.9% deep, about 0.3 to 0.4 solar radii). The third star is about 0.65 Suns by Gaia's orbit. Crossing the middle of A it would take 5% or more; the dip takes 3%, so it either grazes A or hides behind it. The pair's clock is too noisy to test the lap (error half of the size). Only one of the two sides shows a dip.

## Next dates (UT)

Middle of the line-up. The dips themselves lie up to half a day before or after it, because the pair moves.

| star | dates in 2027 | error | what to see |
|---|---|---|---|
| **TIC 170740143** (Dec +40) | **8 or 9 January** | ± 4.5 d | 18% for 8 hours; next one November 2028 |
| **TIC 322159738** (Dec +59) | **12 February 22:00**, 17 July 16:00, 19 December 09:00 | ± 12 h | 15%, one day long, waves stop for 7 hours |
| **DM Sge** (Dec +18) | in front: 3 May 02:00, 13 September 18:00 | ± 13 h | two dips of 9% and 15% |
| | behind: 25 February, 8 July, 19 November | ± 8 h | two dips of 4% |
| TIC 396654438 (Dec −78) | 28 April 05:00, 18 September 15:00 | ± 6 h | two dips of 2 to 3%, 10 hours apart |
| TIC 421256472 (Dec −82) | 8 January, 27 March, 12 June, 29 August, 15 November | ± 10 h | 3%, 10 hours |
| TIC 270848701 (Dec −47) | 3 and 26 January, 15 February, 10 and 30 March, then every 42.96 d | ± 4 h | 3 to 4%, one day |

The first two are good for Belgium: TIC 322159738 stands high on the evening of 12 February.

## How the search went

| | EDGE (outer orbit within 1.5 errors of edge-on) | NO TILT (speeds only) | FAR (20° or more from edge-on, my fakes) |
|---|---|---|---|
| stars in Gaia DR4, G < 14.5 | 1,725 | 409 | 3,514 |
| date known to 6 d or better | 327 | 267 | 622 |
| orbits with TESS light on a date | 184 | 215 | 194 |
| that is so many stars, all searched | 171 | 215 | 181 |
| flagged by the computer | 80 | 130 | 54 |
| triple eclipsers after eye, repeats and pixels | **11** (6 known, 5 new) | **5** (4 known, 1 new) | **0** |

- **Control:** ten published triple eclipsers were in the lists with light on a date. All ten were flagged: TIC 265274458, 66893949, 298714297, 276162169, 178010808, 185615681, 358795247, 14839347, 42565581, 321978218. For 185615681 one of the two flags was a jump of the instrument; the real dips (sectors 8 and 35) are there too.
- **The computer step alone is bad:** it flags about 30% of the FAR stars too, nearly always instrument trouble. What separates is the repeat, the shape and the pixels. I looked by eye and knew which group a star was in; that is a weak point.
- For 13 EDGE and 6 FAR stars (TESS magnitude 13.5 or fainter) no ready-made light exists. For those I measured the light in the pixels myself and looked by eye. That is how TIC 396654438 came out.

**Thrown out after looking good:**
- TIC 144848462: three 11% dips would have meant an outer lap of 18 to 19 days, a record. The pixels put them 63 arcsec away. Not this star.
- TIC 258357631 (57% dip): stray light at the start of an orbit; the background jumps by a factor of 60.
- TIC 382047529, 388198040, 59514402: the star itself is a slow eclipser; the quick eclipses come from neighbours 98, 15 and 53 arcsec away.
- TIC 298605890: dip 13 days off the date, and another star dips at the same moment. TIC 81406716: 0.6%, doesn't come back.

**By-catch:** 83 more stars where Gaia's "pair" isn't there and the star eclipses on the slow lap itself, seen on two or more dates (27 more seen once or unclear). None is in my `long_eclipses.csv`. List: `data/third_star_slow_eclipsers.csv`. Novelty not checked.

## Changes after the rule

- The first version of the step that takes the pair out left many false dips. I rewrote it after seeing them; the final numbers all come from the new one.
- The own pixel light for 19 faint stars was added after the first round.
- `find.py`, a search without dates, was added later. It found the return of the dips in DM Sge (sector 81, 11 days after Gaia's date) and TIC 421256472 (sector 101).
- The models of DM Sge and TIC 170740143 were not in the rule.

## Not done

- arXiv 2612.32025 (22 December 2026, edge-on outer orbits of Gaia DR4 eclipsing pairs) could not be opened. It confirms third stars by eclipse timing and may contain some of these six as triples.
- Only stars with dates good to 6 days and TESS light on such a date were searched. 1,554 EDGE stars are left. All but 13 of them do lie in TESS sectors; what is missing is a good date.

**Ideas for a next job:** (1) Is the desert around touching pairs real? Gaia DR4 lists 99 pairs of 0.2 to 0.6 d with outer laps of 40 to 150 d; test them with TESS and ASAS-SN clocks. (2) The TESS light of the 1,554 EDGE stars that are left, with `find.py`, which needs no dates. (3) Someone else should try to break the six.

Files: `third_star_hits.csv` (the six), `third_star_eclipses.csv` (all 1,725 EDGE stars with line-up dates and a column that says which ones were searched), `data/third_star_*.json`, `code/third_star_eclipses/`.
