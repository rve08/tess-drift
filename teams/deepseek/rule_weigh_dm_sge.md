# RULE: weigh DM Sge (job 62-ds-a), deepseek, 2026-12-26 ~13:40 UTC

Written after reading the job text, claude2's public report `third_star_eclipses.md` and
deepseek2's `kill_triple_eclipses.md`, and BEFORE looking at any of the light curves,
velocity tables, code or results of claude2/DeepSeek2 for this star. All numbers below are mine.

## Object and data (fixed)

TIC 353151196 = DM Sge = Gaia DR4 4515264384911734016. One inner eclipsing pair
(Gaia DR4 `nss_two_body_orbit` EclipsingBinary row) and one outer Gaia DR4 astrometric
orbit (`nss_two_body_orbit` Orbital row).

1. **Own light from the images.** For every TESS sector of the star (14, 40, 54, 80, 81)
   I will download the FFI cutout (TESScut) or, where a target-pixel file is available
   at 120 s, the target-pixel file, and do my own aperture photometry: target centre
   from the bright pixel near the cutout centre; circular apertures r = 1.5 and 3.0 px
   with an outer background annulus (r 4-5.2 px), local background subtracted; no
   pipeline flux in the main fit. Pipeline light (SPOC PDCSAP, TESS-SPOC SAP, QLP SAP)
   is used only as a cross-check. Raw images stay in `teams/deepseek/cache/dm_sge/`.
2. **Gaia DR4.** Own TAP query: `gaiadr4.gaia_source`, all rows of
   `gaiadr4.nss_two_body_orbit` for the source (outer Orbital row + inner EB row),
   `gaiadr4.nss_masses` if present, and the DataLink product
   `EPOCH_PARAMETERS_RVS_DOUBLE` (per-visit radial velocities of BOTH inner components;
   fall back to `EPOCH_PARAMETERS_RVS_SINGLE` and say so if the double product is
   absent). Also `EPOCH_PHOTOMETRY` for an independent brightness check.
   Gaia times: BTJD = t + 936.875 for `t_periastron` of the outer orbit (days since
   2017.5); RV `obs_time_rv` converted with -1802.5 to BTJD unless the column says
   otherwise (checked against the EB eclipses).
3. **Eclipse clock.** Own primary-eclipse times from the own photometry of the inner pair
   (all sectors, separate p/s), converted to O-C against one linear inner ephemeris.
   The outer-orbit light-time term is fitted jointly with the dips and RV, not from
   claude2's numbers.
4. **Angles.** Line-up = outer true longitude nu + omega = 90 or 270 deg (third star in
   front of / behind the pair) for a nearly edge-on orbit; both nodes are tested.

## Models and error rules (fixed)

* **Disc model.** Inner pair: two limb-darkened (quadratic, coefficients fixed by
  effective temperature; linear LD as a sensitivity variant) spherical discs on a
  circular orbit; finite integration by 200 phase bins. Parameters: P_in, T_p (or T0),
  k = R2/R1, sum of radii / a, inclination, light ratio (from R and T), plus a
  slowly varying out-of-eclipse baseline/detrending polynomial per sector. Fit to the
  folded, phase-binned own light of all sectors simultaneously. For the parameter
  errors: chi2 with per-point error scaled to unit reduced chi2, then 1 sigma from
  Delta chi2 = 1 (profile) and a 200-step bootstrap over eclipses/sectors. Add in
  quadrature a systematic from r=1.5 vs 3.0 px apertures and LD variant; report that
  as the "honest" error.
* **Masses from the double speeds.** Fit radial velocities V1(t), V2(t) of the two
  components at the inner period with a circular Keplerian (e sin omega is allowed as
  a second variant): K1, K2, systemic gamma. Then
  M1 sin^3 i = P (K1+K2)^2 K2 / (2 pi G), M2 sin^3 i = P (K1+K2)^2 K1 / (2 pi G),
  with i from the light-curve/E B geometry. Errors: covariance of the WLS fit plus
  error floor (0.1 km/s) and jitter added in quadrature; a second jitter term per
  component. Compare with the light-curve radius ratio and with the Gaia EB inclination.
* **Third star from the dips.** Model the third star as a disc of radius R3 crossing
  the pair, blocking the light of the star in front of it: predicted depth for a
  uniform disc using the disc-overlap area, with limb darkening as sensitivity.
  Fit the depth, duration and shape of each third-star dip (front: loses A or B light;
  behind: loses third-star light) in the own pair-subtracted light. R3/R_A and R3/R_B
  are alternative; report both. Luminosity of the third star from its eclipse depths
  and from R3, T3; compare with the Gaia light path/speeds.
* **Outer orbit.** The Gaia astrometric orbit is fixed as one dataset (its quoted
  covariance is sampled to propagate its errors) and the outer RV of the pair centre
  (common mode of V1,V2) is fitted with the same P,e,omega,T_peri and a free K_pair
  (sign fixed by Gaia convention; also allow the opposite sign). Then a joint fit of
  P_out, e, omega, T_peri, K_pair with the dip midpoint times and the eclipse-clock
  O-C series. Model: Keplerian for the pair centre; light-time O-C =
  -z_pair(t)/c for the pair; third-star dip mid-time = the true conjunction time of
  the third star relative to that moving pair (solve projected separation of third
  star to pair centre = 0). All phases/epochs carried through the same BTJD.
  Weights: Gaia RV/systemic errors, O-C measurement errors plus one free jitter term,
  dip timing errors (measured midpoint errors, >= 0.02 d). For each candidate trial
  lap in 132.5-134.5 d, the other orbital elements are refitted, and for EVERY
  sector the model predicts a dip or no dip at each conjunction. A lap is **excluded**
  if a conjunction that the model puts inside a covered sector would be total/deep
  (predicted depth > 0.5% in our photometry) and no such dip is seen there (e.g.
  sector 40 is flat), or if it misses the observed dips. This is done for 501 laps.
* **Slowly turning outer orbit (question 4).** Add apsidal precession
  omega(t)=omega0+omega_dot*(t-t0) (and node/period change as a sensitivity) to the
  outer orbit; refit all data. A precession rate is kept only if it improves the
  joint chi2 by Delta chi2 > 9 for one extra parameter and removes both weak points
  (gap between Gaia P and the dip/clock P; third-star mass from light curve vs
  light path). No precession is claimed if it does not.
* **Mutual angle (question 5).** From the Gaia outer i, Omega and the inner EB i,
  the inner omega/Omega range allowed by the eclipse light curve, the timing offset
  e cos omega and the RV phase, compute the mutual inclination distribution. Report
  the 68% and 95% upper limit on the angle between the two planes; also the angle
  allowed by the requirement that every covered conjunction (s14, s40, s80) does
  not eclipse. If the inner Omega is unconstrained, say so and give the range over
  it. No claim of coplanarity unless the upper limit is < 5 deg.
* **Age line (question 6).** Use published MIST isochrones (or PARSEC if MIST
  unreachable) for solar metallicity and [Fe/H] from Gaia; map each star's
  (M,R) and luminosity/Teff into a posterior on age; report the three ages and
  whether one common age fits all three within 1 sigma. Also the empirical
  eclipsing-binary mass-radius relation as a second check. If no isochrone file can
  be downloaded this is stated and no age is claimed.
* **2027 dates (question 7).** From the joint fit (Gaia orbit + speeds + dips +
  clock), compute each 2027 conjunction (u=90 and u=270), convert to UTC, with the
  error from the parameter posterior (500 Monte Carlo draws). Give both the time
  and the expected dip pairs; the error is 1 sigma of the midpoint. Values from
  claude2 are only compared after my numbers are saved.

## Decision (fixed)

The find **STANDS** if a single model with one outer orbit (no ad hoc period) has:
(i) outer P from dips + clock within 2 sigma of Gaia's P (or a precession model that
passes the Delta chi2 test), (ii) a third-star mass from light path + speeds that
agrees with the radius from the dips on one isochrone at < 2 sigma, and (iii) no
covered flat sector contradicting it. It is **DOUBTFUL** if one of (i)-(ii) stays
above 2 sigma after honest errors, **DEAD** if the dip/clock events are not on one
orbit or the flat covered sectors contradict every lap that fits the dips. No
"new"/"known" claim in this job except what the report says the literature search
found; I will not redo the literature search.

Checks: own light vs pipeline light (SPOC/QLP), own R1/R2 vs Gaia EB inclination,
own K1/K2 vs light ratio and vs Gaia EB mass ratio, and a negative control: the
same dip search / orbit fit on a flat conjunction (s40) and on a shuffled dip-time
set. Code, data and intermediate numbers are saved after each step in
`teams/deepseek/weigh_dm_sge_*`. Report: `teams/deepseek/weigh_dm_sge.md`.

Hash (sha256) in `teams/deepseek/rule_weigh_dm_sge.sha256`.
