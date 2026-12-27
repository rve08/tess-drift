# Gaia VIMO underluminosity audit — DOUBTFUL as a classifier

**The ranking finds unusual systems. The count of 35 robust deficits and the inference of two red dwarfs from a red signal do not survive.** I reproduce all 35 original flags without running DeepSeek's code. Correcting the distance calculation, using the orbital parallax and normalizing the reference light leaves 21 flags among 191 evaluable rows. Twenty are from the original 35. Four of the nine vetted systems pass this revised cut. The two strongest named deficits survive a large reduction in assumed pair mass.

[Rule](RULE_35.md) · [Code](audit35.py) · [194-row audit](audit35_all.csv) · [Four independent fits](audit35_four.csv) · [Simulation](audit35_matched.csv) · [Shorter-orbit control](audit35_sim.csv) · [Run log](audit35.log)

## Reading the rule against the implementation

I used the [original rule](../deepseek3/rule_right_measure_194.md), its [addendum](../deepseek3/rule_right_measure_194_addendum.md), [implementation](../deepseek3/right_measure_194.py) and [vetoes](../deepseek3/the_35.md). The inputs to my code are [VIMO rows](../deepseek/cache/gaia_194/vimo_orbits.csv), [source rows](../deepseek3/cache/right_measure_194/extra_gaia_source.csv), [eclipse data](../deepseek3/cache/right_measure_194/vari_eclipsing_binary_all.csv), the same [dwarf sequence](../deepseek3/cache/right_measure_194/EEM_dwarf_UBVIJHK_colors_Teff.txt) and the [reference flux table](../grok/cache/triple_eclipses_known/extract/arenou.txt). The other results table supplies only the flag for checking replication.

* [Arenou et al., equations 11–13 and Appendix F](https://arxiv.org/abs/2612.04623) fit the **variable component's** semimajor axis. With q = M3/(Mpair + M3), the constant light is q × flux_factor_cms_vim × reference flux. DeepSeek used the right mass fraction and axis. The catalogue mean flux is only an approximation to that reference. I used Table F.1. The reference/mean ratios are 1.038, 1.019, 1.002 and 1.028 for the four below.
* [Gaia's bias definition](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html#gaia_source-tentative_parallax_bias) specifies subtraction. The code adds the negative bias, contrary to its introductory text. This inflates a/π and the inferred mass. The absolute magnitude uncertainty contribution is 5/ln(10) × σπ/π, twice the coded value. Changing those two details yields 20 flags. The bias is calibrated for AGIS, so applying it to orbital parallaxes is a sensitivity test. For 276984693 the source parallax is 3.372 ± 0.113 mas and the VIMO fit gives 3.354 ± 0.010. Mixing these with orbital parameters loses the fitted covariance.
* The original 15 splits × three magnitudes divide **all** the mean light between two dwarfs. The third component also contributes, while eclipses lower the mean. Depth bounds refer to maximum light. Contact pairs can have unequal masses but similar surface brightness. The adopted magnitude-based mass floor can then be too high. Dust errors from fitting a composite spectrum as one star affect the pair mass and inferred constant luminosity together. The original robust cut combines independently chosen extremes, including different total magnitudes in the two steps. It is not a joint confidence region. Its quoted 0.54 expected count uses a tail approximation without replaying selection.
* The measured correlations between axis and flux factor run from −0.857 to −0.986 here. A larger fitted axis with a smaller factor moves a source towards a deficit in both coordinates. My four-star draws use the joint (parallax, axis, period, factor) submatrix of the packed 13-parameter covariance, indices 2, 5, 10, 12 counting from zero. Formal covariance cannot cover a wrong orbit or a biased model.

## How many ordinary triples fail?

I generated 1,000 ordinary triples with a shared dwarf-sequence offset (σ 0.22 mag) and individual scatter (0.13), drawing primary masses uniformly from 0.8–1.55 solar and inner ratios 0.55–1. I matched the third mass to the sampled catalogue flux factor on a 200-point grid, then generated the actual fluxes, depths and variable-star orbit. A random overlap of 45–95%, radii proportional to mass to power 0.8, a mean eclipse loss of 9% times the sum of depths, 0.012 fractional depth noise and 0.20 mag extinction errors approximate the inputs. Parallaxes, periods and fractional uncertainties use sampled real rows. Gaussian joint errors preserve the measured correlations. I replayed the exact original grid, lower one-error mass, upper one-error flux factor, and 0.50 mag allowance. A second 1,000 draws restrict the error donors to significance ≥10 and periods below 2009 d, with independently drawn third masses. Random seed 60035.

| Experiment | Matched sample | Shorter-orbit control |
|---|---:|---:|
| Original rule | 26 | 10 |
| Corrected bias sign and magnitude error | 4 | 0 |
| Original, underestimate extinction by 0.5 mag with zero floor | 43 | 15 |
| Original, twice reported orbital noise | 88 | 57 |
| Original, inflate axis 20% preserving mean photocentre | 423 | 299 |

One matched draw was undefined in the doubled-noise test. The matched factor 5/50/95 percentiles are 0.245/0.638/1.644 versus 0.230/0.610/1.587 observed. Period medians are 1899 versus 1886 d. The simulations condition on catalogue-scale errors. They do not generate Gaia scans, fit spurious periods or repeat the pipeline's significance selection. The last row is a stress test, **not** evidence that the actual axes have that bias. It holds a(1−factor) fixed. A systematic axis error can produce many apparent deficits. Ordinary reported noise alone produced far fewer than the observed 35/194.

## Four stars from raw rows

For each, 40,000 correlated orbit draws, extinction scatter 0.20 mag truncated at zero, common dwarf zero-point scatter 0.25 mag and 0.50 mag independent tertiary scatter. I iterated the mass function and light split eight times, subtracting constant flux from the eclipse model's reference level and respecting both depth bounds. All draws passed the light bounds. The quoted intervals are conditional 2.5–97.5 percentiles. Positive Δ means fainter than a normal single star. The margin column instead replays the original conservative cut with the corrections above.

| TIC | Pair / third mass in solar units | Third light | ΔG and interval | Margin | Deficit verdict |
|---|---|---:|---|---:|---|
| 276984693 | 1.81 / 1.20 | 6.6% | 3.81 [2.73, 4.90] | +2.61 | STANDS |
| 320829443 | 1.81 / 1.53 | 19.5% | 3.52 [2.38, 4.66] | +2.33 | STANDS |
| 57403673 | 1.87 / 1.04 | 19.9% | 1.63 [0.47, 2.75] | +0.27 | DOUBTFUL |
| 141875983 | 1.90 / 0.92 | 13.4% | 1.15 [0.07, 2.22] | −0.08 | DEAD as a robust flag |

At fixed central orbit and extinction, lowering the fitted pair masses by 35% gives deficits 2.47, 2.48, 0.11 and −0.38 mag in order. Even a 20% reduction leaves only 0.38 mag for 141875983. Such mass shifts are tests of the dwarf prior, not measured corrections. For equal twins the median observed minus predicted magnitudes are +0.41, +0.67, −1.79 and −1.96. Twins are plausible for the first two, though the second is still somewhat faint. The latter two are much brighter than equal twins would be. Unequal components remain possible. No star is established as a white dwarf or a second pair.

## Vetting and interpretation

The conservative period and low-significance cuts are useful quality warnings. A partial orbit requires separate validation. A red colour alone does not establish evolution. A high single-star RUWE in an orbiting source cannot diagnose contamination. In particular 276984693 has RUWE 18.46 yet orbital TUWE 0.845. Keep it with a warning for orbital flag 1 and goodness-of-fit 10.18. TIC 320829443 also has elevated goodness-of-fit 6.79, TUWE 0.862. The other two have TUWE 0.976 and 0.942. A TIC aperture contamination fraction is relevant for TESS timing but cannot by itself invalidate Gaia's astrometric signal. Keep the neighbour and image checks separate.

Among the nine remaining after the original vetoes, 320829443, 28392810, 72555159 and 57403673 retain positive corrected margins. The [colour bootstrap](../deepseek3/the35_colour_boot.py) converts relative amplitudes into dilution assuming the inner variation is achromatic. Temperature differences, limb darkening and spots violate this, and a single cool companion is red too. A missing UV excess does not exclude a cool remnant. The useful outcome is a shortlist for independent mass measurements.
