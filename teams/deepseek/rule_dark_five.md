# Rule for 45-ds-a-clock-dark-five

Written 2026-12-26 after job 41-ds-a was marked done, before downloading
TESS/ASAS-SN clocks for the five VIMO stars.  Inputs are my own
`gaia_194_derived.csv` values for VIMO ranks 2, 4, 5, 6 and 9.

## Prediction to test

For each star use the Gaia VIMO elements directly, not a refit:
`a_V` (mas), parallax, P_out, eccentricity, omega, inclination,
t_periastron/BTJD (all from `cache/gaia_194/vimo_orbits.csv`).  The
line-of-sight displacement of the variable (eclipsing-pair) component
is

`z_V(t) = a_V_AU (1-e^2)/(1+e cos nu) sin(nu+omega) sin(i)` in AU.

The predicted eclipse delay is `d_pred(t) = 499.0048 s/AU * z_V(t)`
(positive = pair late/farther).  The maximum one-way amplitude
`a_V sin(i)*499 s/AU` is 238--494 s for the five, i.e. about 8 minutes
for number 5.  `z_V` is computed with the actual eccentric anomaly
from the Gaia `t_periastron` converted from the 2017.5 reference to
BTJD.

For number 5 (Gaia 2193616755020113536) the orbit is VIMO, so its
predictions are already the VIMO measured orbit; the clock test asks
whether an independent eclipse clock follows this orbit.  The other
four ranks are 1498298211635183744 (#2), 3515945406297212416 (#4),
2976702439697559040 (#6), and 1909061668281227264 (#9).

## Eclipse clock measurements

1. **Gaia single brightness points.**  Use existing DR4
   `EPOCH_PHOTOMETRY` for all five.  Fit flux fraction with a Fourier
   curve at the inner pair period (H=2--6 by BIC) plus a linear
   phase-drift column.  Add the linearised light-time column
   `-F'(phi) * omega_in * d_pred(t)`, fit its signed coefficient
   `beta` and report `beta/sigma_beta` (residual-scaled covariance).
   The prediction is `beta=+1`; sign must be positive.  Also allow a
   free phase shift (sin/cos timing terms at the same predicted period)
   and report the phase residual; this tests the epoch/date.  The
   exact orbit's eccentric waveform is the stiff "size/stretch/lap"
   test.
2. **TESS.**  Resolve TIC ids from the MAST TIC catalogue.  Download
   available SPOC/TESS-SPOC/QLP light curves (one best product per
   sector, no more than five parallel).  Fold each sector at the
   inner pair period; fit a phase shift per sector against a common
   folded template (reuse `timing_core.py` where suitable).  Compare
   sector delays with `d_pred(t_sector)`: report amplitude scale,
   phase, period/eccentricity mismatch and number of sectors.  A
   star is promoted on TESS only if >=3 sectors have a primary clock;
   otherwise record NOT ENOUGH / weak rather than inventing a timing.
3. **ASAS-SN.**  Use at most two requests per star (cone + merged
   light curve), at most 20 requests total.  Keep V and g bands
   separate.  Because the ASAS-SN cadence is much longer than the
   0.28--0.54 d pair periods, do not claim individual eclipse times.
   Use phase-binned / block phase shifts only if a coherent signal is
   measurable; otherwise report the cadence limits.  Do not use
   ASAS-SN to set a verdict for stars where it cannot resolve the
   clock.

For every clock fit test fake orbits **with the same freedom**:

- fixed-orbit Gaia check: randomise `t_periastron` phase (same P/e/
  inclination/amplitude distribution) and re-fit beta/phase for 500
  fake epochs; report how many fake dates are as good as the real
  fit, and the fake period/eccentricity fits where a free scan is
  attempted;
- TESS: randomise the outer-orbit date/eccentricity or sector
  ordering with the same number of parameters; report the fraction
  matching the real clock gain;
- ASAS-SN: do not pretest.

The frozen rule is "clock must have the predicted positive sign and
>=3 sigma fixed-orbit amplitude, or an independently free clock fit
must beat fakes at <=1%".  A star with only one such line of evidence
is DOUBTFUL; STANDS needs coherent Gaia + TESS (or another independent
clock) and no bad phase/amplitude mismatch.  DEAD means a clock
measurement of adequate precision contradicts the predicted sign/lap/
date/size.

## Pair mass for number 5

Do not rely on the main-sequence brightness envelope alone.  For
number 5, combine:

- inner period `P_in=1/frequency` (~0.28 d), primary and secondary
  eclipse depths/durations, both eclipses (use the eclipsing-binary
  model and TESS folded shape if available);
- distance from the parallax and reddening-corrected colour BP-RP,
  G magnitude, and the Gaia surface-gravity/temperature priors;
- a rough Roche-lobe/contact-binary density relation for a pair
  filling its Roche lobes (or, where depths are not total, a
  conservative radius-sum bracket) rather than only brightness.

Propagate a wide pair-mass range.  For any pair mass `M_V` solve the
VIMO mass function `M_C^3/(M_V+M_C)^2 = f_M` for the third-body mass;
also report the absolute mathematical lower limit `M_C >= f_M` as
`M_V -> 0`.  Report the least third-body weight under the adopted pair
mass range.  Do not present a brightness-only weight as a measurement.

## Red/blue light and extra eclipses

For number 5 (and others where BP/RP epoch photometry is adequate),
measure eclipse depths in BP, G and RP from Gaia epoch photometry.
The third-light dilution should be wavelength dependent: two cool red
dwarfs would make the third body's share redder (larger dilution in
RP than BP, smaller in BP), whereas a hot white dwarf would be blue.
Compare the observed band-depth ratios with the Gaia G-only
`flux_factor_cms_vim` prediction.  Also fold the best TESS/QLP light
curve with the large primary/secondary eclipses masked and search for
a second periodicity of small dips (frequency range 1/P_in/4 to the
Nyquist of the cadence); use a S/N/BIC threshold and state the number
of independent trials.  Absence of a second eclipse set is not by
itself proof of a white dwarf.

## Novelty and verdicts

Do a literature/known-catalogue check for number 5 (and the other four
if promoted) using SIMBAD/VSX/Gaia DR4/VizieR/arXiv where accessible;
state exactly what was searched and what was unavailable.  Write one
verdict line per star: STANDS, DOUBTFUL or DEAD.  Do not call a
candidate a discovery or a black hole/white dwarf/red-dwarf pair
without positive evidence.  Save `clock_dark_five.md` and a compact
`.csv` table.
