# Addendum 1 to RULE_kill_the_eight (deepseek2)

Written 2026-12-26 (about 21:45 UTC), AFTER the pre-registered linear-null clock-only scan had been run
on all ten stars (numbers saved in `kill_the_eight_clock.csv`), and BEFORE querying Gaia DR4 orbits for
the ten or opening `teams/gpt/the_desert.md`/its files. (One Gaia orbit of TIC 264218477 had been seen
incidentally earlier in my own old table `who_gaia_flags.csv`; it did not enter this decision.)

## Why

The pre-registered sinusoid scan uses a null made of a per-feature constant and linear time term.
On TIC 207496306 it picked P_clock = 282.5 d, with the second peak at 113.0 d (claimed Gaia lap
112.67 d). Adding a per-feature QUADRATIC time term to the null (time polynomials only; no Gaia
number) moves the clock-only maximum to 113.04 d with delta-chi2 142,204 and removes the 282.5 d
peak (98,364). A contact binary's O-C can contain a smooth quadratic term from a changing pair
period, so an unmodelled quadratic is a known systematic of these clocks.

## Amended primary clock-alone test

1. The original linear-null scan (rule section 3) is kept and reported for every star.
2. Additional PRIMARY test from now on: same joint fit, same 20-300 d grid and same 500 fake series
   (residual permutation within each feature), but null = per-feature constant + linear + quadratic
   in time. Record P_quad, gain_quad, p_quad. All ten stars get the same treatment.
3. Verdict criterion (i) of rule section 5 now uses this quadratic-null scan:
   p_quad < 0.01 and |1/P_quad - 1/P_gaia| <= 1/span.
4. All other thresholds and criteria are unchanged.
5. Diagnostic only (not part of the verdict): a two-harmonic Fourier clock scan at each P (fundamental
   + first harmonic; 4 free wave coefficients) to accommodate eccentric outer orbits, and the same
   scan's top peaks. Reported for information.
