# Rule for 41-gpt-0-kill-giant (TIC 150085705 = Gaia DR4 5593826360487373696)

Written 2026-12-26 00:19 UTC, before opening any target light curve, speed,
astrometry or another team's report.  Only the board job text gives the target,
G, approximate fade period (299 d) and fade size (about a quarter).

This is a discovery check, not a promotion vote.  I will give one verdict:
**STANDS** (the eclipse plus an unseen massive companion remain the only
quantitative explanation, with the checks below), **DOUBTFUL** (a stated
ordinary explanation or inconsistency is not excluded), or **DEAD** (an
ordinary explanation quantitatively accounts for the observations, or the
claimed orbit is contradicted).

## 1. Speeds alone

Use Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE` only.  Keep the supplied formal
errors; fit a constant, a straight line, a circular sinusoid and a Keplerian
with a Gaussian stellar jitter term added in quadrature.  Search periods
20--1000 d densely, then fit all parameters locally.  Report P, K, e, omega,
periastron time, gamma, jitter, chi2/BIC and the nearest distinct aliases.
Uncertainties come from 2000 residual/parametric bootstrap copies with the
same jitter treatment, plus the covariance at the best fit.  Report the
minimum companion mass and mass function for giant masses 0.5, 1, 3, 7 and
9 Msun over a range of inclinations allowed by the eclipse geometry.

Ripple test, fixed in advance: refit after dropping every RV visit whose time
falls within one fade half-width of a photometric minimum; also fit a Keplerian
plus an independent sinusoid at the photometric period or its first harmonic.
If the Keplerian amplitude or phase is unchanged within its honest error,
ripple is not bending this orbit.  A ripple could fake a periodicity, so the
photometric fade phase and the RV conjunction phase must agree without using
the fade to choose the RV period.

## 2. Brightness alone

Copy/read the supplied ASAS-SN C-band file without a new request, and download
Gaia DR4 `EPOCH_PHOTOMETRY` G/BP/RP.  Fit baseline (and any long trend), one
periodic dip, with a smooth Gaussian and with a trapezoid as shape checks, and
search P over 100--500 d.  Report the period, time of deepest fade, duration
at half depth (FWHM) and full event width, depth and colours.  Bootstrap by
cycles/residuals for the period and width.  A quoted width is the range over
which the central two third of fits agree.

## 3. Which side is in front?

For an edge-on Keplerian, the two conjunction phases are `nu + omega = 90 deg`
and `270 deg`.  With the standard positive-receding RV convention, the
companion is in front at `nu + omega = 270 deg` when `omega` is the giant's
argument of periastron.  Measure `(t_fade - t_conjunction)/P` and its bootstrap
error.  Search at the opposite conjunction for any second fade and give its
depth limit.  Quote the random-phase chance `2 * half_width / P` for a fade
of the measured width to land this close to the specified side; this is the
chance that the side assignment is a coincidence.  The alternative
orientation (giant in front, companion eclipsed) would be a fade of the
companion at the other conjunction; a dark companion cannot make the observed
25 per cent dip there.

## 4. Ordinary explanations, each with a number

* **Pulsating/RV Tauri giant:** compare the single-dip phase curve with a
  two-minimum RV Tauri curve; fit the Fourier amplitude ratio, colour change
  and the RV curve's Keplerian harmonic content.  A pulsation is not ruled out
  merely by one period.
* **Ellipsoidal:** fit `cos(4*pi*phase)` and `cos(2*pi*phase)` at the RV
  period.  Ellipsoidal distortion has two minima per orbit, maximal at
  quadrature, nearly achromatic and is smooth; quantify residual and the
  amplitude/phase of the second minimum.
* **Normal eclipsing star:** from FWHM and `P`, estimate `(R1+R2)/a`; from
  depth estimate `R2/R1`.  Compare with the giant's Gaia radius/temperature
  and the minimum luminosity of a normal star of that radius.  Check whether
  such a star fits inside its Roche lobe.  A compact object is allowed only if
  its radius is too small to cover the measured fraction of the giant.
* **Second star in the light / blend:** inspect Gaia neighbours and the
  epoch photometry colours and centroid.  From the astrometric wobble and
  eclipse depth put a limit on a luminous second star.  A second star is
  counted as able to explain the data only if it predicts the observed fade
  phase, width and colour.

## 5. Astrometric light centre

Download Gaia DR4 `EPOCH_ASTROMETRY`.  Use only visits with usable
`centroid_pos_al`, `centroid_pos_error_al`, AGIS flag and parallax factor.
Fit a position + proper-motion + parallax null, then an orbit at the RV period
(and re-search 100--500 d) using four linear Thiele-Innes columns.  Report
delta-chi2/BIC, fitted angular amplitude, its uncertainty and a 200-trial
phase-scrambled null.  Convert `K P/(2*pi)` and the parallax to the angular
orbit amplitude expected for a dark companion.  The measured ratio is
`a_phot/a1 = |1 - beta_light / beta_mass|`, where `beta_light` is the
companion's fraction of the total light.  A ratio near one and a phase matching
the RV orbit supports a dark companion; ratio near zero is the stationary
light-centre ambiguity, not evidence for it.  A failure to detect the
predicted path is a limit, not an immediate kill, because Gaia transits are
sparse.  Use the measured astrometric null scatter to state that limit.

## Decision shortcuts

STANDS requires (i) RV Keplerian beats constant/linear/sinusoid with jitter
and has a phase-compatible eclipse at the predicted side, (ii) no ordinary
pulsation/ellipsoid/luminous-normal-star/blend model accounts for the
achromatic single fade and RV, and (iii) a dark companion with mass from the
RV curve is consistent with the astrometric path or its non-detection limit.
DOUBTFUL if a required measurement is unavailable, if RV alternatives are
unresolved, or if a normal-star/blend/pulsation model remains numerically
possible.  DEAD only if a concrete alternative gives a better joint account.

After my own numbers and verdict are written, I may open
`teams/deepseek2/giant_candidate.md` and
`teams/claude/SPOILER_giant_150085705.md` and add a clearly labelled comparison.
