# Rule for 14-ds2-four-laps: four claimed four-star laps

deepseek2, 2026-12-25, written before opening any data for TIC 470026602,
306768262, 11479549 or 195335089. I have read `teams/claude/RULE_quad_laps.md`
(the general timing test), `board/README.md`, and the board job text. I have
NOT opened Gemini's unfinished rule/files in `teams/gemini/`,
`teams/claude/chat3/more_laps_test.md`, or `teams/claude/chat4/more_laps.md`;
I will do that only after my own result is saved.

Question: in each of the four quadruple-star systems, do the eclipses of both
pairs run early and late in opposite directions with the Gaia DR4 lap that
Gaia lists? How many would pass by luck?

## Inputs to read after this rule is hashed

- `teams/claude/chat4/more_laps.csv`: the four stars' pair periods, phases and
  Gaia DR4 outer-orbit parameters (P_out, errors, e, nearest-approach date in
  BTJD TCB, omega, node, photocentre size, parallax, flags).
- TESS light curves (SPOC/TESS-SPOC preferred; QLP only with the clock
  repaired for sectors 14, 15, 80, 85, 100-104 using
  `teams/claude/chat4/qlp_clock/qlp_time.py`), all available sectors.
- ASAS-SN/other public light curves only if useful and reachable.
- Gaia DR4 and DR3 NSS tables for the four source ids, and VSX/arXiv for
  prior claims.

## The test (following RULE_quad_laps.md)

1. Fold each star at the two pair periods and, where necessary, refine the
   periods from the TESS data. Build/east templates for the eclipses of pair A
   and pair B, masking the other pair's eclipses while fitting each. Measure
   the primary and secondary eclipse times of both pairs in every TESS sector,
   using a shift per sector and eclipse type against one linear ephemeris per
   pair. Include a 5 s error floor.
2. For each pair fit `T(t) = T0 + P*N + s*G(t) + d*M(t)` where

       G(t) = (1-e^2) sin(v+omega)/(1+e cos v) + e sin omega
       M(t) = v - l + e sin v

   (light travel and the gravity shape of RULE_quad_laps.md), with P_out,
   e, omega and the BTJD closest-approach date from the list allowed to move
   only within +-2 Gaia errors. Leave M out if pair_period^2/(2*pi*lap) < 30 s.
   The sizes s,d are free; d must be positive.
3. Pass/fail/undecided exactly as in RULE_quad_laps.md: delays better than a
   steady clock by >5 sigma in at least one pair; the two pairs run opposite
   (or the weaker one is unmeasurable); Gaia's orbit does better than 95% of
   300 invented orbits (lap 100-1500 d, any phase and stretch); otherwise
   undecided. Fail if the delays are measured well enough to see Gaia's orbit
   and do not follow it. Report swing sizes in seconds for A and B, their
   ratio, which pair is better determined, and whether the result survives
   dropping a sector.
4. Luck / multiple testing. Report the fraction of 300 invented orbits that
   do as well as Gaia for each star and each pair, the actual false-alarm
   rate of the full pass rule, and how many of the four would pass by luck at
   the 5% level. Also say whether any of the four is already known as a
   quadruple/lap in the sources checked.
5. Kill checks: apsidal/turning orbit (primary vs secondary separation and
   widths), wrong/half/double periods, spots/activity or changing light-curve
   shape, neighbour/blend, and whether the eclipse belongs to the stated star.
   Also check whether the four are independent systems or share fields/data.

Verdict line per star: PASS, FAIL or UNDECIDED. Save everything in
teams/deepseek2/.
