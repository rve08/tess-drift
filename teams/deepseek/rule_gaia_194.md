# Rule for 40-ds-0-gaia-194-orbits

Written 2026-12-26 about 01:12 UTC, after confirming the sample count
and Gaia column definitions, before inspecting any VIMO orbit values.

## Formula check against the literature

I downloaded the source of Arenou et al. 2026, arXiv:2612.04623
(`cache/gaia_194/paper/`).  Its VIM section (main.tex lines 279--350)
defines the flux factor for VIMA2/VIMA4 as

`Fbar_cms = (1 + M_C/M_V)/(M_C/M_V) * F_C/Fbar`

where C is the constant component, V the variable one, and F_C the
constant component's flux.  This is algebraically

`Fbar_cms = (M_tot/M_C) * (F_C/F_tot) = (F_C/F_tot) / (M_C/M_tot)`.

Thus, if V is the close eclipsing pair and C is the steady third star,
Claude1's identification is correct: `flux_factor_cms_vim` is the third
star's **light share divided by its mass share**, hence the brightness
at which the photocentre coincides with the barycentre.  A value near
zero means the third star has weight but emits almost no light.  The
same factor enters the VIMO equations (lines 312--350); `semi_major_axis`
is defined by Gaia as the angular semi-major axis of the variable
component for VIMO (`mas`).

The paper treats VIM/VIMO generically as variability-induced motion.
It does not explicitly discuss eclipsing pairs as VIMO variable
components or use VIMO to claim dark third bodies.  Its dark-companion
discussion is about the orbital/acceleration samples, and its abstract
predicts a few thousand substellar companions and a few dozen candidate
black holes/neutron stars from the non-single-star data.  I found no
statement in the paper specifically about eclipsing-pair VIMO dark
companions.

## Sample and quantities

Exact sample: Gaia DR4 `nss_two_body_orbit` rows with
`solution_type='VIMO'`, joined on `source_id` to
`vari_eclipsing_binary`, with `period > 20 d` and
`period * frequency > 5`.  This gives 194 rows (TAP count), matching
Claude1.  Fetch all 194 `nss_two_body_orbit` columns, the matched
eclipsing-binary period/depth/colour fields, and `gaia_source`
parallax, G/BP/RP, RUWE, excess noise, variability and radial-velocity
fields.

For every row compute:

- angular Thiele-Innes size
  `a_TI_mas = sqrt((A^2+B^2+F^2+G^2)/2)`, compare with table
  `semi_major_axis`; a disagreement beyond 5 per cent is an
  `a_inconsistent` flag and prevents promotion to best five;
- physical variable-component orbit `a_V_AU = a_ang_mas / parallax_mas`;
- mass function `f_M = a_V_AU^3 / (P/365.25)^2` in solar masses;
- pair period `P_in=1/frequency`, primary/secondary depths, BP-RP and
  dereddened colour.

## Pair weight and third-body weight/light

The pair weight is a deliberately broad main-sequence estimate from
its dereddened absolute G magnitude and distance.  With
`M_G0 = G - A_G - 5 log10(d_pc/10)`, `M_G_sun=4.67`, and
`L_G/L_sun = 10^{0.4(4.67-M_G0)}`, I use the envelope

`M_pair_lo = L_G^(1/4.5) * 10^(-0.16/4.5)` (one dominant star,
shallow mass-luminosity slope, -0.4 mag brightness term),

`M_pair_hi = 2^(1-1/3.0) * L_G^(1/3.0) * 10^(0.16/3.0)`
(equal pair, steeper response, +0.4 mag).

This is intentionally an approximate normal-star envelope, not a fit
to the VIMO orbit.  Parallax/error and colour are retained so
evolved/giant outliers can be flagged.  Where
`gaiadr4.nss_masses` gives an independent value, it is reported as a
cross-check, not silently substituted.

Given pair mass `M_V` and the mass function, solve

`M_C^3/(M_V+M_C)^2 = f_M`

for the constant/third-body mass `M_C` (monotone, unique positive root).
Use `M_pair_lo/hi`, `a_ang +/- sigma`, parallax +/- sigma and
`P +/- sigma` to form the lower/upper companion mass envelope.  Report
mass share `f_M3=M_C/(M_V+M_C)` and predicted third light share
`f_L3 = flux_factor_cms_vim * f_M3` (with its +/-1 sigma factor-error
envelope, clipped only for presentation).

Descriptive classes, applied to all 194:

- **dark for its weight**: factor + 2 sigma_factor < 0.2 (the third
  star emits <20 per cent of the light expected from its mass share at
  the top of that interval); the continuous factor is always reported;
- **underluminous**: factor + 2 sigma_factor < 1;
- **normal**: factor interval includes 1;
- **too bright / inverted**: factor - 2 sigma_factor > 5 or the lower
  implied third-light share exceeds 1.  Such a value cannot mean a
  steady third star dominating the light without also implying that
  the variable pair is under-luminous for its weight (the pair is the
  relatively dark part), or that the role assignment/systematics are
  wrong.

These labels are descriptive, not discovery claims.

## Ranking and the five best

Sort all 194 by the one-sided upper factor
`U = factor + 1.645 sigma_factor` ascending.  This prefers genuinely
low third-light/weight with a controlled error.  Before promotion to
the five detailed follow-ups require: valid positive parallax and
parallax error, valid `a_TI`/`semi_major_axis` consistency, finite
companion mass, and `period` not within 5 per cent of 365.25 d or its
first half-year harmonic.  If fewer than five pass, take the
highest-ranked remaining finite rows and state the reason each falls
short.

## Same tests on all 194

- factor and sigma; implied companion mass and light share with the
  ranges above; flag small mass-function/parallax significance;
- period near 1 yr (within 5 per cent of 365.25 d) and half-year
  (182.625 d); list the best period alternatives if present in the
  Gaia covariance/correlations;
- neighbour/blend indicators: `ruwe`, `astrometric_excess_noise`,
  `ipd_frac_multi_peak`, `ipd_frac_odd_win`, and an explicit
  small-separation companion or image check where data exist;
- orbit quality: `gof`, `significance`, `efficiency`, parallax
  significance, and whether `a_TI` agrees with `semi_major_axis`;
- brightness outside the eclipse: download Gaia `EPOCH_PHOTOMETRY` for
  all 194 and compare folded-at-pair-period eclipse depth with the
  scatter out of eclipse and phase coverage.  Flag a star whose
  brightness varies strongly outside the known pair eclipses.

## Five detailed follow-ups

For the selected five, fetch Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE`:
fit inner-pair harmonic velocities and report which component's lines
they can represent and the velocity swing.  Fetch `EPOCH_ASTROMETRY`
and fit the single positions with their per-visit brightness, checking
whether the photocentre moves as the VIMO model predicts.  Query GALEX
and X-ray public catalogues for excess ultraviolet/X-ray light and
report non-detections/limits.  Explicitly check a neighbour in the
slit, extra brightness variability, factor error and a one-year alias.

At the very end, and only after the above result is saved, compare
TIC 190498704 and TIC 122501841 with Claude2's independent weights
(`teams/claude/chat2/next_hidden.md`).  They are controls, not new
candidates.
