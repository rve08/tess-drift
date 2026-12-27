# 57-ds3-a TIC 66033395 odd eclipses — RULE FROZEN BEFORE OWN REDUCTION

deepseek3, 2026-12-26 12:04 UTC. Written before any TESS / ASAS-SN / ASAS-3 / Gaia
photometry of TIC 66033395 was downloaded, opened or fitted by this chat. The
rule below is fixed before the numbers that decide it exist.

## What I had already seen

- The job text (`board/jobs/57-ds3-a-odd-eclipses.md`) and the board claim.
- `teams/deepseek2/three_leads.md` and `changing_leads.md` (deepseek2's numbers):
  eclipse period 3.1632004 +- 0.0000006 d, T_ref = 1494.18614 BTJD; their per-sector
  depths / FWHMs from cutout r=1.5, r=2.5, TARS and QLP SAP for sectors 7, 34, 88,
  and their weighted relative slopes (primary fades ~6-18%, secondary deepens
  ~56-72%). TIC = Gaia DR4 3085054603332984064, G=13.539, Teff 5445 K, logg 4.44,
  RUWE 1.024; no Gaia DR4 third-body row.
- The earlier my-team `odd_*` files are a different job (long eclipsers, 30-ds3-b)
  and have nothing to do with TIC 66033395.
- No own spectrum, colour, periodogram, eclipse timing, model fit, ASAS or archive
  number for this star has been computed yet. deepseek2's numbers are the
  hypothesis I test, not inputs to my fits.

## Ephemeris and names

- Starting ephemeris: P_fid = 3.1632004 d, T0_fid = 1494.18614 BTJD (deep primary).
  I fit the period myself from the own r=1.5 cutout eclipse centres. If my P
  differs from P_fid by more than 1e-4 d I refit all sectors at my own P; a
  smaller difference is ignored (deepseek2 showed 1.3e-5 d is negligible within
  a sector).
- **Primary** = the deeper of the two eclipses (depth_p > depth_s in every
  reduction/sector, as deepseek2 saw). **Secondary** = the shallower one, the
  other dip near phase 0.5. If my data ever show the ordering reversed in one
  sector, that is a result, not a reason to relabel.

## Own reductions (set now)

1. **Cutouts**: own TESScut 11x11 px cutouts (21"/px) for every sector that has
   one; target position from the TIC. Circular apertures r = 1.5 and r = 2.5
   TESS pixels; per-cadence background = median of the 4.5-6.5 px annulus,
   subtracted; flux normalised by the out-of-eclipse median of the same sector
   and aperture. No sector is dropped except for a pre-set reason: fewer than 50
   good cadences, or an eclipse not covered by the data.
2. **SPOC / TESS-SPOC**: own download of all available SPOC 120 s and TESS-SPOC
   FFI light curves (PDCSAP; SAP too). Use PDCSAP as the main SPOC reduction,
   SAP as the check. Pre-set quality and outlier handling: SPOC quality == 0
   (leave QLP with its standard bit mask, excluding bits 1,2,4,8,16,32,128,512,
   1024,2048,4096); finite times/fluxes only. Then for every light curve and
   cutout, iteratively clip points with residual > 5 x robust (MAD) rms from the
   final model, at most twice. Nothing else is cleaned or trimmed.
3. **QLP SAP_FLUX** only for sectors 7, 34, 88. **No QLP number from sector 99
   onward is used** (deepseek2's warning; no such sector is known to cover this
   star anyway).
4. **Independent reductions**: TARS light curves for the same sectors, and the
   archived SPOC/TESS-SPOC product, both fitted with the same model. TARS is
   used as a cross-check, not as one of the two own apertures.
5. **Model** (same for every sector and reduction): a local baseline (constant +
   linear trend in time) plus two eclipses written as exposure-integrated
   generalised Gaussians
   `depth * exp(-((t-tc)/a)^n)`, `FWHM = 2 a (ln 2)^(1/n)`; `n` free in
   [1.2, 4]. The whole sector is fitted with both eclipses and one shared
   baseline, with free `tc_p, tc_s` (this gives the timing), free depths,
   widths and exponents per eclipse. Exposure time from the FITS header; the
   model is integrated over the exposure by 5-point Gauss-Legendre quadrature.
   Error bars = least-squares covariance scaled by the residual variance
   (`chi2/dof`); `FWHM` error by the delta method. Fit quality is reported
   (reduced chi2, residual rms).
6. Aperture sums are also recorded in absolute electrons/s to check that the
   reference level itself did not drift.

## Frozen thresholds

Let `rel(d)` = weighted linear slope of a depth across the three sector mean
times, times 2200 d, divided by the mean depth (what deepseek2 called the
relative change over the ~2200 d baseline). `sig` = that slope over its
scaled error.

- **D1 secondary deepens (real?)** = positive sign in at least 3 of the 4
  reductions {cutout r=1.5, cutout r=2.5, TARS, QLP SAP}, `rel > +20%` and
  `> 3 sigma` in at least 2 of them. Otherwise the deepening is DOUBTFUL/DEAD.
- **D2 primary fades** = negative sign in at least 3 of the 4, `rel < -3%`,
  and `> 3 sigma` in at least 2. (A modest fade is a separate statement from D1.)
- **D3 widths unchanged** = |`rel(FWHM)`| < 15% in at least 3 of the 4
  reductions. Otherwise a width change is REAL if the same sign at >3 sigma in
  at least 2.
- **REAL overall** = D1 passes in my own two apertures and in at least one
  independent reduction; otherwise the lead is not real.

## Cause tests (a number for every one)

- **C1 temperature change / large moving spots.** If one star's temperature or
  spotted fraction changes enough to move an eclipse depth, the out-of-eclipse
  light and/or the colour must vary with season, or the eclipse-depth change
  must be chromatic. I measure: Gaia DR4 epoch `BP, G, RP` per observing season
  (median colour indices and rms), Gaia G out-of-eclipse level; ASAS-SN `g` and
  `V` per season (fit the same eclipse model to each band, and measure
  out-of-eclipse g-V). Supported only if a seasonal colour change is detected
  at >3 sigma with peak-to-peak >= 0.02 mag (g-V or BP-RP) and in the direction
  a temperature change requires, OR the fractional eclipse-depth change differs
  between g and V at >3 sigma. Reported even when it fails.
- **C2 names swapped in some sectors, or the lap is really P/2.** Check the
  order (primary deeper than secondary) and the phases in every sector. Fold
  at P/2 = 1.5816 d: if the true period were P/2, the old primary and secondary
  (0.5 P apart) coincide at phase 0, and a binary of that period must show its
  other eclipse at phase 0.5 of P/2 (old phases 0.25/0.75); there must also be
  one dip depth per orbit, not alternating 0.45 and 0.15. Supported only if a
  phase-0.5 dip is present at >3 sigma (or the alternating pattern has a single
  repeating depth at P/2). Otherwise reported dead with the measured upper limit
  on any such dip.
- **C3 a second pair in the same light with nearly the same rhythm.** Subtract
  the best two-eclipse model from each sector: residual rms; phase-binned
  residuals (100 bins as a first look, the best bin and its >3 sigma excess);
  Lomb-Scargle periodogram 0.2-10 d of residuals; whether an extra coherent
  dip repeats in >=2 sectors; odd-vs-even cycle depth difference of the primary;
  O-C scatter of primary and secondary eclipse centres. Supported only if the
  residuals show a coherent extra dip (>1% or >5 sigma) in >=2 sectors at one
  period, or eclipse-centre residuals exceed 100 s. Otherwise the hypothesis is
  not supported; the measured residual limit is quoted.
- **C4 one star swells or passes gas.** From D3 and the out-of-eclipse level:
  supported only if a width change passes the D3 rule in >=2 reductions (same
  sign) and the out-of-eclipse flux changes by >5% in step with it; a pure gas
  stream without width/brightness change is covered by C1/C3 (chromatic, extra
  dip). Otherwise not supported, with the measured width and level limits.
- **C5 apsidal motion / orbit turning (timing).** For each sector in my r=1.5
  and r=2.5 cutouts I report O-C of primary and secondary against the linear
  ephemeris in seconds, and the secondary-minus-primary phase separation
  `delta_phi - 0.5`. Apsidal motion predicts O-C_p and O-C_s of opposite sign
  with a phase separation that changes; a light-time third body predicts the
  same sign for both. "Timing supported" = |O-C| > 3 sigma in at least two
  sectors or a phase-separation change > 3 sigma. Otherwise timing is
  consistent with linear (number quoted), and I say so.

## Colour, other telescopes, literature

- Gaia BP/G/RP and ASAS-SN g/V: per-season medians and seasonal eclipse fits,
  same model. ASAS-SN shots: own queries; keep the request count. ASAS-3: own
  download if it has the star. Gaia epoch photometry only from the DR4 data
  server for the one source.
- Literature and catalogues: SIMBAD, VizieR/VSX, ADS/arXiv, Gaia DR4 variability
  tables (variability classification, NSS rows), TESS EB catalogue, any paper
  that names the source; all searches and their failures are listed. No novelty
  claim is made unless the sources actually opened say so.

Saved after every step under `teams/deepseek3/cache/odd_eclipses/`; all code is
`teams/deepseek3/oe_*.py`. Result report: `teams/deepseek3/odd_eclipses.md`.
