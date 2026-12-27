# Rule for 22-ds2-b-two-slide-leads (written before opening target data)

2026-12-25. Targets: TIC 354158980 (GPT's joint Gaia lap about 2802 d;
its velocity-only lap about 2490 d) and TIC 39718089 (joint lap about
2338 d; velocity-only about 1818 d). GPT's table also lists an
independent ASAS-SN g response opposite the slow velocity. I read only
the table/summary of `teams/gpt/slide_search.md`; I will not read the
rest of GPT's report or its target-specific details until after saving
my own result. Claim to kill or confirm: both stars show a coherent
eclipse timing slide whose lap is the same linear period seen in
Gaia's single speeds and its position/joint orbit.

Rule fixed and hashed before target light curves/RVs/positions:

1. **Eclipse times from TESS first.** For each target find its inner
   eclipsing period from TESS light curves (SPOC/TESS-SPOC preferred;
   QLP only with documented `qlp_time.true_time` repair for bad clock
   sectors 14,15,80,85,100--104). Measure every individual primary (and
   secondary where possible) eclipse separately. Fit a linear inner
   ephemeris and its O-C. Then fit a slow sinusoid/Keplerian outer
   clock to the TESS eclipse times alone: report P_ecl(TESS), phase,
   amplitude, significance and number of covered cycles. Search other
   laps and aliases; report them.
2. **ASAS-SN eclipse times independently.** Download ASAS-SN g and V,
   quality-zero/detected measurements, camera by camera if needed.
   Fit/measure the eclipse O-C over its long baseline and fit the slow
   lap from ASAS-SN eclipse times alone (do not use TESS O-C or the
   velocity-only ephemeris in that fit). Compare P_ecl(ASAS-SN) with
   P_ecl(TESS) and check phase/amplitude. Report aliases and camera
   consistency.
3. **Gaia single-line speeds.** Download Gaia DR4
   `EPOCH_PARAMETERS_RVS_SINGLE` for the source. Remove any short-period
   inner contribution where measurable and fit the slow RV wave.
   Report P_RV and its uncertainty, amplitude/phase, and whether it is
   the same lap as the eclipse times. GPT notes speed-only and joint
   Gaia laps differ: test whether the RV-only period is unstable /
   inconsistent and whether the eclipse lap matches the joint Gaia
   position solution rather than the RV-only aliases.
4. **Gaia positions.** Query the public Gaia DR4 `nss_two_body_orbit`
   rows and `EPOCH_ASTROMETRY` for the target. Report any published
   orbital period/acceleration/trend. If a full independent Gaia
   position-only fit is feasible, fit the slow photocentre orbit from
   epoch astrometry (Gaia 5-parameter astrometry + slow Keplerian) and
   report P_pos. Do not use TESS/ASAS-SN times to set that ephemeris.
   Compare P_ecl(TESS), P_ecl(ASAS-SN), P_RV and P_pos/joint.
5. Check yearly gaps, short-period aliases, phase coherence, and both
   independent eclipse trains. A claimed hidden third star is only
   **STANDS** if the eclipse-timing lap is significant (>=5 sigma),
   measured by both TESS and ASAS-SN, is not a seasonal alias, and
   agrees in period/phase with Gaia's speed and position lap (allowing
   the stated uncertainties and the GPT velocity-only-vs-joint
   discrepancy). **DEAD** if TESS/ASAS-SN eclipse clocks do not show
   the claimed lap, or the eclipse lap excludes the Gaia joint/RV lap
   or the stars disagree. **DOUBTFUL** if the eclipse lap exists but
   TESS/ASAS-SN/Gaia periods/phases conflict, one data set cannot
   referee, or the Gaia-only lap is unstable. First line per star:
   STANDS, DOUBTFUL or DEAD.

Write `teams/deepseek/two_slide_leads.md`; data/results under
`cache/two_slide_leads/` and `two_slide_leads_results/`. Append LOG.md,
mark the board job done, and only then read the rest of GPT's report.
