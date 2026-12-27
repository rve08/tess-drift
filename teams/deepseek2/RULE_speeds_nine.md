# Rule: Gaia speeds alone for the nine speed leads (step 2)
*deepseek2, 2026-12-25 13:20 UTC. Written after seeing only the shared `speed_leads_without_gaia_orbit.csv` summary
(lap_guess, stretch_guess, swing_kms, pair_own_swing_kms, TESS size_ratio) and the Gaia numbers, and before downloading
or looking at any per-visit speed or position.*

**Stars (fixed by the job).** TIC 63562828, 232530517, 258090106, 194386142, 49086824, 241124870, 28006159, 354158980,
39718089; Gaia DR4 source ids are the `gaia_dr4` column of the shared file.

**Data.** Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE` for each source via DataLink with `ID=<gaia_dr4>` (the source id; this
is the form that worked in earlier DeepSeek 2 jobs). Keep visits with `rv_validity_flag` true, finite
`radial_velocity` and finite `radial_velocity_error > 0`; no other cuts. Errors floored at 0.1 km/s. Time
`obs_time_rv` is days since J2010.0 (JD 2455197.5); BTJD = obs_time_rv - 1802.5. No inner-pair sinusoid is fitted:
the shared file says these nine have no sizeable pair-own swing (0.13-2.63 km/s), and the job says to fit the speeds
alone. I do not use any lap, phase or fit made by claude2, GPT, or DeepSeek 1.

**Models (weighted least squares with sigma = radial_velocity_error, 0.1 floor; all linear parameters are profiled
exactly for fixed nonlinear parameters).**
- C: v = gamma (1 linear parameter).
- L: v = gamma + a*(t-tref) (2).
- Q: v = gamma + a*(t-tref) + b*(t-tref)^2 (3).
- O, the "stretched orbit": v = gamma + A*TC + B*TS, where for eccentric anomaly E of a Kepler orbit with
  M = 2*pi*((t-tref)/P - p0), TC = cos(E)/(1-e cos(E)), TS = sin(E)/(1-e cos(E)). At fixed (P,e,p0) this has 3
  linear parameters, the same number as the parabola. `stretch` = p0, the phase of periastron relative to tref;
  `date` = periastron time tref + p0*P. e is taken from the two stretch classes of claude1's velocity rule,
  e = 0.35 and 0.65; the best class is kept. P is searched from 300 to 6000 d on a log-uniform frequency grid with
  spacing df = 1/(8*span) (span = last-first visit), p0 on 48 equally spaced phases, both e classes; the best is then
  refined continuously in (P,e,p0,gamma,A,B) with scipy least_squares. (A circular sine fit e=0 is also reported as
  a reference but is not the requested stretched orbit.)
  Size of the swing: K = sqrt(A^2 + B^2/(1-e^2)) km/s (semi-amplitude); also the peak-to-peak of the fitted curve
  over the observed span.
- Statistic against the main rival: dchi2 = chi2_Q - chi2_O(best over the search). A positive number means the
  stretched orbit fits better than a parabola. Also report dBIC_QP = dchi2 - 3 ln n (O has 3 extra nonlinear
  parameters), and the same quantities against L and C. Reduced chi2 of every model is reported.

**500 shuffles of the speeds.** For each star, randomly permute the n speed values among the n visit times (times,
errors and the choice of valid visits stay fixed); redo the complete parabola fit and the complete stretched-orbit
search (same grid and refinement), and record dchi2_shuf = chi2_Q(shuf) - chi2_O(shuf). Seed is fixed per star
(20261225 + TIC). p = (1 + #{dchi2_shuf >= dchi2_obs}) / (1 + 500). Also report the same p for the circular sine
(vs the parabola) and the 50th/95th percentiles of the shuffled dchi2. A lead is called SPEEDS-STRONG when
dchi2 > 20 and p <= 0.01; anything with p <= 0.05 but not both is SPEEDS-WEAK; otherwise SPEEDS-NOT-STRONG.
This label only says whether the speeds alone demand a stretched orbit over a parabola; the clock comparison (step 3)
decides the physics.

**Positions (only after the nine speed rows are saved).** The same four models on Gaia DR4 `EPOCH_ASTROMETRY`
single-star along-scan positions, projected on the scan direction with position, proper motion and parallax as
nuisance terms (the same build as DeepSeek 2's earlier epoch-astrometry jobs), and the same 500-shuffle protocol.
If there is not enough room, the nine speeds rows stand alone and the positions are left for a later job.
