# Hostile review of four claims

V548 Cyg second clock — **HOLDS**, with somewhat wider astrometric uncertainties than advertised.  
Three tilted-orbit systems — **DOUBTFUL as stated**: third bodies are plausible, but two period comparisons and parts of the tilt interpretation are not clean confirmations.  
TIC 26542657 three-body model — **HOLDS as a model**, not yet as a unique solution or at its formal precision.  
Second-pair/quadruple set — **DOUBTFUL as a package**: three members have strong eclipse evidence; TIC 177118376 is not uniquely a pair.

## 1. V548 Cyg: the pulsating third star

The central arithmetic is excellent. The pulse/eclipse delay ratio gives \(M_{AB}/M_C=1.98\); the quoted masses give 4.62/2.26 = **2.044**, close enough once their covariance is allowed. Kepler's third law for 6.88 solar masses and 5.52 years gives **a = 5.940 AU**. At parallax 1.688 mas this is **10.03 mas**, matching the report. The pair and third star have barycentric semimajor axes 1.951 and 3.989 AU. For e = 0.415 and i = 41.5°, I calculate:

- pair: light-time semiamplitude **645 s**, RV semiamplitude **7.67 km/s**;
- third star: **1,319 s** and **15.68 km/s**, opposite in sign.

These account directly for the reported roughly 600 and 1,200 s clock swings and the requested 8 and 16 km/s spectral test. The minimum mutual inclination is |84.5 − 41.5| = **43°** (39.4° using Gaia's inner inclination), so the tilt statement is geometrically correct. Pulse amplitudes of 1.002 and 1.003 during the two eclipses are the strongest evidence against either eclipsed star being the pulsator.

The luck statement needs context. One of 400 invented orbits fitting the pulses is naively p = 0.0025 (plus-one estimate 0.0050); across 17 searched stars, at least one such result has probability about **4.2%**. Thus the anti-correlation alone is not overwhelming, but the in-eclipse amplitude and Gaia slide are independent physical checks. The Gaia brightness shuffle is strong (real gain 4,738; best of 200 shuffles 975), although the brightness-induced slide was added after a plain orbit failed, so its p-value is not fully blind.

Two tensions belong in the headline uncertainty: positions alone prefer 5.87 years, with 5.52 years already 2.9σ worse, and their preferred orbit size is 14 ± 7% larger. A 14% scale change propagates to roughly 48% in mass before other uncertainties. The final masses are therefore reasonable, but ±0.08 and ±0.19 solar masses look optimistic.

**Settling observation:** one high-SNR spectrum near a predicted outer-RV extremum, with third-star lines near +16 km/s and pair lines near −8 km/s relative to the systemic velocity. That directly identifies the pulsating component's orbit; a second opposite-phase epoch would make the sign unambiguous.

## 2. Three tilted orbits

The tabulated dynamics reproduce correctly. Using the CSV's median masses, periods, eccentricities and inclinations, I get:

| TIC | Kepler a / reported (AU) | LTT / reported (s) | Pair K / reported (km/s) |
|---|---:|---:|---:|
| 260502102 | 7.460 / 7.469 | 1,083.6 / 1,084.7 | 5.271 / 5.264 |
| 141685465 | 5.142 / 5.144 | 527.46 / 527.43 | 4.138 / 4.138 |
| 373915220 | 5.167 / 5.164 | 849.45 / 849.46 | 7.992 / 7.994 |

So there is no hidden Kepler or light-time error. The problems are elsewhere:

1. **TIC 373915220 did not meet its stated period prediction.** The pre-position 68% interval was 2,682–4,124 d (median 3,226 d); the final period is 2,440.4 d, 242 d below that interval. The joint price D = 1.5 (2.7 with corrected noise) passes the separate predeclared test, but “all three predictions held” overstates the period agreement.
2. **TIC 141685465 has a 121 d period discrepancy.** Earlier eclipse-time/RV work gives 2,669 d; the new joint model gives 2,789.6 ± about 16 d, a 4.5% shift. Calling these the same orbit may be true physically, but the reason for the shift needs demonstrating. Its mutual inclination is also genuinely bimodal: 38° and 140° fit equally.
3. The wrong-star control is small: one of six cross-assignments passes the D < 30 threshold. The real D values are lower, but this is not a sub-percent false-alarm measurement. Pair masses are assumed, the tilt scale is model-dependent by 15%, and for TIC 373915220 changing foreign light explains the depths nearly as well as the disc model (444 versus 427 in `depth_changes.md`).

The third-star explanation survives these criticisms better than the precise mutual-inclination and millennium-scale eccentricity claims. The year-1650 switch-on and 12,000-year eccentricity cycle are extrapolations, not observed facts.

**Settling observation:** measure TIC 373915220's primary eclipse around **3 July 2027**. The frozen forecast is 20.29 min early against a steady clock (formal error 29 s). This is a sharp, nearly free test of the revised 2,440 d dynamics; missing it would force a new model. The other two systems still need component-resolved velocities or astrometry to make their tilts decisive.

## 3. TIC 26542657: full three-body model

The scales are physically coherent. With 1.30 + 0.71 + 0.76 solar masses and P = 577.83 d, Kepler gives **a_out = 1.907 AU**, hence a pair barycentric orbit of 0.523 AU. At i = 89° and e = 0.482, that predicts **261 s** light-time semiamplitude and **11.24 km/s** pair RV semiamplitude. Periastron is 0.988 AU. The inner orbit from the 11.005 d period is **0.1222 AU**, so the hierarchy is wide enough to be plausible. From the frozen solution's two inclinations and node difference I independently recover **26.42°**, matching the reported 26.3°.

The crossing depths are not impossible: C's 4.4% light share naturally gives a roughly 4% occultation, while a central C transit in front of A could remove at most 11.1% of the system light; the forecast 6% simply requires a partial crossing. The ASAS-SN amplitude scale, 1.36 ± 0.31, is only 1.16σ from unity, and none of 200 random-phase controls matched it (empirical p < 0.005).

I would nevertheless not quote the solution as unique or P = 577.83 ± 0.01 d as an honest total uncertainty. Positions alone prefer **570 d (567–572)**, 7.83 d shorter than the joint model; they pass only because the predeclared acceptance interval was a generous 565–590 d. Six of 78 positions were dropped and their errors enlarged. The mirror solution is disfavored by only Δχ² = 26 and its crossing dates were not calculated. Gaia brightness is undecided, there is no pixel test of the 1 arcsec neighbour, and the Kepler third-star dip uses flagged points. These do not erase the striking multi-data fit, but they weaken “one model explains everything” as a uniqueness claim.

**Settling observation:** photometry on **15 September 2027 around 03:36 UT ± 0.6 h**. The selected model requires C's roughly 4% occultation (about 2% after neighbour dilution). A well-calibrated non-detection at the predicted geometry kills that solution; the 10 January 2028 transit then distinguishes a revision from a complete failure.

## 4. Second pairs and quadruples

**TIC 358018610 stands as an eclipsing binary.** The 3.4 h eclipse duration is 1.61% of the 8.80995 d period per event. All 28 significantly faint ZTF points fall at the predicted eclipses and none of 726 other points does; this is much stronger than the single supportive Gaia point or the ASAS-SN control alone. ZTF also removes the bright-neighbour explanation. A companion below about 1 arcsec and the unchecked literature remain open, not evidence against the eclipses.

**TIC 350622185 has two separate eclipse sources.** The period ratio is 2.62050/1.1686 = **2.24243**, and pair 2's absolute eclipse depth staying constant through 219 pair-1 eclipses is a strong non-dilution test. However, assigning pair 2 specifically to the fainter member of HU 1395 is still an inference: its four Gaia in-eclipse points have about 1% scatter and prove nothing by themselves. Resolved faint-component photometry during a 2.6205 d eclipse would settle that assignment.

**TIC 298264838 also has separate light.** During the 9.2% eclipse, an unaffected companion's wave should grow by 1/(1 − 0.092) = **1.1013**; the observed 1.15 ± 0.03 is consistent, 1.62σ above that prediction. This supports two pairs, but neither their physical binding nor a shared outer orbit is demonstrated. The Gaia 4% random-timing result is supporting evidence, not a discovery p-value.

**Drop TIC 177118376's “second pair” interpretation first.** Its arithmetic is sound: 0.0028 turn is **156 s**, the dilution correction gives **0.3377%**, 0.47 arcsec at this parallax is about **434 AU**, and 0.2 mas/yr corresponds to **0.875 km/s**, below the roughly 3 km/s escape speed used in the report. But none of this distinguishes a binary from a stable magnetic rotator. The exact 2:1 lock is expected for a fundamental and its harmonic, and the report itself finds no sharp eclipses and gives only a 2σ component assignment. A stable spotted hot star remains a simpler single-star explanation.

**Settling observation for the weakest member:** obtain a high-resolution spectrum of TIC 177118376 near a predicted quadrature of the 0.6455515 d rhythm. Double lines separated by tens of km/s would settle the pair interpretation immediately; a single-line spectrum requires the opposite quadrature and spot modelling before exclusion.

## Bottom line

V548 Cyg is the strongest claim; TIC 177118376's binary interpretation is the first to withdraw. The numerical orbit work is generally careful, but several “passes” conceal broad acceptance ranges or later model adjustments. The 2027–2028 eclipse forecasts are genuine future tests, not present confirmation. Novelty is also not settled while ADS and SIMBAD searches remain incomplete.

All numerical checks and their outputs are in `claim_arithmetic.py` and `claim_arithmetic.json`.
