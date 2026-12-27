STANDS

# Independent check of the tight triple around TIC 445629492

I fixed and hashed `teams/deepseek/rule_tight_triple.md` before opening
this target's light curves, RVs or ASAS-SN data. I did not read
`teams/claude/SPOILER_tight_triple_445629492.md` before saving this
result. I used my own measurement/fit code, MAST TESS products, the
documented QLP clock repair for sector 85, ASAS-SN V3 photometry and
Gaia DR4 epoch RV tables. **The claim stands: three independent
measurements give a coherent outer lap near 108.6 days, the individual
TESS eclipses require a many-minute timing wave, and a Newtonian
three-star model with the stated masses naturally produces an effect of
the observed size.**

## TESS data and the QLP sect 85 timestamp repair

MAST returns QLP light curves for sectors 18, 58 and 85, and a TESS-SPOC
light curve for sector 18. I used TESS-SPOC for sector 18 (sound TIME),
QLP for sector 58 (not in the bad-clock list), and QLP sector 85 after
repair. The bad QLP sector 85 TIME column was **not** used: I generated
the corrected time from CADENCENO using
`teams/claude/chat4/qlp_clock/qlp_time.py` with RA=36.224596,
Dec=+58.154273. The correction ranges from -2.1 s to +129.7 s
(mean +58.9 s), as expected from the QLP warning. All three products
were quality-zero, finite, positive flux. The TIC object is Gaia DR4
458889050537771648 (G=11.50, Tmag=10.98).

## Inner binary and the individual TESS eclipses

The TESS light curve has two deep eclipses per ~8-day orbit; the events
are visible every ~3.99 d. I measured **each individual eclipse**
separately with a local generalized-Gaussian plus quadratic baseline fit
to the flux. `tight_measure.py` found 16 useful events: 5 in sector 18,
7 in sector 58, 4 in sector 85 (some predicted events fall in data gaps).
Primary events are the deeper/wider ones (depth ~0.45--0.47, FWHM
~5.6 h); secondary events have depth ~0.44--0.45 and FWHM ~5.36 h. I
kept the two trains separate everywhere below.

The linear fit to all individual events (one zero point per train, a
common inner period) gives **P_inner = 7.9853893 d**, with a linear O-C
rms of **281.6 s**. The individual times and linear residuals are:

| sector | eclipse | BTJD centre | depth | linear O-C (s) | after 108.3-d model (s) |
|---:|---|---:|---:|---:|---:|
| 18 | secondary | 1793.227 | 0.440 | +258 | -81 |
| 18 | primary | 1797.228 | 0.471 | +376 | +70 |
| 18 | primary | 1805.210 | 0.462 | +158 | +48 |
| 18 | secondary | 1809.194 | 0.452 | -109 | -64 |
| 18 | primary | 1813.195 | 0.455 | +36 | +24 |
| 58 | primary | 2883.239 | 0.456 | -52 | +20 |
| 58 | secondary | 2887.223 | 0.445 | -262 | -3 |
| 58 | primary | 2891.222 | 0.455 | -256 | -19 |
| 58 | secondary | 2895.207 | 0.445 | -348 | +23 |
| 58 | primary | 2899.207 | 0.453 | -305 | -12 |
| 58 | secondary | 2903.193 | 0.445 | -336 | +30 |
| 58 | primary | 2907.193 | 0.448 | -261 | -35 |
| 85 | secondary | 3613.905 | 0.443 | +511 | +56 |
| 85 | primary | 3617.902 | 0.453 | +378 | -75 |
| 85 | secondary | 3621.888 | 0.443 | +286 | +38 |
| 85 | primary | 3633.868 | 0.447 | -74 | -21 |

(Full precision is in `tight_triple_results/tess_timing_fit.csv`;
`tight_triple_results/tess_events.csv` has the fit shapes/depths.)

The linear residuals are large and smooth: in sector 18 primary O-C
falls from +376 to +36 s, in sector 58 primary O-C stays around -52 to
-305 s, and in sector 85 it falls from +378 to -74 s. Fitting a single
sinusoid plus linear term at fixed inner ephemeris gives:

- **P_out = 108.32 d**, semi-amplitude **576.5 s**, phase 1.635 rad;
- residual rms **45.1 s** (54.4 s for 11 dof; formal amplitude error
  37.6 s, so the amplitude is formally ~15 sigma);
- primary-only rms after the wave 42.2 s, secondary-only 48.7 s — the
  two eclipse trains follow the same wave;
- the linear chi-square in seconds^2 falls from 1,268,420 to 32,603.

I also scanned outer periods from 60 to 200 d directly. The best is
108.32 d. Nearby aliases are much worse: 153.0 d has residual rms 55.9 s
and 83.7 d 57.6 s; 109.0 d has 63.8 s. With the residual-scaled errors
the 1-sigma local interval is about **108.1--108.5 d**. The three TESS
sectors span 2,552 d, i.e. **23.5 cycles** of a 108-d orbit: although
there are only three sectors, the data cover a full lap many times and
do constrain the lap. Longer/shorter laps outside the local minimum
(notably 83.7 and 153 d) are worse by several in chi-square but are not
utterly impossible from TESS alone; ASAS-SN below breaks them.

## ASAS-SN independently gives the same lap

I downloaded the public ASAS-SN V3 light curve (star_id 8074713): 1,952
quality-zero g points from BTJD 1320 to 4396 (2018--2026) and 404 V
points from BTJD 8 to 1452 (2014--2018). I built an inner-binary flux
template from the high-cadence TESS sector 58 (60 harmonics,
phase-folded at P_inner=7.9853893 d; residual 0.0023). No TESS eclipse
O-C value was used in the ASAS-SN fit.

I fitted the ASAS-SN fluxes directly for a phase delay
`d(t) = d0 + d1*(t-t0) + A*sin(2*pi*t/Pout) + B*cos(2*pi*t/Pout)` in
the phase of that template, with a quadratic baseline and the two
ASAS-SN g camera offsets. The fit is over all 1,952 g points, not just
seasonal averages.

- **g alone: P_out = 108.9 d**, semi-amplitude **581 s**, reducing the
  weighted chi-square from 16,117.7 (no outer term) to 15,887.4, a
  Delta-chi-square of **230** for the added 3 parameters. The preferred
  period is 108.88 d and 108.9--109.0 d fits equally; 104 d is worse by
  Delta-chi-square 11.5, 100 d by 30, 153 d by 46.
- TESS-SPOC/QLP give 108.3 d and 576 s; ASAS-SN g gives 108.9 d and
  581 s. These independent amplitudes agree to 1%.
- V (2014--2018) has only 404 quality-zero points and gives only a weak
  outer fit (best ~104 d, Delta-chi-square ~13, amplitude ~325 s); it
  is not used as a period measurement. The g baseline spans 3,312 d =
  **30.5 cycles** of 109 d, so ASAS-SN alone covers the lap fully.

The ASAS-SN g-only result is the second independent witness of the
claimed 109-day lap; the V data are consistent in rough phase/amplitude
but too noisy to add weight.

## Gaia DR4 speeds: two real inner components, unequal roles, outer swing

Gaia DR4 source 458889050537771648 has:

- `nss_two_body_orbit`: one **EclipsingBinary** solution, inner period
  **7.985405 d**, e=0, inclination 89.93 deg, subtype S1S2T2. This is the
  inner pair, not the claimed 108-d outer orbit.
- `nss_acceleration_astro`: a significant **JerkColour** astrometric
  acceleration solution (significance 38.8, `astrometric_jitter`
  0.088 mas), i.e. evidence for additional long-timescale motion.
- `nss_multiple_orbits`, `rvs_two_body_orbit` and `rv_combined_orbital_solutions`:
  no rows. I found no already-published outer ~109-d orbit.
- DR3 `nss_two_body_orbit` and `nss_non_linear_spectro` have 0 rows for
  this source. (The DR3 acceleration table was overloaded during my
  final retry and is not claimed either way.)

Gaia DR4's `EPOCH_PARAMETERS_RVS_DOUBLE` product (explicit
`RELEASE=Gaia DR4`) contains **19 transits** for this source, all with
valid primary and secondary velocities and all flagged `rv_assumed_sb2`.
The single-line `EPOCH_PARAMETERS_RVS_SINGLE` product has 26 transits
whose single-star validity flags are all false; `all_source_rvs` marks
the single-star radial velocity invalid and reports
`fraction_double_lined=0.422`. Thus the two velocity columns are genuine
double-line detections, not a single clean line that can be read as one
star.

**They are the inner pair, but the raw primary/secondary roles switch.**
The absolute velocity difference has a strong periodogram peak at
**3.9924 d = P_inner/2** (Lomb-Scargle power 0.91); velocity pairs taken
0.08 d apart can have opposite signs while `is_reordered` is blank. The
velocity separation reaches about +/-159 km/s, of the same order as the
expected inner K1+K2 ~158 km/s for 1.54+1.72 Sun masses and P=7.985 d.
Naive signed folding at 7.985 d is therefore bad, and a naive mass
weighting using the raw column labels is not reliable. The **mean of
the two speeds** is invariant under role swaps and is the appropriate
pair-centre clock here.

For the equal-weight pair mean `(v1+v2)/2`:

- the weighted fit with a constant gives chi-square 1220.8; a linear
  trend 1053.1; adding a sinusoid gives **chi-square 134.8** for
  2 extra parameters at **P_out = 108.63 d**;
- semi-amplitude **14.25 km/s**, residual rms 2.88 km/s;
- the RV periodogram after linear detrending has its clear maximum at
  108.6 d (108.5--108.8 d acceptable; the local structure around the
  109-d claim is much tighter than the TESS-only period because Gaia
  spans 1,729 d = 15.9 cycles).

This is the previously claimed ~13 km/s swing: my value is 14.3 km/s
with equal weights. For m3=0.75, m1+m2=3.26 Suns and P_out=108.6 d the
predicted pair-centre RV semi-amplitude is **13.3 km/s**, in good
agreement. (The raw mass-weighted number, using the sometimes-swapped
column labels, is 18.8 km/s and should not be overinterpreted.) A simple
blend of the two inner-star lines is therefore not an alternative
explanation: the mean cancels the inner K1/K2 motions and leaves the
outer-star reflex. The two lines are consistent with the inner pair;
the large single/double blending flags mainly mean that one must use the
double-line table and average the components to measure the pair centre.

## Three-star gravity: light-time alone is not the timing signal

The observed Gaia pair-centre RV semi-amplitude is 14.3 km/s. For a
circular outer orbit this predicts a light-travel (Roemer) timing
semi-amplitude of only
`K_pair * P_out / (2*pi*c) = 66 s` (and the stated 0.75-Sun mass gives
13.3 km/s and 66 s as well). The observed TESS timing semi-amplitude is
577 s, about nine times larger, so a light-time-only explanation would
not fit.

The dynamical perturbation does. Using the stated masses
(1.54+1.72+0.75 Suns), P_in=7.985 d, P_out=109 d and circular coplanar
initial conditions, I integrated Newtonian three-body equations
(DOP853, 800 d, 200 inner conjunctions) and measured the geometric
eclipse times including the line-of-sight light travel. The resulting
O-C has rms **250 s** and peak-to-peak range **1,031 s** for one
arbitrary outer phase; the observed sinusoid has semi-amplitude 577 s
(peak-to-peak ~1,153 s, rms ~407 s). The peak-to-peak timing scale is
the same order. The light-time part alone
is 66 s; the rest is the gravitational perturbation of the inner orbit
by the third star. I did not try to fit the outer eccentricity,
inclination or phase to the TESS curve with this simple circular
integrator; the point is that the claimed masses and periods naturally
produce the observed ~10-minute timing scale without an unphysically
massive/close companion.

## Verdict

**STANDS.** My sound-time individual TESS eclipses have linear O-C rms
281.6 s, fit a coherent **108.32-d, 576.5-s** wave with residual 45.1 s
and both primary/secondary trains agreeing. ASAS-SN g independently
measures **108.9 d, 581 s** (Delta-chi-square 230). Gaia DR4 double-line
pair mean independently measures **108.63 d, 14.25 km/s**; the predicted
pair-centre RV for 0.75 Suns is 13.3 km/s. A Newtonian three-star model
with the stated masses/period gives the observed hundreds-of-seconds
dynamical timing perturbation, while light-time alone is only 66 s.
The remaining TESS aliases (83.7 d, 153 d) are worse and are broken by
ASAS-SN; the raw Gaia component labels swap and the single-star RV is
invalid, but the two-line pair mean is robust and is not a simple
single-line blend. No outer 109-d orbit is already in the DR3/DR4
orbit tables.

## After-the-result comparison with the SPOILER Claude report

Only after saving the result above did I read
`teams/claude/SPOILER_tight_triple_445629492.md`.

- We reach the same **STANDS** verdict. Claude1's q=0.897 weighted Gaia
  pair-centre fit gives 12.9 km/s (range 11--15.4) at P=108.25 d
  (95% 108.0--108.5 d), and their TESS eclipse times show the same
  ~10-minute wave. My independent equal-weight mean gives 14.3 km/s at
  108.63 d, within their quoted amplitude range; my TESS-only sinusoid
  gives 108.32 d / 576.5 s with 45 s residual, versus their joint
  three-star fit at 109.06 d and ~35 s timing residual. The small
  differences are fit choices (they combine TESS+RV in a full gravity
  model; I first measure TESS and Gaia independently and use a simple
  circular coplanar integration to check the physical scale).
- Their gravity fit finds a third-star mass around 0.83 Suns (0.77--0.84
  for similarly good starts), slightly above the 0.75-Sun lead value.
  My corrected fixed-0.75-Sun coplanar integration gives O-C rms ~250 s
  and peak-to-peak ~1,031 s (observed sinus peak-to-peak ~1,153 s);
  the scale is right, though the detailed waveform/phase is not fitted
  by my simple model. Their fitted value is the sharper one. I caught
  and fixed a centre-of-mass initialization bug in my simulation after
  the first version of this report; all numbers here are from the
  corrected run.
- They explicitly warn that the leftover timing residuals are larger
  than the formal errors (up to 80 s), that the model is incomplete and
  that only three TESS sectors exist. My TESS sinusoid residual is 45 s
  raw (54 s per dof), and my ASAS-SN g fit has weighted residual scatter
  ~2.9 formal errors, so I agree that a simple sinusoid/round model is
  not the final word. Their full gravity model is more ambitious than
  my simple circular three-body check but describes the same ~109-day
  phenomenon.
- Their new-gravity result predicts a third star in front near BTJD
  1758.9 + 109.06 n; I did not independently test for a third-star
  eclipse/dip or fit the outer eccentricity/tilt. That is a remaining
  prediction rather than a point of disagreement.
- One observational caution I found in the public Gaia tables is that
  the raw primary/secondary velocities switch roles between transits
  (`is_reordered` is blank; the absolute velocity difference peaks at
  P_inner/2), and the single-star RV product is invalid. Claude1 did
  not mention this; their q-weighting evidently handled the role
  ordering to get such a small scatter. The two lines are still the
  inner pair, and the mean/pair-centre reflex is robust.
- ASAS-SN g, which was not in Claude1's brief SPOILER report, provides
  the additional independent period/amplitude measurement: 108.9 d,
  581 s, Delta-chi-square 230, fully covering the lap. This is the
  strongest independent confirmation of the 109-day lap besides the
  TESS eclipses.
