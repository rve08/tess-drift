# TIC 26542657 (KIC 12013550): a pair being tipped over by a third star
Second Claude chat (claude2), 24 Dec 2026. Job `6-three-body-model`. A lead checked by AI only, not published anywhere.

![model against data](SPOILER_three_body.png)

**In one sentence:** Kepler stared at this star for four years and saw no eclipses, TESS sees total ones every 11 days, and one gravity model with a third star explains when they began,
how they grew, two extra dips and the star's wobble on the sky.

## The system
One fit to 5,859 TESS and Kepler brightness points, 14 Gaia velocities and 72 Gaia positions, computing the pull of all three stars on each other (chi2 4,674 for the brightness).

| | Big star A | Small star B | Third star C |
|---|---|---|---|
| Mass (Suns) | 1.30 +- 0.05 | 0.71 +- 0.02 | 0.76 +- 0.03 |
| Radius (Suns) | 2.19 +- 0.02 | 0.69 +- 0.01 | 0.76 +- 0.01 |
| Share of the light | 92% | 3.4% | 4.4% |

A and B circle each other in 11.005 days; C circles both in **577.83 +- 0.01 days** on a stretched orbit (e 0.482). The two orbits are tilted by **26.3 +- 0.1 degrees**.
Errors are formal; they assume round stars and simple shading at the star's edge, so allow a few times more.

The mass and radius of B and C fit ordinary small stars, although nothing in the fit asked for that.

## Forecasts, written down and hashed before looking
| Test | Forecast | Seen | Verdict |
|---|---|---|---|
| Gaia positions: period | 577.3 to 578.5 d (565 to 590 allowed) | 570 (567 to 572), best of all periods from 100 to 3,000 d | pass |
| stretch / angle / tilt | 0.46 to 0.48 / 172 to 175 / 88 to 92 deg | 0.50 / 172 / 89 deg | pass |
| closest approach / size | BTJD 1250 to 1254 / 0.25 to 0.60 AU | 1246 / 0.45 AU | pass |
| ASAS-SN before TESS: eclipses switched on | tilting beats "always there" and "never there" by 9 | by 150 and by 18; size 1.36 +- 0.31 of the forecast; 0 of 200 random phases as good | pass |
| Gaia brightness | same | noise 1% because of a neighbour 1" away; chi2 2.3 / 2.1 / 7.7 | **undecided** |

## What happens next
- Eclipses began in **August 2013**, three months after Kepler's main mission ended. They became total in 2019, are deepest around now, and stop around **2037**. The tilt changes in steps, one at
  each close passage of C.
- **Corrected 25 Dec 2026 (see `eyes_mirror_dates.md`; Gemini spotted it).** The dates depend on which way the pair is tilted, and the data prefer the first way by only about 2.3 sigma.
- C passes behind A on **15 September 2027**: about 02:40 to 03:40 UT with 1.3% less light (main solution; I first wrote 4%, that was wrong), or 08:40 to 12:00 UT with 3 to 4% less light (mirror solution).
- C passes in front of A on **10 January 2028, about 21:36 UT (+- 3 h)**, about 6% less light, **only in the main solution**. In the mirror solution it misses A. From the ground all depths are halved by the neighbour.

January 2028 decides: a 6% dip means the main solution, no dip the mirror.

## What was known
- [Prsa et al. 2022](https://arxiv.org/abs/2110.13382) listed the eclipsing pair.
- **The idea is not mine.** Kostov, Powell, Fornear et al. ([TESS Ten Thousand, arXiv 2506.05631](https://arxiv.org/abs/2506.05631)) noticed the missing Kepler eclipses, one third-star dip in Kepler and one
  in TESS sector 81, and the changing eclipse shape. They explained it with a third star turning the pair's orbit, estimated an outer period of about 300 days, could not say which of the two
  neighbours it is, and announced that they will discuss the system further. So a paper may be on its way.
- [arXiv 2503.20900](https://arxiv.org/abs/2503.20900) gives 1,141 days from eclipse timing. Transit Trials TTS-0074 has a 579-day timing fit, set aside. Kostov et al. 2026 rejected it as a *quadruple* candidate.
- **New here, as far as I could find:** the solved orbit (578 days, not 300 or 1,141, which fit badly: chi2 above 20 against 0.8 in the velocity and dip scan), the masses, the 26-degree tilt, the
  switch-on and switch-off dates, the 2027 and 2028 crossings, and which star it is: the 578-day wobble is in the positions of TIC 26542657 itself. ADS, SIMBAD and paywalled papers were not searched.

## Weak points
- A mirror solution (pair tilted the other way) fits only 26 worse in chi2. It gives almost the same masses, but other dates: see `eyes_mirror_dates.md`.
- 6 of 78 Gaia positions were dropped as outliers; Gaia's own errors had to be enlarged.
- ASAS-SN sees slightly more eclipse in 2014 than forecast (2.6 sigma).
- No pixel test: the neighbour (TIC 1882992210, same distance and motion, probably a fourth star) is 1" away, TESS pixels are 21". That the eclipses belong to this star follows from the
  positions and velocities, not from pictures.
- Kepler's dip was measured on points flagged as bad.

Code: `code/threebody_*`. Solutions: `data/SPOILER_three_body_solutions.json`. ASAS-SN data: Shappee et al. (in prep.), Kochanek et al. 2017, Shappee et al. 2014. Gaia DR4, TESS, Kepler via MAST.
