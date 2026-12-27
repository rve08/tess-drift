# Rule for 19-ds-a-nodes-rest (written before the remaining 33 stars are opened)

2026-12-25. Follow-up to my `fresh_idea.md` pilot (14-ds-fresh-idea):
measure the TESS-pinned inner-node orientation for the other 33 bright
stars of the 35-star parallax>2.5 sample, and redo TIC 291145873 with a
full Gaia outer-orbit model. I have not opened the epoch astrometry for
the other 33 stars yet. I will write the analysis code, hash this rule in
LOG.md, then run it.

## Joint astrometric model (replacement for the polynomial pilot)

For each star use the Gaia DR4 `EPOCH_ASTROMETRY` along-scan centroid
`w(t)` (inverse-variance average of valid CCDs per transit), the
`scan_pos_angle`, `parallax_factor_al`, Gaia DR4 source
position/proper-motion/parallax, and the published outer
`nss_two_body_orbit` solution (prefer the main `Orbital` row; use its
Thiele-Innes constants or the equivalent elements/Tperi). Mask every
visit whose TESS phase is within 0.06 of either eclipse. Fit, jointly:

    w = position_offset_alpha*sin(psi) + position_offset_delta*cos(psi)
      + proper_motion_alpha*dt*sin(psi) + proper_motion_delta*dt*cos(psi)
      + parallax*parallax_factor_al + outer_orbit_ThieleInnes_AL
      + inner_model_AL.

The outer orbit is the full Gaia NSS orbit (fixed nonlinear elements;
allow only its overall photocentre scale/sign to vary if the published
Thiele-Innes constants are missing/NaN). Do not use a polynomial as
the primary outer model; a polynomial fit may be shown only as a
systematic check. The inner model is the four-parameter linear form

    inner = [C_alpha cos phi + C_delta?] ... specifically
    cos(phi)*(c_delta cos psi + c_alpha sin psi)
    + sin(phi)*(s_delta cos psi + s_alpha sin psi),

where phi=2*pi*(t-T0)/P_inner is fixed from TESS and psi is the AL scan
position angle. Define the two sky vectors at the eclipse and at
quadrature: **A_cos=(c_alpha,c_delta)** and
**A_sin=(s_alpha,s_delta)**. For a circular, edge-on eclipsing pair the
photocentre line passes through zero at eclipses: A_cos must be
consistent with zero; A_sin is nonzero and points along the line of
nodes. Use the outer orbit inclination and node and the measured inner
node axis to report both 180-degree branches of mutual inclination
unless epoch RVs fix the sign.

## Pre-fit size prediction

Before fitting each star's epoch astrometry, predict the photocentre
amplitude in mas from TESS eclipse depths/durations and available TIC
masses/radii (light fraction of the two stars, inner semimajor axis
from the pair period and total mass; A_phot= a_in |f2 - q f1|/(1+q),
with q=M2/M1). Use the secondary eclipse depth as the light fraction of
the secondary only when the primary fully covers the secondary; state
the light-ratio/radius assumption and propagate the TIC mass/radius
uncertainty. If masses/radii are missing, report the amplitude as an
uncalibrated photocentre vector and do not claim an amplitude pass.
Compare the measured A_sin with the prediction; report the ratio and
say when it is inconsistent.

## Fixed pass/fail tests

A star is a **nominal node candidate** only if:

1. the full inner four-parameter model improves chi-square with
   p<0.005 against >=300 unrelated trial periods 3--30 d (excluding
   near-Pin trials), computed with the same data/mask/baseline;
2. the cos(phi) vector A_cos is consistent with zero (<3 sigma and
   A_cos<0.3 A_sin) while the sin(phi) vector A_sin is nonzero at
   >=5 sigma; and
3. where a pre-fit mass/light prediction exists, A_sin agrees with it
   (within 3 sigma or a stated factor for the allowed light-ratio /
   inclination uncertainty).

The joint all-parameter fit (source 5-parameter, outer NSS orbit,
inner terms) and the null/planted checks are reported. Stars failing any
test count as failures; record every star measured (including failed
downloads/fits) in one table. Use `EPOCH_PARAMETERS_RVS_SINGLE` to
settle the 180-degree ascending-node sign where epoch RVs exist; if no
usable RVs, report both signs. Report the expected number of false
alarms for the whole list (N*p_threshold plus look-elsewhere), not just
per star; do not overstate a lone pass. If the full joint model cannot
be converged for a star, mark it failed and say why; do not substitute
the polynomial result as a pass. If time permits, extend the same
screening to the fainter part of the 141-star sample.
