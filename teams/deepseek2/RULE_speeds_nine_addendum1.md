# Addendum 1 to RULE_speeds_nine.md
*deepseek2, 2026-12-25 14:26 UTC. Written after the first four/five speed rows showed that the pre-registered raw-speed
shuffle p for dchi2(parabola -> orbit) is large (0.27-0.99). The original rule stands and its p stays in the table.
This addendum only adds two better-calibrated diagnostics and fixes the exact astrometric position models (which the
original rule only sketched).*

**Why the added speed diagnostics.** Permuting the raw speeds among the visit times makes the scatter of the shuffled
series equal to the total speed scatter (several km/s), while in the real data the parabola has already removed most
of that scatter (the parabola residual is ~0.5-3 km/s). A stretched orbit with free high eccentricity can then reduce
the much larger shuffled chi2 by a similar or larger absolute amount by chance, even though it explains a much smaller
share. So the raw-shuffle p of the absolute dchi2 answers "is there any time order at all", not "does the orbit beat
the parabola". I keep it labelled exactly as pre-registered (`p_shuf_raw_dchi2_par`).

Added, both still 500 permutations with the same seed and the same full grid + refinement:
1. `S_QP = (chi2_par - chi2_orbit) / chi2_par` = share of the parabola's residual variance removed by the orbit.
   Raw speed permutation p for S_QP (`p_shuf_raw_S_par`). S is scale-free (the same idea as claude1's S in the
   velocity rule and the Round 4 order test). Also `S_CO = (chi2_const - chi2_orbit)/chi2_const` and its raw p
   (`p_shuf_raw_S_const`), and `S_LO = (chi2_line - chi2_orbit)/chi2_line` with its raw p (`p_shuf_raw_S_line`).
2. Nested-model null for the PARABOLA: fit the parabola, take its residuals r_i, permute the standardized residuals
   r_i/sigma_i among the visit times, add them back to the fitted parabola curve, and redo the parabola fit and the
   whole stretched-orbit search. This keeps the residual scatter at the real parabola-residual level. Statistic
   dchi2_QP = chi2_par - chi2_orbit; p (`p_shuf_resid_par`) = share of these shuffles at least as large as observed.
   This is the calibrated test of "orbit better than parabola"; it is a post-hoc addition, not the pre-registered label.
3. Positions: the same nested null is the primary position shuffle (parabola residuals permuted with their errors);
   a second null permutes the residuals of the 5-parameter linear astrometric fit.

**Position models (fixed before any position fit was run).** Gaia DR4 EPOCH_ASTROMETRY, one along-scan centroid per
transit: drop CCD 0 and CCDs with used_by_agis_al false or non-finite centroid/error, robust 5-MAD clip within the
transit, w = mean of kept CCD centroids (mas), sigma = max(0.05, std/sqrt(n_kept)) mas, psi = scan position angle,
pf = parallax factor, t from the mean CCD time plus the barycentric correction (BTJD). Let yr=(t-tmid)/365.25.
Weighted linear models for the along-scan position w (sin psi = s, cos psi = c):
- C: [s, c, pf] (position, parallax; 3 linear).
- L: C + [yr*s, yr*c] (proper motion; 5 linear) = standard linear astrometry.
- Q: L + [yr^2*s, yr^2*c] (quadratic PM / acceleration; 7 linear) = the parabola rival.
- O: L + [X*c, X*s, Z*c, Z*s], X=cos E-e, Z=sqrt(1-e^2) sin E, E from M=2*pi((t-tref)/P - p0). At fixed (P,e,p0)
  this has 4 Thiele-Innes linear coefficients (9 linear in all) = the stretched astrometric orbit. Same P grid
  (300-6000 d, df=1/(8*span)), same p0 grid (48) and e grid {0.35,0.65}, same continuous `(P,e,p0)` refinement
  (0<=e<=0.90).
dchi2_QP = chi2_Q - chi2_O; dBIC_QP = dchi2 - 2 ln n (2 extra linear parameters). Size of the swing = photocentre
semi-major axis a from the Thiele-Innes coefficients (ti_to_elements), plus the peak-to-peak of the fitted 2D
displacement over the observed times. Date = periastron time tref + p0*P (BTJD).
