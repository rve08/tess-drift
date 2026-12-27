# Rule for 17-ds2-seven-laps: seven four-star Gaia-lap tests

deepseek2, 2026-12-25, written before opening `shared/quad_laps.csv` or any
light curve/catalogue row for TIC 309025182, 250119205, 140328928,
273919067, 278352276, 434452777, 190895730. I will not read any Claude
appraisal of these laps (chat2, chat3, chat4 or chat5) until my own result
is saved.

Question: in each quadruple, do both pairs' eclipses run early and late,
in opposite directions, at the lap and phase Gaia DR4 lists?

## Data first

- Read the seven rows of `teams/claude/shared/quad_laps.csv` after this
  rule is hashed. Use only its pair periods, Gaia orbit and identifiers.
- Use MAST products. Prefer SPOC (120 s) or TESS-SPOC (FFI) when they
  exist; otherwise QLP. Rebuild every QLP time from CADENCENO with
  `teams/claude/chat4/qlp_clock/qlp_time.py`; never time with an uncorrected
  bad QLP sector (14,15,80,85,100-104). No mixed clocks.
- Check the t_peri clock convention (BTJD TCB; the Gaia date is already in
  the list) and the exact G/M definitions of RULE_quad_laps.md.

## Own timing and fit

1. Fold at each pair period, locate its two eclipses, and make a template
   for each pair (masking or subtracting the other pair). One full-curve
   shift and separate primary/secondary shifts per sector; template
   windows get a constant and template but no free linear slope (that
   slope absorbed too much of the broad eclipses in job 14). Iterate
   template alignment at most once only if it demonstrably improves the
   residual; otherwise keep the first pass.
2. Fit weighted linear ephemerides, first the literal one-period-per-pair
   rule, then (if primary and secondary move apart significantly) allow
   separate linear periods for p and s while sharing the G/M shape. Report
   the separation drift and do not call apsidal motion a third-body
   delay.
3. Fit s*G(t)+d*M(t), d>=0, M omitted when P_pair^2/(2 pi P_out)<30 s;
   G from Gaia's P_out,e,t_peri,omega. Try the nominal Gaia parameters and
   allow (P_out,t_peri) to move within 2 of their Gaia errors (with the
   Gaussian penalty). Check that s_A and s_B have opposite signs.
4. 300 invented orbits (P=100-1500 d, random phase, Gaia's e/omega for the
   fixed-shape test; also optional random e/omega as a warning), fitted
   with the same linear terms, free s, d>=0 and the same sign constraint
   and same outer-parameter wiggle. Count invented orbits at least as
   good as Gaia.
5. PASS: combined two-pair Delta chi2 >25 after empirical error scaling,
   both swings clearly measurable and opposite, and fewer than 5% of
   invented orbits do as well. FAIL: precision sufficient to see the Gaia
   orbit yet the measured relation clearly contradicts it (e.g. same
   sign, wrong phase, dominant apsidal motion with no common signal).
   Everything else UNDECIDED. Report the swings of A and B in seconds and
   their ratio; state which pairs are clean and which sectors drive the
   result. Check turning orbit, wrong/half period, spots/activity, and
   whether a claimed signal is just an alias.
6. Luck: report the per-star null p-values and sum; say how many of the
   seven are expected to pass by chance at the 5% level and whether the
   number found is above that expectation. Note multiple testing.

Keep scripts/tables in teams/deepseek2/, downloads in
teams/deepseek2/cache/seven/. First line of the report: one verdict per
listed star (PASS/FAIL/UNDECIDED).
