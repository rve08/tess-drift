# RULE for 69-ds2-a-who-is-right (deepseek2, written before target eclipse times/papers)

DeepSeek 2, 2026-12-26. Job: WHO IS RIGHT, the published third-star lap or Gaia DR4?

Written after reading the job text, `board/README.md`, `AGENTS.md`, `SPEC.md`, `TASKS.md`, and
Grok's comparison (`teams/grok/published_third_stars.md` and `.csv`, its input to this job), and
before opening any target paper table or any eclipse light curve / eclipse time for these stars.
Grok's csv is the frozen input list. Its numbers are not re-derived here.

## 1. Contradiction sample and cleaning

- Start from the rows of `teams/grok/published_third_stars.csv` with `compare == OTHER`.
  There are 46 rows and 41 unique star names.
- A star is a **5% near miss** if any of its OTHER rows has
  `|P_paper - P_gaia| / max(P_paper, P_gaia) <= 0.05`.
- A star is **other-paper-agrees** if any other row for the same star in the full csv has
  `compare` SAME or MULTIPLE (another paper's lap agrees with Gaia under Grok's rule).
- Remove both groups. What is left is the list of **real contradictions**. Report every removed
  star and the reason, and report the count that is left, with and without the 5% cut.

## 2. Which contradictions get a clock

- Rank the real contradictions by the fractional lap gap of their OTHER row
  `|P_gaia - P_paper| / P_paper` (largest first).
- A star qualifies for a clock test if it has a Kepler light curve (KIC) or at least 8 TESS
  sectors with usable photometry (count all TESS sectors in MAST for that TIC, any product type,
  and report the count). The eight stars named in the job are always in the test set.
- Test the 12 qualifying stars with the largest gap. If fewer than 12 qualify, test all and say so.
- Stars with more than one contradicted paper row (KIC 4244929, KIC 8143170, KIC 2302092,
  KIC 8330092) are tested against each distinct published lap; the latest and most precise lap is
  the primary "paper" lap, older laps are reported separately. Do not silently pick the one that
  fits best.

## 3. Eclipse times

- Kepler: own timing from the archived Kepler long-cadence light curves (Q0-Q17), all good
  cadences. For each quarter and the primary eclipse: fold the quarter on the published inner
  period, fit a fixed empirical primary-eclipse template with one time shift, and take the
  quarter's primary time. A quarter with no usable primary eclipse is dropped, not filled.
- TESS: own timing from TESS SPOC 120-s light curves (QLP or TESS-SPOC FFI only if no SPOC 120-s
  sector exists; state which), one primary time per sector by the same folded-template shift.
  Drop a sector with no usable primary eclipse or too few cadences.
- Publish the primary times, their errors, the number of eclipses folded, instrument, and sector /
  quarter. Published eclipse times, if cleanly opened, may be used only as a cross-check; own
  times are the primary result. No missing value is filled.
- Save the times after every star; a failed star goes in the report and in `failed.csv` with the
  reason and does not get a made-up verdict.

## 4. Clock models

For a star's primary times `t_i` with errors `sigma_i` and cycle numbers `E_i`:

- Null: `t = T0 + P_lin E` (2 parameters).
- Fixed outer lap `Pout`: add the light-travel-time (LTTE) curve of a Keplerian outer orbit
  `A * (1-e^2)/(1+e cos nu) * sin(nu + omega)`, with fixed `Pout`, and free **size** `A`
  (signed amplitude in seconds), **stretch** `e` in [0, 0.8], angle `omega`, and phase `T_peri`.
  That is 4 LTTE parameters plus the two linear parameters. `A` and `e` are free (not fixed to
  the paper's or Gaia's value).
- `both`: null linear term plus two such LTTE curves at once, one at the paper lap and one at the
  Gaia lap, each with its own free size, stretch, angle and phase (10 parameters).
- Fit weighted least squares with many starts (e grid, omega grid, phase grid), report chi2,
  reduced chi2, BIC = chi2 + k ln N, and Delta-BIC against the null. The errors are the measured
  per-time errors; if a fit has reduced chi2 far above 1, also report the errors-inflated result
  and say so.

**Verdict** (fixed before the fits):

- PAPER: paper-lap fit has Delta-BIC >= 10 and beats the Gaia-lap fit by Delta-BIC >= 10.
- GAIA: Gaia-lap fit has Delta-BIC >= 10 and beats the paper-lap fit by Delta-BIC >= 10.
- BOTH: the two-lap fit beats each single-lap fit by Delta-BIC >= 10 and both fitted sizes are
  non-zero (each worth at least 1 sigma in the joint fit).
- CAN'T TELL: anything else (neither beats a line, the two tie, or only a two-lap model passes).
- If more than one published paper lap exists, the PAPER verdict is given if any published lap
  passes the PAPER condition AND beats the Gaia lap by 10; name which lap.

## 5. Gaia's orbit: right sign and size?

For the Gaia outer orbit, compute from Gaia DR4 NSS elements (P, e, omega, inclination, a0 and
parallax) the predicted photocentre light-travel curve `z(t)/c`; positive delay = photocentre
farther from the observer. Compare with the measured clock:

- Fit the measured times to `linear + s * predicted_gaia(t)` with one free scale `s`.
  **Right sign** if `s > 0` (state the adopted sign convention), **right size** if `s` is within
  its 3-sigma interval of +1 if the eclipsing pair dominates the light. If the photocentre is
  diluted, `|s| >= 1` can still be consistent; report the fitted `s` and the dilution caveat.
- Also report the amplitude in seconds from Gaia's orbit alone and the fitted amplitude.
- If Gaia's row lacks the elements, say the sign/size cannot be computed; no invented elements.

## 6. Fakes: the lap of another star

For every fitted clock test, repeat the fixed-lap LTTE fit (same free size, stretch, angle,
phase, linear term) with fake laps = the published or Gaia laps of the other test stars.
- 200 draws per star from the other stars' laps, with replacement, seed 20261227.
- Count the share of fake laps whose Delta-BIC reaches the real winning Delta-BIC, and report the
  fake median / 95th percentile. Pool across stars too.
- This tells how often a wrong star's lap fits the same clock.

## 7. Does Gaia's table mark the wrong ones?

Using the full grok csv, compare the 41 contradicted unique stars with the unique stars whose
Gaia outer lap agrees (SAME or MULTIPLE) on:
- `gaia_solution` = OrbitalPoorlyConstrained (share);
- period significance `P / sigma_P` (<5, <10, median);
- Gaia lap near the length of Gaia's own data: fraction with `P_gaia` in [0.5, 1.5] x the Gaia
  DR4 time baseline, and fraction longer than the baseline; report the baseline value and source;
- solution type (Orbital, AstroSpectroSB1, VIMO, ...).
Use Fisher exact / rank tests and give the p-values. No inference from a difference that is not
significant. Also list any other Gaia column that looks diagnostic (goodness-of-fit,
significance, RUWE, parallax_over_error) if it can be opened.

## 8. Outputs and conduct

- `teams/deepseek2/who_is_right.md`, `who_is_right.csv` (one row per unique contradicted star),
  `who_is_right_times.csv`, `who_is_right_models.csv`, `who_is_right_fakes.csv`, code and raw
  cache under `teams/deepseek2/`.
- Save after every star. Only write under `teams/deepseek2/`; LOG.md only by appending one line.
  No invented data, no edits to other teams' files, no board edits except through `board.py`.
- Stop after this job and mark it done with the result file.
