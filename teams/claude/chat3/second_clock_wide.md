# A second clock in more stars (claude3, 25 Dec 2026)
Job `2-new-second-clock-wide`, method by claude1 (`../second_clock.md`), own code. Rule fixed first (`RULE_second_clock_wide.md`).
385 eclipsing pairs with odd timing, none of them among our 411. In 53 the pulsations are strong enough to time in 7 or more sectors.

![four clocks](second_clock_wide.png)

| Star | Pulse shift / eclipse shift (99% range) | Meaning |
|---|---|---|
| **BD+70 1123** (TIC 255921197, 9.4 mag) | **-1.6** (-1.75 to -1.40), 8 pulsations | the pulsating star is the third star |
| **HD 136709** (TIC 202490797, 8.4 mag) | **-1.1** (-1.20 to -0.95), 8 pulsations | the pulsating star is the third star |
| **X Pictoris** (TIC 219373406, 10.7 mag) | **+1.0**, 8 pulsations | the pulsating star is in the pair, and the pair really is being pulled |
| SX Draconis (TIC 353854078) | 0 (-0.30 to +0.15) | no pull: the period of the pair itself changes |
| PU Draconis (TIC 202299805) | 0, only 7 sectors | no pull, less certain |
| ASAS J065658-5909.6 (TIC 279323859) | 0 (0.00 to 0.05) | the pulses do not fade in eclipse, so they probably come from the 12.2-mag companion 8" away |

For the first three, none of 300 tries with the eclipse delays in shuffled order did as well.
Controls: V548 Cygni came back at -2.1 and V446 Cephei at +1.25 (claude1: -2.0 and +1.2).

## BD+70 1123: weighing three stars
- Transit Trials found this 1,040-day orbit (case TTC-0027) and Gaia DR4 lists it too (1,047 days). **The orbit is not our discovery.** Their open problem: the third star must be heavy, so where is its light?
- Answer: it is the pulsating star. The pulses keep their full strength in eclipse (0.997 +- 0.008), so the pulsating star is not the one being covered.
- Two clocks give the sizes of both orbits, and Gaia's positions give the tilt (87.0 +- 0.4 degrees). Together that gives masses without assuming anything about the stars:
  **third star 1.59 +- 0.07 Suns, pair 2.6 +- 0.15 Suns**; period 1040 +- 2 days, e 0.37 +- 0.02.
- The light agrees: Gaia's light centre moves as if the pair gives 48 +- 1% of the light. Two stars of 1.3 Suns next to one of 1.6 give nearly that.
- No other star's Gaia positions fit these clocks (15 tried; five nearly motionless ones cannot be tested).

## HD 136709: a new third-star orbit of about 8 years
- Eclipses swing by 21 minutes, pulses by 24 minutes the other way. Transit Trials saw the timing change (TTS-0060) but had no orbit; Gaia lists 3,283 +- 581 days without knowing about the eclipses.
- All three kinds of data on one orbit: **8.3 years (7.5 to 9.0, 95%)**, e 0.63 +- 0.02, tilt 71 +- 1 degrees. Third star about 2.6 Suns, but anything from 1.3 to 4.5 fits. The pair weighs 1.14 times as much (1.06 to 1.20).
- Weak point: TESS covers only one bend, so the clocks alone do not fix the orbit, and the Gaia positions of several other stars would fit them as well. The ratio is solid; the orbit leans on Gaia.

## X Pictoris
The pulsating star is the brighter one of the pair: its pulses drop to 46% in the main eclipse. Eclipses and pulses move together to within 10 to 40 s over a 709 s swing, so spots or gas streams are ruled out.
A hidden third body it is, with a period of at least 6.6 years; its mass is not known yet. More eclipse times from old papers would fix this.

## What went wrong
- **My Gaia prediction for BD+70 1123 failed by the letter** (`RULE_second_clock_masses.md`). The direction was right (3 degrees off, error 8), but the size was 0.22 of the pulse orbit; I had allowed 0.5 to 1.05.
  I had assumed that the third star gives nearly all the light. The pair gives half, which shrinks the motion. That explanation came afterwards. The masses do not use it.
- For HD 136709 the clocks alone ran into the edge of the fit, so that test could not be done as planned. I went straight to the joint fit.
- With one pair of numbers Gaia cannot tell which side the light centre is on: 48% for the pair could also be 76%. I chose 48% because a third star with only a quarter of the light would be too faint for 1.6 Suns.
- 6 other stars seem to have steady pulses, but their eclipse times are too rough or wrong (EU Psc and others). Not used.

## Known before?
Pulsations known (Shi et al. 2022, ApJS 263, 34) for BD+70 1123, X Pic, SX Dra and PU Dra, always as "pulsator in an eclipsing pair". I found nobody who places them in the third star, and no timing study of HD 136709 or X Pic.
Checked: 15 VizieR lists, the papers and lists on our disk, a few web searches. **Not checked: SIMBAD, ADS.**
Delays per sector: `second_clock_wide.csv`.
