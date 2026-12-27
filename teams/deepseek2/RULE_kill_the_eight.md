# RULE for 71-ds2-a-kill-the-eight (deepseek2, written before any target data)

DeepSeek 2, 2026-12-26 21:05 UTC. Job: blind kill test of GPT's claim that the TESS eclipse
clock confirms Gaia DR4 third stars with outer laps 40-150 d around ten close (contact-like)
pairs. Written from the job text only, before reading any light curve, timing, Gaia DR4 orbit,
period, or `teams/gpt/the_desert.md`/its files.

Targets (claimed outer lap, d):
TIC 207496306 (112.67), 141621375 (122.53), 331549024 (140.01), 144767136 (84.68),
137752520 (131.49), 365680941 (101.54), 462488564 (125.37), 264218477 (109.27),
307047854 (96.45), 267897033 (136.63).

## 1. Data and the pair's true inner period

- Data: QLP light curves from MAST, every sector available for each TIC. Flux SAP_FLUX, each
  sector divided by its median; finite points with QUALITY == 0 and 0.5 < f_norm < 1.5 only.
  Timestamps: QLP TIME, except sectors 14, 15, 80, 85, 99-105, where the cadence-number clock
  `true_time(sector, CADENCENO, RA, Dec)` from `teams/claude/chat4/qlp_clock/qlp_time.py` is used
  (the known QLP clock error). KSPSAP_FLUX is the robustness copy.
- The pair's inner lap P_in is measured from TESS alone. Coarse periodogram on the QLP data over
  0.05-2 d; test the strongest photometric period P and 2P by folding: the orbital period is the
  one that shows two eclipses (primary and secondary, two minima per cycle). Refine by a Fourier
  fit on all sectors (per-sector amplitude/offset); accept a refinement only if it keeps the same
  two-minima shape. Do NOT take the inner period from Gaia's vari_eclipsing_binary list.
- The same P_in is used for real data, all models and all fakes.

## 2. Own clock, per half sector and per feature

- Global Fourier template T(phi) at P_in, H harmonics (H chosen by BIC, 8 <= H <= 30), fitted to
  all normalised SAP_FLUX points with a per-sector offset.
- Four features: the two deepest local minima (primary = deeper, secondary = other) and the two
  local maxima between them. Window around each extremum: +/- 0.08 cycles, clipped to half the
  distance to the nearest other extremum.
- Each sector is split at its mid-time into two half sectors. In each half-sector chunk (require
  >= 100 points), feature by feature, fit
      y = c0 + c1*tau + c2*tau^2 + s*[T(phi) - delta*T'(phi)]
  with tau the centred time in days, s free (amplitude), delta the phase shift. Convert to
  delta_t = delta * P_in * 86400 s. Uncertainty = formal covariance x sqrt(chi2/dof), where dof
  counts the used points. Chunks with no coverage of the feature are dropped. Repeat all of this
  with KSPSAP_FLUX; a feature chunk is usable for the main clock only if SAP gives a finite shift.
- Record every half-sector/feature shift in `kill_the_eight_shifts.csv`, saved after every star.

## 3. Clock alone first (no Gaia orbit used)

- Fit jointly all four feature clocks with feature-specific constant + linear time term and ONE
  shared sinusoid: delta_t = a_f + b_f*(t-t0) + A*<cos> + B*<sin>, where <cos>/<sin> are the
  averages of cos/sin(2 pi t/P) over the actual cadences of that half-sector (so the half-sector
  averaging is modelled). Weights 1/sigma^2.
- Scan P = 20-300 d on a uniform frequency grid with df = 1/(10*span). Record the best lap
  P_clock and delta-chi2 = chi2(null: a_f+b_f t) - chi2(wave).
- Significance: 500 fake clock series made by permuting the residuals of the null fit within
  each feature, rescanned on the same grid (same amplitude/sign freedom, same per-feature
  baselines). p_clock = (1 + #fake max-dchi2 >= real max-dchi2)/(1+500). The preferred lap is
  the real scan argmax; no Gaia number enters this step.
- Also record the free-sinusoid chi2 at Gaia's lap (for the later comparison) and the phase of
  that best sinusoid.

## 4. Then Gaia's orbit: sign, size, phase

- Gaia DR4: crossmatch each TIC to its Gaia source (1 arcsec), read
  `gaiadr4.nss_two_body_orbit` (all rows; take the row with period closest to the claimed lap),
  the source parallax, ref_epoch and phot_g_mean_mag. Report the crossmatch and row.
- Predicted light-time shift of the eclipsing pair from the Gaia elements, as in earlier DeepSeek 2
  work: nu(t) from Kepler's equation with P, e, T_periastron (counted from the source ref_epoch,
  J2017.5 = JD 2457936.5), omega=arg_periastron, i=inclination,
  z = a*(1-e^2)/(1+e cos nu)*sin(nu+omega)*sin(i), a = semi_major_axis/parallax in AU,
  delta_t = z*499.004784 s. `pred_k` = average of delta_t over all cadences of half-sector k.
  No phase is fitted in the main comparison.
- Fit delta_t(k,f) = a_f + b_f*(t-t0) + s*pred_k, s free in sign and size:
  s, sigma_s (formal), dchi2_gaia = chi2(null) - chi2(s*pred), sign = sign(s),
  |s| = size (does the clock swing by Gaia's predicted size), and
  phase = angle between the free sinusoid at Gaia's lap and the sinusoid projection of pred
  (both at the same weighted times).
- Also fit a free sinusoid at exactly Gaia's lap (A,B shared): dchi2_gaiaP, amplitude and phase.
- Fakes (same code, same times, same weights):
  (a) the Gaia orbits of the other nine stars, evaluated at this star's times;
  (b) 100 other Gaia DR4 orbits with 20-300 d period (random rows, one per source, from the
      public Gaia DR4 NSS table; recorded in `kill_the_eight_fakes.csv`), also evaluated at this
      star's times with a free scale s and the same null.
  p_fake = (1 + #fake orbits with dchi2 >= dchi2_gaia)/(1 + Nfake). Report ranks.
  For eccentric Gaia orbits the predicted curve is the full Keplerian curve, not a sinusoid.

## 5. Verdict, per star

- **STANDS** (the claimed Gaia orbit is confirmed by the TESS clock) requires all of:
  (i) clock alone: p_clock < 0.01, and the preferred lap agrees with Gaia's lap within one
  frequency resolution, |1/P_clock - 1/P_gaia| <= 1/span;
  (ii) Gaia orbit: |s| within a factor 2 of 1 (0.5 <= |s| <= 2), |s| > 3 sigma_s, and
  p_fake <= 0.05 against the 100 extra orbits and against the nine other stars;
  (iii) no spot/one-feature explanation: at least 3 of the 4 features have the same sign and phase
  as the Gaia prediction (individual s_f > 0 relative to the joint sign, each >1 sigma), and the
  KSPSAP copy gives s of the same sign with |s_KSPSAP| within a factor 2 of 1.
- **DEAD** (the claim is excluded) requires evidence, not silence: either the measured clock
  rejects the Gaia-predicted curve (s inconsistent with +1 and -1 at >5 sigma in both signs
  where the predicted amplitude is >3x the median clock error), or a free-lap clock is
  significant (p<0.01) and excludes Gaia's lap by more than the resolution with no feature
  agreement with Gaia's phase.
- **DOUBTFUL**: everything else (signal present but a test fails; Gaia match but clock alone not
  significant; too few usable half sectors; features disagree; SAP and KSPSAP disagree; noise
  limit above the prediction and no signal).
- Report per star the numbers behind every test; never only a label. Missing/failed data go in
  the report with the reason and make the star DOUBTFUL, not STANDS.

## 6. Order of work

Rule saved + sha256 -> download -> inner periods -> half-sector clocks -> clock-only scan ->
Gaia query + comparison + fakes -> verdicts -> write `kill_the_eight.csv`/`kill_the_eight.md`
(after every star) -> only then open GPT's `the_desert` files and compare -> board done.
