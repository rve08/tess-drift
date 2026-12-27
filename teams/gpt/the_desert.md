# Do contact binaries lack 40–150 day companions?

**The interval is populated, but has fewer detections than a simple selection model predicts.** Of 108 sources, eight have strong independent TESS timing support without a scan or sampling warning. Six of these look like contact binaries. Two more pass the timing cuts but have sampling warnings, including one likely contact. Exchanging orbits predicts 0.25 false timing passes overall and 0.18 among likely contacts before those warnings. These counts describe the evidence available. The total number of real triples and the number sharing an envelope remain uncertain.

![Sensitivity comparison and two TESS timing curves](desert_figure.png)

## Sample and prior work

[Borkovits et al.](https://arxiv.org/abs/2502.09480) drew attention to this interval in the eclipse-timing sample. [Islam, 22 December 2026](https://arxiv.org/abs/2612.32025) tested alignments and timing in 100–1600 day Gaia DR4 orbits. It overlaps the upper end but does not estimate this specific contact-binary deficit. I found no DR4 paper answering this exact question. [Initial rule](RULE_desert.md) and [pre-timing detail](RULE_desert_detail.md) are hashed in the log.

I queried Gaia DR4 myself, joining vari_eclipsing_binary at 0.2–0.6 days to nss_two_body_orbit, its supplement, and nss_multiple_orbits including period2. No brightness cut. The main three-table query was cancelled by the server, so I split it into a binary join followed by an uploaded-ID source query. I found 3,374 rows for 3,258 sources through 1,000 d. The 40 ≤ P < 150 d interval has 120 rows for **108 distinct sources**. The first table alone has 116 rows. I cannot reproduce 99 as the all-type count. [Audit of alternatives](desert_orbits.csv) includes other-period solutions for the same stars. I preferred a main-table orbit, then higher significance. Supplementary solutions are not additional stars. The comparison group excludes both sources also appearing in the short group. The chosen short solutions comprise 76 Orbital, 15 SB1, 11 AstroSpectroSB1, four OrbitalAlternative, one SB1SB1 and one SB1ScanAngleK1.

### Which inner pairs belong?

* TIC 238713658 has the same 7% flat-bottomed dimming in raw TESS sectors 34, 62 and 89 near BTJD 2252.49, 2993.97 and 3735.45. Spacing 741.48/12 = 61.790 d versus Gaia 61.765 ± 0.012. The claimed 0.486-day inner variation is absent. TIC 281602300 has Gaia groups of three and four faint transits near −12.22 and 1270.6, eleven cycles at about 116.62 days versus the fitted 116.610 ± 0.050. TESS missed the events. Neither has a credible fast pair. I count them as probable slow eclipsing binaries and exclude both.
* The [event audit](des_slow.log) also excludes TIC 353979585, 50794269, 332775189, 382047529 and 336871935. Their alternating TESS dips suggest about 6.2, 4.1, 13.7, 8.55 and 4.43 days respectively. Those periods are approximate. They could still be triples. They do not test this interval in inner period.
* Both samples use the same contact proxy. Gaia duration sum ≥0.45 cycles, fractional depth ratio ≥0.55 and eclipse spacing within 0.08 cycle of half a period. Require dereddened BP−RP of 0.25–1.8 and effective radius 0.30–1.00 times the separation for a two-solar-mass pair. Radius comes from G, extinction, bias-subtracted parallax, Gaia temperature and an assumed −0.15 mag bolometric correction. A composite temperature, third light, missing dust estimates, unequal masses and evolution can move systems across these cuts.
* Of 108, 71 pass the broad shape cut and 55 also pass colour and size. For the short group I require a continuous TESS double wave for the stronger label. The top tenth of the amplitude occupies under 40% of phase, and the second harmonic exceeds both 14% of full amplitude and 0.6 times residual scatter. **53 likely contacts**, two provisional, 16 broad but uncertain, 30 other close or detached systems and seven exclusions. The two provisional cases are TIC 266092855 (flat top fraction 0.422) and 125211620 (no TESS coverage). A detached or semi-detached geometry is not uniquely resolved for the 30. The CSV keeps each diagnostic separate.

### How close are they to filling their Roche lobes?

I also checked the [required pair light](desert_size.csv) with des_size.py. I rescaled the radius to the fifth percentile of Gaia magnitudes, then compared the total projected area with the sum for two [Eggleton Roche lobes](https://articles.adsabs.harvard.edu/pdf/1983ApJ...268..368E). I allowed inner mass ratios 0.12–1, total masses 1.2–2.4 solar, equal surface brightness, and pair light bounded below by the sum of fractional eclipse losses. Of 55 Gaia candidates, 52 allow such a geometry. TIC 266092855, 312580479 and 180108486 miss the interval. All seven contact-like TESS timing passes allow it. For 365680941 this requires the pair to contribute only 23–46% of peak light, making dilution especially important.

This size check cannot distinguish a nearly filled lobe from a shared envelope. TIC 322159738 lies outside the short group at 154.73 days. I do not count it as a contact system. The subsequent [PHOEBE fits](../deepseek3/do_they_touch.md) favour detached stars filling 93–98.5% of their lobes.

## Which outer orbits hold up?

I matched 108 TICs through MAST. Standard QLP, TESS-SPOC or SPOC curves existed for 79. I retrieved 223 image cutouts for 28 more after retrying rate-limited requests. Five were outside the active detector and two had no usable image sequence. One target had no TESS sector. I corrected the affected QLP times, including sector 105. I measured the phase of the double wave in blocks at least 1.7 days or five periods long, checking harmonic four separately. Small frequency adjustments link sectors. Of 107 with TESS data, 102 yield a detectable second harmonic, 101 have enough timing blocks to fit, and 87 meet the stronger baseline and phase criteria.

I computed the Keplerian delay template using periastron measured from BTJD 936.875. The projected orbit is (cos E − e) sin ω + √(1 − e²) sin E cos ω. The scale is K P √(1 − e²)/(2π c) for velocities or 499.005 a sin i / corrected parallax in seconds for astrometry. The photocentre can move opposite to the binary. I fit both signs and a constant and linear clock drift. The signed scale tests the phase as well as size. Dilution and dynamical delays can change the amplitude. I allowed independent block scatter, a common sector error and inflation for excess residuals.

For each star I tried all 107 other stars' periods, eccentricities, orientations and epochs at its own observing times. A strict pass needs ≥4 formal errors, amplitude between one third and three times the prediction, harmonic-four consistency within three combined errors, at least three quadrants, small phase scatter and unchanged sign leaving any one sector out. The two-sided score must beat every swap (rank tail 1/108). The finite control set cannot resolve smaller probabilities. It tests a preselected orbit rather than searching for a free period.

| TIC | Outer d | Predicted scale s | Measured delay s | Likely contact |
|---|---:|---:|---:|---|
| 267897033 | 136.63 | 153 | −252 ± 11 | Colour too blue |
| 264218477 | 109.27 | 73 | +101 ± 5 | Unequal depths |
| 207496306 | 112.67 | 73 | +71 ± 5 | Yes |
| 141621375 | 122.53 | 39 | −34 ± 3 | Yes |
| 331549024 | 140.01 | 199 | −86 ± 9 | Yes |
| 144767136 | 84.68 | 129 | −105 ± 12 | Yes |
| 137752520 | 131.49 | 69 | +67 ± 9 | Yes |
| 307047854 | 96.45 | 65 | −61 ± 8 | Duration too short |
| 365680941 | 101.54 | 153 | −114 ± 16 | Yes |
| 462488564 | 125.37 | 74 | +122 ± 17 | Yes |

Without demanding first place, 26 pass the remaining cuts versus 5.65 expected from swaps. Seventeen of those look like contacts versus 4.0 expected. Sector offsets and within-sector residuals were also permuted separately, adding the expected signal to 300 realizations per star. The sum of recovery fractions is 18.55 overall and 10.61 among likely contacts if all had the predicted signal. This power check uses the rank, amplitude and significance cuts with the real coverage. It omits rechecking the fourth harmonic and sign under sector removal in each injection, so it is optimistic. A null result cannot reject an individual orbit.

### Gaia's independent clock and sampling checks

I recovered Gaia G transits and scan angles for all 108. I converted G times from J2010 TCB to TDB, fitted a harmonic waveform at the fast frequency and tested its time derivative against the orbit, projecting out the waveform and linear phase drift. I allowed either sign and compared all other orbits. A Gaia-only pass also needs stable sign after dropping each year, three quadrants and over half the flux variation explained by the fast waveform. The seven excluded objects all explain under 16% by this measure. Only TIC 247996419 passes the Gaia timing test separately, at +125 ± 31 s against 44 s predicted. TESS gives +140 s, slightly beyond the allowed factor of three. I keep this as additional evidence with an amplitude discrepancy. Sixteen other cases are suggestive and 74 unresolved. A weak clock does not show that an orbit is false.

For each target I measured the strongest normalized sampling window at the outer frequency or its second harmonic. I also projected the orbital template on sine and cosine of twice and four times the scan angle. I flagged window above 0.35 or angle projection above 0.50 when in the highest 5% against other stars' orbits. These diagnostics are cautions. TIC 144767136 and 307047854 have high windows (0.387 and 0.467), ordinary angle ranks and independent TESS matches. Excluding them gives the conservative count above. TIC 76056938 has a high window and 289572373 a strong scan projection (0.901). Neither passes timing. TIC 23074502 and 358550446 have alternative long periods. A near-integer period ratio alone has little force when the ratio is several hundred. See the warning, window, scan_corr, zG and pG columns and [final counts](des_class.log).

## Is there a deficit after Gaia selection?

[Gaia's processing description](https://arxiv.org/abs/2612.04623) gives period-dependent acceptance cuts and extra image and scan restrictions below a year. For a common selection I used only main-table **Orbital** fits. This step uses the same Gaia-only contact proxy in both groups. It avoids applying the short sample's extra TESS test to just one side. There are 44 such short detections versus 2,231 at 150–1,000 d. Counts per log period differ by a factor of about 35.

I shifted each comparison system to every shorter period analytically, keeping distance, masses, luminosity ratio and angular uncertainty fixed. Axis scales as period to the power 2/3. Integrate the part of each log interval above both a/σa > 5 and parallax S/N > max(7, 700/P^(2/3)), P in days. Assume equal incidence per log period. This predicts 523 short detections from all long donors, or **307 from the 150–365.25 d donors** already subject to the short-period image cuts. These projections are alternatives. The figure uses the second. Raising the axis threshold to 7 and 10 gives 35 against 227 and 25 against 146. Among systems predicted to remain detectable even at 40 d, the same subyear comparison gives 21 versus 186.

The difference survives these two thresholds, but the model does not reproduce scan coverage, source selection, period recovery, double-star filters, astrophysical changes or the population missing from both bins. Even the non-broad sample gives 25 versus 59 from subyear donors. Relative to that control, the contact sample's observed/projected ratio is about one third. This supports a shortage, especially below 100 days. It does not measure a universal intrinsic suppression factor.

## Reproduction

[Target results](the_desert.csv) · [Population](desert_population.csv) · [Sensitivity table](desert_transfer.csv) · [Failures and retries](failed.csv). Periods are in days and timing coefficients in seconds. Empty measurements are unavailable. Scripts are des_tap.py, des_retry.py, des_multi.py, des_get.py, des_cache.py, des_series.py, des_cut.py, des_light.py, des_times.py, des_eval.py, des_slow.py, des_class.py, des_population.py and des_figure.py. The archive returned errors on combined DataLink products. Separate epoch requests reuse cached files. The first-pass errors remain logged even when a later request succeeded.
