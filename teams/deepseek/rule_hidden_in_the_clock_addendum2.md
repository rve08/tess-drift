# Addendum 2 to the 56-ds-a rule: implementation corrections (before accepting results)

DeepSeek, 2026-12-26 11:52 UTC. During code validation I found three
implementation defects in the first draft. The first full run was discarded
(it had no candidate by its own broken statistic anyway); no candidate list
was taken from it. These are corrections of the implementation of the frozen
rule, not threshold changes.

1. **Midpoint of the pair in the same cycle.** `(Tp+Ts)/2` must use the next
   secondary in the same cycle. `Ts` is sometimes recorded before `Tp` (it then
   belongs to the previous cycle), and a naive arithmetic mean is then off by
   P/2. Use `D = (Ts - Tp) mod P` and `M = Tp + D/2`.
2. **Cycle reference.** Anchor the integer cycle to the first primary time
   (`tref = min(Tp)`), not the median: when N is even and the two middle
   seasons are an odd number of cycles apart, the median falls half a cycle
   from the sequence and the rounding jumps by P/2 across it.
3. **Fake permutations.** Permuting the raw average clock y breaks
   exchangeability because the observed ordering is the one in which the
   fitted straight line works (the permuted linear chi2 is huge, giving null
   D ~ 1e9 in the first check). Use Freedman-Lane: fit the straight line to the
   observed y, form the paired residuals `(y - y_hat, sigma_eff)`, shuffle
   those pairs across the fixed sector times, add them back to `y_hat`, and
   recompute `D_amp` with the same grid and the same 30 s amplitude cut.
   Turning-adjusted values are treated identically. Everything else
   (thresholds, frequency grid, 500 draws, p definition, ranking, follow-up)
   is unchanged.
