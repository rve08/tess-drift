# Rule for 46-ds3-b-giant-disc

Written 2026-12-26 02:05 UTC, before opening the ASAS-3 file or any new
report about TIC 150085705.  I may use my own previous results
(`kill_giant_prelook.md`, `giant_light_*`, `giant_two_eclipse_fits.csv`,
`giant_astrometry_*`) and the Gaia/ASAS-SN data already in my cache.

Target: TIC 150085705 = Gaia DR4 5593826360487373696.  The 1178-d/disc
question is the shape of the object crossing a G/F supergiant every
299.33 d, not whether an unseen mass exists.

## 1. All brightness data together

Use ASAS-3 (from the path named in the job, `teams/deepseek2/cache/giant_solved`),
ASAS-SN g/V from my cache, and Gaia DR4 epoch photometry G/BP/RP.  Convert
mag to relative flux; use only finite detections and quality==0 for ASAS-SN.
Join Gaia BP/RP by their own observation times.  Times are BTJD:
ASAS-3 HJD-2457000 is assumed to be HJD_TDB-2457000; ASAS-SN
BJD-2457000; Gaia g_obs_time-1802.5.  If the ASAS-3 time convention turns
out to differ, say so and fix only that offset; do not adjust individual
points.

Fix the folding period to 299.33 d as specified.  Fit one common normalized
dip profile with per-dataset/per-band zero-points and flux depth scales.
Reject 5-sigma isolated outliers, but report how many.  Quote chi2 by
dataset and residual rms.

The supergiant's ripples last weeks.  For all uncertainties and all fake
tests use a moving **block bootstrap** of residuals in time blocks of
30--50 d (at least 4 blocks), not independent-point errors.  Compare
block-bootstrap and ordinary errors; quote the block result.

## 2. Occultation-shape models

The star is a uniform circular disk of radius 1.  The obscurer moves with
projected velocity across it; a shape is a 2-D transmission mask.  The
model light curve is the obscured fraction of the stellar disk (never
negative, never more than the total light from the pair) times the band's
depth scale.  Fit the following with the **same time sampling, time
blocks, baseline and band-amplitude treatment**, and the same maximum
number of shape parameters where possible:

1. **dark ball** -- opaque circular disk radius r, impact parameter b,
   mid-time t0 (3 shape parameters).  Exact circle-circle overlap.
2. **thin tilted disc** -- projecting thin ellipse of semiaxes (a,b),
   same uniform opacity, t0 (3 shape parameters; a very thin ring with
   its thickness below the sampling is one limit).  This is the same
   overlap integral with an ellipse.
3. **thick disc** -- an ellipse with a smooth optical-depth profile,
   e.g. transmission exp(-tau0 * exp(-rho^p)), with p, tau0, a,b, t0;
   p=2--4 compares to a soft/thick cloud.  Same number of free parameters
   as the other 3-parameter models for the BIC table and extra p
   reported separately.
4. **disc with hole/see-through edge** -- a radial transmission
   `exp(-tau0 * window(rho))` with an inner hole radius and/or soft/partial
   outer edge; same outer size and t0 plus one or two structure parameters.
5. **lopsided disc** -- the preceding opaque/thick disc with a linear
   opacity gradient (or a displacement of the cloud centre from the
   orbital centre), plus t0; same outer shape.

Smooth-model predictions will be evaluated by direct numerical integration
on a polar grid for each set of parameters.  The integration must converge
when doubled.  Fit a free phase/time offset t0 and, for the secondary
check, a possible second dip.  The same residual blocks are used for the
models' BIC and for >=500 fake realisations drawn from the best one-dip
model plus block-resampled residuals.  Report delta-BIC and the fake tail.

Use my measured one-orbit mass/radius only as a size comparison:
`R1~53--66 Rsun`, `a_rel~2.36 AU~508 Rsun`; compute the Roche-lobe
radius at the closest approach for M1~7.3, M2~12.4, e~0.37 and check
whether the extent needed to cover the giant at mid-eclipse plus
half-width fits inside it.  A model that requires a radius/impact
parameter exceeding the closest-approach Roche geometry is not viable.

## 3. Timing and the second fade

The predicted conjunction from the RV orbit is about 7--12 d after the
observed fade centre.  Measure that offset using the joint multi-band
profile (fixed P and free t0) and test whether an asymmetric/lopsided or
leading-edge model reduces it without an arbitrary time shift.  Report the
residual in days and sigma.

Search for the opposite (shallow) dip at phase about +0.315 of 299.33 d.
Fit one vs two dips in the same global solution.  Do it separately in
ASAS-3, ASAS-SN g/V, Gaia G/BP/RP, and state which data confirm it.
If a real shallow eclipse remains, use its depth to estimate the
companion/disc light fraction and compare with the Gaia VIMO light-centre
result.  If it is not confirmed, say so.

## 4. Spectrum date

Extrapolate the ASAS-3/ASAS-SN/Gaia common ephemeris from 2026 to 2027.
Give the predicted 2027 mid-eclipse date and a window, and state which
spectral features would distinguish a dust disc, a stellar photosphere,
and a Roche-lobe-filling stellar companion.  Do not claim a spectrum was
taken.

## Verdict

First line: **BALL**, **THIN DISC**, **THICK DISC**, **HOLE/SEE-THROUGH**,
or **LOPSIDED/DISC+OTHER** (the best-supported shape family by BIC and
fake test).  Do not call a complex shape preferred unless it beats the
dark ball by a meaningful BIC and fake probability and the extra
parameters are physically allowed.  If no model passes the fakes or the
Roche constraint, write **OPEN** and say which measurement is missing.
No publishing, no new ASAS-SN request, no other team's files written.
