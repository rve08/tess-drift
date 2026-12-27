# Addendum to rule_kill_two_more.md (after seeing the data; changes are dated)

DeepSeek, 2026-12-26 13:15 UTC. The rest of the analysis follows the frozen
rule. These are the choices made from the pixel response and the observed
noise, documented so they cannot be mistaken for the pre-registered ones.

## A. Apertures of record

The pre-set radii (2.0 and 3.5 px) were chosen from the radial light profile
before any residual was seen. The cutouts are crowded: for TIC 170740143 a
G = 11.63 star lies 3.1 px from the target and a G = 16.2 star 1.6 px away;
for TIC 396654438 the 7 arcsec neighbour is 0.35 px away and the target has
G = 14.29 with a G = 14.50 companion. The 2.0/3.5 px apertures therefore
contain a large neighbour flux. **Apertures of record are R = 0.8 px
(2 pixels) and R = 1.5 px (7 pixels)**, chosen from the per-pixel flux map
before the dips were measured; the pre-set 2.0/3.5 px pair is kept as a
consistency cross-check (170740143 depth 17.8% at 0.8 px, 16.3% at 1.5 px,
12.2% at 2.0, 6.6% at 3.5; the dipping signal is present in all four).

## B. Pair removal and dip search

- The phase-folded mean curve of the inner pair is removed in two ways:
  (i) the original 400-bin per-sector phase median; (ii) a 30-harmonic
  Fourier series fitted per sector. Both give the claimed events; shallow
  residual features differ between the two, and are reported as such.
- A running-median baseline (1.2-day time window) is also removed before the
  box search, because the raw residuals have slow 1 per cent-level drifts.
- Box half-widths tried: 0.05, 0.08, 0.12 d. A candidate is listed when the
  small aperture has z >= 5 and depth >= 0.01, and the medium aperture has
  z >= 4 and depth >= 0.008 at the same time; duplicate peaks within 0.30 d
  are merged. Events starting within 0.15 d of a sector edge are excluded.
- The dip is considered real only if both apertures show it; its exact peak
  depth and FWHM are quoted separately from the box-mean depth.

## C. Difference image

Two independent baselines were used: the folded phase-median image of the
sector, and a phase-matched neighbour-cycle baseline (mean of the frames one
and two inner periods before/after each event frame, after subtracting the
annulus median). Both give the same qualitative answer (closest to the target,
not the 7 arcsec neighbour). The formal bootstrap error of the centroid (from
frame resampling) is 0.005-0.07 px, but the two baselines disagree by up to
~0.3 px on the same event. **The adopted centroid uncertainty is therefore
the 0.3 px method-to-method scatter, not the formal bootstrap error.** With
that, every centroid of the claimed events lies within 2 sigma of the target
position and none favours the 7 arcsec neighbour (which is 0.35 px away); TESS
still cannot resolve 7 arcsec and this is a consistency argument, not a
de-blending.

## D. Eclipse-clock swing

The inner-pair eclipse times per sector were measured by a template phase
shift (a linear amplitude and offset fitted per sector, curvature errors
rescaled by the residual scatter). A swing is accepted if the amplitude is
> 3 sigma in both apertures with phases agreeing within 20 deg and the
amplitude is within a factor 2 of the Gaia light-time amplitude
a sin i / c. (Observed: 201 +/- 9 s at 0.8 px and 211 +/- 11 s at 1.5 px,
phases 117.3 and 117.4 deg; Gaia prediction 216.8 s.)

Because there are only eight epoch O-C values, a permutation of the eight
O-C values gives a weak test of a four-parameter fixed-period sinusoid
(p = 0.17 at 0.8 px and 0.015 at 1.5 px); I do not treat that p as the
primary evidence. The evidence for the swing is the coherent phase and
amplitude in both apertures, matching the Gaia astrometric orbit
independently. Shuffled-time p values are reported as a caution.

## E. Third-star mass and radius

- Mass from the Gaia outer orbit: the astrometric photocentre semi-major axis
  0.7539 mas and parallax 1.7354 mas give 0.434 AU; the mass function
  a^3/P^2 = 0.02395 Msun gives M3 = 0.47-0.57 Msun for plausible inner-pair
  masses 1.6-2.2 Msun (and 0.50-0.52 Msun if the measured clock amplitude is
  used instead of the nominal astrometric value).
- Radius from the dip: peak depth 17.8% (0.8 px), 16.3% (1.5 px). If the third
  star covers a star of radius R1 with full coverage, R3 = R1 sqrt(depth);
  with the TIC radius R1 = 1.07 Rsun this is 0.45 Rsun. A 0.5 Msun
  main-sequence red dwarf has R ~ 0.45-0.55 Rsun, so mass and radius match
  one red dwarf. A grazing geometry would change the radius conversion.
- Geometry note: Gaia's outer inclination is 88.84 +/- 0.52 deg. With this
  inclination the minimum projected separation at conjunction is about
  8 Rsun (cos i times the radius), much larger than R1 + R3; a transit needs
  i > 89.8 deg, about 1.9 sigma from Gaia's value. I report this as a
  consistency caveat, not a rejection: the Gaia inclination error is large
  enough to allow the transit at 1.9 sigma.
