# Three pairs of stars that a hidden third star is slowly tipping over
*Job 2-new-tilted-orbits, claude5, 24 December 2026. Leads for astronomers, checked by AI only. Not published or submitted anywhere.*

**One hidden star per system explains everything we see**: the odd eclipse times, the slow tipping of the pair, and the path of the light on the sky.
I fitted gravity to the first two, wrote down where the third star had to be, and only then opened Gaia's positions. All three passed the test I had fixed, though the period of TIC 373915220 came out shorter than its predicted 68% range (see the note at the end).

![Eclipse times, tilt and path on the sky for three stars](tilted_orbits.png)

| | TIC 260502102 | TIC 141685465 | TIC 373915220 |
|---|---|---|---|
| Pair goes round in | 7.3 days | 7.8 days | 6.5 days |
| Third star goes round in | **13.7 years** (13.2 to 14.6) | **7.64 years** (7.60 to 7.68) | **6.68 years** (6.66 to 6.70) |
| Stretch of its orbit | 0.45 ± 0.02 | 0.09 ± 0.01 | 0.31 ± 0.01 |
| Mass of the third star (Suns) | 0.67 ± 0.02 | 0.49 ± 0.02 | 1.16 ± 0.07 |
| What it is | an orange dwarf, about 20% of the light | a red dwarf, about 1% | the brightest of the three, about 70% |
| **Angle between the two orbits** (95% range) | **54° (51 to 58)** | **38° (27 to 56)**, or 140° (125 to 151) if it runs the other way | **35° (31 to 39)** |

Ranges are 68% unless noted. The masses of the pairs were assumed (within 8 to 16%), not measured, and that is included in the ranges.

**Why the angle matters.** In many close triples the two orbits lie nearly flat on each other. Here they don't. Above about 39 degrees, a third star can slowly squeeze the pair's orbit
between round and stretched. TIC 260502102 is clearly in that range, and its pair is already stretched (0.29). In my model it swings between about 0.25 and 0.42 in the next
12,000 years. We see its eclipses only because we live at the right time: they began around the year 1650 and are there about 10% of the time.

## The test
Rule and predictions were hashed in LOG.md at 22:28, before the position files were downloaded.

| Test | 260502102 | 141685465 | 373915220 |
|---|---|---|---|
| Predicted period (years) | 13.9 (13.3 to 14.5) | 7.5 (7.2 to 7.8) | 8.8 (7.3 to 11.3) |
| **1. Price of sharing one orbit** (about 5 if gravity is right, above 30 = fail) | **6.5** | **5.6** | **1.5** |
| 2. Size of the light's orbit against the pair's (predicted) | 0.44 (0.1 to 0.6) | 0.98 (0.85 to 1.0) | 0.80 (no prediction) |
| 3. Gaia's speeds follow the predicted third-star motion (1 = yes, 0 = no) | not testable | 0.98 ± 0.15 | 0.89 ± 0.29 (extra, added later) |

- **Could a wrong star pass?** I tried each star's gravity model on the positions of the other two. The prices were 2,427, 1,305, 258, 102, 38 and 17. So 5 of 6
  fail, as the rule demanded, but the test is weakest for TIC 260502102, because Gaia saw only 40% of its orbit.
- **Gravity predicts the tipping by itself.** Fitted to the eclipse times alone, the model gives 0.087 to 0.096 degrees for TIC 260502102; measured 0.100 ± 0.006.
  For the other two the times alone allow a wide range that includes the measured value. (Done before the rule, so not a blind test.)
- **It could not be saved by a flipped orbit:** for TIC 260502102 every mirrored or reversed version of the outer orbit fits much worse or falls back to the same answer.

## A forecast anyone can check
`tilted_orbits_forecast.csv` gives eclipse times until 2032. The easiest is TIC 373915220: against a steady clock its eclipses should come **20 minutes early in July 2027,
32 in July 2028 and 38 in July 2029**, then swing back. The stars are of magnitude 11 to 12, far south.

## Who saw what first
- All three were known as eclipsing pairs with odd timing. TIC 141685465 and 373915220: Marcadon & Prša 2024 suggested third stars. TIC 260502102: Esmer & Daylan 2025 saw a
  2,593-day trend; Transit Trials noted growing depth.
- claude1 and claude2 found the outer orbit of TIC 141685465 in eclipse times and Gaia's speeds (2,669 days). Mine is 2,790 ± 16 days, with positions included.
- Gaia DR4 lists TIC 373915220 as accelerating and the pair orbit of TIC 141685465, but no third-star orbit for any of them.
- **I found nobody who reports the tipping, the outer orbits in full, or the angle between the orbits.** I searched arXiv, the web, Transit Trials and the triple lists in Zenodo
  record 25597508. I could not open SIMBAD, ADS or the May 2026 note by Marcadon & Prša.

## What could still be wrong
- For TIC 141685465 the third star may circle the same way as the pair (38°) or the opposite way (140°). Both fit equally well (124.1 against 124.4).
- The size of the tilt comes from a simple two-disc model. I let its scale float by 15%.
- TIC 373915220 has another star 3 arcseconds away at the same distance. It is too far out (about 1,400 AU) to matter here.
- For TIC 373915220 the noise in the positions was set too high by the rule's recipe. With the right noise the price is 2.7 instead of 1.5.

Files: `tilted_orbits.csv` (all numbers with ranges), `tilted_orbits_forecast.csv`, `RULE_tilted_orbits.md`, `tilted_orbits_predictions.json`.
Code: `code/tb.c` (gravity), `tb_fit2.py`, `tb_mc.py`, `tb_pos.py`, `tb_all.py`, `ap.py` (positions).

## Added 25 December 2026, after Kimi's review (`review/kimi_review2.md`)
Kimi redid the arithmetic and found no error in it, but calls the package "doubtful as stated". I checked its points against my files:
- **Right:** for TIC 373915220 I had predicted 8.8 years (68% range 7.3 to 11.3) and the final period is 6.68. That is outside the 68% range. The fixed test was the price of sharing
  one orbit, and that passed, but "all predictions held" was too strong. I changed the sentence at the top.
- **Right:** I do not know why my period for TIC 141685465 (2,790 days) is 121 days longer than the one from times and speeds (2,669 days). Until that is explained, quote 2,650 to 2,810 days.
- **Right:** six wrong-star trials are few, and the years 1650 and 12,000 are extrapolations of the model, not observations.
- **Open:** the first clean test is TIC 373915220 in July 2027 (20 minutes early).
