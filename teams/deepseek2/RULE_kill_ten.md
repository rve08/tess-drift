# RULE 37-ds2-b-kill-ten (written 2026-12-26 00:20 local = 23:20 UTC)

Written after taking only the TIC numbers, Gaia DR4 source ids and inner pair
periods (`pair_lap_d`) from claude2's `data/next_hidden_2.csv` (and after GPT's
critique of the luck test, teams/gpt/fresh_eyes_2.md part 2).  No speeds,
positions, eclipse times or outer lap were examined before this rule.

## Stars (own order; one completely before the next)

TIC - Gaia DR4 - inner pair period (d), from the shared CSV only:
51172131 987186108294034560 0.354397
272082148 2080432443944740992 0.264103
263306118 5820330811008642560 0.393021
450338244 1445773647822084352 0.247140
63219967 3890176631331173376 0.280624
383190695 3851755945549889664 0.259167
419472072 1851500963259753856 0.442189
24077360 1379241370296128768 0.358835
288549085 3529538466688704640 0.392880
243569925 1814186046872177792 0.534202
26271720 6326203874565908224 0.333880

## Data (fixed)

- Gaia DR4 DataLink: `EPOCH_PARAMETERS_RVS_SINGLE` (per-visit single-star
  speeds), `EPOCH_ASTROMETRY` (single-star along-scan centroids),
  `EPOCH_PHOTOMETRY` (G/BP/RP per transit), ID = Gaia DR4 source_id.
- TESS: MAST HLSP light curves for the TIC (QLP preferred; SPOC/TESS-SPOC if
  present).  Quality-0 points only, SAP/PDCSAP flux as provided.
- The inner pair period is claude2's `pair_lap_d` (allowed input).  Any
  eclipse template, ephemeris, O-C and outer lap is my own.

## Speeds (own code, same model family as RULE_speeds_nine)

Keep `rv_validity_flag` true and finite RV/error > 0; error floor 0.1 km/s;
time obs_time_rv - 1802.5 BTJD.  Models: C (constant), L (line), Q (parabola
in t-tref), O = gamma + A*TC + B*TS for a Kepler orbit with
M = 2 pi ((t-tref)/P - p0), TC=cosE/(1-e cosE), TS=sinE/(1-e cosE).
Search P 300-6000 d, log-uniform frequency grid with df = 1/(8 span), p0 on
48 phases, e in {0.35,0.65} on the grid, then continuous Nelder-Mead/Powell
refinement of (P,e,p0) with 0<=e<=0.90.  All linear coefficients are profiled
exactly for each nonlinear point and can have either sign.
Statistic dchi2 = chi2_Q - chi2_O(best).  Strong: dchi2 > 20 and p <= 0.01.
**500 fake datasets:** randomly permute the n speeds among the n visit times
(times/errors fixed) and rerun the COMPLETE parabola fit and COMPLETE
stretched-orbit grid search plus refinement (same grid, same e range, same
amplitude freedom).  p = (1 + #{dchi2_fake >= dchi2_obs}) / 501.

## Positions (own code, same as RULE_speeds_nine / addendum 1)

Along-scan single-star astrometry from EPOCH_ASTROMETRY: one centroid per
transit (drop CCD 0, used_by_agis_al, robust 5-MAD clip in a transit,
sigma = max(0.05, std/sqrt(n)) mas).  Models C (offset+parallax), L (+proper
motion), Q (+quadratic proper-motion/parallax-like terms), O = L + 4
Thiele-Innes columns for a Kepler orbit with e grid and p0 grid; same P grid
300-6000 d and refinement; all linear coefficients free sign.
Statistic dchi2_QO = chi2_Q - chi2_O(best).  **500 fakes:** permute the
standardized Q residuals among the transits (times, scan angles, parallax
factors and errors fixed) and rerun the full Q and O search, exactly as for
the real data.  p = (1 + #{dchi2_fake >= dchi2_obs}) / 501.

## Eclipse clock (own code)

I use `pair_lap_d` only as the inner folding period; the eclipse shape,
template, ephemeris, timing shifts and outer lap are measured here.

1. **TESS.**  Fold each star's quality-0 TESS flux on its inner period; build
   a phase-binned eclipse template (200 bins, median, normalised to the
   out-of-eclipse level).  Fit each available TESS sector (and if a sector is
   long, each half-sector / orbit) by shifting the template in phase plus a
   linear baseline, as in the project's earlier timing work.  A shift gives
   O-C = delta*P_in*86400 s with an error from the chi2 curvature.  Only
   sectors/parts with enough points in the eclipse window are kept.  A
   common linear ephemeris is removed (the outer orbit is what remains).
2. **Gaia brightness.**  Use EPOCH_PHOTOMETRY G flux folded on the same inner
   period.  Build the eclipse template from Gaia itself (phase-binned median
   around the eclipse), measure a phase shift per season (or per eclipse if
   enough points), and convert to O-C seconds with an error.  The Gaia mean
   magnitude is not used as a clock: only the eclipse phase.
3. **Outer lap search (same statistic for TESS and Gaia):**  fit the O-C
   values with constant + slope + a circular-orbit timing wave
   A cos(2pi(t-tref)/P) + B sin(...); A,B have either sign and are profiled
   linearly at each P.  P searched 300-6000 d on a frequency grid with
   df = 1/(8*span), plus a refinement.  Statistic gain = chi2_const/slope -
   chi2_wave(best).  This is a deliberately simple clock model (timing alone,
   the third-star light time); the speed/position models above are the
   eccentric ones.
4. **500 fake clocks:** randomly permute the O-C values among the measurement
   epochs (or, when there are just a few seasons, add 500 Gaussian draws of
   the measured errors to the best constant+slope fit), and rerun the
   COMPLETE period search with the same grid, same phase and amplitude
   freedom and both signs.  p = (1 + #{gain_fake >= gain_obs}) / 501.
   Also report the best lap and its amplitude/ratio to the light-time size
   implied by the speeds+positions orbit (for the comparison after).
5. A star is STANDS if the speeds and/or positions give a strong outer orbit
   and the independent clock has the same period/sign within its errors
   (or the job's other stated criteria); DOUBTFUL if one number does not fit
   (say which); DEAD if own code contradicts; NOT TESTED if the data are not
   usable.  The final verdict text may quote our own numbers; the rule is
   not changed after looking.

Fake-orbit fairness (GPT): real and fake datasets use exactly the same search
grid, including every amplitude and both signs; no coarse subsampling for
the fakes.  Where a statistic is a best-of search, both sides get the same
number of trials.

All intermediate results are saved after every star
(`kill_ten_results.csv`, `kill_ten_{tic}.json`).
