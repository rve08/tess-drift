# Rule for 29-ds-a-weigh-hidden-four (deepseek), fixed before the joint fit

Written 2026-12-25, before any joint clock+speed+position fit for the four
stars was run.  I had already read my own earlier clock/speed/position
results, Claude2's `slide_search.csv` and GPT's `slide_follow.csv`; those
were the starting points named by the job.  This rule fixes the model,
the meanings of the columns and the error method *before* the joint fit.

Targets: TIC 63562828, 241124870, 28006159, 354158980.

## Inputs (already on disk, no new ASAS-SN requests)

- `teams/deepseek/clock_nine_oc.csv`: ASAS-SN 150-d block and TESS-sector
  delays, `t_centre` (BTJD), `delay_s`, `delay_err_s`, band/instrument.
- `teams/deepseek2/cache/speeds9/<tic>_RVS_SINGLE.csv`: Gaia DR4 per-visit
  single-line RVs, same filter as speeds9_fit.py (valid flag, finite
  RV/error, 0.1 km/s error floor, BTJD = obs_time_rv - 1802.5).
- `teams/deepseek2/cache/speeds9/<tic>_ASTROMETRY.csv`: Gaia DR4 epoch
  along-scan positions, same transit construction as speeds9_positions.py
  (drop CCD 0, used_by_agis_al, 5-MAD clip within a transit, sigma=
  max(0.05,std/sqrt(n)) mas), plus the transit `g_mag` from the same rows.
  `dn = 10**(0.4*(g-g10))-1` with g10 the 10th percentile of transit g
  (0 out of eclipse, >0 in eclipse); this is the only use of Gaia's
  epoch brightness.  It enters the astrometric slide term (below).
- Inner period `P_in_d` from `teams/deepseek/clock_nine.csv` only for the
  optional small inner-period sine in the RV model.

## One common orbit

Keplerian outer orbit, nonlinear parameters: P (lap), e (stretch),
T_peri (BTJD, nearest periastron to BTJD 2500), omega (argument of
periastron of the pair's barycentre orbit), i (tilt, 0 = face-on,
90 = edge-on), Omega, a12 (semicentre of the pair's barycentre orbit in
AU), S (dimensionless light-mixing parameter), f_v (signed speed scale),
plx (mas).  E solved from M = 2 pi (t - T_peri)/P; X = cos E - e,
Y = sqrt(1-e^2) sin E.

- Eclipse clock: delay = b0 + b1*dt/1000 + bV*I_V + bT*I_TESS +
  (a12 sin i / c) * (sin omega X + cos omega Y).  [seconds]
- Gaia RVs: v = gamma + u1 sin(phi_in) + u2 cos(phi_in) +
  f_v * c * d(delay_orbit)/dt (km/s); f_v is the single free factor on
  the size of the speed swing relative to the swing the fitted clock
  orbit implies for the pair's barycentre.  phi_in = 2 pi (t-tref)/P_in.
- Gaia positions: along-scan = astrometric baseline (sin psi, cos psi,
  dt*sin psi, dt*cos psi, parallax_factor*plx) +
  plx * a12 * (1 - S - dn*S) * unit_sky_orbit(i,omega,Omega, X,Y),
  projected on the scan direction (sin psi * East + cos psi * North).
  `unit_sky_orbit` is the standard Thiele-Innes rotation of the same
  Kepler ellipse, semimajor axis 1.  This form follows directly from
  r_phot = (l_p - l3*q) r_pair - dn*l3*(1+q) r_pair, so
  S = l3(1+q) and a_phot = a12*|1-S|.

Linear nuisances (profiled out by weighted least squares at every
nonlinear step): clock [1, dt/1000, I_V, I_TESS]; RV [1, sin phi_in,
cos phi_in]; astrometry [sin psi, cos psi, dt*sin psi, dt*cos psi,
parallax_factor].  (plx is then the coefficient of parallax_factor; it is
kept as a separate linear output, not a nonlinear parameter; a12 is
expressed in AU using that plx.)  Weights 1/sigma as given, no extra
jitter, no clipping beyond what the input tables already did.

Start values: clock_nine.csv (P, e, date, omega, K), positions_nine.csv
(i, Omega), a12=K*c/AU/sin i, S from the slide-size relation
S=1-a_phot/a12 (sign allowed), f_v from the speeds/clock ratio; several
starts covering the (omega -> omega+pi, i -> 180-i, Omega -> Omega+pi)
sign branches.  Local least-squares (trust-region) minimizing the
combined weighted chi-square; the best minimum is reported; distinct
local minima and the sign branches tried are recorded.

## Quantities derived from the fit

- lap = P, stretch = e, date = T_peri (BTJD, with calendar date).
- tilt = i (deg, 0 face-on; also quoted as 90-i to the edge-on plane).
- a12 and a_phot in AU; S = l3(1+q).
- q = M_pair/M3 = |f_v| **under the standard reading that the Gaia RVS
  lines are the third star's lines** (it is the sharp-lined star that
  Gaia sees).  l3 = S/(1+q).  If instead the RVs were the light-weighted
  mean of pair and third star, |f_v| would equal |1-S|; this is reported
  as a check but not used as the primary reading.
- M_total = (a12(1+q))^3 / (P/365.25)^2 Suns; M3 = M_total/(1+q),
  M_pair = q M3.
- speed swing factor = f_v (signed; negative means the RVs run opposite
  to the pair's clock velocity).  Also report |f_v|, the implied RV
  semi-amplitude |f_v|*K12 and |f_v|/|1-S| (1 would be pure light
  weighing, f_v=0 no signal).

## Error bars: 500 fake sets with the same scatter

After the real fit, for each star and each of 500 fake sets: add to the
best model, separately in each data set (ASAS-SN clock, TESS clock, RVs,
astrometry), a randomly permuted copy of that data set's standardized
residuals times its own error bars (same empirical scatter and
distribution, order destroyed).  Refit the identical model from the real
best fit.  The 16th-84th percentile of the 500 refits gives the quoted
range; the real-fit formal covariance is reported separately.  The fake
sets also give the per-year forecast ranges.

## Forecasts

Predicted eclipse delay (seconds, positive = late) relative to the
*linear* part of the fitted clock baseline (b0 + b1*dt/1000, V=0,
TESS=0), at the middle of 2027, 2028 and 2030 (1 July 00:00 TDB, BTJD
from calendar) and the min/max over each calendar year; median and
16-84% range over the 500 fake sets.  Also the date and delay of the
nearest predicted extremum after 2026 if useful.

## Wording / honesty

"weight" means mass in Suns.  Ranges from the 500 fakes are statistical
only and inherit the scatter and the model; the light share is tied to
the RVS-lines-are-the-third-star reading.  If the fakes show S or l3
outside [0,1], or masses outside 0.1-20 Suns, say so rather than clip.
