# Rule for 35-ds3-kill-next-hidden (fixed before opening target data)

2026-12-25 23:17 UTC. Targets: TIC 190498704, 45813458, 32304746,
144637761, 122501841, 390299306, 50492743, 278520683. Start with
390299306 (claude2 itself calls it the weakest).

I will take only the star numbers and the inner pair periods (P_in) from
claude2's `next_hidden.md`/table before my own measurements; I will not
open claude2's claimed outer lap (period), stretch (e), date, sign,
weights or light share until my own four probe results are saved in
`teams/deepseek3/kill_next_hidden_probe.csv`. No ASAS-SN is needed.

## Data
- TIC coordinates; Gaia DR4 `gaia_source`, `vari_eclipsing_binary`
  (P_in = 1/frequency) and `nss_two_body_orbit` only to say whether an
  outer orbit is already in the catalogue.
- Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE` (radial_velocity,
  radial_velocity_error; time BTJD = obs_time_rv - 1802.5; valid flag,
  error floor 0.1 km/s).
- Gaia DR4 `EPOCH_ASTROMETRY` (one along-scan centroid per transit from
  used_by_agis_al CCDs, CCD 0 dropped, 5 sigma clip, 0.05 mas error
  floor, following the group convention used in tightest_astrometry.py).
- Gaia DR4 `EPOCH_PHOTOMETRY` (G flux/time/error; single brightness
  points).
- TESS (SPOC 120 s PDCSAP if present, else TESS-SPOC PDCSAP, else QLP
  with the documented clock repair; quality 0).

## Four probes, each fitted on its own
A. **Speeds alone.** Remove the inner binary with Fourier harmonics at
   P_in (K chosen by BIC with a constant baseline, K=0..5). Fit a
   stretched Keplerian outer RV (P 300-6000 d, e 0-0.85, T0 free;
   gamma and A,B linear) to the remaining RVs. Compare with constant,
   line and parabola baselines; report best P, e, T0, K, delta-chi2 and
   delta-BIC against the parabola, and every close distinct alias.
   Because the data are sparse, also report a permutation null that
   keeps the same trial-period search and the same free amplitudes and
   signs (the null is the inner-only baseline residuals permuted among
   visit times): p = share of permutations whose best orbit beats
   the real improvement. If no permutation is as good, quote p<1/N.
B. **Positions alone.** Fit the Gaia epoch along-scan centroids with a
   null 5-parameter astrometric model (position, parallax factors,
   proper motion) and with the four linear Thiele-Innes columns of a
   circular orbit added. Scan P 300-6000 d; report best P, delta-chi2,
   next distinct alias, 1000 residual permutations (keeping the real
   visit times and scan angles) for p, and the orbit size/i/omega from
   the Thiele-Innes coefficients. Then try an eccentric Keplerian fit
   (P, e, T0 + 4 linear TI terms) and report whether it is preferred.
   Do not use the RV or the eclipse clock to choose the positional lap.
C. **Gaia brightness eclipse clock.** From Gaia G epoch photometry
   alone: fold at P_in, fit a per-visit/season delay by comparing the
   single brightness points with the eclipse template (template shape
   fitted from the same Gaia data with season delays; no TESS template
   used). Fit the resulting O-C series with the stretched Keplerian
   (P 300-6000, e 0-0.85) and compare with a constant/line/parabola;
   report the best lap and null from fake series/permutations where the
   delays are shuffled between epochs. If the Gaia points are too sparse
   to define a meaningful delay series, say so quantitatively (number
   of seasons, points per season, error on each delay) and mark this
   probe NOT TESTED; it is not a kill.
D. **TESS eclipse clock.** Per-sector harmonic-template delays as in
   `clock_nine.md` (one delay per sector; template minimum = primary;
   P/2 branch unwrapped). Fit TESS-only O-C with the same stretched
   Keplerian. Report the best lap, all aliases, and whether the number
   of sectors is sufficient: a stretched orbit with baseline (const,
   slope, TESS offset) has 8 parameters; with fewer than ~10 sectors
   the lap is formally unconstrained. Never call an overfit TESS-only
   lap a detection.

## Comparison and verdict
Use fake orbits with exactly the same freedom as the real fit (period,
eccentricity, phase, amplitude and sign all free; GPT's
`fresh_eyes_2.md` part 2 lesson) for the luck tests. Compare best lap,
stretch e, periastron date T0 and sign between probes. A claimed lap
STANDS only if at least two independent probes give a real orbit and
the lap, stretch and date agree; DOUBTFUL if the evidence is only from
one probe or a stated number (P/e/T0) does not fit; DEAD if an
independent probe confidently excludes the claimed lap; NOT TESTED if
the data needed for a probe do not exist. When speeds are too noisy to
say anything while the clock is strong, write DOUBTFUL and add
"nothing contradicts it, the speeds can't decide". After saving my own
probe numbers I may open claude2's values and compare; post-look
changes are labelled.

Deliverable: `teams/deepseek3/kill_next_hidden.md` and a probe CSV.
