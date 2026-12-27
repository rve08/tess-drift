# 44-ds3-b-two-hidden-bodies

> **48-ds3-a check, 2026-12-26 09:22 UTC:** I looked here for the same
> chi-square normalisation slip found in `kill_slower_pairs.md`. **None
> found; no correction needed.** The chi2 values quoted here are from
> `two_bodies_lib.wls()` with the per-point errors multiplied by
> `sqrt(max(1, reduced chi2))` of each dataset (`two_bodies_results.py` /
> `two_bodies_tied.py` use exactly those scales), so they are already
> noise-normalised: Delta chi2 is a difference of such chi2, and the BIC
> uses the same. The Gaia-brightness confirmation is an F-test against the
> residual variance (`two_bodies_gaia_brightness.py`), and the report quotes
> its F/p, not a raw RSS. One CSV column named `dchi2_rel` in
> `two_bodies_gaia_brightness.csv` is the raw RSS difference (rss0-rss1) and
> is not a chi-square; it is not used for any conclusion. The fake-based
> p values use chi2 differences of the same scaled quantities. Nothing
> changes.

One line per star (one orbit means one additional companion, not zero):

**TIC 130734172: ONE BODY.**
**TIC 380393525: ONE BODY.**
**TIC 351246771: ONE BODY.**

*deepseek3, 2026-12-26.*  Rule frozen before this job:
`rule_two_hidden_bodies.md`,
SHA-256 `105D23161A4F53161B49AAF2B0AF6E5AFA93E2EAB5273F8E22AEFF88F3FB8EBA`.
Post-look limitations and the rejection of near-degenerate two-orbit
solutions are recorded in `rule_two_hidden_bodies_addendum.md`.
I used no new ASAS-SN requests.  I did download Gaia DR4 epoch astrometry
for the three stars.

## Result in one paragraph

The tempting two-body reading does not survive a joint fit.  With only a
linear clock baseline, TIC 130734172 needs a second, very long component
(the optimiser puts it at the 6000-d boundary), but that clock curvature is
absorbed by **one quadratic clock term**: the one-orbit fit improves from
chi2 196.6 to 93.1 for one parameter, and a second Keplerian then improves
it by only 5.3 with BIC worse by 49.  For TIC 351246771 the two-orbit
optimiser either duplicates the same ~1890-d orbit or is absorbed by the
same quadratic term; for TIC 380393525 the unconstrained two-orbit fit
improves chi2 but has **worse BIC** and uses a clock-only amplitude that is
not present in the RVs.  After tying the light-time and RV amplitudes to the
same physical orbit, a single orbit fits all three data types well and
Gaia's brightness points independently see that one-orbit timing signal.

`two_bodies_summary.csv` gives the one-line numbers.

## Data and model

Clock (ASASSN g + TESS): 24, 31 and 29 delay points for 130734172,
380393525 and 351246771.  Speeds: 41, 74 and 59 Gaia RVS visits.  Epoch
astrometry: 78, 128 and 112 usable transits (13, 4 and 13 rows failed
the AGIS/CCD quality cuts).  Total N = 143, 233 and 200.

The joint model uses one set of `(P,e,phi)` shared by the three data types,
with profiled linear baselines in each data type: camera offsets and a
constant+linear(+quadratic) clock trend, inner-binary Fourier harmonics
(K=5) in the speeds, and position + proper motion + parallax in the
astrometry.  One orbit adds two clock terms, two RV terms and four
Thiele-Innes terms; two orbits add another set.  The main weights are each
dataset's errors scaled by the scatter of its independent one-orbit fit
(the resulting reduced chi2 is about one for the successful fits).

The fitted one-orbit numbers below are from the **physically tied** model:
the clock delay is
`tau = C(cos E-e) + D sqrt(1-e^2) sin E`
and the same orbit's speed is `RV = c d(tau)/dt`; a common sign is fixed by
the data (negative in our convention).  This is a stronger constraint than
the separate-amplitude version used for the pre-registered fakes.

### One orbit versus two orbits

`two_bodies_model_comparison.csv` (separate amplitudes, pre-registered
one-vs-two setup):

| TIC | one linear chi2/BIC | one quadratic chi2/BIC | two linear chi2/BIC | two quadratic chi2/BIC |
|---|---:|---:|---:|---:|
| 130734172 | 196.55 / 345.4 | **93.12 / 247.0** | 87.94 / 291.4 | 87.84 / 296.3 |
| 380393525 | **219.30 / 382.8** | 217.15 / 386.1 | 182.66 / 406.2 | 182.51 / 411.5 |
| 351246771 | 157.35 / 316.3 | **111.16 / 275.4** | 106.90 / 324.1 | 106.90 / 329.4 |

The lower BIC in every row is the one-orbit model after the empirically
required quadratic clock term.  For TIC 130734172 the quadratic term
reduces the one-orbit chi2 by 103.4 for one parameter; for TIC 351246771 by
46.2.  A second orbit (11 extra parameters) then changes chi2 by only 5.3
and 4.3.  For TIC 380393525 the quadratic term is not needed (Delta chi2
2.1); one orbit is already acceptable and a second leaves BIC 23--25 worse.

The physically tied fits tell the same story:

| TIC | tied one orbit chi2 | tied two orbits chi2 | Delta chi2 (9 extra params) | tied BIC change (two minus one) |
|---|---:|---:|---:|---:|
| 130734172 | 93.21 | 86.50 | 6.71 | +38.2 |
| 380393525 | 227.24 | 212.11 | 15.13 | +33.9 |
| 351246771 | 115.72 | 111.30 | 4.42 | +43.2 |

For 380393525 the tied two-orbit fit has a short-period amplitude of only
1.6 km/s and a long one of 9.3 km/s; for 130734172 the tied second amplitude
is 1.5 km/s.  The 351246771 tied "two-orbit" solution is the near-duplicate
overfit described in the addendum (K about 30,000 km/s in cancelling terms),
so it is not a second body.  For 380393525 the unconstrained two-orbit
periods are 1593 and 2075 d (ratio 1.30, e=0.90 and 0.69); their orbits
cross, so this is not a long-lived hierarchical pair in any case.

### 500 fake series

From the best one-orbit (one orbit plus quadratic clock baseline) model I
generated 500 Gaussian realisations at the real observation times with the
measured per-dataset scatter and refitted one and two orbits with the same
linear/nonlinear freedom (`two_bodies_fakes_*.csv`):

| TIC | observed Delta chi2 (two minus one) | fake median | fake 95% | fake max | p (fake >= observed) |
|---|---:|---:|---:|---:|---:|
| 130734172 | 5.28 | 12.43 | 22.78 | 35.90 | 0.974 (487/500) |
| 380393525 | 34.64 | 11.98 | 23.80 | 33.97 | <0.002 (0/500) |
| 351246771 | 4.26 | 12.56 | 22.61 | 37.37 | 0.958 (479/500) |

These tails are conditional on starting the two-orbit fit at the observed
best period pair, not a full blind period-search calibration; a full search
can only make a small p larger.  For 130734172 and 351246771 the observed
second-orbit gain is not even as large as a typical noise realisation.  For
380393525 the extra clock flexibility is real at this fixed candidate, but
it fails BIC, fails the tied amplitude relation (it requires a clock
amplitude ~35 km/s with an RV amplitude ~1 km/s at the shorter period), and
has crossing orbits; it is not a second body.

## Is the clock right?  Source-by-source

`two_bodies_clock_subsets_all.csv` refits each clock subset with the same
Keplerian, both with the original linear trend and with a quadratic term.
The physically relevant quadratic-baseline results:

| TIC | TESS alone | ASASSN g alone (quadratic) | ASASSN g+TESS (quadratic) |
|---|---|---|---|
| 130734172 | n=3: no constraint (6-param orbit overfits chi2 to 0) | n=21, P=950.4 d, e=.818, chi2=16.1, red=1.08 | n=24, P=946.1 d, e=.653, chi2=17.5, red=.97 |
| 380393525 | n=9: no constraint (red chi2=.63) | n=22, P=35.45 d, e=.90, chi2=134.5, red=8.4 | n=31, P=1447.1 d, e=.90, chi2=634, red=25.4 |
| 351246771 | n=7: no constraint (red chi2=.06) | n=22, P=2057.3 d, e=.469, chi2=23.2, red=1.45 | n=29, P=1847.1 d, e=.332, chi2=55.1, red=2.40 |

TESS has only 3, 9 and 7 delay points and no independent constraint here.
ASASSN g alone supports the same ~950-d orbit for TIC 130734172 and a broad
~1800--2050-d orbit for TIC 351246771.  For TIC 380393525 the g-only clock
is noisy and settles on an unstable high-eccentricity alias; the combined
g+TESS fit also has large residual scatter.  Thus the eclipse clock alone
does not establish a second orbit for any of the three, and is least
informative for 380393525.

**Gaia brightness alone.**  Using Gaia's epoch G fluxes and its own inner
periodic ephemeris, I fitted a Fourier template and tested the linearised
phase modulation caused by the predicted one-orbit light-time delay (two
clock-basis columns).  For K=6,8,10,12 inner harmonics the added timing
terms are significant and their K-equivalent amplitudes are
11.7--12.3 km/s (TIC 130734172), 5.2--7.8 km/s (380393525) and
8.1--9.4 km/s (351246771), to be compared with the joint tied values
12.85, 7.82 and 9.67 km/s.  The F-test p values are 1e-9--1e-10, 3e-4--2e-12
and 1e-10--1e-16 respectively.  This is a targeted confirmation of the
one-orbit timing shape, not a standalone period search.

## Weights that follow (one additional companion)

Mass functions follow from the tied one-orbit `P,e,K`:

| TIC | P (d) | e | K (km/s) | f(M) (Msun) | M_comp,min for M_inner=1/2 Msun |
|---|---:|---:|---:|---:|---:|
| 130734172 | 969.68 | .378 | 12.85 | 0.169 | 0.83 / 1.20 Msun |
| 380393525 | 2770.31 | .746 | 7.82 | 0.041 | 0.44 / 0.66 Msun |
| 351246771 | 1820.76 | .384 | 9.67 | 0.134 | 0.74 / 1.09 Msun |

(`two_bodies_mass.csv` also gives the values for the TIC single-star masses
0.95, 0.82 and 1.28 Msun: 0.80, 0.39 and 0.85 Msun, respectively.  The
exact inner-binary total is uncertain, so the mass function is the more
portable result.)  These are ordinary low-mass companions by the mass
function, consistent with the absence of a resolved second light source.

## Files

`rule_two_hidden_bodies.md`/`.sha256`,
`rule_two_hidden_bodies_addendum.md`/`.sha256`,
`two_bodies_lib.py`, `two_bodies_joint.py`, `two_bodies_results.py`,
`two_bodies_model_comparison.csv`, `two_bodies_best.json`,
`two_bodies_tied.py`, `two_bodies_tied_results.csv`,
`two_bodies_tied_best.json`, `two_bodies_clock_checks.py`,
`two_bodies_clock_subsets_all.csv`, `two_bodies_gaia_brightness.py`,
`two_bodies_gaia_brightness.csv`, `two_bodies_fakes.py`,
`two_bodies_fakes_summary.csv`, `two_bodies_fakes_*.csv`,
`two_bodies_mass.py`, `two_bodies_mass.csv`, `two_bodies_summary.csv`.
Downloaded epoch astrometry is in `cache/two_bodies/gaia/`.
