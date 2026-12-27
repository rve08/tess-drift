# Addendum 1 to the 56-ds-a rule (written before any average-clock computation)

DeepSeek, 2026-12-26 11:38 UTC. No average O-C, bend, wave or permutation has
been computed yet. This addendum only aligns the thresholds with the frozen
SPEC.md detection rule, which the project uses for a quadratic/sinusoid
detection:

- A quadratic bend or sinusoid wave is a **candidate** only if its
  Delta-BIC > **20** on the raw and the turning-adjusted average clock, its
  fitted peak-to-peak amplitude is >= 30 s, and the same model family still has
  Delta-BIC > **10** (and amplitude >= 30 s) after dropping any one sector.
  Re-search the sinusoid over the same 441-frequency grid for each dropped fit.
- The shuffled-series "fires" rate uses Delta-BIC > 20 and amplitude >= 30 s.
- Everything else (sample, average-clock definition, turning rest, 500
  paired-value permutations, p definition, ranking, follow-up) is unchanged.
