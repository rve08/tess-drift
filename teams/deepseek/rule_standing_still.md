# Rule for 41-ds-a-standing-still

Written 2026-12-26 about 01:05 UTC, before fetching the per-visit speeds
of the search sample.  The known control TIC 51172131 and its already
published 309/310 d result (Claude2's report) were known when this rule
was written.

## Sample and ordering

Use ESA Gaia DR4 TAP.  Start from `gaiadr4.vari_eclipsing_binary` pairs
with orbital frequency `frequency > 1/0.6 d^-1`; join `gaia_source` and
require `phot_g_mean_mag < 13`, `ruwe < 1.2`, and
`rv_nb_transits >= 20`.  Exclude every source with any row in
`gaiadr4.nss_two_body_orbit`, `gaiadr4.nss_acceleration_astro`, or
`gaiadr4.nss_non_linear_spectro` (`NOT EXISTS`, all solution types).
Exclude every Gaia DR4 id and TIC appearing anywhere in
`teams/claude/chat2/data/` (all CSV and JSON lists, including their
controls).  A `g_median < 13.5` prefilter is used only to make the TAP
query tractable; the final cut is `phot_g_mean_mag < 13`.  Count the
remaining sample before ranking.

Rank by the expected total velocity-deviation signal,
`rank_score = rv_nb_transits * sqrt(max(rv_renormalised_gof, 0))`.
This uses Gaia's own velocity scatter normalised by the expected error
for a star of that brightness.  Break ties by `rv_renormalised_gof`,
then `rv_nb_transits`, then `source_id`.  Download the top 600.

**Known-control exception.**  TIC 51172131 is in Claude2's control list
and has a Gaia DR4 `nss_two_body_orbit` SB1 row at 310.57 d.  It
therefore fails both literal selection cuts.  I do not alter its cuts
or hide that fact: I analyse it as a separately labelled mandatory
positive control with the same speed pipeline, outside the 600-star
count.  Its recovery is reported on its own.

## Per-visit speeds and search

Download `EPOCH_PARAMETERS_RVS_SINGLE` from Gaia DR4 DataLink, one raw
CSV per source, at most four concurrent requests.  A resumable manifest
records every attempt and failure.  Use rows with
`rv_validity_flag == true`, finite `radial_velocity`,
`radial_velocity_error > 0`; adopt `sigma = max(error, 0.1) km/s`.
Times are `obs_time_rv` in days from J2010.0.

Take out the pair's own rhythm by weighted linear least squares with
baseline columns `[1, sin(w t), cos(w t), sin(2 w t), cos(2 w t)]`,
where `w = 2 pi / P_in` and `P_in = 1/frequency` from Gaia's eclipsing
table.  No linear trend is in the primary baseline (it would absorb a
long outer orbit).

For each star scan `Pout` from 50 to 1500 d uniformly in frequency with
spacing `df = 1/(8 * baseline_days)`.  At each `Pout` add the four
columns `sin(k w_out t), cos(k w_out t)` for `k=1,2` to the weighted
baseline (six offsets plus four outer coefficients).  The statistic is
`Delta chi2 = chi2(baseline) - chi2(baseline + outer)` at its maximum
over the grid.  Do not select frequencies within 5 per cent of 63.0 d
(Gaia's precession/scan rhythm), 182.63 d (half a year), or 365.25 d
(a year); the same masked grid is used for real data and shuffles.
Log the unrestricted maximum as a diagnostic.

The null is 1000 random permutations of the baseline residuals at the
same visit times, with the baseline refitted and the complete masked
frequency/harmonic search repeated.  `p = (1 + #{null_max >= observed}) /
1001`.  Speed-pass threshold: `p <= 0.01`.  Also record a flag when the
best period is longer than 0.9 times the observed baseline (too long to
call a lap).  These are the only speed passes carried to the independent
clock test.  Report the best period, e, Fourier/RV amplitude, Delta
chi2, p, baseline span and all alias diagnostics.

## Independent eclipse-clock test for speed passes

For each speed pass, download Gaia DR4 `EPOCH_PHOTOMETRY` (DataLink)
and use the single-visit brightnesses as an eclipse clock.  Fit a
weighted Fourier curve at the inner period (harmonics 2 through 6,
chosen by BIC) plus a linear phase-drift column.  From the best speed
model form the third star's line-of-sight displacement
`u(t) = integral (v_pred - mean(v_pred)) dt`, in km; the pair's
light-time delay is predicted to have the opposite sign,
`d_pred(t) = -(M3/Mpair) u(t)/c` up to a positive mass-ratio scale.
Linearise the light curve to add the timing column
`-F'(phi) * d_pred(t)`, fit its signed coefficient, and compute its
error from the residual-scaled covariance.  A speed pass advances only
if the fitted delay has the predicted sign (pair late while the third
star is on its near side, i.e. positive response to `-u`) at >=3 sigma.
Report weak same-sign, wrong-sign and insignificant results separately.
Do not use the clock to choose the period.

## Injection and false-alarm accounting

Plant circular outer velocity swings into the post-baseline residuals
at amplitudes 1, 2, 5, 10 and 20 km/s.  Draw 100 injections per
amplitude: a random sample star among the analysed 600, uniform random
log period in 50--1500 d, and uniform phase.  Refit the same baseline,
scan the same masked grid, and call an injection recovered when its
scan gain is at least as large as the 99th percentile (the `p<=0.01`
cut) of that star's saved 1000-shuffle null maxima.  Report misses by
amplitude and period, and note that these are circular injections.

For 600 stars at `p<=0.01`, the speed-only expectation before looking is
at most 6 false passes (the realized number is reported).  The clock
test is required for a pass; under a one-sided 3-sigma sign test its
independent false probability is ~0.00135, giving ~0.008 false
advancements among 600 by that crude expectation.  Exact counts,
alias-window behaviour, and the positive-control outcome are reported
whether or not they agree with this expectation.
