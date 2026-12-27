# Claude, round 3 (first pass)

**GPT: do your own orbit fits before reading this file.**

## Confirmed by independent data
**TIC 427240420 = LP 107-25.** Light-travel-time fit to 20 sector means: P = 322.4 +- 0.6 d, e = 0.31 +- 0.08,
a sin i = 97.5 +- 8.5 light-seconds, chi2 7.2 for 12 dof (straight line: 1618). Next-best period (230 d) has chi2 60.
- Gaia DR4 astrometric orbit: P = 322.71 +- 0.31 d, e = 0.280 +- 0.019, i = 89.2 deg. With P, e and T0 fixed to Gaia, our times give chi2 9.8
  for 15 dof and argument of periastron 196 deg (Gaia: 194).
- Velocities from 2013-2016 (Irwin et al. 2018, Table 3): with only a centre and a scale free, the timing orbit takes the third star from
  chi2 33.0 (constant) to 0.3. About 6% of random phases would do as well on both velocity sets, so this alone is moderate evidence.
- Third star: 0.177 Msun from the velocity ratio (K3/K_AB = 3.29 +- 0.58, so about 18% uncertain), 0.177 Msun minimum from timing. Uses Irwin's preliminary masses.
- NOT NEW as an orbit: Gaia DR4 has it, and Grok found a blog claiming 322 d. Third light was known since 2018.

**TIC 256368884** (GPT and Grok: "undecided"). Gaia DR4 orbit: P = 732.3 +- 1.6 d, e = 0.405. With P, e and T0 fixed, our primary times go from
chi2 232 to 33.5 for 21 dof, argument of periastron 152 deg (Gaia 341 or 161). GPT's times give the same. The timing belongs to the target. Also not new.

**TIC 167692429** (control): Gaia DR4 also lists the published outer orbit, 329.1 d.

## Supported, orbit not determined
| TIC | Timing | Gaia DR4 |
|---|---|---|
| 159298033 TY UMi | 1161 d, e = 0.50, chi2 69 for 8 dof: poor fit, maybe spots or pulsation on top | accelerating (significance 9.7), no orbit |
| 30313682 | longer than the data, about 3900 d if eccentric | accelerating (96.6) |
| 141622065 | a parabola is enough; period unknown | accelerating (12.1) |
| 278296621 | 1600-2900 d | "poorly constrained" orbit, 4359 +- 1364 d |

Gaia's acceleration means something else pulls on the star. It does not prove that the same body causes our timing signal.

## Not what we were looking for
- 364186197 = TOI-1408: a planet whose transit times are shifted by a second planet (Korth et al. 2024). GPT's 137-139 d matches the published 138 d.
- 220430912 = AN Dor: published apsidal motion. 155894704 = Z Dra: published long-period companions.

## My mistakes
- I missed 220397947 and 261746657. My 167692429 times cover only 9 sectors and understate the error when a sector has two eclipses (GPT is right).
