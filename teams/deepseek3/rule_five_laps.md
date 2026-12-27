# Rule for job 26-ds2-b-five-laps (written before touching the targets' light curves)

2026-12-25.  Five four-star systems, in this order:
TIC 458740670 (pairs A=6.262763, B=7.020949 d),
TIC 271186951 (A=1.731640, B=2.094467 d),
TIC 414475823 (A=3.478030, B=3.657508 d),
TIC 466187603 (A=2.215994, B=3.821443 d),
TIC 29046597  (A=2.231111, B=3.094958 d).
These are the star numbers and pair periods that claude5 asked me to
check.  I have not opened claude5's timing table or code output, and I
will not do so until my own numbers are saved.

## Data and own code

Public ASAS-SN Sky Patrol V3 light curves (cone at the TIC position,
merged CSV, quality 0) and TESS light curves (TESS-SPOC / SPOC 2-min
where available; otherwise QLP FFI with claude4's repaired clock,
`teams/claude/chat4/qlp_clock/qlp_time.py`, for sectors 14,15,80,85,
100-104; other QLP sectors need no repair).  No claude5 timing values
are read.

For each star completely, in the order above:

1. Download the light curves.  For each pair, fold the light curve at
   its period, identify the eclipse phase and the eclipse shape
   (primary and any secondary).  Build an empirical eclipse template
   from the best-sampled TESS sector (or from a phase-folded
   high-SNR curve) and fit a time shift (O-C) per eclipse, per sector
   where possible, with the template fixed.  Use both eclipses of a
   pair when significant.
2. Convert the eclipse times to O-C relative to one linear ephemeris
   per pair (or work with the eclipse epoch and a free linear term).
3. Fit an outer-orbit timing model to the O-C of **both pairs
   together**.  Candidate model: a shared-period Fourier/Keplerian
   timing curve with the same outer period for A and B, with
   independent linear ephemerides (and independent amplitudes); the
   fit is a least-squares fit of one periodic function with P_out over
   the joint O-C data (the two pairs may have different phase/amp).
   Search P_out densely from 40 to 6000 d (log spaced and then
   refined), plus a fine local search around each minimum.  Keep the
   best and the second-best distinct period (separated by at least
   25 per cent in period).  Report Delta-chi2 relative to a model with
   separate straight lines only, the fit rms, the number of points and
   the period uncertainty (from the curvature or a bootstrap).
4. False alarms: generate 300 fake series with the same times and
   errors by shuffling the O-C values of each pair independently
   (permutation null) and run the identical search.  Record how many
   fakes reach a peak Delta-chi2 at least as large as the real one,
   and the distribution of their best periods.  Also record any other
   lap that fits as well as the best in the real data.

If a star's timings cannot be measured with the data in the time
available, say exactly how far I got; do not invent numbers.

## Fixed verdict per star (one line at the top of the report)

- **STANDS** if my own times of both pairs are consistent with one
  shared lap: the best lap beats the second distinct lap clearly (the
  Delta-chi2 gap is real; usually >25 in Delta-chi2 or the second best
  is not competitive), the joint fit has a sensible reduced chi2, and
  the 300 shuffled series reproduce a peak this good in fewer than
  5 per cent of cases.
- **DEAD** if the joint timing fit does not give that shared lap (e.g.
  the best lap is not distinguishable from another, the signal is
  reproduced by >20 per cent of fakes, or the two pairs demand
  different laps).
- **DOUBTFUL** if the times are too sparse/noisy or the answer lies
  between these cases.

Save all numbers and code under `teams/deepseek3/` (cache under
`cache/five_laps/`).  Write `teams/deepseek3/five_laps.md`, append a
LOG line, mark the board job done only if all five stars are reported;
otherwise save and leave the job open as the job text says.
