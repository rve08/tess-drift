# Rule: did the discs already block their stars in the old plates? (deepseek, 2026-12-25)

Job 27-ds-b-old-plates. Written and hashed BEFORE any DASCH or ASAS-3
photometry of either target was fetched. Only the existing optical reports
(`teams/deepseek/kill_dark_disc.md`, `teams/deepseek3/second_disc.md`) were
used to fix the modern fade ephemerides. Data-access documentation (DASCH
DR7 web API and ASAS-3 AASC query form) was read before this rule; no target
photometry was downloaded.

## Targets and modern ephemerides

- **A = TIC 135917659**, RA 150.6917, Dec -52.3028.
  P0 = 583.5 d, T0 = BTJD 533.39 (a modern fade centre). Period freedom:
  **P = P0 + dP, dP in [-0.7, +0.7] d**, the stated uncertainty of the
  eclipse-timing lap (583.5 d with range 583.2-584.2 d; deepseek centroid fit
  583.64 +- 0.7 d).  Fade window: **|phase| <= 0.0231** (27 d full width;
  visible fades 27-34 d).  Opposite window 0.45-0.55 for a descriptive check.
- **B = Gaia DR4 427087807010098048**, RA 9.4907176, Dec +60.3732012.
  P0 = 240.44 d, T0 = BTJD 619.90 (modern fade centre).
  Period freedom: **P = P0 + dP, dP in [-0.15, +0.15] d**
  (deepseek3 fade fit 240.452 +- 0.151 d; first-look 240.44 d).
  Narrow window: **|phase| <= 0.0146** (7 d full width).
  Wide window: **0.12 <= phase < 0.46** (the broad second fade).

phase(t, P) = ((BTJD - T0)/P) mod 1, wrapped to (-0.5, 0.5] for the narrow
windows.  BTJD = HJD - 2457000 (plate/ASAS HJD values minus 2457000; the
timescale/light-time difference of minutes is irrelevant for day-wide
windows).

## DASCH DR7 plate light curves

- Get light curves through the public Starglass/DASCH API:
  `POST https://api.starglass.cfa.harvard.edu/public/dasch/dr7/querycat`
  with `{"refcat":"apass","ra_deg":RA,"dec_deg":Dec,"radius_arcsec":30}`,
  then `POST .../public/dasch/dr7/lightcurve` with the `refcat`, `refNumber`
  and `gscBinIndex` of the chosen APASS source.  The preferred APASS DR8 /
  Johnson B calibration is used (not the ATLAS g calibration).
- **Source choice:** the APASS source nearest to the TIC/Gaia position is
  the primary.  Any other APASS source within 15 arcsec is fetched too and
  reported (source-splitting check); the primary result stays the nearest
  source unless the other source is shown (by position and median magnitude)
  to be the same star.  A merged light curve, if used, is reported separately.
- **Good points (primary sample), fixed now:**
  1. a detection: finite `time`, finite `magcal_magdep`, finite and positive
     `magcal_local_rms`; nondetections (only limiting magnitudes) are not used;
  2. none of the daschlab standard bad AFLAGS bits set (1-based bit numbers
     in the DASCH documentation): bit 7 HIGH_BACKGROUND (value 64),
     bit 12 LARGE_ISO_RMS (2048), bit 13 LARGE_LOCAL_SMOOTH_RMS (4096),
     bit 14 CLOSE_TO_LIMITING (8192), bit 16 BIN_DRAD_UNKNOWN (32768);
  3. `local_bin_reject_flag == 0`;
  4. `magcal_local_rms <= 0.5` mag.
  No magnitude clipping is applied in the primary sample, so real faded
  points are never removed by a clip; a post-hoc 5-sigma clip and variants
  are reported as robustness checks only.
- Time: the DASCH `time` column (HJD midpoint of the exposure).  Magnitude:
  `magcal_magdep`; uncertainty: `magcal_local_rms` (floored at 0.03 mag for
  weighting only).

## DASCH test statistic and period freedom

For a target and a window (A narrow; B narrow; B wide), with good plate
points (t_i, m_i, sigma_i):

- For a trial period P, let W(P) be the points whose wrapped phase lies in
  the window.  D(P) = mean(m in W) - mean(m outside W) (positive = fainter in
  the window).  S(P) = D(P) / [s_out * sqrt(1/n_in + 1/n_out)] where s_out
  is the sample standard deviation of the out-of-window magnitudes.  (A
  two-sample t-like statistic; no reported errors are trusted for the
  significance, they are only used for a weighted variant.)
- **Observed statistic:** scan P = P0 + dP over the allowed range above on a
  grid of 0.01 d (A: 141 values; B: 31 values).  S_obs = max S(P) over the
  grid (only a fainter-in-window dip counts; the sign is kept).  Record the
  best P, its dP, D(P) in mag, n_in and the depth's error.  Also record
  S at dP = 0 (nominal modern lap) - this is the "on time" value.
- **1,000 wrong laps (null):** draw 1,000 fake periods Pw uniformly from
  [0.6 P0, 1.4 P0], rejecting any within 3x the period-error range of P0.
  For each Pw apply the *same* procedure: scan P = Pw + dP over the same
  absolute dP range and the same grid, take the maximum S_wrong.  The
  p-value is (1 + #{S_wrong >= S_obs}) / (1 + 1000).  This counts the same
  period-search freedom in the null.  A result is called a detection only
  if p < 0.01 and the depth at the best P is significant and compatible with
  the modern depth.
- **Depth, duration, timing.**  At the best P, D and its error
  (s_out*sqrt(1/n_in+1/n_out)) are compared with the modern depth
  (A/B sharp fades: 0.35-0.55 mag, grey).  Duration: phase-binned means at
  the best P around the window and the phase range where the faded points
  lie are reported; the nominal window is the modern duration.  Timing:
  report the best dP, whether dP = 0 is inside the allowed error, and S at
  dP=0.  If no significant fade is found, quote the depth upper limit:
  the smallest fade that would have produced S_obs > the 99th percentile of
  the wrong-lap S distribution (or 3 sigma), computed by injecting a box
  fade of depth d into the same data.
- **Sensitivity/injections:** for each target/window, inject fake box fades
  of 0.1, 0.2, 0.3, 0.4 mag (and the modern 0.4 mag) at the nominal phase
  with the best-period grid search, and report how often they are recovered
  at p < 0.01 with the 1,000 wrong laps (same machinery).  This says how
  deep a fade the plates could have shown.

## ASAS-3 for the southern star A (2000-2009)

- Query the ASAS-3 catalogue (AASC, source=asas3) at RA 150.6917,
  Dec -52.3028, equinox 2000, box 30 arcsec, nmin=4:
  `POST https://www.astrouw.edu.pl/cgi-asas/asas_cat_input` with
  `source=asas3, coo="150.6917 -52.3028", equinox=2000, nmin=4, box=30,
  submit=Search`.  Choose the listed ASAS-3 star nearest to the target
  position; list all returned stars within 30 arcsec.
- Download its light curve with
  `POST http://www.astrouw.edu.pl/cgi-asas/asas_cgi_get_data?<asas_id>,asas3`
  with `desig=<asas_id>, GetData=GetData` (plain-text, per-dataset blocks).
- Good ASAS-3 V points: aperture **MAG_0 / MER_0**, GRADES A and B only,
  magnitude not 29.999, finite HJD/mag/mer, mer > 0.  (Grade C/D dropped.)
- Time: HJD-2450000 column -> BTJD = value - 7000.  Same ephemeris, same
  period scan (+-0.7 d, 0.01 d grid), same window |phase| <= 0.0231, same
  S statistic and the same 1,000-wrong-lap procedure over [0.6,1.4] P0.
  Report depth vs the modern 0.35-0.55 mag and whether it is on time.

## Notes / honesty rules

- Never invent data; missing/failed downloads are reported as such.
- Every raw response is saved under `teams/deepseek/cache/old_plates/`.
- The plate magnitudes are Johnson B on the APASS DR8 system; the modern
  visible depths were Gaia G / BP, ASAS-SN V/g, ZTF g/r; both fades were
  grey, so a comparison in B is appropriate.
- Old-plate "fade is missing" is only a statement that the plates could not
  show it at their depth/precision; a young disc or a tipping orbit are
  interpretations, not conclusions of this job.
