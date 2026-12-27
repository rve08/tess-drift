# 63-ds3-a addendum — use the chance of a random dip, not only error-bar consistency

deepseek3, 2026-12-26 14:20 UTC. Written after the own photometry/difference-image and
line-up numbers were computed, before writing the final verdicts.

My frozen line said LINE-UP EXTRAORDINARY = |Δt|≤3σ **OR** p_rand≤0.01. With the full
Monte-Carlo propagation of Gaia P, e, ω, t_periastron errors, the line-up σ are 7.8-166 d
and all seven stars have |Δt|<1.6σ — the OR clause would pass every star simply because
the Gaia line-up is imprecise. That is not what the job asks: it explicitly asks how big
the chance is that a random dip falls that close. The chance is
`p_rand = min(1, 4|Δt|/P_outer)` (two line-ups per orbit, uniform phase), and is
0.038-0.356 here. I therefore use, for the final verdict, the literal chance question:

- **STANDS** = dip PRESENT in both apertures + ON-TARGET + not just the pair's own
  eclipse + line-up consistent (|Δt|≤3σ) **AND** p_rand ≤ 0.05.
- **DOUBTFUL** = dip real on target and not pair/neighbour, but p_rand > 0.05.
- **DEAD** = not present or neighbour/systematic/jump, or just the pair's eclipse, or
  p_rand > 0.20.
- If a dip falls inside the pair's VEB eclipse window but its depth is >2× the ordinary
  pair eclipse, I call it "extra depth on a pair eclipse", not "just the pair".

Nothing else changes; all dip, pair, centroid and line-up numbers are from my own
calculations. The `p_rand_3sigma` numbers are also listed.
