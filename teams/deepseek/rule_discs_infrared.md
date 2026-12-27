# Rule: mid-infrared fades of the two dark-disc stars (deepseek, 2026-12-25)

Job 27-ds-a-discs-infrared. Written and hashed BEFORE any NEOWISE/WISE or ZTF
photometry of either target was downloaded. Only the optical results already in
`teams/deepseek/kill_dark_disc.md` and `teams/deepseek3/second_disc.md` were used
to fix the ephemerides and the fade windows.

## Targets and optical fade ephemerides (fixed, from the existing reports)

- **A = TIC 135917659** (Gaia DR4 5404908173836312448), RA 150.6917, Dec -52.3028.
  Fade ephemeris: **T0 = BTJD 533.39, P = 583.64 d** (deepseek kill_dark_disc.md,
  fit to the seven ASAS-SN fade centroids; P = 583.64 d).  Fade window:
  **|phase| <= 0.025** of the lap (half-width 14.6 d, full 29.2 d), which matches
  the 27--34 d width seen in the visible.  Baseline: |phase| > 0.05.
  Opposite-side ("half a lap later") window: **0.45 <= phase < 0.55**.
- **B = Gaia DR4 427087807010098048**, RA 9.4907176, Dec +60.3732012.
  Fade ephemeris: **T0 = BTJD 619.90, P = 240.452 d** (deepseek3 second_disc.md).
  Narrow-fade window: **|phase| <= 0.017** (half-width 4.1 d, full 8.2 d).
  Wide-fade window (seen in ASAS-SN and Gaia, ~0.12--0.46): **0.12 <= phase < 0.46**.
  Baseline for the narrow fade: 0.46 <= phase < 0.10 (wrapped), i.e. away from
  both the narrow and the wide fade.  Opposite-side ("half a lap later") window:
  **0.45 <= phase < 0.55** (reported separately from 0.46--0.60, since the wide
  fade formally reaches 0.46).

phase = ((BTJD - T0)/P) mod 1, taken in [0,1).  BTJD = MJD - 56999.5
(no barycentric correction: light-travel time is minutes, irrelevant for windows
of days).

## Data (IRSA TAP, https://irsa.ipac.caltech.edu/TAP/sync)

Query each target separately with
`CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',RA,DEC, 3/3600)) = 1`:

1. `neowiser_p1bs_psd` (NEOWISE-R single exposures, 2013--2024), W1 and W2.
2. The 2010 WISE single-exposure tables, all three bandsets:
   `allsky_4band_p1bs_psd`, `allsky_3band_p1bs_psd`, `allsky_2band_p1bs_psd`.
3. Cross-check only (not primary): `allwise_p3as_mep` multi-epoch photometry.

Keep all rows returned inside 3 arcsec, then apply the following **quality cuts
for the primary photometry**, per band b (W1 or W2):
- finite `wbmpro` and `wbsigmpro`;
- `ph_qual[b]` in {A, B};
- `cc_flags[b] == '0'`;
- `wBsat == 0`;
- `moon_masked[b] == '0'`;
- `qual_frame > 0`, `qi_fact > 0`, `saa_sep > 0`;
- `sso_flg == 0`.
No magnitude clipping against the predicted fade window is done.  Robustness
variants (pre-registered, reported as checks): ph_qual 'A' only; nb == 1;
unweighted instead of weighted visit means.

## Visits

Sort the kept exposures of both bands together by time and split into visits
where the gap between consecutive exposures is **> 0.5 d**.  A visit is therefore
one NEOWISE/WISE pass of a day or so.  Per visit and band: weighted mean
magnitude (weights 1/sigma^2), weighted-mean formal error 1/sqrt(sum w), the
unweighted mean, the median, the number of exposures, and the exposure-to-
exposure scatter.  Per-visit error used below:
`e_visit = max(formal, scatter/sqrt(N))`, then
`e_eff = sqrt(e_visit^2 + s_sys^2)` where `s_sys` is the robust (1.4826*MAD)
visit-to-visit scatter of out-of-fade visit means in that band.
Visits are put on the lap with the target's ephemeris.

## Questions and estimators (fixed)

1. **How many visits fall inside a fade?**  Count visits (per band) whose phase
   is in the window.  Also list the phases of all visits and the nearest visit
   to phase 0 (and its distance in days and in phase).
2. **Infrared depth of the fade.**  For each band:
   `dmag = weighted mean(mag of in-window visits) - weighted mean(mag of baseline visits)`,
   error `sqrt(1/sum_in 1/e_eff^2 + 1/sum_base 1/e_eff^2)` (and the same without
   s_sys as a formal-only check).  Positive dmag = fainter in the fade.
   Flux depth = `1 - 10^(-0.4*dmag)`; error by propagation (and a 95% limit from
   dmag/error).  Compare with the visible depths: A ~0.35--0.47 mag (ASAS-SN),
   B ~0.35--0.55 mag narrow, ~0.1--0.3 mag wide (ASAS-SN); Gaia G: A 0.35--0.68 mag,
   B 0.42 mag narrow, 0.21 mag wide.  Also report per-visit values and the
   individual deepest visits.  If there are zero in-window visits, say so
   explicitly and say that the fade depth is NOT measured; give only the
   precision that a single visit would have had (median e_eff) and the nearest
   visit.
3. **Another dip half a lap later** ("the disc goes behind the star"): compare
   the mean magnitude in the opposite-side window with the baseline, same
   estimator and error.  Positive = fainter.  For A this is the only check of
   the far side; for B also report 0.46--0.60 as a wider window.
4. **Neighbours within 10 arcsec.**  Query `allwise_p3as_psd` within 10 arcsec
   of each target (and Gaia DR4 neighbours if available from the existing
   report); list separation, W1, W2, and check whether any neighbour is bright
   enough to matter in WISE and whether the target's `nb`/`cc_flags` show
   blending.  Also compare the target's W1/W2 with 2MASS/Gaia photosphere
   colours already in the reports (infrared excess / "the thing glows").
5. **ZTF g, r, i colours during the fades (B only, the Cassiopeia star).**
   Get the ZTF light curve(s) from the IRSA ZTF light-curve service (all
   available bands g, r, i; public DR).  Apply the standard quality cuts
   (catflags == 0, finite mag/magerr).  Fold on B's ephemeris.  Per band:
   in-narrow-fade mean minus baseline mean, error from visit-to-visit scatter;
   same for the wide fade; also compute in-fade minus baseline colour indices
   (g-r, r-i) with errors, to see whether the fade is grey in ZTF.  Report
   number of ZTF points per band inside the narrow and wide windows.
   If the ZTF service is down or the star is undetected in a band, say so.

## Interpretation statements fixed in advance

- If IR fade depth is compatible with the visible depth (grey, same amplitude,
  within errors) -> big grains or a solid edge.
- If IR fades much less than visible -> fine dust, or the thing in front glows
  by itself.
- If the star is fainter in the IR half a lap later -> the disc itself goes
  behind the star.
- Zero visits inside a fade -> no infrared depth can be quoted from this dataset;
  state that and quote the largest depth a single visit could have hidden and
  the nearest-visit phase.

## Notes

- `neowiser_p1bs_psd` covers 2013--2024; the 2010 WISE single-exposure tables
  cover the cryogenic and post-cryo 2010--2011 mission.  Both are the
  "all NEOWISE single exposures ... 2010 to 2024" asked for in the job.
- Every raw download is saved under `teams/deepseek/cache/disc_ir/`.
  All code and intermediate tables are in `teams/deepseek/`.
- No data are invented; a failed query is reported as such.
