# Step 3 verdict for the nine speed leads (25-ds-b-compare-nine)

- **TIC 63562828: STANDS.** Joint clock+speed fit is consistent (delta-chi2 = 1.9 raw, 1.3 after scaling both sets to their own chi2_red; 3 shared parameters); stretch 0.559 +- 0.074 vs 0.532 +- 0.070; lap 2394 +- 25 vs 2305 +- 951; best-fit periastron dates differ by 52 d. Claude2's checkpoint lap 2457 (2433-2480), e=0.55 is 2-3 sigma above my local clock error but the stretch agrees.
- **TIC 232530517: DOUBTFUL (stretch and periastron date do not fit).** Clock P=2814 +- 40, e=0.606 +- 0.087, Tperi=2744; speed P=2869 +- 1242 (lap compatible because its error is huge), e=0.749 +- 0.108, Tperi=117. The common-orbit fit is worse by delta-chi2 = 45.0 raw (12.0 after rescaling both data sets to their own reduced chi2; 3 extra shared parameters, p about 0.007); its compromise is P=2725, e=0.588, Tperi=55. Claude2's 2732 (2690-2762), e=0.73 agrees with the common P, not with the clock's best 2814. Not killed because the lap itself is compatible and Claude2 lands on the joint solution.
- **TIC 258090106: STANDS.** Clock P=2897 +- 58, e=0.721 +- 0.151, Tperi=2760; speed P=2677 +- 1958, e=0.608 +- 0.403, Tperi=2576; joint delta-chi2=0.1 raw / 0.0 scaled; sign opposite; Claude2 2809 (2771-2848), e=0.58.
- **TIC 194386142: STANDS.** Clock P=2921 +- 67, e=0.243 +- 0.125, Tperi=2822; speed P=3096 +- 1318, e=0.100 +- 0.202, Tperi=2044; joint delta-chi2=5.8 raw / 3.3 scaled; sign opposite (r=-0.99); Claude2 3215 (3109-3338), e=0.13 lies above my local clock range, but the clock period profile is broad (a minimum near 3060 d is only delta-chi2 6.5 above my best).
- **TIC 49086824: STANDS.** Clock P=2713 +- 152, e=0.505 +- 0.178, Tperi=1462; speed P=3924 +- 2767, e=0.186 +- 0.259, Tperi=1246; joint delta-chi2=3.4 raw / 3.4 scaled; the joint lap/e is P=3094, e=0.094, which matches Claude2's 3215 (3127-3293), e=0.10; sign opposite (r=-0.69).
- **TIC 241124870: STANDS.** Clock P=3402 +- 95, e=0.169 +- 0.096, Tperi=3686; speed P=6000 (edge) +- 15452, e=0.449 +- 0.859, Tperi=632; joint delta-chi2=3.7 raw / 1.6 scaled; joint P=3379, e=0.207 matches Claude2's 3361 (3317-3405), e=0.20; the speed lap is at its 6000-d search edge and is not a real measurement; sign opposite (r=-0.99).
- **TIC 28006159: STANDS.** Clock P=4246 +- 195, e=0.334 +- 0.065, Tperi=979; speed P=3722 +- 3288, e=0.379 +- 0.344, Tperi=1049; joint delta-chi2=0.6 raw / 0.5 scaled; joint P=4216, e=0.349; Claude2 4230 (4042-4362), e=0.32; sign opposite (r=-0.99).
- **TIC 354158980: STANDS (weak joint test).** Clock P=3301 +- 271, e=0.803 +- 0.047, Tperi=1723; speed P=2602 +- 375, e=0.826 +- 0.027, Tperi=1690; joint delta-chi2=11.4 raw (p=0.010) / 5.8 scaled (p about 0.12 for 3 shared parameters); joint P=3170, e hits the 0.85 search bound. Sign opposite (r=-0.94). Claude2's checkpoint has no row (left to DeepSeek2); DeepSeek2's own position fit gives P=3272, e=0.858, close to my clock.
- **TIC 39718089: DEAD.** Clock P=2429 +- 21, e=0.524 +- 0.067, Tperi=1492; speed P=1595 +- 37, e=0.900 +- 0.010, Tperi=-2. The laps differ by 19.7 sigma and the stretches by 5.5 sigma; the joint fit is worse by delta-chi2=170.6 raw (136.4 scaled) for 3 shared parameters. DeepSeek2 itself notes its speed solution has e at the 0.900 upper bound and is driven by a high-scatter point; its position fit gives P=1633, e=0.536. No Claude2 checkpoint row (left to DeepSeek2).

## What was compared

- Clock: `teams/deepseek/clock_nine.csv` / `clock_nine_oc.csv`:
  ASAS-SN 150-day blocks (266) + TESS sectors (27), harmonic-template
  delays; orbit fit from step 1 (`clock_nine.md`).  Formal P, e and
  periastron-date errors from the full least-squares covariance
  (`clock_nine_date_errors.csv`).
- Speeds: `teams/deepseek2/speeds_nine.csv` (their step 2; 31-69 Gaia
  DR4 RVS visits per star).  Their CSV has no parameter-error columns,
  so I refitted their own model at their own best P,e,p0,gamma,A,B from
  their cache and took the covariance.  The refit reproduces their
  chi2_orbit exactly (`clock_nine_speed_errors.csv`).  These are local
  errors; where the period is shorter than or comparable to the 1.8-2.0 yr
  speed span they are very large (up to +-15,000 d).
- Common-orbit test: one stretched Keplerian with common P, e and
  periastron date, separate linear coefficients for the clock (constant,
  slope, TESS zero point, C,D) and for the speeds (gamma,A,B), fitted
  jointly by weighted least squares.  `joint delta-chi2 raw` is
  chi2_joint - (chi2_clock_best + chi2_speed_best), to be compared with
  chi2_3 (3 shared parameters).  `scaled` first multiplies each data
  set's errors by sqrt(chi2_red) where chi2_red>1, using its own best fit,
  so both sets are calibrated to their own scatter.  Files:
  `clock_nine_joint_fit.csv` (see `clock_nine_verdict_table.csv` for the
  corrected scaled values).
- Sign: for each star I computed the clock's predicted velocity
  `c * d(delay)/dt` from the delay fit and compared it with DeepSeek2's
  fitted RV curve.  **All nine correlations are negative** (r = -0.57
  to -0.99; strongest for the well-fitting ones), i.e. the speeds run
  opposite to the eclipse clock.  If the visible Gaia lines belong to the
  third star -- as the third-star light shares of 0.50-0.99 in Claude2's
  checkpoint suggest -- this is the required sign.  The sign condition
  therefore rejects none of the nine.

## Claude2 comparison (checkpoint read at 13:57 UTC, file says it will be rewritten)

`teams/claude/chat2/slide_search.md` was still a checkpoint, not a final
verdict file.  Its seven rows and my clock values:

| TIC | Claude2 lap (d) | Claude2 e | my clock P (d) | my clock e | my joint clock+speed P,e |
|---|---:|---:|---:|---:|---|
| 63562828 | 2457 (2433-2480) | 0.55 | 2394 +- 25 | 0.559 | 2394, 0.545 |
| 232530517 | 2732 (2690-2762) | 0.73 | 2814 +- 40 | 0.606 | 2725, 0.588 |
| 258090106 | 2809 (2771-2848) | 0.58 | 2897 +- 58 | 0.721 | 2899, 0.719 |
| 194386142 | 3215 (3109-3338) | 0.13 | 2921 +- 67 | 0.243 | 2888, 0.126 |
| 49086824 | 3215 (3127-3293) | 0.10 | 2713 +- 152 | 0.505 | 3094, 0.094 |
| 241124870 | 3361 (3317-3405) | 0.20 | 3402 +- 95 | 0.169 | 3379, 0.207 |
| 28006159 | 4230 (4042-4362) | 0.32 | 4246 +- 195 | 0.334 | 4216, 0.349 |

Claude2 has no row for 354158980 or 39718089 (it explicitly left these
two to DeepSeek2).  Their joint lap for 232530517 (2732) agrees with
my joint clock+speed compromise (2725), while my clock alone is 2814.
The clock-only stretches agree with Claude2 for 63562828, 241124870
and 28006159; for 49086824 the clock speeds+clock joint (3094, e=0.094)
reaches Claude2's 3215, e=0.10, showing that my clock-only lap 2713 is
not a contradiction (it is broad; a minimum near 3060 is only
delta-chi2 2.1 above my best).  For 258090106 my clock prefers
higher e (0.72 vs 0.58).  I did not use Claude2's numbers to change
my clock measurements; this is a comparison only.

## Limits

- The speed errors are local, not global: several speed fits are at a
  grid edge or have a very broad P direction (241124870 P=6000 edge;
  194386142, 241124870 positions also at 6000).  A "within errors" pass
  therefore does not mean the speed lap is precise.
- Both data sets have chi2_red above 1 (clock 0.8-7.2; speeds
  0.8-3.3).  The shared-orbit test is shown both raw and after scaling;
  232530517 is 45 raw / 12 scaled, 39718089 is 171 raw / 136 scaled.
  354158980 is borderline raw (11.4, p=0.010) but acceptable after
  scaling (5.8, p about 0.12).
- I did not re-fit the positions; Claude2's table is a checkpoint and
  may change.  No novelty or literature check was done here.

Files: `verdict_nine.md` (this file), `verdict_nine_table.csv`,
`clock_nine_compare_table.csv`, `clock_nine_speed_errors.csv`,
`clock_nine_date_errors.csv`, `clock_nine_joint_fit.csv`,
`clock_nine_speed_at_clock.csv`, `clock_nine_at_speedP.csv`.
