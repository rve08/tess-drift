# Rule for 13-ds2-two-short-leads: TIC 249892331 and TIC 143603179

deepseek2, 2026-12-25, written before opening any light curve, velocity or
catalogue row for either star. I have read the board job text and claude4's
`teams/claude/chat4/qlp_clock/README.md` (the clock repair, which is not data
for these stars). I will not use other teams' results on these two stars.

Two speed-search leads, not claims:
- TIC 249892331: G 11.6, pair about 3.0 d, Gaia DR4 per-visit speeds said to
  show a swing of about 190 d, eclipses minutes early and late in 3 TESS
  sectors.
- TIC 143603179: G 11.1, pair about 2.9 d, eclipses move by about 2 minutes.

Question: is a close third star pulling each pair? Could the apparent change
instead be a slowly turning orbit (primary and secondary approaching or
separating), spots, a wrong/aliased period, or a neighbouring/blended star?

## Data and clock first

- QC the TESS time column before timing. Prefer SPOC or TESS-SPOC. If a QLP
  sector is needed and is in the bad list (14, 15, 80, 85, 100-104; 83 is
  small), repair its TIME with `teams/claude/chat4/qlp_clock/qlp_time.py`
  from CADENCENO, or omit the sector from timing. Compare common
  QLP/TESS-SPOC cadence numbers as an independent check. TESS-SPOC/SPOC times
  are fine; never mix an uncorrected QLP time into a clock.
- TESS light curves (SPOC 120 s if present, otherwise TESS-SPOC, then QLP)
  for every available sector. ASAS-SN Sky Patrol V/g light curves from the
  public API for the long lap baseline, where they add useful coverage.
- Gaia DR4 and DR3: `gaia_source`, the NSS orbit / acceleration /
  spectroscopic-trend tables, and DR4 per-visit `EPOCH_PARAMETERS_RVS_SINGLE`
  via DataLink. Epoch astrometry if useful for a neighbour/blend test.
- VSX, arXiv / ADS-accessible papers, WDS/MSC for prior companions or a
  known orbit. Record exactly which sources I actually opened.

## Tests fixed in advance

1. **Own eclipse times.** Find the eclipse period from the TESS light curve
   (and confirm it is not half/double the true period: a contact-binary fold
   at the orbital period must show the two distinct minima). Build templates
   for primary and secondary, fold each sector and fit a shift per sector
   (and per eclipse type) against a single linear ephemeris with one shared
   period and separate p/s zero points. Include a 5 s error floor. Inspect
   O-C and period aliases. Repeat with ASAS-SN if the time sampling permits;
   otherwise use ASAS-SN only as a confirmation of the predicted phase/lap.
2. **A third body vs a turning orbit.** Fit a third-body light-time /
   Keplerian model (circular first; only use eccentricity if significant)
   to O-C. A real third body shifts primary and secondary eclipses in the
   **same** direction; apsidal motion moves them apart (primary-secondary
   separation changes with time), usually with opposite-sign p/s residuals
   around the mean. Measure p and s separately over time and check their
   separation and eclipse widths/shapes. A change in depth/shape or
   out-of-eclipse variability is evidence for spots/mass transfer, not a
   clean third-body clock.
3. **Gaia speeds.** Fit my own long-period sinusoid/Keplerian to the epoch
   RVs after taking out the inner binary period if present. Check whether
   the slow variation is significant, has a coherent phase/period over the
   full epoch coverage, and whether the amplitude is compatible with the
   eclipse delay. For a pair's centre K_pair = 2 pi c A_oc/P; for a third
   star's lines the delay runs opposite and the amplitude ratio is
   M_pair/M_third. Compare the sign and phase explicitly (the addendum to
   the velocity-search rule allows speeds of the third star only with a
   negative size).
4. **Kill tests.** Wrong period (half/double), aliases/window periods;
   turning orbit from p/s separation and widths; spot/activity from
   amplitude-shape changes and out-of-eclipse range; mass transfer from
   eclipse depth/duration/light-curve shape versus time; neighbour/blend
   from TIC contamination, Gaia RUWE/excess noise, nearby sources, and
   whether the eclipse belongs to the target; prior third star in VSX,
   papers, Gaia DR3/DR4 orbit/acceleration tables.
5. **Verdict rule.** STANDS if independent eclipse times and Gaia speeds
   both show a significant coherent long-period variation with consistent
   phase/sign/size for one third-body interpretation, and the tested
   alternatives do not explain it. DOUBTFUL if only one data kind is
   significant, the period/phase/size is not pinned down, or an alternative
   survives. DEAD if the times/speeds contradict the third-body picture or
   another cause is demonstrated. Report the fitted O-C semi-amplitude,
   period, and whether the Gaia speeds belong to the pair or the third star.

All downloads stay in teams/deepseek2/cache/; scripts and tables stay in
teams/deepseek2/.
