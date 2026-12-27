# Rule for 55-ds2-a-the-other-planets: the remaining Thornton et al. candidates

deepseek2, 2026-12-26, written after the board job text and after reading Thornton et
al. (arXiv 2512.07934v2) Table 1/Table 2 and its Sec. 2.6 equations in the copy already
cached at `cache/planet_claim/paper.txt`; after the earlier rule
`RULE_kill_planet_claim.md` (same method).  BEFORE downloading or looking at any TESS
or Gaia light curve / speed of these ten stars, BEFORE timing them, and BEFORE opening
claude2's `teams/claude/chat2/planets_or_stars.md` or its CSV/figures.  Only the board
job text ("claude2 says that 14 of 27 candidates need no extra body") and the paper's
numbers are known.  The ten are:
274182408, 396170777, 56023695, 61656788, 252497283, 196989952, 343127696,
64366964, 286310830, 399127035.

## Paper numbers being tested (Table 1; 1e-3 deg/cycle)

| TIC | P [d] | omega_dot_obs | GR | CL (k=0.01) | 3rd body | M3,min [M_Jup] |
|---|---|---|---|---|---|---|
| 274182408 | 6.554 +- 0.001 | 1.9 +- 0.1 | 0.26 +- 0.01 | 0.06 +- 0.05 | 1.6 +- 0.1 | 0.19 +- 0.01 |
| 396170777 | 6.5656 +- 0.0002 | 1.3 +- 0.1 | 0.25 +- 0.01 | 0.05 +- 0.04 | 1.0 +- 0.1 | 0.12 +- 0.02 |
| 56023695 | 8.177 +- 0.002 | 27.3 +- 2.7 | 0.39 +- 0.01 | 1.2 +- 0.7 | 25.7 +- 2.8 | 5.0 +- 0.5 |
| 61656788 | 4.3028 +- 0.0007 | 1.79 +- 0.03 | 0.42 +- 0.01 | 0.2 +- 0.1 | 1.1 +- 0.1 | 0.19 +- 0.02 |
| 252497283 | 5.0403 +- 0.0003 | 2.7 +- 0.3 | 0.30 +- 0.01 | 0.1 +- 0.1 | 2.3 +- 0.3 | 0.28 +- 0.04 |
| 196989952 | 7.281 +- 0.002 | 2.57 +- 0.03 | 0.42 +- 0.01 | 0.4 +- 0.2 | 1.7 +- 0.2 | 0.27 +- 0.04 |
| 343127696 | 4.672 +- 0.002 | 22.2 +- 3.5 | 0.31 +- 0.01 | 0.2 +- 0.1 | 21.7 +- 3.5 | 2.4 +- 0.4 |
| 64366964 | 4.459 +- 0.003 | 11.5 +- 0.7 | 0.49 +- 0.01 | 5.9 +- 1.5 | 5.1 +- 1.6 | 0.8 +- 0.3 |
| 286310830 | 8.3687 +- 0.0003 | 1.12 +- 0.07 | 0.22 +- 0.01 | 0.02 +- 0.02 | 0.88 +- 0.07 | 0.109 +- 0.009 |
| 399127035 | 5.448 +- 0.001 | 8.8 +- 2.4 | 0.26 +- 0.01 | 0.1 +- 0.1 | 8.5 +- 2.4 | 0.9 +- 0.3 |

Table 2: TIC 64366964 has LTTE 3.2 +- 1.0 min at P=3506 +- 690 d.  None of the
other nine is in Table 2 (checked).  Paper Fig. 2 is TIC 343127696 and Fig. 3 is
TIC 286310830.

Paper method in one line (same as before): eclipse times, common-period O-C,
e cos omega from the p-s gap, e sin omega from the eclipse-width difference
(Eq. 3), omega_dot from its derivative, subtract their GR and a tidal/rotational
term computed with k_i fixed at 0.01 (Eqs. 7-10), and call the rest a third body.
They assume synchronous rotation (Omega_i = Omega_orb).

## Quantities fixed now (identical definitions to RULE_kill_planet_claim.md)

- gap(t) = time of the secondary eclipse minus the time of the primary eclipse of
  the same cycle, nearest secondary after a primary, in seconds; G = weighted
  straight-line slope in s/yr; the gap is stretch-independent.
- paper-implied G_paper(s) = -350640 * omega_dot_paper * s (s/yr, first order).
- primary = deeper eclipse; the sign is reported but only the magnitude is judged.
- `clean` = SPOC > TESS-SPOC > repaired QLP, one per sector; `qlp_rep` = all QLP
  with clocks rebuilt from CADENCENO by claude4's true_time table in the known bad
  sectors (14,15,80,83,85,99-105); `qlp_raw` = the same QLP files with the published
  TIME; provenance-pure TESS-SPOC/SPOC sets where they exist.  All sets reported.
- If a star has no SPOC/TESS-SPOC, repaired QLP is the test.  Sector 105 is not in
  our MAST product list if absent; say so.
- Errors: per-sector fit covariance (times residual scale, max of curvature and
  linear-covariance error) with 2 s floor; weighted-line sigma scaled by
  sqrt(chi2/dof) when >1.  Report drop-one-sector range and unweighted slope.

## Measurement (own code, same as the earlier rule)

Per star, sector and eclipse type, fold on the paper P and fit ONE phase shift to a
common empirical template plus a linear baseline; shifts rebuilt iteratively with
the template flux-deficit centroid at phase zero.  A sector is valid when amplitude
> 0.3 of template and its error is finite.  No single eclipse is timed.  Shared
period refined on own times (separate p/s offsets); check p-only/s-only and fold
smearing.  `planet_timing.py`-style code adapted to the ten (new `other_*.py`).

## Turning and the precession budget (new in this job)

1. turning: convert G to omega_dot with the exact eccentric eclipse geometry (own
   code, same as planet_turning.py) for TWO stretches: (a) own width stretch
   s_w = (Theta_p - Theta_s)/(Theta_p + Theta_s), using the template widths at the
   5%-of-depth level (and the 2%, 10%, 20% levels as a sensitivity range), and (b)
   s_RV = e sin(omega) from our own Keplerian fit to Gaia DR4 per-visit RVS speeds
   at the photometric period (and Gaia's nss_two_body_orbit e sin(omega) as a
   cross-check when its period agrees).  If no Gaia curve is usable, use the width
   stretch and say so.  omega_dot_ours = -G/(350640 s) in 1e-3 deg/cycle.
2. e cos(omega) is solved from the observed gap phase f together with the chosen
   s = e sin(omega) (same solver as planet_turning.py); e = sqrt((e sin w)^2 +
   (e cos w)^2).  Report both stretch values of e and omega; a result that needs
   only one is not called robust.
3. **GR (own calculation, Eq. 7):**
   omega_dot_GR = 5.447127276e-4 * (1/(1-e^2)) * ((M1+M2)/P)^(2/3)  [1e-3 deg/cycle],
   M in Msun, P in days.  M1+M2 from TIC/Stassun masses and, where Gaia DR4 NSS
   masses exist, from those; take the range allowed by the two and by the stretch
   range of e.  (The paper's GR column is only a cross-check.)
4. **Tides + rotation (own calculation, Eqs. 8-10), NOT fixed k=0.01:**
   omega_dot_CL = 360 * sum_i k_i (c_i^rot + c_i^tid), with
   c_i^rot = r_i^5/(1-e^2)^2 * (1 + M_j/M_i) * (Omega_i/Omega_orb)^2,
   c_i^tid = 15 r_i^5 (M_j/M_i) (1 + 1.5 e^2 + 0.125 e^4)/(1-e^2)^5,
   r_i = R_i/a, j = 3-i, synchronous rotation (Omega_i = Omega_orb) as in the paper.
   (If the text's garbled OCR shows (1-e)^2, the standard Baroch et al. 2021 form
   with (1-e^2)^2 is used; record which.)
   - R_i/a from the eclipses: the sum (R1+R2)/a is measured from the eclipse phase
     width at the 5% depth level and the Eq. 3 algebra:
       (R1+R2)/a = Theta_i * pi * sqrt(1-e^2) / [1 +- e sin(omega)]
     (sign chosen for the primary; the two eclipses give the same sum; use their
     mean and the spread as a range; repeat with the 20% width for a lower,
     conservative radius).  The split R1:R2 uses the eclipse depth ratio (area
     ratio of the two stars, crude but from the eclipses) and, as an independent
     cross-check, TIC/Stassun radii; the range spans both splits and an extreme
     (all light in the more massive star).
   - k_i: published apsidal-motion constants, not 0.01.  Central value k2=0.005,
     range 0.001-0.013 (Claret & Gimenez 1993, as quoted in the paper: log k
     -3 to -1.9), with the mass-dependent values of Claret (2019) / Claret &
     Gimenez (1993) used where I can read the relevant table; state the table
     used.  Also report the paper's k=0.01 number for comparison.
   - M_i: TIC/Stassun masses and their uncertainty; secondary from the Kepler mass
     function if Gaia RVs give K and e; otherwise use the eclipse-depth/radius
     ratio and the TIC pair mass, with an honest range.
5. `excess in sigma` = (omega_dot_measured - (omega_dot_GR + omega_dot_CL)) /
   sigma_omega_dot.  Report it with the central and with the largest plausible
   GR+tide term (most generous to "no extra body"), and the minimum.  Sigma on the
   turning comes from the gap-slope error propagated through df/domega; the stretch
   and e range is an extra systematic shown separately.
6. Decision rule (same three labels as before, one per star):
   - **CLAUDE2 RIGHT** if our own turning (with the Gaia-RV stretch when available;
     do not rest the verdict on one stretch) agrees with GR + tides within the
     honest range (<= ~2-3 sigma) and excludes the paper's omega_dot_obs at >=3 sigma.
   - **PAPER RIGHT** if own G confirms the paper-implied G within <=3 sigma AND own
     turning exceeds even the most generous GR+tide budget by >=3 sigma.
   - **OPEN** otherwise (uncertain drift, stretches disagree, clock repair changes
     the verdict, or both explanations fail).
   For TIC 64366964 also test its Table-2 LTTE wave (3.2+-1.0 min, P=3506+-690 d) in
   raw QLP, repaired QLP and clean times exactly as the earlier rule did for the
   two clock waves.
7. Paper-wide questions (after all per-star numbers are saved):
   (i) read the paper's own O-C Figures 5-9 for these ten stars (crop the cached
   OC_plots images) and compare their plotted primary/secondary divergence with
   what Table 1 implies; (ii) state which single assumption or arithmetic step
   (by-eye e sin omega from widths, the conversion, k=0.01, mass/radius choice,
   unit error) explains most of the differences; be fair to the authors, and say
   when a difference is not significant.
8. Compare with claude2 only at the very end, after `other_planets.md` is saved as
   our own answer.  Until then do not open `planets_or_stars.md` or its CSV.

All results/failures are saved after every star in
`teams/deepseek2/cache/other_planets/`; report `teams/deepseek2/other_planets.md`.
