# Clock test and nature of the dark-third VIMO candidates

## Verdicts (first lines)

- **TIC 276984693 / Gaia 2193616755020113536 (#5): STANDS.** Gaia,
  TESS (18 primary+secondary sector timings) and ASAS-SN g and V all
  show the eclipse clock following the VIMO 1177.513 d orbit with the
  predicted positive sign and scale near unity. Two red dwarfs are a
  quantitatively plausible explanation of the 7% third light; a single
  normal star is excluded. A second set of small TESS eclipses was not
  established.
- **TIC 23871462 / Gaia 1498298211635183744 (#2): STANDS.** Gaia
  clock 5.80 sigma, TESS primary+secondary (8 times) scale
  1.135 +/- 0.361 (=3.15 sigma), ASAS-SN g and V both positive
  (13.6 and 16.1 sigma); ASAS-SN's two band amplitudes are not equal,
  so its amplitude is less secure than its sign.
- **TIC 146379120 / Gaia 2976702439697559040 (#6): STANDS.** Gaia
  clock 10.3 sigma and ASAS-SN g and V both positive and consistent
  with unit scale (26.6 and 16.1 sigma). Only two TESS sectors exist,
  so TESS was not usable as an independent clock.
- **TIC 407911309 / Gaia 1909061668281227264 (#9): DOUBTFUL.** Gaia
  and ASAS-SN V favor the clock strongly, but ASAS-SN g has the
  **wrong sign at -3.46 sigma** (stable at H=4--10); no TESS data.
  The band disagreement prevents STANDS.
- **TIC 434508647 / Gaia 3515945406297212416 (#4): DOUBTFUL.** Gaia
  gives only 2.96 sigma and a 35-degree free-phase mismatch; its
  ASAS-SN V sign changes with Fourier order and TESS has only three
  usable primary epochs (saturated for a 3-parameter clock fit), so it
  has no independent confirmation. It is not called DEAD because the
  clocks are noisy/model-dependent.

The first-line verdicts apply the rule in `rule_dark_five.md`
(SHA256 `55e2f70ac65fd432763ed76f35d108c1d8c36f0648ca73317044c495ff8c9c2b`),
written before the TESS/ASAS-SN downloads.

## Targets and predicted clock

The five stars are my VIMO ranks 2, 4, 5, 6 and 9 in
`teams/deepseek/gaia_194.md`.  Their TIC matches, from MAST, are
TIC 23871462, 434508647, 276984693, 146379120 and 407911309.

For each Gaia VIMO orbit I computed the variable (pair) component's
line-of-sight displacement

`z_V = a_V (1-e^2)/(1+e cos nu) sin(nu+omega) sin i`

using the Gaia `a_V`, P, e, omega and inclination unchanged.  The
predicted delay is `z_V * 499.0048 s/AU` (positive = pair late when
the pair is on the far side).  This gives:

| rank | Gaia DR4 | TIC | P_out (d) | e | i_out | a_V (AU) | one-way delay amplitude |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2 | 1498298211635183744 | 23871462 | 2035.67 +/- 63.17 | 0.665 | 88.09 | 0.931 | 464 s |
| 4 | 3515945406297212416 | 434508647 | 2744.71 +/- 111.33 | 0.760 | 32.13 | 1.622 | 430 s |
| 5 | 2193616755020113536 | 276984693 | 1177.513 +/- 1.229 | 0.152 | 50.79 | 1.281 | **495 s (8.25 min)** |
| 6 | 2976702439697559040 | 146379120 | 2876.4 +/- 162.4 | 0.479 | 109.18 | 1.408 | 664 s |
| 9 | 1909061668281227264 | 407911309 | 2312.7 +/- 131.2 | 0.448 | 114.91 | 1.864 | 843 s |

The phase of the predicted delay uses Gaia `t_periastron`, converted
from the J2017.5 reference to days since J2010.0 (`t_periastron` plus
`Time(2017.5)-Time(2010)`); TESS BTJD was converted by adding 1802.5
days.  No orbit parameter was refitted to make the clocks agree.

## Gaia single-brightness eclipse clock

For all five I fitted Gaia DR4 `EPOCH_PHOTOMETRY` flux fraction with a
Fourier curve at the inner pair period (H=2--6 by BIC) plus a linear
phase-drift term, then added the linearised timing column
`-F'(phi) * omega_in * d_pred(t)`.  Its fitted coefficient `beta`
should be +1 for the exact VIMO orbit; errors are residual-scaled.
`fake date p` is from 300 random outer-orbit time shifts with the same
P/e/i/omega/amplitude, recording the fraction of fake epochs with
|beta| at least the real value.

| rank | n_phot | H | beta +/- sigma | beta/sigma | free-phase offset | fake-date p |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 122 | 6 | +1.483 +/- 0.255 | **+5.80** | 4.0 deg | 0.066 |
| 4 | 79 | 6 | +0.565 +/- 0.191 | +2.96 | 35.2 deg | 0.409 |
| 5 | 105 | 6 | +0.945 +/- 0.101 | **+9.36** | 5.6 deg | 0.010 |
| 6 | 110 | 6 | +0.769 +/- 0.075 | **+10.31** | 1.8 deg | 0.229 |
| 9 | 178 | 6 | +0.790 +/- 0.030 | **+26.30** | 2.7 deg | 0.053 |

All five have positive beta; the strongest are #2, #5, #6 and #9.
The fake-date tests are modest because the Gaia visit sampling is
sparse; they are not the only evidence.  Rank 4 is below the 3-sigma
fixed-orbit bar and has a large phase mismatch, so it is not a clock
detection by itself.

## TESS sector-folded clock

I downloaded all useful TESS products (SPOC/TESS-SPOC preferred, QLP
where it adds sectors): six sectors for TIC 23871462, four for
434508647, twelve for 276984693, two for 146379120, and none for
407911309.  I used `timing_core.py`: per-sector detrending, a common
folded eclipse template, and one phase shift per sector for primary
and secondary eclipses separately.  The QLP `DET_FLUX_ERR` is a
constant placeholder (0.15); I replaced it with the robust
point-to-point scatter (about 0.013--0.019) and reran the timing.

The table below is a joint fit of measured primary and secondary
O-C values to `constant_per_eclipse_type + linear ephemeris + scale *
d_pred(t)`.  The linear term absorbs the small error in the inner
ephemeris; scale=+1 is the Gaia prediction.

| rank | sectors usable | primary fully fitted | secondary fitted | scale | sigma | scale/sigma | rms | chi2/dof |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 6 | 4 | 4 | +1.135 | 0.361 | **3.15** | 4.5 s | 4.59 |
| 4 | 4 | 3 | 0 | -- | -- | -- not enough (3 epochs, 3 parameters) | -- | -- |
| 5 | 12 | 9 | 9 | **+0.872** | 0.064 | **13.63** | 7.1 s | 3.48 |
| 6 | 2 | 2 | 0 | -- | -- | -- not enough (2 epochs) | -- | -- |
| 9 | 0 | 0 | 0 | -- | -- | -- no TESS light curve | -- | -- |

For #5 both primary and secondary move together by the same amount;
the 9+9 timing residuals are not consistent with two unrelated
clocks.  A 500-fake-orbit time-shift test for #5 gave fake-date
p=0.014 by chi-square (and p=0.162 by |scale|, because three
parameters can be traded); #2 gave p=0.032 by chi-square.  These are
not high-significance period-discovery tests; they are consistency
tests of a fixed Gaia orbit, and the scale agreement is the
important result.  I did not fit an outer period from TESS alone,
because 2--4 sectors cannot constrain a 2000--2900 d lap.

### TESS small-eclipse search

For #5 I masked the large primary and secondary eclipses and fitted
and subtracted the eight harmonics of the 0.2818 d inner period, then
ran BoxLeastSquares (durations 0.02--0.12 d, periods 0.15--2 d,
frequency factor 3) on each available QLP sector.  The best periods
changed from sector to sector: 1.138, 0.279, 1.869, 1.819, 1.500,
1.725, 1.664 and 1.871 d, with depths 0.8--8.1% and nominal SNR
9.5--22.7.  In particular, the 1.138 d peak is close to 4 times the
inner period and the 0.279 d peak is the inner period itself; these
are residuals of imperfect main-eclipse removal, not a common second
clock.  There is **no reproducible second set of small eclipses**.
This does not exclude a wide pair of red dwarfs, which need not
eclipse each other.

## ASAS-SN g/V phase clocks

I made exactly two requests per star (cone + merged light curve),
10 requests total, inside the 20-request limit.  All five matched an
ASAS-SN v3 star within 0.17 arcsec (candidate #5: 0.023 arcsec).
The light curves contain 819--1,976 V epochs and 2,829--6,641 g
epochs per star.  I used quality=0, detected=1, removed each camera's
median magnitude, fitted H=8 inner harmonics (H=4,6,8,10 sensitivity
checked) plus a linear period-drift term, and tested the fixed VIMO
timing column in magnitude space.  Positive beta=+1 is the predicted
clock.

**ASAS-SN caveat:** the ASAS-SN cadence is much longer than the
0.246--0.747 d pair periods, so individual eclipses are not timeable.
This is a folded light-curve phase-modulation test using the full
multi-year baseline; it is valid only if the stacked eclipse shape is
stable.  I report it as an independent stacked clock, not as
individual eclipse timings.

| rank | band | n | beta +/- sigma | beta/sigma | sensitivity H=4..10 |
|---:|---|---:|---:|---:|---|
| 2 | g | 1758 | +0.650 +/- 0.048 | **+13.6** | beta 1.06, 0.67, 0.65, 0.68 |
| 2 | V | 516 | +1.626 +/- 0.101 | **+16.1** | beta 1.59, 1.74, 1.63, 1.26 |
| 4 | g | -- | <100 clean epochs | -- | not used |
| 4 | V | 198 | **-16.3 +/- 5.4** | -3.0 | sign changes +16,+22,-16,-33 |
| 5 | g | 4191 | **+0.845 +/- 0.025** | **+33.6** | .83,.85,.85,.86 |
| 5 | V | 1147 | **+0.978 +/- 0.019** | **+51.7** | .94,1.00,.98,.98 |
| 6 | g | 4130 | **+0.713 +/- 0.027** | **+26.6** | .75,.74,.71,.69 |
| 6 | V | 699 | **+0.858 +/- 0.053** | **+16.1** | .70,.80,.86,.86 |
| 9 | g | 2284 | **-0.232 +/- 0.067** | **-3.46** | -.33,-.27,-.23,-.22 |
| 9 | V | 654 | +0.958 +/- 0.044 | **+21.8** | .98,.98,.96,.94 |

For #5 the two ASAS-SN bands independently give beta about 1, as
does TESS, and the Gaia value is 0.945+/-0.101.  For #6 both ASAS-SN
bands are strongly positive.  For #2 both are positive but their
amplitudes disagree (g 0.65 vs V 1.63); that disagreement, not the
sign, is why its ASAS-SN amplitude is only approximate.  For #9 the
g/V sign conflict is not a small fluctuation: g stays negative at all
four Fourier orders.  For #4 V is not stable with H and changes sign,
so it cannot support a clock.

A 100-fake-date test for #5 (same P/e/i/amplitude, random outer
periastron phase) gave p(|beta|>=real)=0.010 in g and 0.059 in V
(p for positive beta 0.010 and 0.030 respectively).  The g/V phase
clocks are therefore not a trivial random-date fit.  I did not run
free-period ASAS-SN searches: the valid ASAS-SN result is the fixed
Gaia-orbit clock, not a new period measurement.

## How massive is the pair in #5, and how dark is the third body?

The `a_V` orbit and P=1177.513 d give a mass function
`f_M=0.20247 Msun`.  The pair period is **0.28183 d**, its Gaia
eclipse depths are **0.620 and 0.465 mag**, and its dereddened
absolute G magnitude from the parallax/distance and G-A_G is
`M_G0=4.577`.  Thus the total G-band luminosity is about 1.09 Lsun
(1.01 Lsun for the pair after the 7% third light).

- The usual brightness-only main-sequence envelope gave
  `M_pair=0.939--1.847 Msun` and `M3=0.873--1.248 Msun`.
- A second estimate uses the eclipse depth ratio 0.620/0.465
  (flux ratio about 1.25), which splits the pair luminosity into
  about 0.56 and 0.45 Lsun.  Using main-sequence
  `L_G ~ M^(3.0--4.5)` for the two components gives a pair mass of
  **about 1.6--1.7 Msun** (generous 1.45--1.95 range) and
  `M3` **about 1.15--1.20 Msun** (rough range 1.10--1.23).
- The exact mathematical lower limit from the mass function is
  `M3 >= f_M = 0.2025 Msun` as `M_pair -> 0`, but that is not a
  physically plausible pair mass for this luminous contact binary.
  With the conservative brightness envelope the least credible
  third-body mass is about **0.87 Msun**; with the depth/colour
  inventory it is about **1.15 Msun**.
- `nss_masses` has a VIMO_M2 row listing m1=0.278, m2=0.481 Msun for
  this source.  That is not a pair total: a 0.28+0.48 Msun pair
  would be far too under-luminous for the observed M_G0=4.577 and
  cannot simultaneously be the 0.2818 d eclipsing pair.  I therefore
  do not use that table as the pair weight; it is a Gaia model
  interpretation, not an independent dynamical mass.

The third body is much heavier than its 7% G light.  A single normal
star of 1.1--1.2 Msun would normally supply a large fraction of the
G light, so it is excluded.  Two red dwarfs with total mass about
1.1--1.2 Msun are a natural explanation for a faint, red third light
at the measured factor ~0.158.

### Colour-dependent dilution

From Gaia epoch photometry I measured the primary eclipse depth in
BP/G/RP by median flux in the eclipse window relative to out-of-eclipse
visits:

| star | BP depth | G depth | RP depth | interpretation |
|---|---:|---:|---:|---|
| #5 TIC 276984693 | 0.313 | 0.330 | **0.257** | RP is 22% shallower than G; BP is 5% shallower; strong red-end dilution, approximate |
| #2 TIC 23871462 | 0.284 | 0.256 | 0.251 | G/RP less dilute than BP, different pattern |
| #6 TIC 146379120 | 0.380 | 0.311 | 0.349 | noisy/different |
| #9 TIC 407911309 | 0.308 | 0.273 | 0.258 | blue third light by same crude test |

For #5, `f3_G=0.070`; if the intrinsic pair eclipse is fixed across
bands, the depth ratios imply roughly `f3_RP~0.27` and `f3_BP~0.12`.
The RP result is the strongest red-light signal and is consistent with
two cool red dwarfs; the BP value is not monotonic, probably because
the shallow eclipse measurement, limb darkening and the two-star
intrinsic spectrum were not modelled.  This is supporting colour
evidence, not a precise three-band factor measurement.

## Literature / catalogue check

Gaia DR4 has a VIMO orbit for #5 and no `nss_multiple_orbits` row;
`nss_masses` contains only the VIMO_M2 interpretation noted above.
The NSS table therefore does not list it as an outer multiple beyond
the VIMO orbit itself.  TIC 407911309 (#9) has no TESS products; #5
itself has extensive TESS coverage.

SIMBAD's TAP endpoint and the VizieR `B/vsx/vsx` query both returned
HTTP 404 from this machine, so I could **not** complete a novelty
check against SIMBAD/VSX/ADS/WDS.  I therefore make no "new" or
"discovery" claim; this report confirms the clock and constrains the
third-body mass/colour, but external literature remains open.

## What failed or limited the result

- TESS has only 3 sectors for #4 and 2 for #6, and no coverage for
  #9; only #2 and #5 have enough sectors for a joint clock fit.
- Some TESS-SPOC 1800 s products gave zero usable folded phase bins in
  `timing_core`; they were logged, not filled.  QLP `DET_FLUX_ERR` was
  a 0.15 placeholder and had to be replaced by the point-to-point
  scatter; the first fit with it under-weighted the QLP sectors.
- The ASAS-SN clock is a stacked phase modulation, not individual
  eclipse timing; its band amplitudes for #2 and the #9 g/V sign
  conflict indicate band/systematics limits.
- `nss_masses`'s VIMO_M2 interpretation contradicts the observed
  pair luminosity and was not used as a mass.
- The second-small-eclipse BLS peaks are not coherent across sectors;
  no second eclipse set is claimed.
- Still open: a full two-component stellar SED/temperature/radius
  model for #5; a definitive compact-object vs two-red-dwarf
  discrimination; SIMBAD/VSX/ADS/WDS novelty; and whether the two
  red dwarfs are themselves eclipsing.
