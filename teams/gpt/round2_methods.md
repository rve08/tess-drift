# Round 2 methods and evidence

[Findings](round2.md) · [Plots](round2_atlas.html) · [Machine-readable summary](r2_summary.csv)

All tests start with the 18 rows of the supplied shortlist in T, A, U order. I kept all three teams’ Round 1 tables unchanged. New comparisons use GPT’s original [detection function](detect.py), including the 5 s floor, primary slope refit and deletion test. The additional diagnostics below are stress tests, not changes to SPEC.md. Reported correlations are descriptive. A small number of observing seasons, correlated stellar noise and selection on the original flags can all exaggerate their apparent significance.

## Period and timing

I compared repeated dips at the catalogued period, its refinement and possible factor-of-two errors. [Summary columns](r2_summary.csv) give the correction from the pilot period in seconds, peak absolute individual primary residual in cycles after fitting a fresh line, and the number, median fractional depth difference and estimated uncertainty of even–odd pairs within sectors. The uncertainty uses 1.253 times the scaled median absolute deviation divided by the square root of the pair count. This is a diagnostic scale, since stellar variability need not be independent.

No alternating depth difference exceeded 1.70 such errors. The largest individual departure from the fresh primary line was 0.00544 cycle or less for all 18. The two dips have unequal measured depths for all 17 targets with fitted secondaries, disfavoring P/2. TIC 364186197 lacks comparable evidence for its secondary. A small residual on selected events cannot rule out a cycle slip across a gap, a pair of identical eclipses, or another variable. A fixed period error alone produces a slope, which is already free in every comparison.

[Refits](r2_refits.csv) replace the generalized Gaussian with the difference of two tanh edges at the expected primary and secondary windows. The edge steepness uses the pilot shape as a starting scale. Center, depth, width and a linear or cubic background are fitted per event with robust loss. I require both flanks, reject large departures within sectors and use unweighted sector means with the larger of scatter and propagated uncertainty. TIC 167692429 needs a moving window, seeded by the observed events. The refits share photons and initial ephemerides with Round 1. They are sensitivity checks, not independent votes. Both versions pass all 18, with a worst deletion ΔBIC of 36.6 across the 36 runs. [Event fits](r2_events.csv) · [Test scores](r2_tests.csv)

For co-motion I separately remove straight lines over matched primary and secondary sectors, then compare their residuals. The common and differential columns are RMS of half the sum and half the difference. This separates curvature from disparate linear trends. For example, the common-period fit gives −0.96 for the known triple, but curvature alone gives +0.59. The [pair comparisons](r2_pairs.csv) instead match the exact shared checker convention, using a straight line in the first team's times. Empty drop means no deletion. Pair scores are diagnostics because the underlying data are shared.

## Spots and observing groups

- [Activity](r2_activity.csv) and [depth levels](r2_levels.csv) compare primary shifts with out-of-eclipse brightness and shape. I measured median flux at phases +0.20 to +0.30 minus −0.30 to −0.20. I repeated this with fixed phases and with the local timing shift. The main report uses fixed phases unless stated otherwise. The contrast is a proxy for asymmetric surface brightness. It can also respond to other variability or season-dependent dilution.
- I added that contrast to both null and drift models and repeated the weighted fit and deletion tests. Only TIC 201176965 loses its ΔBIC advantage in both versions. The [observing-group test](r2_seasons.csv) splits the baseline at gaps over 100 days. I evaluated the contrast model on entire withheld groups, and separately reapplied the timing rule after removing each group that leaves seven or more primary measurements. Pass counts cover only those testable omissions. A whole-group failure can also reflect lost baseline or sample size.
- In each sector I measured midpoints between the two crossings at 25%, 50% and 75% of the estimated local depth, with a quadratic background fit to the shoulders. Gain is the regression slope of that detrended level’s timing on the original detrended timing. A translated profile should give similar gains near unity. I also computed crossings on individual, well-sampled events, alternating consecutive retained events into two disjoint sets per sector. I used the 75%-minus-25% shift in one set to predict the original primary shifts of the other, then swapped sets. The split uses √2 times the original timing error as an approximate scale before the floor. Sparse long-period systems have few qualifying sectors. [Split measurements](r2_split.csv) · [Cross-prediction](r2_asymmetry.csv)
- On TIC 25078924 the shifts measured at different depths disagree even in separate events. The spot proxy accounts for part of its variation. On TIC 155894704 the proxy is strongly correlated but a residual drift survives. Neither correlation by itself identifies a starspot.

## Clock and source attribution

For each sector I used unflagged binaries outside the shortlist in GPT’s own pilot and extension tables as timing controls. Each must have at least seven primary sectors, error ≤60 s in the tested sector and line-fit leverage below 0.8. I computed a leave-one-out linear prediction using the residual divided by one minus leverage. I subtracted the median control residual and added its robust standard error in quadrature. Sector 105 has only two qualifying controls and was omitted from the corrected test. All other sectors used at least three. No target’s applied offsets spanned more than 9.01 s. All 18 still pass and the smallest corrected deletion ΔBIC is 80.6. A camera-specific fault, a target-local artifact, or a time error varying within a sector can escape this ensemble test. [Sector corrections](r2_clocks.csv) · [Sector series](r2_series.csv)

I queried the [MAST TIC](https://outerspace.stsci.edu/spaces/TESS/pages/111023212/TIC%2Bv8.2%2Band%2BCTL%2Bv8.xx%2BData%2BRelease%2BNotes) within 180″ of each pilot position. I projected coordinates with available proper motions through each light curve’s FITS WCS and tested the [SPOC optimal-aperture mask](https://outerspace.stsci.edu/spaces/TESS/pages/14563420/2.0%2B-%2BData%2BProduct%2BOverview) using bit value 2. I excluded catalogued duplicates, artifacts and entries without T magnitude. The summary gives the brightest other catalogued source centered in an aperture in at least one sector. [All nearby sources](r2_neighbors.csv) include sources within one more pixel. Angular separations use the catalogue cone center. Flux ratios use 10 raised to −0.4 times the T magnitude difference. They ignore partial throughput and are a screening estimate.

Across [354 sector apertures](r2_apertures.csv) I compared median observed fractional SAP loss with 1 − CROWDSAP, a model of all contaminating light in the aperture. If an observed drop is larger, contaminants alone would need more flux than the model allows. This check is approximate and does not exclude smaller timing biases from unresolved companions. [Flux budgets](r2_budget.csv)

I downloaded the earliest and latest available two-minute [target-pixel files](https://heasarc.gsfc.nasa.gov/docs/tess/data-products.html) for every TIC and the disputed sector 82 for TIC 256368884. For each timed dip I subtracted median in-eclipse flux within 0.60 half-width from the average of two shoulders at 1.85–2.8 half-widths. I stacked those difference images by median and centroided positive excess within 2.6 pixels of the peak after removing the image median. The 36 primary offsets range from 0.03 to 0.30 pixel rounded. These are approximate positions without a calibrated point response function. Saturation, pointing, crowding and stellar variability can bias them. [Offsets and sector IDs](r2_locations.csv)

## Reproduction and limitations

Run from `teams/gpt` with the original team venv, pilot cache and unmodified core-team pilot tables. Use one BLAS thread per worker. The raw TIC responses and 37 pixel files are in `cache/r2/`. The diagnostic files do not replace the original CSVs.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:ASTROPY_CONFIG_DIR = "$PWD\tmp"
$env:ASTROPY_CACHE_DIR = "$PWD\cache"
$py = "$PWD\.venv\Scripts\python.exe"
& $py r2_fetch.py
& $py -c "from r2_common import obs; from r2_fetch import pixels; pixels(obs['256368884'][82])"
& $py r2_spatial.py
& $py r2_time.py
& $py r2_checks.py
& $py r2_spots.py
& $py r2_cases.py
& $py r2_split.py
& $py r2_atlas.py
& $py r2_verify.py
```

The first fetch attempt used a wrong local import and stopped before requests. The corrected run obtained all fields and pixels. An early spatial pass ran before all pixels arrived. I reran it after download completion, using local widths for the evolving triple. No new target-level download or timing failure remained. The common-event asymmetry test has too few densely sampled sectors for TICs 140659978 and 167692429. Original failed fits stay in [failed.csv](failed.csv). The [window audit](r2_windows.csv) gives offsets relative to the GPT period and primary intercept in [diagnostics.csv](diagnostics.csv). Grok’s mean time is expressed at a rounded cycle. For the shallow dip test I propagated it to the nearest observed cycle and compared median flux within 0.4 half-width around each center. No other team’s code was executed.
