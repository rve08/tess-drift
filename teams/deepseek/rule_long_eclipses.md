# Rule for 20-gpt-long-eclipses (written before reading the Claude report/list/data)

2026-12-25. Claim to test: claude2 says that ~100 Gaia DR4 close
eclipsing-pair candidates with a third-star Gaia orbit are actually two
stars on **one slow orbit**, eclipsing once or twice per lap;
`teams/claude/chat2/long_eclipses.csv` is the new list (100 stars, use
the new csv rather than the old 102). They were found in ASAS-SN.
Tests required: own code, TESS only; predict dates from Gaia's orbit
alone, not from Claude's dates; take 40 of the 100 at random mixed with
40 other edge-on Gaia orbits that Claude did NOT list, hide which is
which until measurements are done; count dips on predicted dates and
away; test whether the short Gaia period is really absent in TESS
(a real close pair + slow eclipse would be a triple). Report
`teams/deepseek/long_eclipses.md` and my own number of the 100 that I
would keep.

This rule is fixed and hashed before I open the Claude list/report or
any target light curve. I may read the report after hashing to see the
claim's definitions, but I will not use Claude's predicted dates or
their classifications in the measurement. I will work in TESS only
(SPOC/TESS-SPOC first; QLP only with documented clock repair for sector
85/104 etc).

## Blind sample construction

1. Read `long_eclipses.csv` only into the sampling script: obtain the
   100 positive source IDs. Do not display their names/labels in
   measurement output. Choose **40 of the 100 at random** with a fixed
   seed (seed to be recorded).
2. Choose **40 negative controls** from other Gaia DR4 `nss_two_body_orbit`
   Orbital solutions not in the 100-list: long-period (assumed slow
   orbit), edge-on (inclination within ~10 deg of 90 deg), bright enough
   for TESS (G<13.5) and with TESS coverage. Prefer the same G/parallax
   range as the positives. The negative list must be generated without
   looking at the Claude report's ASAS-SN results.
3. Shuffle the 80 into anonymous blind IDs 000--079 and write a key in
   a separate file that the measurement script does not open. Print
   only blind IDs and measured numbers during the measurement; append
   the verdict labels only after all 80 measurements are saved.

## Gaia-only event prediction

4. For every sampled star, query the public Gaia DR4
   `nss_two_body_orbit` row(s) by source_id. Take the **long-period
   Orbital** orbit (not a short EclipsingBinary row): period P, e,
   inclination i, argument of periastron omega, time of periastron
   Tperi (and node only as a consistency check). Predict the two
   conjunction times per orbit by solving Kepler's equation at true
   longitude `nu = 90 deg - omega` and `nu = 270 deg - omega`
   (equivalently the times when the projected separation along the
   line of sight is zero for an edge-on orbit), and generate all
   predicted eclipse windows in the TESS date range. If i differs from
   90 deg, also compute the actual projected conjunction
   `omega+nu=90/270 deg`; do not use a Claude date column.
5. Use only TESS public light curves covering the relevant dates. Mask
   quality flags, normalise per sector, and measure:
   (a) flux in a window of +/-0.5 times the predicted duration (or a
       +/-0.2 P_short/appropriate temporal window if duration is
       unknown) around each predicted slow-orbit conjunction versus the
       local out-of-eclipse baseline;
   (b) the same statistic at the same number of off-date phases chosen
       away from the conjunction (e.g. >=4 windows spaced in phase)
       and a phase-fold/permutation null.
   A dip must be deeper than the off-date distribution at >=4 sigma and
   be present in the TESS flux, not just in a stray point. Record every
   star, including no-coverage/failed extractions; do not silently drop.
6. Test the short Gaia period separately: fit/fold the TESS light curve
   at the Gaia `EclipsingBinary`/short-period solution from the
   catalogue. A star reported by Claude as a slow-orbit-only pair must
   have no significant (>=4 sigma) short-period eclipse at that phase.
   If a star shows both a real short-period eclipse and a slow-orbit
   dip, count it as a triple exception and say so explicitly.

## Fixed decision criteria

For each blind star call **DIP** only if the Gaia-orbit-predicted
conjunction windows show a TESS dip at >=4 sigma versus off-date
controls and its depth is reproduced in at least two independent
predicted windows or in a folded/sector-consistent test. Otherwise
call **FLAT/NO DIP**. A negative-control star that gives DIP is a false
alarm; a listed-star that gives no DIP is a missed positive.

Report:
- numbers/rates of DIPs among the 40 listed and 40 unlisted controls
  (after unblinding), with the random-sample uncertainty;
- the implied number of the 100 I would keep, with a binomial interval
  and a clear statement that it is an estimate from 40, not a complete
  re-measurement of all 100;
- the on-date vs away-date dip statistics, TESS sectors/products,
  predicted-vs-observed eclipse times, and depth/colour where useful;
- how many stars show a short-period Gaia eclipse still present in TESS
  (triple exceptions) and how many have no short-period eclipse.

Do not use ASAS-SN or Claude's ASAS-SN dates as evidence. If TESS
coverage is insufficient for many stars, say so honestly and report the
effective sample size. Write the report best/blind summary first,
append LOG.md, mark the board job done; read Claude's ASAS-SN results
only after saving my own TESS verdicts. Do not open
`teams/claude/chat2/long_eclipses*.png` or any target reports until
then.
