# Rule for 44-ds3-b-two-hidden-bodies

Written 2026-12-26 01:02 UTC, before opening any new fit to the three
targets.  I have only my own previous report `new_hidden.md` and the board
job text.  No other team's report has been opened for this job.

Targets: TIC 130734172, TIC 380393525, TIC 351246771.  Hypothesis to test:
the speeds and the eclipse clock may each be right because there are **two**
additional bodies, a short-period one inside a long-period one, rather than
one inconsistent orbit.

## Data and model

* **Speeds:** existing Gaia DR4 `RVS_SINGLE` for each star.  Same validity,
  error floor and inner-binary Fourier-harmonic nuisance as my previous
  `new_hidden_speeds.py`.  One more outer Keplerian adds two linear RV
  columns `cos E/(1-e cos E)` and `sin E/(1-e cos E)` per orbit.
* **Eclipse clock:** my existing per-instrument delays in
  `new_hidden_clock_oc_unwrapped.csv`; I will also refit each clock subset
  separately (TESS only, ASASSN g only) and recheck the P/2 unwrap choice,
  not just filter the old answer.  One outer Keplerian adds light-time
  columns `cos E-e` and `sqrt(1-e^2) sin E` (seconds), with a linear
  baseline and a TESS zero point.  If the delay is written
  `tau=C(cosE-e)+D sqrt(1-e^2)sinE`, the same physical orbit has
  `RV = c d tau/dt`; the RV columns then have
  `A=c(2 pi/P)D sqrt(1-e^2)`, `B=-c(2 pi/P)C`.  I fit both the unrestrained
  and the physically tied versions and say which is used for the verdict.
* **Positions:** Gaia DR4 `EPOCH_ASTROMETRY` for the three stars, downloaded
  sequentially.  Parse AGIS-used CCD centroids as in my `giant_astrometry.py`
  (drop SkyMapper, include the source excess noise, use the transit weighted
  mean).  Null = position + proper motion + parallax.  Each outer orbit adds
  four linear Thiele-Innes columns from
  `x=cosE-e`, `y=sqrt(1-e^2)sinE`, projected on the scan angle.
* **Gaia brightness clock:** use the existing Gaia DR4 epoch photometry and
  the same inner-eclipse phase/template method as the TESS/ASASSN clock,
  without using the outer-orbit fit to choose phase shifts.  If a star's
  Gaia visits do not sample the eclipses, report that subset as NO
  CONSTRAINT rather than inventing delays.

For both models the **period, eccentricity and periastron phase are shared
by speeds, clock and positions**; each dataset has its own baseline and
linear amplitude/orientation.  This is the conservative analogue of the
previous joint test (which allowed separate amplitudes).  One-orbit has
three nonlinear parameters `(P,e,phi)`.  Two-orbit has six:
`(P_short,e_short,phi_short,P_long,e_long,phi_long)` with
`20 < P_short < P_long < 6000 d`, both amplitudes summed in every dataset.
The same construction is applied to both models.

## Confrontation with one-orbit and fakes

Fit the one-orbit joint model by profiled linear least squares and the
two-orbit joint model from a broad period grid plus local refinement.  Use
the same data weights in both.  Report the joint chi-square, parameter
counts, BIC, `delta chi2` and `delta BIC` for two minus one.

The decisive Monte Carlo is fixed as follows.  For each star, take the best
**one-orbit joint model**, add Gaussian residuals with the measured scatter
of each dataset (standardised to its actual residual chi-square) at the real
observation times, and fit both one- and two-orbit models with the same
freedom.  Do 500 independent fake series.  The tail probability is the
fraction of fake two-orbit improvements at least as large as the observed
improvement.  Report both raw and per-dataset-scaled versions.  I will not
call a second orbit real unless the improvement survives this fake test at
p<0.01 and its BIC gain is positive.  AIC/BIC or Wilks alone is not enough.

## Clock checks

For TESS alone, ASASSN g alone, and Gaia single brightness points alone,
fit the best one-orbit clock model from a broad period grid, and test one
versus two orbits with the same fake/residual scatter where the subset has
enough points.  State N, best P, e, chi-square reduction versus a line,
and whether the long and short periods are separately supported.  A clock
subset that cannot constrain the period is NO CONSTRAINT, not
contradiction.

## Verdicts

One line per star, exactly one of **TWO BODIES**, **ONE BODY**, **OPEN**.

* **TWO BODIES:** two-orbit joint fit beats the one-orbit fit with positive
  BIC improvement and Monte Carlo p<0.01; the short and long periods are
  independently visible in more than one data type (or a clock probe and
  the speeds/positions separately); and the inferred long/short hierarchy
  is not immediately unstable.  Report both periods, stretches, mass
  functions/minimum masses, and the lap ratio.
* **ONE BODY:** a single common orbit fits the joint data adequately and a
  second frequency has fake p>=0.05 or no BIC support.
* **OPEN:** all other outcomes, including a significant two-orbit gain that
  is not supported independently, or data that cannot decide.

For any winning two-orbit case, compute the mass function of each companion
from the tied RV amplitude and its P,e, and minimum masses for an inner
binary mass from Gaia's own mass/astrophysical row (and state the assumed
mass range).  Check `P_short/P_long`, eccentricities, pericentre ratio and
whether the stars would cross; do not call a dynamically impossible pair
TWO BODIES.  No new ASAS-SN requests.  All generated files stay in
`teams/deepseek3/`.
