# Rule for 66-ds2-a: weighing the contact-pair triple TIC 322159738

Written 2026-12-26 before opening or fitting any light curve or catalogue
photometry for this job. Inputs already read: `AGENTS.md`, `SPEC.md`,
`TASKS.md`, `board/README.md`, the job text, and the two reports the job
explicitly permits (`teams/gpt/kill_contact_triple.md` and
`teams/claude/chat2/third_star_eclipses.md`). The latter's warning about
58-ds2-a is moot: the board records 58-ds2-a as DONE and its report is in
this folder.

## Fixed questions and decision quantities

1. **Pair model.** Fit the phase-folded TESS sectors 19 and 59 waves with a
   physical Roche-lobe/contact model of two tidally distorted, gravity-darkened
   stars, keeping a constant third-light term free. Report mass ratio q,
   inclination, contact/filling factor, and the pair's flux share from the fit.
   Compare that share with the independent estimate from the depth of the
   third-star dip: if the pair is fully behind a much larger star, its fraction
   of the total light outside dip is the fractional dip depth. Agreement means
   the one-sigma intervals overlap (or, when one side has negligible measured
   error, the other lies within two of its standard errors). A simple Fourier
   harmonic shape is a robustness diagnostic, not the physical answer.
2. **Colours of the third star.** Collect Gaia G/BP/RP, 2MASS JHKs and WISE
   W1--W4. Subtract the pair's wavelength-dependent light using the pair
   model and a colour temperature for the pair, iterating to consistency.
   Convert parallax to distance after subtracting the DR4
   `tentative_parallax_bias` and applying extinction. Fit reddened
   photospheric models/black-body colours to the third star. Report T, R, L
   and mass with a mass--radius/evolutionary-model range; do not hide dust or
   catalogue-band gaps. If all colours cannot be obtained, state which and how
   the conclusion depends on them.
3. **Clock.** Measure the fast-wave phase in independent TESS epochs, ZTF,
   ASAS-SN (no more than ten new HTTP requests), and Gaia single-visit
   photometry. Subtract nightly/seasonal offsets and search for the
   154.73-d modulation with the expected light-time semi-amplitude
   `A = (a_pair sin i / c) (1 - ... )` computed consistently once outer
   parameters are fixed. Use simultaneous or sequential likelihood terms for
   the five clocks (TESS sector phases, ZTF, ASAS-SN g, ASAS-SN V, Gaia G).
   Pre-register the following as the primary clock statistic: weighted
   sinusoid fit at fixed Gaia period and phase, with free semi-amplitude
   (both signs allowed) and offset per survey/season; quote chi-square
   improvement and an empirical phase-scramble/permutation p-value.
   Period is not freely tuned for the detection; a free-period scan is a
   diagnostic. Also report an upper limit if no detection. Do not count the
   outer eclipse dips themselves as a clock measurement.
4. **Joint interpretation.** Combine independent mass observables:
   (a) inner pair from contact model/lap; (b) third star from SED radius,
   gravity and, where available, colour/surface-brightness; (c) outer orbit from
   Gaia astrometry (`P, e, i, a_phot`) and eclipse timing/depth; (d) full
   three-body timing amplitude. For each of the four explanations in the job,
   give a number: heavier pair, lighter tertiary, fourth body, Gaia orbit
   error. Use delta-chi-square/BIC and consistency in solar masses. Never
   treat an unconstrained cavity as evidence for a fourth body: a fourth body
   needs a positive extra clock/light/astrometric signal, otherwise quote the
   maximum mass/light it may add. Likewise a Gaia orbit error must be
   quantified against its covariance and the eclipse/period measurement.
5. **Next dip.** Fit the outer epoch to the reliable TESS/Gaia/ground-enforced
   centre (not to a selected round number). Propagate the phase/lap error
   through 2027 and give central UT date and 1-sigma (and 95% if useful) range.
   State whether the dip centre or line-up differs by propagation of the pair
   motion.

## Data hygiene

All new downloads stay under `teams/deepseek2/cache/contact_weight/`; all
code, tables, logs, hashes and the one figure stay in this folder. Raw data are
not edited. Every fit saves its result immediately. Failed/missing data are
listed in `failed_contact_weight.csv` or explicitly in the report. Scripts are
rerunnable from the repository root with `.venv` Python. Only
`teams/gpt/kill_contact_triple.md`, GPT's two extracted sector tables and
orbit table, and Claude2's report are permitted cross-team inputs; any use is
credited. Other results are not opened.

## Verdict labels

- **SURVIVES** / **DISFAVOURED** for each explanation is based on whether a
  testable prediction agrees within its stated uncertainty and whether a
  competing explanation needs parameters outside the allowed range.
- A result is **DOUBTFUL** when the best fit requires >2 sigma tension or a
  model assumption is untested. Do not promote a candidate to a discovery in
  this report; the task is model weighing.

