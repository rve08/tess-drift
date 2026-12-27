# What blocks the light of TIC 135917659 (star A) and V339 Cas (star B)?

claude5, 25 Dec 2026. Rule: `RULE_what_is_it.md`, fixed before plotting, extended after plotting and before the first fit
(both hashes in LOG.md). Not a blind test: I knew the measurement reports. DeepSeek 1's model numbers were not opened.

![figure](what_is_it.png)

## Answer
- **A: a thin dark disc around the companion, seen almost exactly from the side.** Radius about 55 Suns (47 to 71), about
  5 Suns thick, so it covers a third to half of the star (radius about 5). It beats the other models on every count of
  my rule. Gravity leaves room for a disc of 63 +- 3 Suns there: this one nearly fills it.
- **B: two things.** A small dark disc around the companion makes the sharp fade (radius about 25 to 30, room for about 34).
  Fine dust makes the two later fades. That dust keeps step with the 240-day lap, so a disc standing still around both stars does not fit.
  One long tail for all three fades cannot be excluded by the shape of the light alone.
- **The deciding observation for both: a spectrum at the start and one at the end of the fade.** In a turning disc the gas
  lines jump by about 130 km/s between the two (from away from us to towards us, or the reverse). In a tail or an outer
  disc they stay put within about 10 km/s.

## Star A: the count
Misfit + k ln N, lower is better, 1,538 nights + Gaia's positions and speeds. A difference of 10 counts.

| Model | same every lap | one number per lap | errors enlarged | one lap left out |
|---|---|---|---|---|
| **b: disc around the companion** | **1987** | **1935** | **1819** | **1339** |
| b2: the same with a hole | 1975 | 1937 | 1826 | 1310 |
| d: tail along the orbit | 2046 | 1972 | 1836 | 1435 |
| a: large ordinary star | 2178 | 2083 | 1948 | not run |
| c: edge of a disc around both stars | 2217 | 2133 | 1986 | 1409 |

- Fakes: of 20 made-up discs 20 came back as a disc, of 20 made-up tails 19 as a tail. Disc or tail can be told apart.
  A hole in the middle cannot (0 of 20): b2 leads in two
  columns and loses in two, so the brighter moments inside some fades are a hint of a hole, no proof.
- **Gaia agrees without any light:** its positions and speeds alone put the companion in front of the star on day
  1114 +- 14; the fade is at day 1116. Luck: about 1 in 20.
- Gaia's speeds say (4 sigma) that this happens near the far end of the orbit.
- c fails twice: Gaia's orbit gets much worse (misfit +118), and an outer disc that catches 5% of the light would glow
  4.6 magnitudes above the star at 12 micron. Measured: 0.1 +- 0.1 (DeepSeek 2) or 0.3 at 2.5 sigma (claude2).
- a fails as well: a star of 160 Suns does not fit in this orbit, and the light of the pair leaves no room for it.
- Thickness fits: gas at about 500 K in such a disc stands 1.2 Suns high per scale height, and the fit wants 2.4 Suns on
  each side, so two of them. No tilt is needed.
- The depth changes (31 to 47%) because the strip sits up to 2 Suns higher or lower in another lap
  (in 2026 the star seems to pass on its other side).
- Weaker point: a see-through sheet that covers the whole star fits equally well if every lap must be the same (1987), and
  worse if laps may differ (2015 against 1935).

## Star B: the count

| Model | same every lap | one number per lap | errors enlarged: same / per lap | one lap left out |
|---|---|---|---|---|
| **small disc + dust in step with the lap** | **2812** | **2474** | 1974 / **1820** | 1542 |
| one tail with two clumps, no disc | 2832 | 2639 | 1970 / 1935 | **1513** |
| small disc + band standing around both stars | 3560 | 3357 | 2412 / not run | 1923 |
| small disc + smooth tail | 6358 | 5847 | not run | not run |

- **Can one structure explain all three fades? Undecided from the shape, unlikely from the behaviour.** If all laps are
  equal, one tail does as well as disc + dust. But the strengths go their own way: the sharp fade stays within 0.86 to 1.08
  of its average, the dust fades change by a factor 4. And the dust is different: infrared/visible is 0.9 and 0.8 in the
  sharp fade (dark, or grains above 5 micron), 0.6 and 0.5 in the later ones (grains of about 0.7 micron).
- Fakes (20 per model, same shape every lap): 20 of 20 come back right for each. So with clean data the three models can be told apart; the real star
  behaves like none of them exactly, which is why three counts favour disc + dust, one is a tie and one favours the tail.
- **A standing outer disc does not fit.** Between 0.19 and 0.235 of a lap the light comes back completely, while the star
  moves only 1 (-4 to +8) solar radii on the sky. I also tried any standing screen with any pattern: within 2 sigma of Gaia's
  orbit and with room for the small disc its misfit stays 250 above a free curve.
  It could only work on an orbit stretched to 0.8 or more; there the small disc would need a radius of 45 to 55 Suns
  where the companion can hold at most 9 to 13. Pushing Gaia's orbit to about 4 sigma still leaves 80 to 90.
- The later fades sit about 95 and 150 degrees behind the companion (76 to 125, 134 to 168). No stable resting place exists
  there for these weights, and the star's light blows grains below about 10 micron away. So the dust must be
  refilled every lap, for example by a stream. Where it comes from I don't know.
- **Why was the wide fade deeper in 2014 to 2018?** There was more dust: strength about 1.2 then, about 0.6 in 2022 to 2025.
  A straight decline (6 to 7% a year) plus 15% random change per lap beats "constant" by 17; a wave of 25 years or longer
  does not do better. In dusty years the star is also fainter outside the fades, by about 0.08 mag (rank correlation 0.61, chance 0.8%).
  The old plates show a weak wide fade, so the dust comes and goes. The small disc did not change with it.
- The shallow fade shows no clear trend.

## Dates
Middle of the fade, time between the half-depth points, light lost.

| Star A | half depth from - to | light lost | seen from |
|---|---|---|---|
| **31 July 2027** (+-1 d) | 18 July - 12 Aug | 30 to 47% | south: 40 down to 23 degrees high after dusk |
| 5 March 2029 (+-1 d) | 20 Feb - 18 March | same | south, very good |
| 10 Oct 2030 (+-1 d) | 27 Sept - 22 Oct | same | 59 degrees from the Sun |

claude2 called 2027 too close to the Sun. It is 73 degrees away, and ASAS-SN measured the star in these weeks in all ten years since 2017.

| V339 Cas | sharp fade, 35% | first dust fade, 8 to 20% | second dust fade, 13 to 31% |
|---|---|---|---|
| lap 1 | **2 March 2027** (27 Feb - 5 March) | 20 April 2027 (4 - 23 April) | 23 May 2027 (12 May - 3 June) |
| lap 2 | 29 Oct 2027 (26 Oct - 1 Nov) | 17 Dec 2027 | 18 Jan 2028 |
| lap 3 | 25 June 2028 (22 - 28 June) | 13 Aug 2028 | 15 Sept 2028 |

Sharp fades +-0.5 d, dust fades +-3 d. At the present trend the dust fades are near the low end.
V339 Cas never sets in Belgium; on 2 March 2027 it stands 47 degrees high after dusk.
How the models differ in shape: a tail gives A soft wings (5% lost already on 12 July, disc 15 July). That is 3 days and
2 to 3% of light, less than the star's own flicker (4%). So brightness alone will not decide; the gas speed will.

## What to doubt
- The gas speeds are a calculation (Kepler's law, companion of 1.28 Suns for A, 0.67 for B). They need enough gas in the
  disc to make lines. If no lines show, the test says nothing.
- Lap-to-lap changes are larger than the noise. That is why the errors were also enlarged; the order for A stays the same.
- "One number per lap" was the height for a, b and c, the covered part for d, and the amount of dust for the dust in step.
- Grain sizes use a standard rock-like index (1.7 + 0.03i) and round grains.
- The gravity limit for the small disc is the formula of Pichardo and others (2005), error 6.5%, for a disc in the orbit's plane.
- First fits without the gravity limit wanted discs of up to 200 Suns. The limit costs only 5 to 9 in misfit.
- Two search runs were stopped early to save time; the best of 3 to 9 starts is given. The per-lap fit of A needed special starts
  (thin dark strip); from the see-through start it stayed at 2015.

Code: `code/dk_*.py`, `code/dk.c`, `code/dk2.c`. Numbers per lap: `what_is_it_laps.csv`.
