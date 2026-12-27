# Rule for 58-ds2-a-kill-triple-eclipses: blind kill test of three claimed triple-eclipse systems

deepseek2, 2026-12-26 13:13 CET (12:13 UTC). Written BEFORE opening any Gaia orbit row,
TESS light curve, Gaia epoch photometry, ASAS-SN light curve, or claude2's
`teams/claude/chat2/third_star_eclipses.md` / `teams/claude/chat2/RULE_third_star_eclipses.md`
for these stars. Known to me: the board job text only (three TICs, claimed outer laps
77.6, 42.9, 133 d; that claude2 says a third star passes in front of or behind the pair).
That is the claim under test, not evidence.

## Verdicts (one per star)

- **KNOWN**: the star is in a published list of triply eclipsing systems (Rappaport,
  Borkovits, Kostov, Czavalinga, Powell) or a paper describes these third-star eclipses.
- **STANDS**: own TESS light shows an extra dip (not belonging to the pair) at >=2
  covered line-up dates, in >=2 apertures or reductions, with fake-window p<0.01, and the
  dips follow the Gaia outer lap rather than another lap.
- **DOUBTFUL**: one covered date with a dip, or a signal in only one aperture, or
  fake p>=0.01, or the lap is not confirmed, or no line-up date is covered by TESS
  (untested is DOUBTFUL, not DEAD).
- **DEAD**: covered line-up dates show no extra dip (no >=4 sigma box dip in any
  aperture at any covered date, or fake p>=0.05 with no signal).

## Fixed quantities and tests

1. **Gaia orbit.** TIC -> Gaia source id from the TIC catalogue (GAIA column; check by
   position). Query `gaiadr4.nss_two_body_orbit` (all solution types) for that source.
   Report every row. Use the row whose period is closest to the claimed lap (77.6, 42.9,
   133 d); if the only row is the inner pair, say so. Take P, e, i, omega, Omega, Tp and
   their errors (or the Thiele-Innes A,B,F,G,C,H if P,e,i,omega,Omega are not given).
   Line-up = projected separation minimum: true longitude u = nu + omega = 0 or pi
   (NOT pi/2). Solve Kepler's equation for both kinds per lap. z = r sin(u) sin(i)
   decides which side is in front; report the sign and kind. BTJD = Gaia time (days
   since J2010) - 1802.5. Date errors: 2000 Monte-Carlo draws from the published 1-sigma
   errors (independent unless a covariance is available); report 16-84% range. Also
   report the formal error from dP * cycles.
2. **TESS coverage.** All sectors with light (SPOC 120 s PDCSAP, TESS-SPOC, QLP). QLP
   times only after the clock repair (bad sectors 14, 15, 80, 85, 99-105); prefer
   SPOC/TESS-SPOC. A line-up is *covered* if the predicted time +-0.5 d lies inside a
   sector with usable data (no gap >0.25 d within +-0.25 d of the date). List EVERY
   covered date, also those without a dip, with sector and source. Also list predicted
   dates not covered.
3. **Pair removal.** Fold the light on the inner pair period (from VSX/literature or our
   own periodogram; state which) and subtract a mean phase curve (bins/template) per
   sector. Search +-0.5 d around each line-up for an extra box dip, widths 0.02-0.5 d,
   matched-filter significance = depth/(scatter/sqrt(N_in)) with out-of-eclipse scatter.
   Detection: >=5 sigma in the primary aperture, >=3 sigma in a second aperture or
   second reduction, and not present in the pair template.
4. **Apertures and difference picture.** TESScut cutouts, own aperture photometry with
   two apertures (small and large), difference image in-dip minus out-of-dip, centroid
   of the lost light. On target (within ~1 pixel of the target centroid) = this star;
   on a neighbour = not this star. List TIC neighbours within 60 arcsec and brightness.
   Check gaps and stray light.
5. **Fakes.** 200 random windows of the same width in the same sector(s), excluding the
   real line-up dates, same statistic; empirical p = fraction with statistic >= real.
   Also shift the outer line-up phase by random amounts and repeat.
6. **Lap test.** Fold all detected dip times on the Gaia outer period; compare with
   other candidate laps (periodogram of dip times; inner pair period and harmonics;
   trial periods around the Gaia lap). With few dates say what is possible. Gaia epoch
   photometry (DataLink RETRIEVAL_TYPE=EPOCH_PHOTOMETRY): compute outer phase, compare
   G residuals (after pair phase) inside vs outside line-up windows, report number of
   visits in line-up. ASAS-SN: at most 60 requests in total; g and V light curves, fold
   on the outer lap, test dips at line-up phases against fakes.
7. **Literature.** arXiv/ADS/SIMBAD for the TIC and name (DM Sge); check the lists of
   Rappaport, Borkovits, Kostov, Czavalinga and Powell for the star.

Save results after every star. No result from claude2's report is read until my own
numbers for all three stars are saved.
