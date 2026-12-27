# RULE 43-ds2-a-solve-giant (written 2026-12-26 ~01:30 local, before any new data)

All prior facts below are from my own 28-ds2-b / 37-ds2-a reports.  I have NOT
opened `teams/claude/SPOILER_giant_150085705.md` or GPT's giant note, and will
not until every number and verdict in this job is written down.

Object: Gaia DR4 5593826360487373696 = TIC 150085705 (C below).

## Fixed inputs (own prior work)

- Gaia NSS Orbital: P = 299.109647 +- 0.767629 d; e = 0.304230; i = 88.7302
  +- 1.4354 deg; omega = 35.7554 +- 10.1349 deg; Tp = -94.4310 BTJD;
  a_phot = 0.349226 +- 0.009178 mas (semi_major_axis).  Gaia `vari_lpv`
  Fourier RV amplitudes are NOT used as K.
- Photometric dip: Gaia epoch fluxes (101 visits) dip near BTJD T = 1066.931585;
  pre-registered box in my 28-ds2-b: half width w = 0.0594 in phase (35.53 d).
  ASAS-SN g: 689 in-window / 4430 out, Delta_g = 0.2777 mag (51.5 sigma);
  V Delta_V = 0.2544 (15.3 sigma); 11/11 g laps and 5/5 V laps fade.
- Distances: Gaia GSP-Phot 4263 pc; Gaia parallax 0.174478 +- 0.007765 mas
  (5731 pc).  R_gspphot = 53.15 R_sun (52.66-53.71), R_flame 53.02, T_eff
  7385 K, L_flame 7473 L_sun, mass_gspphot 7.29, mass_flame 8.94.  A
  parallax-distance radius from L and Teff is ~66 R_sun.
- ASAS-SN raw light curve: `cache/giant/asassn_C.csv` (g + V), already
  downloaded; points `detected == 1`, finite mag.  No further ASAS-SN request.

## Data to fetch now (own code)

1. DataLink `EPOCH_PARAMETERS_RVS_SINGLE` for this source (all visits).
2. DataLink `EPOCH_ASTROMETRY` for this source (single positions).
3. 2MASS + ALLWISE photometry by coordinate/TIC name; Gaia DR4 `ap_xp` already
   in `giant_gaia_ap_xp.csv`.  Old surveys: query ASAS-3 by coordinate; query
   DASCH plates by coordinate (report coverage or miss); SIMBAD/VSX/ADS by TIC
   and Gaia id as a novelty/emission check.  Hydrogen: query Gaia DR4
   `astrophysical_parameters`/RVS products and public spectroscopy (SDSS,
   LAMOST, APOGEE, GALAH) by coordinate; report nulls and failures.
   No invented data: absent coverage is "not available", not a null result.

## RV model and fit (fixed)

Relativistic none.  Keplerian:
`v(t) = gamma + K [cos(nu(t)+omega) + e cos(omega)]`, positive = receding
(standard Gaia convention).  Parameters: P, e, omega, K, gamma, M0 (mean
anomaly at t_ref = 1066.931585).  Solve Kepler's equation exactly (Newton,
tolerance 1e-12), start from the Gaia NSS values, use weighted least squares
with sigma = quoted RV error, then a Gaussian jitter s added in quadrature
(maximise log-likelihood over parameters + s).  Search P in 250-350 d on a
grid of 100 values to avoid a local minimum; keep the global best.
Model `all`: all finite RV visits with positive error.
Model `out`: drop every visit inside the fade, i.e. |((t - T)/P_Gaia + 0.5)
mod 1 - 0.5| <= 0.0594; refit exactly as above.  Report P, e, omega, K, gamma,
s, chi2, dof, RMS for both, and the RV phase-folded curve near phase 0.

Bootstrap: 1,000 residual bootstraps (resample all fit residuals, add them to
the model, refit P, e, omega, K, gamma, M0) with the fitted jitter included in
the noise model; report 2.5/16/50/84/97.5 percentiles.  An extra ripple
scatter is the fitted jitter s (also quote the residual RMS and the 2.5-97.5
range of s across the bootstrap).  Also report a leave-one-visit-out range of K.

Mass function: `f(m) = P K^3 (1-e^2)^(3/2) / (2 pi G)` in solar masses.
For M1 = 0.5, 1, 3, 7, 9 M_sun solve `f(m) = M2^3 sin^3 i/(M1+M2)^2` with
sin i from Gaia i = 88.7302 deg and also sin i = 1; report M2 and M_tot.
The "least weight" is the M2 at the given M1 with the reported i; its range
comes from the K,P,e bootstrap (central 16-84%).  Also give a lower bound from
the 97.5 percentile of the mass function.

"Who is in front" test (fixed): the photometric fade centre T is when the
giant must be behind the companion for a dark eclipse.  A star behind the
companion recedes from us: v(T) - gamma > 0.  (At fixed orbital elements the
companion-in-front conjunction is nu + omega = 90 deg; verify the sign of the
fitted v at that conjunction, not only the astrometric omega.)  Compute
`v_pred(T) - gamma` and its bootstrap uncertainty, and also the model-free
mean/median residual of the (few) RV points within |phi_fade| <= 0.0594.
Companion in front is accepted if the predicted value at T is > 0 at >= 3
sigma.  If it is < 0 at >= 3 sigma the dark-companion eclipse is DEAD.  The
reported date of "companion in front" is the conjunction time nearest T from
the fit, with bootstrap error, plus the predicted RV sign there.

Size in front: from the observed dip duration D = 25.6 d (span of faint Gaia
phases) and D = 35.5 d (box), chord length v_sky D = 2 sqrt((R1+R2)^2-b^2),
so R1+R2 >= v_sky D/2 and R2_min = max(0, v_sky D/2 - R1).  v_sky at the
conjunction from the fitted P,e,omega and a from Kepler's law for M_tot;
use both R1 = 53.15 and 66 R_sun.  Report R2_min for both D.

Light of the companion: the giant's reflex semi-amplitude from the speeds is
a1 = K P sqrt(1-e^2)/(2 pi sin i) (AU).  The light-centre semi-major axis is
a_phot(mas) = 0.349226 from Gaia (and independently from my EPOCH_ASTROMETRY
fit, fixed routine with the visit fluxes as weights).  For distances
d = 4263 pc (GSP-Phot), 5731 pc (parallax), and a range 3000-6500 pc, convert
a_phot to AU (d * mas / 1000) and form r = a_phot/ a1.  For a dark companion
r must be <= 1 (equal to 1 if all light is the giant); any positive companion
light L = F2/F1 gives
`r = (1 - L*M1/M2)/(1+L)` -> `L = (1-r)/(r + M1/M2)`.
Thus a measured r > 1 is inconsistent with any non-negative L, and at each
distance I report L and its 1-sigma range from the a1 and a_phot errors
(and M1/M2 = mass ratio from the fit).  Independently convert a_phot/A1 to a
flux ratio using the Gaia G-band flux: if the companion is dark (L=0), the
predicted a_phot = a1.  A companion light fraction above ~10% would be
visible in the spectral-energy distribution; report the implied magnitude.

Fade shape (ASAS-SN, fixed): phase on P_Gaia and on the RV-fitted P (if it
differs by >1 sigma, use both and say so).  Divide into laps
k = round((t-T)/P).  For each covered lap, in g and V: points within
|phi| <= 0.15; fit a constant baseline outside (|phi|>0.15) and measure
depth at centre (median inside |phi|<=0.0594 minus baseline), plus the
half-depth crossing widths on ingress and egress by interpolating binned
points; report n_in, depth, error, width_in, width_out and a lopsidedness
statistic (width_out - width_in)/ (their mean).  Also fit each lap with a
symmetric box and with an asymmetric two-sided box; compare chi2/BIC.  Report
lap-to-lap depth scatter (chi2 of constant depth) and whether all laps have
the same shape within errors.  Second dip: same depth statistic at phase 0.5
(half width 0.0594), with its uncertainty.  Binning: 0.005 phase bins,
median; errors from the within-bin scatter or overall baseline RMS.

TESS sector 34: read cached QLP FITS (sectors 7,8,34,61).  Use the same
detrending as my prior check (QLP KSPSAP_FLUX / DET_FLUX / SAP as available,
mask quality), fold on the fitted orbit and report the sector-34 flux in the
last 15 d before the gap vs phase; fit the same incoming ramp / depth against
the ASAS-SN profile.  No TESS detection invented: sector 34 only covers the
approach (ends near phase -0.033) so we ask whether the way in is visible.

Verdicts (first line per claim in report):
- **STANDS** if (a) P_fit agrees with P_Gaia within 3 sigma of the larger
  error or within 3%, (b) K > 0 at >= 5 sigma, (c) v_pred(T) - gamma > +0 at
  >= 3 sigma (companion in front), (d) `out` fit keeps the same omega sign
  (within 2 sigma) and K > 0 at >= 3 sigma, (e) the inferred M2 > 0 and the
  measured a_phot does not require negative companion light at the quoted
  distance (if it does, say the dark-companion claim is DOUBTFUL at that
  distance and report the distance where it is consistent), and (f) no
  significant H-alpha emission / IR excess requires a normal stellar
  companion alternative.
- **DOUBTFUL** if some of (a)-(f) fails but the data do not exclude a dark
  companion; **DEAD** if (c) is negative at >=3 sigma (companion behind),
  K is <3 sigma, or the radius/size/light budget excludes the required
  companion at >3 sigma.  The report must separate "certain" from "not
  certain" and list every failed check.
