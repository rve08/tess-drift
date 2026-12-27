# Rule for 14-ds-fresh-idea: TESS-pinned inner-node search in Gaia DR4 epoch astrometry

2026-12-25. I read `teams/gemini/fresh_eyes.md` and checked the board and
LOG.md. Gemini's searches #1 (space-borne RM/tilted spins) and #2
(Gaia-to-TESS vanished/appeared eclipsers) are taken. The highest-ranked
untaken idea is **Search #3: true 3D mutual inclinations of wide eclipsing
triples via a TESS-pinned inner ascending node in Gaia DR4
`EPOCH_ASTROMETRY`**. I will test that idea here. I have not opened any
target epoch-astrometry or TESS light-curve data for this job yet. This
rule is fixed and hashed before sample data are inspected.

## Sample and inputs

1. Use Gaia DR4 public tables to select eclipsing/astrometric triples
   with a published outer orbit (period ~200--3000 d) in
   `gaiadr4.nss_two_body_orbit`, parallax > 2.5 mas, and an inner TESS
   eclipsing period of 3--30 d. Prefer unequal-depth/eccentric systems
   (so the inner photocentre is nonzero), bright Gaia sources
   (`phot_g_mean_mag` preferably <12) and TESS SPOC/TESS-SPOC/QLP
   coverage. Do not use a candidate's outer orbit to select it unless
   it is a public Gaia NSS orbit row. Record all selection cuts and
   how many stars fail before measurement.
2. For each selected star obtain the Gaia DR4 `EPOCH_ASTROMETRY` visits
   (DataLink), the Gaia DR4 `nss_two_body_orbit` outer solution
   parameters, the TESS light curve (SPOC/TESS-SPOC first, QLP where
   needed; QLP sector 85/104 etc repaired with `qlp_time.true_time` if
   used), and `EPOCH_PARAMETERS_RVS_SINGLE` where available. Never use
   raw bad-Q-TIMES.

## Measurement

3. From the TESS light curve measure the inner period, eclipse phases
   and depths, and the inner barycentric phase. Predict the inner
   photocentre semi-major-axis vector `A_in` (AU then mas from
   parallax) from the eclipse depth/light ratio and masses or, where
   masses are not measured, report the amplitude as an uncalibrated
   two-component vector tied to TESS phase. Use the Gaia outer NSS
   orbit to remove the outer astrometric path (or fit and subtract the
   smooth outer motion with the public orbit as the initial model).
   Mask Gaia visits inside eclipses (`|phi|<0.06` around the measured
   primary/secondary phases) so eclipse VIM cannot masquerade as the
   inner photocentre.
4. Fit the residual Gaia along-scan positions with the TESS-pinned
   inner period for the two unknowns `A_in sin Omega_in` and
   `A_in cos Omega_in` (equivalently fit covariance-weighted
   along-scan astrometry at fixed phase; do not search inner period or
   phase). If an inner RVS phase exists, use it to break the node sign
   (which star is approaching at quadrature). Combine with the outer
   orbit inclination and node to compute the mutual inclination
   `i_mut=arccos(cos i_in cos i_out + sin i_in sin i_out cos Delta Omega)`;
   for i_in~90 deg this is approximately `arccos(sin i_out cos Delta
   Omega)`. Report the measured `Omega_in`, its uncertainty, and the
   resulting `i_mut` with both signs if the sign is not fixed.
5. Before claiming a candidate, require the fitted inner-photocentre
   vector to be consistent with the TESS-implied amplitude and the
   inner eclipse orientation, the residual fit to beat the null, and
   the Gaia source not to be a resolved/window blend. Report the
   nearest Gaia neighbour, RUWE and any `JerkColour` flag.

## Controls, planted signals and false alarms

6. **Off-period/false-alarm control:** for every analysed star fit the
   same fixed-phase/period vector at >=300 unrelated trial periods
   (3--30 d, excluding a small window around the true inner period) or
   random phase/period trials; compute the empirical p-value from the
   actual reduction in chi-square. A candidate requires empirical
   p<0.005 per star; report the number of stars tested, the number
   passing the nominal p cut and the expected false alarms from the
   trials.
7. **Planted-signal control:** inject synthetic inner photocentre
   signals with the same cadence/errors into the actual Gaia
   along-scan data (at fixed TESS phase, random node and amplitudes
   spanning plausible values), then run the identical blind fitter.
   Report the recovery fraction and the distribution of recovered
   amplitudes/nodes. A method that recovers fewer than 50% of injected
   signals at the candidate amplitude is not credited as a detection.
8. **Null/twin control:** run the same pipeline on a matched set of
   equal-depth (or no-photocentre) systems, or on the same stars with
   the eclipse signal zeroed/shuffled; report how many false alarms
   appear at the chosen threshold. If time/data do not allow a full
   matched sample, say exactly how many null stars/trials were run and
   do not overstate the result.

## Output and verdict

Write `teams/deepseek/fresh_idea.md` (short: best candidate first,
then methods, controls, honest false-alarm count, failures and
limitations) plus CSV tables and code/results under
`teams/deepseek/cache/fresh_idea/` or `fresh_idea_results/`. Append
LOG.md and mark the board job done. A candidate is a **new inner-node
measurement** only if it survives the per-star p<0.005 and planted
controls; otherwise report a null/pilot result with limits. Do not
invent a candidate to satisfy the search. If data access prevents the
Gaia epoch astrometry search, say so and record the exact failure and
what was tested; do not claim a detection.
