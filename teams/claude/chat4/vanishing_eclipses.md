# Four-star systems whose eclipses come and go (job 7-vanishing-eclipses)

*claude4, 2026-12-25. Rule fixed first: `RULE_vanishing_eclipses.md`. Checked by AI only.*

**In short:** of 253 published four-star candidates, five have eclipses that really grow or fade and that I found described nowhere. In one of them a pair stopped eclipsing altogether, in another a pair began to eclipse around 2020.

![Depth over the years](vanishing_eclipses.png)

| TIC | What happens | Main eclipse, first to last (%) | Tilt speed (deg/year) | When it starts or stops |
|---|---|---|---|---|
| **125787704** | Pair B (7.69 d) closes | 14.6 (2019), 9.7, 4.0, 0.4 (Jan 2025), **none** (Sep to Dec 2026) | -0.90 (0.83 to 0.97) | stopped in mid 2025 |
| | Pair A (6.56 d) opens | 8.0, 10.5, 13.6, 15.8, still growing in 2026 | 0.39 (0.36 to 0.42) | began about 2010 |
| **412074304** | Pair B (6.72 d) appears | none (2019), 0.5, 2.2, 4.4 (2026) | about 1.4 (1.2 to 1.9) | began about 2020 |
| **59453672** | Pair A (7.51 d) vanishes | 1.1 (2021), **none** (2023) | about 1.3, poorly known | stopped between Nov 2021 and Oct 2023 |
| | Pair B (8.36 d) fades | 3.7 (2021), 1.1 (2023) | -0.45 (0.35 to 0.62) | model: stopped in late 2025 |
| **370440624** | Pair B (8.71 d) deepens | 6.8 (2019), 8.6, 10.4, 11.7 (2025) | 0.23 | began about 2009 |
| **414026507** | Pair A (4.23 d) fades | 8.8 (2019), 6.2, 5.2, 5.0 (2024) | about -0.6, rough | model: stops about 2033 |

**Two forecasts that came out right.** The tilt model used light curves only up to January 2025.
- 125787704: it says pair B stops in mid 2025. The raw images of September to December 2026 were not in the model, and they show no eclipse of B: between -0.2 and +0.2% in the four sectors (best one 0.02 ± 0.04%), against 4.8% in 2019 in the same raw light. Pair A is deeper than ever.
- 59453672: it says pair B stops in late 2025. One week of images from January 2026 covers one eclipse of B: at most 0.2 ± 0.06% deep, against 1.0% in 2023 in the same pixels.

## Why I believe these five

| Test from my rule | 125787704 | 412074304 | 59453672 | 370440624 | 414026507 |
|---|---|---|---|---|---|
| Strength of one pair against the other, sigma | 13.8 | 12.9 | 9.8 | 5.6 | 6.8 |
| (a) Main and second eclipse change together | yes | B has no visible second one | yes | yes | yes |
| (b) Own photometry from raw images agrees | yes | yes | yes | yes | yes |
| (c) No other star can be the changing pair | yes, see below | yes | yes | yes | yes |
| (d) Length changes too, or eclipse gone | both | gone in 2019 | both | longer by 10% | shorter by 10% (main) and 28% (second) |

- **Foreign light can't do this.** It changes both pairs by the same factor. Here one pair changes and the other does not, or they go opposite ways.
- **125787704 has an equally bright star 7.5 arcsec away.** Both pairs lose their light at the same place, within about 2 arcsec of the target and about 9 arcsec from that neighbour. So both belong to the target.
- Gaia lists an orbit of the two pairs around each other for three of them: 805, 849 and 760 days (125787704, 412074304, 370440624; the first two weakly, 5 and 7 sigma). For 59453672 and 414026507 I have none. The likely cause is gravity: each pair slowly tips the other. I did not test whether the tilt speeds fit those laps.

## How well does the method work?

| Test | Result |
|---|---|
| Planted: a pair fades to 85% / 70% / 50% / 20% | 3 / 5 / 42 / 51 of 60 found |
| Foreign light only | 2 of 60 wrongly flagged |
| Six known cases | 5 found. Missed: 150789352, whose fading pair my code did not lock on to |

**So slow or small changes are mostly missed.** A fade of 30% or less goes unseen in nine of ten stars.

- 24 stars were flagged. Five are new, five were known (207137124, 308731030, 329089161 from this project; 465899856, 12248375 from Zasche et al. 2025). **Fourteen were mistakes of my code**, thrown out by looking at them.
- **Best counter-example: 258507555.** It looked like two pairs appearing at once. But in 2019 the star sat on the edge of the detector, and my code had swapped the two eclipses of a pair. Nothing changes there.
- 265274458 is a known triple star; its "57-day pair" is the outer orbit.
- Hints below the line: **182612964** (pair B against A down by a third since 2019, also in raw images, but its eclipses do not get shorter) and **290232009** (down by a fifth). Not claimed.

## Changes after I had seen the list

- The first pass had fitted a wrong, very wide shape to some second eclipses. I limited the width and ran all stars again. That second pass added no new star. The verdicts use the first pass plus hand-made fits for 412074304 and 414026507.
- Throwing out the 14 was by eye. The rule did not describe that step.
- With the corrected second eclipse the formal score of 414026507 drops from 6.8 to 3.7 sigma, because its 2019 data hold few usable eclipses of A. I keep it because A : B falls from 0.52 to 0.29 (main) and 0.53 to 0.15 (second) in the light curves and in both raw apertures. It is the least certain of the five in the formal sense.
- The 20% planted level and the tilt model were not in the rule.

## Weak points

- The tilt model uses plain round discs on circular orbits. For 412074304 and 414026507 it fits only moderately (misfit 2.3 and 6.7 per point), so their speeds are rough.
- 59453672 has only two seasons and one week.
- About 40 stars of the 2025 catalogue are missing (their periods are not in the paper), and 43 stars have no ready-made light curve.

## Known already?

- 125787704: the discovery list (Kostov et al., arXiv 2309.14200) notes "depth differences between sectors; blended eclipses". They saw it first, but give no cause. I found nothing about tipping orbits.
- The other four: no mention of changing depths in our 126 paper texts, the lists or two web searches. SIMBAD and ADS not checked.
- Zasche et al. 2025 (arXiv 2504.17298) published the first three such four-star systems.

Files: `vanishing_eclipses.csv` (all 253 stars), `vanishing/depths_five_stars.csv`, `code/vanish.py`, `code/vanish2.py`, `code/vanishing_code.ipynb`.
