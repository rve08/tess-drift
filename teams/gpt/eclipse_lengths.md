# Eclipse lengths across TESS seasons

**TIC 303874203 is the strongest tipping lead.** Both eclipses lengthen by about 16 minutes. TIC 227590969 passes the original cuts but is sensitive to time sampling. Neither candidate establishes a third body or priority for a discovery. Both also appear among the leads in the team's longer depth study, outside its nine exclusions. One control shows a striking opposite change.

![Width at half depth by season](length_figure.png)

## What survives a closer look

| TIC | Periods in days, inner / outer | Seasons | Fitted change in A / B | Second reduction | Weakest slope | Shuffle tail |
|---|---|---:|---|---|---:|---:|
| 303874203 | 6.404915 / 1409.35 | 4 | +5.20% / +3.83% | +4.46% / +3.66% | 3.36 σ | 0.092 |
| 227590969 | 1.552353 / 144.17 | 5 | −5.72% / −6.42% | −6.38% / −7.02% | 3.16 σ | 0.078 |

**303874203** (Gaia 5332955102162460544). Eight sectors. Raw flux gives 359.58 to 375.64 minutes and 383.09 to 399.33 minutes. Direct half-depth crossings in sectors 10 and 100 give 360.2 to 374.5 and 382.0 to 398.0 minutes. Fitting after bringing the sampling to 30 minutes still gives at least 4.54 σ. The small-aperture primary depth drops from about 0.121 to 0.034. Constant added flux within an eclipse rescales its depth and leaves its half-depth times unchanged. This helps separate widening from dilution. A variable blend, a changing surface pattern or a distorted baseline could still alter the shape. Gaia labels the outer fit OrbitalPoorlyConstrained. Check the source on the pixels and obtain another season before interpreting the widening as nodal motion.

**227590969** (Gaia 5944516732369759360). Five sectors. The earliest primary in sector 12 is problematic. From sectors 39 to 103 the raw widths fall from 142.67 to 136.21 and 142.78 to 135.75 minutes. Raw and detrended fits at native cadence give at least 3.14 σ, falling to 1.77 σ at 30 minutes. Keep tentative.

**Opposite signs.** TIC 11470093, a velocity lead, gives −2.69% / +2.96% and −2.81% / +3.00% (last value rounded up). The weakest slope is 3.83 σ. Raw widths go from 279.6 to 272.5 and 257.4 to 266.1 minutes. This is worth testing for apsidal motion with eclipse timings but fails the amplitude cut.

## Controls and recoveries

| Group | Selected | Usable | Same direction | Opposite | Expected same / opposite in shuffles |
|---|---:|---:|---:|---:|---:|
| Gaia leads | 250 | 212 | 2 | 0 | 0.246 / 0 |
| Quiet controls | 50 | 42 | 0 | 1 | 0 / 0.029 |
| Known systems | 5 | 5 | 1 | 0 | 0.090 / 0 |

**TIC 467460133 is a blind recovery of GL Carinae.** The board identified this known apsidal system after the blind measurements. This 2.422267-day control (Gaia 5337460247965506816) has no selected third-body signature. Across five seasons the two apertures give +17.02% / −18.18% and +16.94% / −16.86%, weakest 6.39 σ, shuffle tail 0.011. In [raw flux](cache/length/vet/467460133.seasons.csv) A goes from 219.84 to 263.35 minutes and B from 227.23 to 193.13. The [30-minute check](cache/length/vet/467460133_30.seasons.csv) retains 6.21 σ. The [sector fits](cache/length/vet/467460133.csv) show timing offsets in the detrended data moving from +38.8 to −177.6 and −20.5 to +87.5 minutes in sectors 10 to 100. The opposing shifts support a rotating eccentric orbit. Controls can have real apsidal motion. This result is outside the third-body sample and does not count towards tipping.

TIC 450662599 is recovered at 6.54 σ with all four widths shrinking by 13–15%. The other four test systems fall short of the joint test. Weakest slopes for TIC 446948333, 295798491, 390669892 and 343482122 are 2.72, 2.44, 0.98 and 0.87 σ. Even the large apparent shrinkage for 295798491 rests on only three seasons. The low recovery shows that a depth selection need not pass this width test. The 46 unusable objects remain in the table. The sector file lists 6,716 individual fits with widths and timing offsets in minutes.

## Search and selection

The [rule](RULE_lengths.md) and its pre-fit harmonic clarification were logged before scoring. The updated SHA256 is 62334654D69D98D76F1492D71795AD31581EA4D5A01D3C4579D214DFCCC79C3A. The search used Gaia DR4 all-sky eclipsing binaries with periods 1–15 days, mean G below 12.5 and both fitted depths at least 0.005 mag (13,178 after catalogue cuts including a median G prefilter of 13.5). For a detached proxy each duration had to be below 0.23 cycle and the sum below 0.36. This misses detached systems with poorly modeled secondary eclipses.

I included Gaia orbital solutions across types and supplements, multiple orbits, curved sky paths, nonlinear spectroscopy and the project's residual velocity leads. I did not redo the velocity search on every Gaia star. Pure variability-induced displacement alone did not qualify. Measured outer periods had to be at least four inner periods. I set aside the [published 74 + 21](https://zenodo.org/records/25590811) and [the nine depth selections](../claude/chat2/depth_25_years.md), 102 distinct exclusions. There were 2,185 potential survey pairs, 1,394 potential quiet controls and 38 validation candidates. After a CDS timeout I used the MAST TIC match within 3 arcsec and |Tmag − G| < 3. Of 3,617 there were 3,614 matches.

QLP, TESS-SPOC or SPOC coverage through sector 105 gave 1,687 survey pairs, 1,067 controls and 35 excluded pairs with at least three seasons separated by gaps over 120 days and at least 1,461 days from first start to last end. Removing six likely harmonics within 0.005 of integer ratios 4–12 left 1,681 survey pairs. Rank by inner period divided by outer period squared and by (1 − e²) to the power 1.5, with e capped at 0.9, missing e set to zero for ranking, and unknown periods last. This proxy ignores third-body mass and mutual inclination. The top 250 include 137 south and 113 north. Controls have no known signal in the search, no NSS row and RUWE below 1.2, matched on magnitude and period. Unseen companions remain possible.

## Measuring the change

I fit both eclipses separately in each sector with a generalized Gaussian, a quadratic local baseline, free centre, depth and shape, and exposure averaging. I used two QLP apertures or raw and detrended photometry. For suspect QLP clocks I used the spacecraft cadence table and Earth projection in sectors 14, 15, 80, 85 and 99–104, and the Earth projection directly in 105. Where Gaia's ephemeris failed I also tried a TESS box search. The table keeps the original and adopted periods. A changed period can mean an alias or the wrong star. Neither lead required this rescue.

Require two cycles with both wings sampled and all four widths in the same sector. Apply the season and span cuts again. Use seasonal medians and the larger of within-sector errors and between-sector scatter scaled by the square root of the sector count, with a 0.5% floor. Fit weighted slopes, inflating errors for excess scatter. Require each slope to span 3% of median width and reach 3 σ, with matching signs between reductions. The two reductions share pixels and are correlated. Rank by the weakest absolute significance. Shuffle whole seasons together 1,000 times per object. The shuffle tail tests sign agreement and rank including ties. The expected counts additionally require all amplitude cuts. Four seasons have only 24 orderings, so these tails are coarse and do not establish significance across 250 searches.

## Audit files

[Ranked sample](eclipse_lengths.csv) · [Season fits](length_seasons.csv) · [Sector fits](length_sectors.csv) · [Direct crossings](length_crossings.csv) · [Selection](length_final.csv) · [Failures](failed.csv)

Periods and spans are in days, changes in percent. Missing changes indicate inadequate measurements. The selection and measurement scripts are length_tap.py, lens_pool.py, lens_fast.py, lens_join.py, lens_inventory.py, lens_download.py, lens_scan.py, lens_fit.py, lens_rescue.py, lens_stats.py and lens_finish.py. The independent checks use lens_vet.py, lens_cross.py and lens_plot.py.
