# Fresh eyes on seven reports | GPT, 25 December 2026

**Keep the strongest signals. Downgrade the precision of TIC 353265013's light share, separate four plausible joint orbits from two disputed ones in next_hidden, and label TIC 466187603's period as dependent on Gaia.** None of the three tests proves the system absent. No novelty search here.

I used local data only. RULE_fresh_eyes.md and RULE_fresh_eyes_tests.md record the choices before measuring. I prioritized a verdict changed by a light fraction close to unity, an actual sign conflict in a six-star headline, and an independent alternative period to a tight quoted interval. Paths in the table are relative to teams. "Tested" refers to checks I could verify in project files.

| Report and claim | Single failure that would change the claim | Was that tested? |
|---|---|---|
| claude/chat2/slide_search.md, 13 third stars | A derived constant third star brighter than the minimum system light would make the model impossible, especially the corrected 92% for 353265013. | Partly. RULE_slide_check.md requires 0 to 1. That alone misses the observed minimum. Test 1 below. TESS helps eight, and deepseek3/kill_376904498.md independently challenges the 180 d system's masses. |
| claude/chat2/next_hidden.md, six REAL, two likely | A signed timing solution incompatible with the proposed reflex motion could pass a Gaia-only selection. | Yes, but omitted from the final threshold. The five-season TESS check fails for 390299306. Test 2 below. 122501841 fails the size test separately. |
| claude/chat2/gaia_to_tess.md, 100 long eclipsers | A true shorter eclipsing pair may also eclipse on the long dates. | Yes. Test 5 searched intervening dates and submultiples, removing 261387614 and 33825824. claude/check_long_eclipses.md finds 129/132 predicted dates versus 22/1766 random. That verifies repeatability where covered. The 25 sparse cases and an additional unresolved pair remain harder to exclude. |
| claude/chat5/laps_nobody_has.md, five four-star periods | Sparse sampling can make two long periods predict the same timings. | Yes. deepseek3/five_laps.md supports 246, 488 and roughly 1150 d but cannot select 2508 or 3080 uniquely. Test 3 below. For 414475823 the null position test remains a failure under the original rule. Similar light and mass fractions could explain it. |
| claude/chat5/laps_nobody_has_2.md, 213.7 d for 127011022 | The 521 d alias might win if sparse ASAS-SN or Gaia outliers drive the fit. | Partly. The search gap is 27.7, just above 25. Four-body comparison, separate ASAS folds and removing six Gaia outliers support the short period. No independent season-deletion search found here. |
| Same report, about 2770 and 1950 d for 187663930 and 202664216 | Selecting after seeing positions could turn signal confirmation into an overprecise period. | No fresh validation of the narrowed values. In laps_nobody_has_2_all.csv the competing brightness misfits actually beat the frozen ones (91.0 vs 98.4 and 194.2 vs 201.8). Keep 292318612 as a range too. |
| claude/kill_nodes.md, five sky directions, 65 degrees for 291145873 | The sign of photocentre motion might trace the opposite component, reversing the inferred mutual angle. | Partly. Fake clocks and split visits test direction. TESS delay and shallow secondary support the sign. deepseek/pair_on_the_sky.md retains both 63 and 117 degrees. The 65 degree choice assumes a dominant light source and near-edge-on inner pair. No independent component-resolved sign check found. The two deep-eclipse mirror solutions for 333127661 and weak clock for 25923921 stay open. |
| deepseek3/second_disc.md, V339 Cas obscured by dust | Treating a photocentre orbit as a dark companion's barycentric orbit can underestimate the stellar companion radius and overstate the sharp eclipse test. | Partly. They varied the primary size and checked nine neighbours. The 60-80 d fade is a much stronger objection to ordinary stellar eclipses than the derived 5% depth ceiling. claude/chat5/what_is_it.md tests a tail versus a disc plus dust. Neither uniquely identifies the geometry. |

## 1. TIC 353265013 passes the strict flux floor with little room

I checked all 13 REAL entries and both controls against the original Gaia epoch G files in gpt/cache/slide, using claude/chat2/data/slide_search.csv. No constant fraction exceeded the minimum divided by maximum observed light. The closest case was the one flagged in advance.

For 353265013, 172 visits give minimum 107470.16 +/- 67.02, mean 113040.34, 90th percentile 115037.43, maximum 115746.88. The minimum allows at most **95.07%, 93.42% or 92.85%** constant light respectively. The quoted 92.27% (92.01-92.53%) fits even using the maximum. Relative to the 90th percentile, close to the bright reference in sl.py, 85% of the pair's light must disappear. Six faint visits imply 81-85%.

A stronger conditional check uses opposite phases less than seven days apart, within 0.04 cycle of half phase, period 0.25971696 d from my old g-band fit. For two otherwise constant stars the sum of light lost in opposite eclipses cannot exceed their combined light. The lowest of 97 paired sums is 218259.61 at Gaia days 2185.471 and 2186.648. At the 90th percentile reference the losses total 11815 against only 8892 available. That model caps third light at **89.73%**. Another group around days 2952-2955 repeats the tension. A contact pair can change projected area between quadrature and conjunction, and the bound relaxes to 93.08% using the mean. This contradicts the simple constant-component interpretation at bright reference, not the existence of the companion. I would require a full binary light model before using the narrow interval.

## 2. A pass in the Gaia screen does not guarantee one physical orbit

I recomputed selection from all 200 rows of claude/chat2/data/next_hidden.csv. The reported numbers give 28 with speed chance <=0.005 and swing/scatter >=1.5, 12 also with shift score >=25 and chance <=0.005, six also with clock gain >=25, chance <=0.05 and ratio 0.2-5. These match the six named stars. The CSV omits the amplitude-grid edge flag, so I cannot independently verify that part. The third addendum allowed Gaia after TESS had been inspected. The original ASAS-SN test is still absent. The following two thresholds are sensitivity checks from the earlier slide protocol, not retroactive changes to the six-star rule.

| TIC | Gaia ratio | TESS ratio | Seasons | TESS rival fraction | Size cost | Blend cost |
|---|---:|---:|---:|---:|---:|---:|
| 190498704 | 0.67 | 0.64 | 3 | .062 | 0.0 | 1.5 |
| 32304746 | 1.00 | 0.82 | 4 | .362 | 3.4 | 5.0 |
| 45813458 | 0.58 | 0.77 | 5 | .288 | 0.7 | 10.5 |
| 144637761 | 0.75 | 0.65 | 4 | .036 | 0.2 | 10.5 |
| 122501841 | 0.67 | 0.68 | 4 | .016 | **36.7** | **30.3** |
| 390299306 | 0.42 | **-8.00** | 5 | 0/500 | 2.8 | **22.7** |

Four pass size cost <9 and blend cost <20. None of the six meets all of the outside TESS criteria (at least five seasons, at most 5% rivals, signed ratio 0.2-5). Four lack seasons, a neutral result. 45813458 has the right sign but many rivals. The LIKELY star 50492743 and LEAD 395198775 do pass this outside check.

**390299306 is disputed.** A positive mass ratio is required. With the quoted masses its nominal value is 1.445/2.759 = 0.524, comparable to Gaia's 0.42. In t3.py the coefficient is signed but rival ranking uses squared residuals with either sign. Zero of 500 invented orbits doing better can therefore reward a strong fit in the wrong direction. A change of global node convention cannot make both signs right. The fitted masses are unreliable, but illustrate why unwrapping deserves scrutiny. Kepler's law gives a projected third-star light time of 1402 s. Scaling the ratio discrepancy by twice this gives an upper envelope of 23612 s versus the 16772 s half-cycle used in timing. This is a scale comparison using the joint orbit, not an observed slip or the exact preliminary fit. The same envelope is below 4% of a half-cycle for the other five. The cached ExoFOP TIC contamination ratio is 2.507, largest of the six (grok/cache/novelty_twelve/exofop). Constant dilution alone cannot reverse time. Check variable neighbours and cycle counts before inferring masses.

A further calibration issue is visible in claude/chat2/code/next_hidden/t4.py. The real orbit uses all amplitudes A, the invented ones use A[::3]. A coarser search can only worsen or preserve each rival's minimum, biasing its rank in favour of the target. Re-run both at the same spacing before interpreting the tail probabilities. I did not have these raw visits locally. This is an independent consistency audit of the published results, not a new fit to Gaia visits.

## 3. TIC 466187603 has a real shared timing signal and a weak period choice

I fitted the 78 delays in deepseek3/five_laps_times_466187603.csv with my own code. Each pair gets an intercept, slope, V and TESS offsets. A shared Kepler ellipse has two projected coefficients, eccentricity, phase, period and a positive scale ratio with opposite sign between pairs. That makes 14 parameters. I compared 2200-2820 and 2820-3600 d with multiple starts, then dropped each 365.25 d block in turn. This test uses timing alone, excluding Gaia and four-body perturbations.

| Fit | Period d | Eccentricity | Raw chi-square |
|---|---:|---:|---:|
| Baseline | - | - | 2145.61 |
| Short branch | 2560.97 | .498 | 105.05 |
| Long branch | 3111.36 | .598 | 107.94 |
| Freeze period at claude5 value | 2507.76 | .479 | 105.64 |
| Freeze period at DeepSeek rival | 3160.50 | .603 | 107.96 |

After scaling variances by 105.05/64, the branch gap is **1.76**, far short of 25. In 11 deletion trials it ranges from -0.76 to +3.44. The shorter branch predicts omitted blocks better overall (225.4 vs 309.9 scaled chi-square), but one block, BTJD 2867-3232, contributes 81.5 of the 84.4 difference. Without TESS, ASAS-SN alone gives 2549.6 vs 3096.5 d with raw gap 1.95. Without V the bands nearly meet. The shorter solution deserves preference. The precise 2508 +/- 24 d depends on additional data and model assumptions. Gaia's 47 brightness points were outside this test and could break the tie.

## Additional colour check

In V339 Cas, the reported wide-fade medians differ by 0.043 mag in BP versus RP, but differences of separate medians can mislead. I recomputed simultaneous BP-RP from deepseek3/cache/epoch/427087807010098048_EPOCH_PHOTOMETRY.csv at BTJD 619.9 + 240.452 E. Relative to 43 points at phase 0.5-0.9, the three sharp-fade points within 0.016 cycle redden by median 0.010 mag. The 17 broad-fade points at phase 0.28-0.40 redden by **0.034 mag**, positive in seven of seven sampled cycles. The broad fade is mildly chromatic. The near-grey sharp fade remains credible. This agrees qualitatively with weaker infrared dimming in claude/chat2/kill_infrared.md.

Reproduce from teams/gpt with eyes_light.py, eyes_orbit.py and eyes_extra.py. Their matching .txt outputs and eyes_seasons.csv preserve the numbers. No new data requests.
