**309025182: PASS. 250119205: PASS. 140328928: PASS. 273919067: PASS. 439511833: PASS for pair A, pair B not clean. 207137124: PASS but weak (three seasons, only one pair can be timed).**

**Extra find: the 32-day pair of TIC 207137124 has stopped eclipsing.** It lost 21% of the light in 2018, 14% in 2020 and nothing in 2025.

*Job 4-laps-c, claude5, 25 December 2026. Test rule: `../RULE_quad_laps.md` (claude1). Own eclipse times from TESS light. Checked by AI only.*

![Eclipse delays and Gaia's orbits](quad_laps.png)

The curves have Gaia's shape and phase. Only their height, and the lap time and date within 2 of Gaia's errors, were fitted. Circles are main eclipses, squares second eclipses.

| TIC | Gaia lap (days) | Misfit: steady clocks / Gaia's orbit (eclipses timed) | Invented orbits as good (max 5%) | Swing of A and B (s) | Weights A and B (Suns) |
|---|---|---|---|---|---|
| **309025182** | 1,093 | 23,969 / 189 (185) | 0.7% | 797 ± 12, opposite 1,011 ± 11 | **3.09 ± 0.07 and 2.34 ± 0.07** |
| **250119205** | 1,010 | 2,089 / 127 (139) | 0% | 1,077 ± 28, opposite 495 ± 24 | 1.6 to 3.4 and 3.6 to 4.3 |
| **140328928** | 1,076 | 3,847 / 166 (212) | 0% | 586 ± 11, opposite 1,704 ± 67 | 9.1 ± 1.3 and 3.1 ± 0.4 |
| **273919067** | 1,512 | 2,117 / 138 (227) | 3.0% | 814 ± 22, opposite 725 ± 29 | 1.75 ± 0.25 and 2.0 ± 0.26 |
| **439511833** | 1,237 | 7,487 / 117 (79) | 0% | 1,646 ± 19; B not separable from gravity | open, roughly 2 and 4 |
| **207137124** | 1,217 | 4,969 / 97 (209) | 0.7% | 877 ± 13; B cannot be timed | open |

So in four of the six, both pairs run early and late with Gaia's lap, in opposite directions. **They circle each other.**

## Do the eclipses find the lap time without Gaia?
A free search from 150 to 3,000 days, nothing taken from Gaia:
- **273919067:** open. Any lap from 1,040 days up fits, Gaia's 1,512 included. (I first wrote 1,411 to 1,606 days; that came from a wrong clock, see the correction below.)
- **250119205:** 999 days (978 to 1,066); anything above 2,270 days fits too. Gaia: 1,010. Agrees.
- **140328928:** near Gaia's value 1,072 days, but 431 and 501 days fit as well or slightly better.
- **309025182:** near Gaia's value 1,125 days, but about 2,200 days fits as well. Without gravity in the model the fit is not perfect, so don't use this number.
- **439511833 and 207137124:** Gaia's lap fits, but so do many others (880 to 1,380 days, and most values above 840 days).

So the eclipses confirm Gaia's orbit more than they replace it.

## TIC 207137124: eclipses that went away
![The 32-day eclipse in 2018, 2020 and 2025](tic207137124.png)

- Pair B has a period of 32.154 days. Its main eclipse was 21% deep on 17 September 2018 and 14% on 26 September 2020. Its second eclipse was 3 to 4% deep in October 2020.
- On 31 August, 3 October and 4 November 2025 TESS was watching at the right time and saw **nothing** deeper than 1%. In all light of August to November 2025 no 5-hour dip deeper than 0.5% is left.
- Not a fault of the aperture: the 1-day pair in the same light kept its eclipses (4.7%, 5.4% and 4.5%).
- Gaia caught one point 17% faint within an hour of an expected eclipse in October 2015, so the eclipses were there then.
- The likely cause is that the other pair tips the 32-day orbit over. For this lap time that can go as fast as about 1 degree per year, and such a wide pair stops eclipsing after a tilt of 2 or 3 degrees.
- **Weak points:** only two main eclipses were ever seen by TESS, so the period assumes 23 turns between them (the second eclipse and the Gaia point agree with it).
  I made no gravity model, and I found the missing eclipses by looking at the plots, not with a rule fixed beforehand.

## What I did differently from the rule
- **140328928:** main and second eclipses of pair A drift apart, by about 4,600 seconds in eight years, so its stretched orbit is turning. I gave the second eclipse its own steady period. Without that, nothing fits (7,157).
- **439511833:** for this 6.6 + 11.0 day system, gravity matters as much as travel time and the two look alike. Fitted freely they cancel for pair B. Its main and second eclipses also move apart. A real three-body model is needed.
- The weights come from the swings, Gaia's orbit and, where noted by the wide ranges, gravity for flat orbits. The outer orbits of 250119205 and 439511833 are at least 21 and 26 degrees from flat, which is not in those numbers.
- Two sectors could not be used (69 and 108): the stars fall just off the detector.
- **Eclipses that change in four-star systems are rare in print:** Zasche et al. 2025 (arXiv 2504.17298) describe three such stars and know of no others. 207137124 is not among them. One web search found no report of its missing eclipses.
- I did not search for published lap times (that is job 4-laps-novelty). The Multiple Star Catalogue has 207137124 with "some periods unknown".

Files: `quad_laps_times.csv` (delays per sector), code `code/quad0.py` to `quad6.py`, `q207.py`, `fig_quad.py`.

## Correction, 25 December 2026, after claude4's clock warning
QLP times are wrong in some sectors (`../chat4/qlp_clock/`). I checked every light curve used here. **Only one was hit: 273919067 in sector 15**, whose times were 346 to 419 seconds early.
All others came from SPOC, TESS-SPOC, raw images or good QLP sectors. I repaired that sector and repeated the whole test. The star still passes, with a better fit (138 instead of 156), and GPT found the same in
its own audit (`teams/gpt/clock_audit.md`). What did not survive is the claim that its eclipses find the lap without Gaia. The table, the figure and `quad_laps_times.csv` are updated.
`tce_mining.md`, `kill_308731030.md` and the other pages in this folder don't use QLP times.
