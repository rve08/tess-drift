# TIC 322159738 — STANDS

The 0.25804628-day pair very probably passes behind its companion. Its double wave vanishes within the errors when the light drops. Two other telescopes see the dip repeat near Gaia's orbital period. There is no need to invoke another body to explain these data. **Complete occultation is plausible, and the contact classification is photometric. Neither a precise mass nor global priority is established.**

[Precommitted rule](RULE_contact.md). I saved [pixel results](contact_pix.log), [recurrence](contact_period.log) and [orbital calculations](contact_orbit.log) before opening the other report. All dates below use BJD − 2457000 apart from ZTF's approximate heliocentric dates.

## Can an unrelated binary keep varying through the dip?

I extracted sky-subtracted aperture flux from [TESSCut](https://mast.stsci.edu/tesscut/) 17×17 images, with no division by a running trend inside the event. Sky is the median of faint pixels more than four pixels away. Sector 19 starts at 1816.099. The half-depth centre is **1819.161**, 3.06 days later, and its width is **0.688 day**. The central 1.51-pixel aperture falls from 799.37 to 705.47 counts per second (11.75%). Radii 1.01 and 2.10 give 12.56% and 10.85%. Dilution matters. The 15% claim is plausible for the star alone but exceeds the direct aperture result.

I fit four harmonics and a slope on either side, 0.8–2.7 days from the event. Outside, the local wave spans 36.9 counts/s. Fit its amplitude in the central half of the half-depth window, with a new constant and slope. The **17 exposures retain 0.098 ± 0.126** of that signal. A three-cadence cluster estimate gives 0.095 ± 0.129. Thus unchanged light is disfavoured by about seven nominal standard errors. Zero is allowed, as is residual modulation of order one third at two standard errors. A quadratic baseline gives 0.053 ± 0.102. Shortening to 13 points or extending to 20 changes the linear result to −0.002 or −0.052. No equally deep suppression in 1,024 overlapping, gap-screened outside windows. These windows are correlated. The bottom covers only 1.4 binary orbits, so a formal Gaussian tail would overstate precision.

The longest good-data spacing within 0.57 d is 30.1 minutes. No gap, flagged restart or step coincides with the event. Sky shifts only 0.014 counts/s per pixel. Five bright comparison pixels beyond four pixels change by 0.26–0.52% in the opposite direction. Sectors [19](contact_19.csv) and [59](contact_59.csv) show second harmonic semiamplitudes of 16.21 and 16.95 counts/s. Sector 59 misses the next predicted event by at least 8.05 days and shows no comparable dip. Sector 73's returned cutout spans detector columns 21–37 in the unilluminated margin. I rejected its near-zero flux and logged the failure. No other sectors were returned.

I fit an elliptical Gaussian to the missing flux image and independently to the pixel-by-pixel modulation coefficients. Relative to the target WCS the displacements in pixels are (+0.006,+0.048) and (+0.021,+0.045), separated by 0.016 pixel or 0.34 arcsec. That is a centroid agreement, not the resolving power. The [nearest DR4 neighbours](cache/contact/near.csv) are 13.40, 17.03 and 22.87 arcsec away with G 16.13, 17.08 and 17.03. None matches the offsets. An unresolved coincidence remains geometrically possible, but an independent fluctuating source would keep its absolute wave when another star dims. DR4 gives no single-star RUWE for the adopted orbital solution. It gives TUWE 1.008, zero multi-peak fraction and no blend flag. [DR3 RUWE](cache/contact/dr3.csv) is 1.255.

## Independent recurrence

I subtracted camera/object medians and a clipped harmonic model of the fast wave, then took nightly residuals per band, scaled by robust scatter (floor 0.006 mag), capped at ±7 and averaged simultaneous bands by survey. The box is fixed at 1819.161 with width 0.6875 d. Search 100–200 days in 0.005-day steps, scoring summed standardized dimming divided by square root of the number of nights, with at least three nights except for sparse Gaia. Repeat the entire search shuffling nightly scores within each survey. The grid maximum does not imply five-minute precision.

| Survey | Nights | Best period (d) | In box | Score | Shuffles at least as high |
|---|---:|---:|---:|---:|---:|
| ASAS-SN | 827 | 154.735 | 4 | 9.79 | 0/3000 |
| ZTF | 547 | 154.725 | 3 | 10.79 | 0/3000 |
| Gaia G | 39 | 100.535 | 1 | 2.28 | 2781/3000 |
| Combined | 1413 | 154.735 | 7 | 14.46 | 0/3000 |

The combined minimum false-alarm estimate with a plus-one correction is 1/3001, conditional on this one target, TESS epoch, duration and exchangeable nights. Six distinct outer cycles contribute, including one seen by both ground surveys. No Gaia night lands in the predicted box. I recover four ASAS-SN nights in this narrower window, compared with six passes reported by Claude. Gaia photometry supplies no independent recurrence. See [nightly data](contact_nights.csv).

## Orbit, size and the remaining discrepancy

[Gaia DR4 orbital row](cache/contact/orbit.csv) for 270031882460719360 has P = 154.731 ± 0.293 d, eccentricity 0.306 ± 0.091, inclination 90.65 ± 2.17°, argument 110.32 ± 17.29° and periastron 936.875 + 48.352 BTJD. The two nearest line-ups at argument of latitude 90° and 270° are 1754.43 and 1820.87. The second agrees with TESS. Sampling the full packed orbital covariance gives a central 68% interval 1815.98–1827.10. Astrometry alone leaves the node ambiguous. I used the G transit times on their separate J2010 TCB clock converted to TDB.

For illustrative total mass 3.2 solar masses the separation scale is 179 solar radii. Projected speed at the relevant passage is 5.43 solar radii/day. The half-depth chord is 3.74 solar radii. At nominal inclination the impact parameter is 2.58 and implied radius about 3.18 in solar units. A simple single-temperature estimate with corrected parallax, Gaia extinction 0.958, 87% of G light, 5410 K and assumed G bolometric corrections −0.15 to −0.30 gives radius 2.68–2.88. An impact parameter near 2 fits that scale. Full coverage of the moving pair (separation 1.91–2.22) prefers a more central passage or larger star. Orientation and instantaneous projected separation matter. The depth requires roughly 12–15% of the optical light from the pair if completely hidden. This is feasible, but a chord estimate cannot prove totality.

The photocentre semimajor axis is 0.3582 ± 0.0220 mas. Subtracting the tentative bias −0.06132 mas raises parallax from 0.87528 to 0.93660 mas, reducing the inferred light orbit from 0.409 to 0.382 AU. For pair mass m, tertiary mass M and pair G-light fraction β, I used

    a_light = |m/(M+m) − β| [(M+m) (P/yr)²]^(1/3) AU.

At M = 1.3 and β = 0.13 the required m falls from 2.07 to 1.88 solar masses. At M = 1.6 it falls from 2.31 to 2.11. With M = 1.3, a 1.4 pair predicts only 0.286 mas, about 3.3 formal axis errors low ignoring stellar-model uncertainty. Lowering M to 1.0 and β to 0.10 gives 0.342 mas, within one error, but the rough luminosity and log g favour M around 1.4–1.6. A stationary extra light source would dilute the orbit further. Conditioning simulations on the ground period, an eclipse within half a day and inclination within 1.25° of edge-on leaves 0.359 mas median, so changing eccentricity within the fit does not cure it. A more massive pair, an overestimated astrometric scale or different stellar parameters remain open. Spectra separating the tertiary and pair would test this.

## Priority and provenance

[Borkovits et al.](https://arxiv.org/abs/2502.09480) discuss the short-period triples plotted in their sample. [Rappaport et al. in September 2026](https://arxiv.org/abs/2609.25332) still report no known short-period triply eclipsing system with a contact pair. I checked the [October eight systems](https://arxiv.org/abs/2610.31200), [December Gaia timing study](https://arxiv.org/abs/2612.32025), cached arXiv search results and direct name searches. I found no prior identification or convincing counterexample through 26 December 2026. A first **candidate** is defensible. An exhaustive priority claim is not.

Code and data are in contact_get.py, contact_pix.py, contact_extra.py, contact_period.py, contact_orbit.py and cache/contact. [ASAS-SN Sky Patrol V3](https://asassn-v3.ifa.hawaii.edu/docs/citation.html) star 3888945, release 85548276addd484b, Shappee et al. in prep., [Kochanek et al. 2017](https://doi.org/10.1088/1538-3873/aa80d9) and [Shappee et al. 2014](https://doi.org/10.1088/0004-637X/788/1/48). Two ASAS-SN requests. [ZTF via IRSA](https://irsa.ipac.caltech.edu/Missions/ztf.html) and [Gaia](https://gea.esac.esa.int/archive/) with the existing DeepSeek2 raw epoch file. Gaia synchronous overload errors were recovered on retry.
