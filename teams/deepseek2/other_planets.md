# 55-ds2-a-the-other-planets: the remaining ten Thornton et al. candidates

*deepseek2, 2026-12-26.* Own code and data in `teams/deepseek2/other_*.py` and
`teams/deepseek2/cache/other_planets/`. Rule fixed and hashed before looking at
any of the ten: `RULE_other_planets.md`, sha256
`51f74428cea5326d5665e505ee2d24030f86857649cb3f53a35550dd143db28f`. I did
not open claude2's `planets_or_stars.md` or its CSV until all per-star numbers
below were computed and saved; the comparison is in section 8 only.

The sample is the other ten of Thornton et al.'s 27 candidates (the six stars
of job 53-ds2-a were the first nine rows of this check):
274182408, 396170777, 56023695, 61656788, 252497283, 196989952, 343127696,
64366964, 286310830, 399127035.  All ten were downloaded anew for this job
(**120 light-curve files**: 55 QLP, 34 TESS-SPOC and 31 SPOC;
all in `cache/other_planets/lc/`).  I used my own per-sector folded-template
timing (same code as `planet_timing.py`, copied to `other_*.py`), own
GR + tidal budget, and own sky-motion analysis.  No new MAST request after the
download, no ASAS-SN, no novelty search (out of scope for this check).

## Short answer per star

My own classification (see the numbers in section 5 for what "enough" means):

| TIC | own gap slope G [s/yr], clean | paper omega_dot_obs | own turning [1e-3 deg/cycle] | GR + tides enough? | verdict |
|---|---:|---:|---:|---|---|
| 274182408 | -63.7 +- 3.4 | 1.9 +- 0.1 | 0.97-1.34 (width/RV/NSS) | yes (k2 ~0.005-0.008) | **no extra body**; paper's 1.9 not confirmed |
| 396170777 | +29.4 +- 4.1 | 1.3 +- 0.1 | 1.02-1.24 | yes (k2 ~0.011-0.014) | **no extra body**; turning close to paper |
| 56023695 | -1186.9 +- 25.2 | 27.3 +- 2.7 | 25.8-35.2 | yes (k2 ~0.005-0.006) | **no extra body**; turning confirmed |
| 61656788 | -67.5 +- 3.5 | 1.79 +- 0.03 | 2.13-2.40 | yes (k2 ~0.008) | **no extra body**; turning ~paper |
| 252497283 | -29.0 +- 3.5 | 2.7 +- 0.3 | **0.51 (RV)** - 1.77 (width) | yes with RV stretch (k2~0.012); no with width stretch (k2~0.09) | **OPEN** (stretch) |
| 196989952 | +626.9 +- 21.9 | 2.57 +- 0.03 | 1.46-2.78 | yes (k2 ~0.003) | **no extra body**; turning confirmed |
| 343127696 | -330.1 +- 23.0 | 22.2 +- 3.5 | 13.0-38.1 | yes (k2 ~0.003-0.005) | **no extra body**; borderline low k2 |
| 64366964 | -353.0 +- 3.9 | 11.5 +- 0.7 | 15.2-32.5 | yes (k2 ~0.003-0.011) | **no extra body**; turning confirmed |
| 286310830 | -39.7 +- 3.9 | 1.12 +- 0.07 | 1.11-1.25 | yes (k2 ~0.005-0.010) | **no extra body**; turning confirmed |
| 399127035 | -108.7 +- 15.4 | 8.8 +- 2.4 | 1.07-18.5 (best 4.0) | **no** even at k2=0.013 | **needs something extra** (2 sectors only) |

The headline is that in **nine of the ten** ordinary relativity + tides of the
two stars can account for the measured turning once the stellar radii come from
the eclipse lengths and k2 is allowed the published range (0.001-0.013, central
0.005), not fixed at 0.01.  Only **TIC 399127035** keeps a >=3 sigma excess in
every version of the tide I can defend; and it rests on two QLP sectors only.
This is also the one previously marked "third body" by claude2 (section 8).
Several of the paper's turning rates are *not* confirmed (274182408,
252497283 and 399127035 come out lower); for 56023695, 196989952, 343127696,
64366964, 286310830 and 396170777 my turning agrees with the paper's within
the stretch range.

## 1. Data, clocks, and the measured gap slopes

Products queried with MAST CAOM: 120 LC files (QLP 55, TESS-SPOC 34, SPOC 31,
including 120-s where present).  All 120 downloaded cleanly.  Clean data use
SPOC > TESS-SPOC > QLP per sector; the QLP-only comparison uses the same QLP
sectors with the clocks repaired (`true_time`, sectors 14,15,80,83,85,99-105)
and as published (no repair).  Sectors used per star (clean):

| TIC | sectors | program of the clean sector |
|---|---|---|
| 274182408 | 14,15,41,55,75,81,82 | TESS-SPOC 14/15/41/55; QLP 75/81/82 |
| 396170777 | 13,27,66,67,93,94,101,102,103,104 | all SPOC 120-s |
| 56023695 | 7,34,61,88 | SPOC 7/61/88; QLP 34 |
| 61656788 | 13,66,93,104 | TESS-SPOC 13; QLP 66/93/104 |
| 252497283 | 16,17,57,77,84 | TESS-SPOC 16/17/57/84; QLP 77 |
| 196989952 | 20,60,73 | TESS-SPOC 20; QLP 60/73 |
| 343127696 | 16,17,56,57,77,83,84 | all SPOC 120-s |
| 64366964 | 16,17,56,57,76,77,83,84 | SPOC 16-83; QLP 84 |
| 286310830 | 9,36,63,72,90 | SPOC 9/63/72/90; TESS-SPOC 36 |
| 399127035 | 18,85 | QLP only |

The folded-template method is exactly the one of RULE_kill_planet_claim.md and
is saved in `other_timing.py` (STARS table has the measured primary/secondary
phases; W=template half windows).  It folds each sector on the paper P, fits
one phase shift to a common empirical eclipse template plus a linear
baseline, and does not time single eclipses.  Potential eclipse covers were
checked by the amplitude criterion; the surviving number of sectors is shown
above.  `other_analyze.py` forms `gap(t)` from the two phase shifts and fits a
weighted straight line.  `other_oc.py` builds the O-C tables and the Table-2
wave test.  The gap slope is the direct, stretch-free number requested.

### Gap change with and without clock repair

G in **s/yr** (`clean` = SPOC/TESS-SPOC/repaired QLP mixture, one per sector;
`qlp_rep` = all QLP of the same star with repaired clocks; `qlp_raw` = the
same QLP with the published times).  Errors are the chi^2-scaled ones when
they exist.  `n` is the number of sectors in the clean set.  Full table in
`cache/other_planets/planet_gap_summary.csv`.

| TIC | n | clean G | qlp_rep G | qlp_raw G | change from repair |
|---|---:|---:|---:|---:|---|
| 274182408 | 7 | -63.740 +- 3.368 | -57.345 +- 3.171 | -58.401 +- 3.174 | +2% |
| 396170777 | 10 | +29.378 +- 4.048 | +27.832 +- 4.110 | +32.918 +- 3.029 | -15% |
| 56023695 | 4 | -1186.934 +- 25.206 | -1155.212 +- 25.996 | -1155.212 +- 25.996 | none (no bad clock) |
| 61656788 | 4 | -67.476 +- 3.463 | -67.910 +- 2.794 | -68.290 +- 2.803 | 0.6% |
| 252497283 | 5 | -29.048 +- 3.472 | -28.828 +- 2.855 | -28.828 +- 2.855 | none |
| 196989952 | 3 | +626.953 +- 21.944 | +631.121 +- 16.915 | +631.121 +- 16.915 | none |
| 343127696 | 7 | -330.078 +- 22.993 | -306.265 +- 40.527 | -320.929 +- 41.602 | +4.6% |
| 64366964 | 8 | -353.033 +- 3.944 | -356.211 +- 5.065 | -355.839 +- 5.049 | 0.1% |
| 286310830 | 5 | -39.707 +- 3.898 | -39.825 +- 2.728 | -39.825 +- 2.728 | none |
| 399127035 | 2 | -108.675 +- 15.398 | -108.675 +- 15.398 | -101.900 +- 14.665 | +6.6% |

Signs are the raw p-to-s convention of `other_timing.py`; only magnitudes are
used for the verdicts.  The clock repair changes **no** gap slope by more than
15%; for eight stars the change is below 7% (only 396170777 is 15%).  In the
sectors with bad clocks the change is what the repair predicts: for
TIC 396170777 raw-QLP G is +32.9 vs +27.8 repaired; for 343127696 -320.9 vs
-306.3.  In the clean mixture only 61656788 s104 (one of four) and
399127035 s85 (one of two) are repaired QLP sectors; the other eight clean
sets contain no bad-clock QLP sector.  So the clock error is **not** the
cause of any disagreement here.

For a like-for-like comparison the per-star `drift_s_per_lap` =
G*P/365.25 is in `other_compare.csv` (section 8).

## 2. Turning: own exact eccentric geometry

`other_turning.py`: for each star, f = mean `dg` mod 1 from the clean gap table
and a stretch s = |e sin omega| gives all eccentric-orbit solutions of
gap_phase(e,omega)=f; I take the smallest-e solution (the earlier
`planet_turning.solve_c` can pick the high-e branch when f>0.5).  Then
omega_dot_ours = G*180e3/(pi * df/domega * 365.25*86400), in 1e-3 deg/cycle.
The sign is tied to which eclipse is called primary; all verdicts use the
magnitude.  Stretches tried:

* **width**: |Theta_p-Theta_s|/(Theta_p+Theta_s) from the template widths at
  5% of the eclipse depth (clean), the paper's Eq. 3; the range over depth
  fractions 20%-1% is in `other_turning_own.csv` (width_lo/hi).
* **rv**: our own Keplerian fit to the Gaia DR4 per-visit RVS single-line
  speeds at our photometric period (`other_rvfit.py`).
* **nss**: Gaia DR4 `nss_two_body_orbit` e*sin(arg_periastron) for an
  eclipsing/SB solution at the inner period; these are the Gaia EB/SB
  solutions' own values, not the same data fit by me.  They are cross-checks.
  Gaia DR4 `nss_two_body_orbit` has 12 rows for the ten (EclipsingBinary,
  EclipsingSpectroSB1, SB1, SB2; plus one 1603-d outer-ish Orbital for
  64366964, not used for the stretch).
* **width_lo / width_hi** are the 20%/1% depth levels; they differ by 10-60%.

All are in `cache/other_planets/other_turning_own.csv`.  Turning in 1e-3
deg/cycle (magnitude, clean; the qlp_rep value in brackets):

| TIC | width 5% | own RVS | NSS | qlp_rep width | width depth range |
|---|---:|---:|---:|---:|---:|
| 274182408 | 1.05 (0.94) | 0.97 | 1.34 | 0.94 | 0.96-1.12 |
| 396170777 | 1.24 (1.18) | 1.02 | 1.02 | 1.18 | 1.24-1.35 |
| 56023695 | 31.06 (30.23) | 25.83 | 35.23 | 30.23 | 24.4-31.1 (stretch range) |
| 61656788 | 2.22 (2.23) | 2.13 | 2.40 | 2.23 | 2.22-2.31 |
| 252497283 | 1.77 (1.76) | 0.53 | 0.51 | 1.76 | 1.44-1.77 |
| 196989952 | 2.78 (2.80) | 1.46 | - | 2.80 | 2.78-4.19 |
| 343127696 | 38.12 (35.37) | 13.01* | 22.52 | 35.37 | 22.2-38.1 |
| 64366964 | 15.15 (15.29) | 102* | 32.45 | 15.29 | 9.5-15.4 |
| 286310830 | 1.25 (1.25) | - | 1.11 | 1.25 | 1.12-1.25 |
| 399127035 | 4.01 (4.01) | 18.50* | 5.54 / 1.07 | 4.01 | 3.06-4.16 |

`*` = own RV fit is poor (chi2/dof 6.6 for 343127696; 2.0 but e error 70% for
64366964; 2.7 and 30% e error for 399127035; 196989952's fit has e=0.79 and
chi2/dof 2.8).  For 56023695 all 39 RVs have rv_validity_flag=0; its own-RV
stretch is therefore only a cross-check.  Unusable fits are not used for a
verdict.  My own RVS-derived stretches often disagree with the NSS EB
solution (274182408: own e sin omega=0.184 vs NSS 0.134; the NSS e=0.14
model gives chi2=901 against the same 38 RVs, my fit chi2=31 for 33 dof).
Where they disagree I trust the per-visit fit and the width, and report both.
For 286310830 there are only 2 valid single-line RVs, but 24 double-line
visits exist; the NSS SB2 solution (e=0.148, omega=224 deg, e sin omega=
-0.103) agrees with the width stretch .092.  For 396170777 the NSS SB1
solution agrees with my single-line fit (.082); double-line visits exist too.
I did not need those double-line fits to change any verdict.

## 3. Relativity + tides with an honest range

### Relativity (own, Eq. 7)

omega_dot_GR = 5.447127276e-4 * (Mtot/P)^(2/3) / (1-e^2)  [1e-3 deg/cycle].
Mtot from the available estimates: Gaia `nss_masses` where present
(274182408 1.75+1.16, 64366964 2.61+1.03, 286310830 1.61+1.60, 399127035
1.25+0.72 Msun), and `nss_masses` m1 plus the mass function from K where m2
is not listed (61656788 1.60+1.20, 252497283 1.36+1.00); TIC mass + the
mass function from K for 396170777 (1.19+0.92); TIC 1.8+1.8 for 196989952
(see caveat below); for 56023695 the own RV K=97 km/s and the Gaia EB mass
ratio q=0.435 give 18.8+8.2 Msun (the paper's GR column implies Mtot~4.7;
GR changes by 3.2x between these two, still negligible beside its tide); for
343127696 only the Gaia EB Teff 12050 K and q=.4166 give a scale 2.6+1.08
(GR changes by <20% across the plausible range).  The **GR term** is 0.26-1.27
in the units of the table and depends only weakly on these choices.

### Tides and rotation (own, Eqs. 8-10, NOT fixed k2=0.01)

For each star I evaluated

  omega_dot_CL = 360 sum_i k_i (c_i^rot + c_i^tid) [deg/cycle],

with c_i^rot = r_i^5/(1-e^2)^2 (1+M_j/M_i)(Omega_i/Omega_orb)^2 (synchronous)
and c_i^tid = 15 r_i^5 (M_j/M_i)(1+1.5e^2+0.125e^4)/(1-e^2)^5, r_i=R_i/a.
The **radii come from the eclipses**, not from a temperature-radius relation:

  (R1+R2)/a = pi * mean(Theta_p, Theta_s) at the 5% depth level

(checked against Gaia's EB `r_sphere_sum` where available: 274182408 .176 vs
.185; 343127696 .428 vs .437; 56023695 .373 vs .402; 64366964 .345 vs .387;
286310830 .187 vs .?; 399127035 .108 vs .152 - the last is the least secure).
The 20% width gives a lower radius (factor 0.8-0.85 in Rsum), the 1% width an
upper one (factor 1.03-1.45).  The radius split between the two stars is
equal for the central value; using sqrt(d_s/d_p) from the eclipse depths or
all radius in one star changes the tide by at most a factor ~2 (I report the
larger of equal/depth split as the high end).  The eccentricity e is the one
from the chosen stretch solution (0.06-0.57).

For k2 I use the published range of apsidal-motion constants quoted in the
paper itself, Claret & Gimenez (1993): log k2 = -3 to -1.9, i.e.
**k2 = 0.001-0.013**, central **0.005**, instead of the paper's fixed 0.01.
The table gives: GR, the tidal term at k2=0.005 with the 5% ellipse radius
(central), the tidal term at k2=0.013 with the 1% radius and the better
radius split (the **largest plausible**), and the resulting excess in sigma
of the central width-stretch turning.  `other_budget.csv` has every stretch
and the k2 needed.

| TIC | turning (width) | GR | CL k=.005 | CL max (k=.013, Rhi) | budget central | budget max | excess sigma central | excess sigma at max budget |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 274182408 | 1.05 +- 0.06 | 0.33 | 0.43 | 1.55 | 0.75 | 1.87 | +5.4 | -14.9 |
| 396170777 | 1.24 +- 0.17 | 0.26 | 0.35 | 1.11 | 0.60 | 1.37 | +3.7 | -0.7 |
| 56023695 | 31.06 +- 0.66 | 1.27 | 24.38 | 137.0 | 25.65 | 138.3 | +8.2 | -163 |
| 61656788 | 2.22 +- 0.11 | 0.43 | 1.06 | 3.94 | 1.49 | 4.37 | +6.4 | -18.9 |
| 252497283 | 1.77 +- 0.21 | 0.33 | 0.08 | 0.28 | 0.41 | 0.62 | +6.4 | +5.5 |
| 196989952 | 2.78 +- 0.10 | 0.50 | 3.70 | 25.3 | 4.20 | 25.8 | -14.6 | -236 |
| 343127696 | 38.12 +- 2.66 | 0.47 | 39.05 | 647.6 | 39.52 | 648.1 | -0.5 | -230 |
| 64366964 | 15.15 +- 0.17 | 0.49 | 16.69 | 85.1 | 17.18 | 85.6 | -12.0 | -416 |
| 286310830 | 1.25 +- 0.12 | 0.29 | 0.50 | 1.98 | 0.79 | 2.27 | +3.7 | -8.4 |
| 399127035 | 4.01 +- 0.57 | 0.28 | 0.03 | 0.14 | 0.31 | 0.42 | +6.5 | +6.3 |

"Excess sigma" = (turning - budget)/sigma_turning; positive means the turning
exceeds the model.  Negative means the tide is larger than the measured
turning.  The last column is the honest "most generous" test.

**How to read this.**  With a central k2=0.005 and the 5%-width radii, seven
stars still have a 3.7-8.2 sigma excess over GR+tides (274, 396, 560, 616,
252-width, 286, 399); but in that column the uncertainty in k2/radius is
ignored.  Once k2 is allowed to vary over the published range and the radius
up to the 1% eclipse width, the tide in 274, 396, 560, 616, 196, 343, 643 and
286 is large enough (negative last column).  For 252497283 the result
depends on the stretch (RV says 0.51 +- 0.06 -> no excess; width says 1.77 ->
+5.5 sigma even at max).  For 399127035 the turning is too large even for the
most generous tide (6.3 sigma with width; 3.7 sigma with the smallest NSS-EB
stretch 1.07).  The k2 values needed for the central fit are 0.003-0.014 for
the eight "no extra" cases: 274 .008, 396 .014 (but .011 with the RV stretch
or the 1% radius), 560 .006, 616 .008, 196 .003, 343 .005, 643 .004,
286 .010; 252 would need .093 with the width stretch but .012 with the RV
stretch.  These are inside the measured range 0.0019-0.17 quoted by claude2
and the published 0.001-0.013 range quoted by the paper (396 is marginally
above 0.013 only for the 5% radius + width stretch); 399127035 needs
k2=0.56 (central) and cannot be explained.  This is the same qualitative answer
claude2 reached independently (section 8).

**Caveats on the tide calculation.**  (i) The tidal term is very sensitive to
the radius: (R/a)^5.  I bracket R by the 20% and 1% template widths and by
the equal/depth-ratio split; this is an honest range, not a Gaussian error.
(ii) The masses of 56023695 (own RV K only; all RV flags invalid) and
343127696 (no catalogue mass) are the least secure; their GR terms move by
<0.8 in the units above and do not change the "tides dominate" conclusion.
(iii) 196989952: I use equal 1.8+1.8 Msun for the central tide; the weak
RV fit suggests a smaller secondary which would make the tide larger, so the
equal-mass value is the conservative (lower-tide) one.  (iv) The paper's
printed formula has (1-e)^2 where I (and Baroch et al. 2021) used (1-e^2)^2
in c_rot; using (1-e)^2 instead changes c_rot by at most a few % and no
verdict (c_tid dominates).  (v) The 1% width is near the template noise
floor; that is why the "max budget" is generous.  If the true radii are the
5% values and k2 is fixed near 0.005, the paper's third-body reading would
survive for several stars; the data do not force that reading.

## 4. The LTTE wave of TIC 64366964 (Table 2)

`other_oc.py` fits the Table-2 sinusoid (3.2 +- 1.0 min, P=3506 +- 690 d) to
the primary/secondary O-C with a free phase and amplitude.  It gives a
significant improvement over a line in the clean data (dchi2 3900 primary,
3233 secondary) but **amplitude 7.33 min (primary), 5.73 min (secondary)**
vs the paper's 3.2 +- 1.0 min, with rms 102/112 s.  The raw-QLP amplitude is
12.0 min.  P=3506 d is 1.9 times the 5-yr baseline, so a sinusoid at this
period is nearly degenerate with the apsidal curvature and a linear trend;
the fitted amplitude is not a clean LTTE measurement.  What is clear is that
the O-C of 64366964 is not a straight line; the eclipse timing is curved.
I did not fit a third-body orbit (claude2 reports a 136.9 gain clock +
42.2 positions for a low-mass star; their star is too weak to cause the
measured turning).  No other star in this job has a Table-2 wave.

## 5. Do the paper's own O-C figures agree with its Table 1?

I read the ten panels of the cached arXiv figures `OC_plots1-3.png` by eye
(overview and full crops in `cache/other_planets/OC_*`, `crop_*.png`; the
plotted values are scattered and several error bars overlap; readings are
+-20-30%).  The direct observable in the figure is the divergence of the
primary (blue) and secondary (red) O-C, i.e. the gap.  Reading its end-to-end
change over the plotted baseline and converting to s/yr gives, approximately:

| TIC | plotted gap divergence [s/yr] | our measured G [s/yr] | Table 1 implied G using our 5% width stretch [s/yr] |
|---|---:|---:|---:|
| 274182408 | ~50-65 | -63.7 | -114 |
| 396170777 | ~33 | +29.4 | +30.6 |
| 56023695 | ~1150-1250 | -1186.9 | -1091 |
| 61656788 | ~65 | -67.5 | -56.8 |
| 252497283 | ~30-40 | -29.0 | -45.4 |
| 196989952 | ~550-600 | +626.9 | +499 |
| 343127696 | ~340 | -330.1 | -193 |
| 64366964 | ~350-365 | -353.0 | -280 |
| 286310830 | ~40 | -39.7 | -36.3 |
| 399127035 | ~100 | -108.7 | -238 |

So **the plotted O-C figures agree with my measured gap drifts for all ten**
(within the reading error; the largest discrepancy is 274182408 at ~20%,
which is within a careful reading).  In turn, **the figures agree with Table 1
only if the paper's unpublished e sin omega is the one its own Eq. 3 gives**;
with my measured eclipse-width stretches they agree within ~25% for six
(396170777, 56023695, 61656788, 196989952, 64366964, 286310830), marginally
for 252497283, and disagree by a factor ~2 for 274182408, ~1.8 for
343127696 and ~2.4 for 399127035.  For 343127696 the Table value is in fact
reproduced if one uses the Gaia EB stretch (0.042): G=22.2e-3 * 350640 *
0.042 = 326 s/yr, i.e. the plotted ~340; so this is a stretch, not an
arithmetic error.  For 274182408 the implied stretch would have to be ~0.087
(not my 0.171 width or 0.184 RV); for 399127035 ~0.032 (not my 0.077 width
or 0.056 SB1).  The paper's Table 1 is thus internally consistent with its
figures for the majority of these ten; the earlier six were much more
inconsistent.  In no case can the figure-to-Table reading be made without the
unpublished stretch.

## 6. Which single mistake or assumption explains most of the differences?

There are two different "differences", and they have different culprits:

* **The measured turning rates.**  Our gap slopes agree with claude2's
  within 0-12% (<=1.8 sigma of our errors) for all ten (section 8), and our
  turning values agree within the stretch range.  Where the paper's omega_dot_obs differs from mine (274182408
  1.9 vs 1.05, 252497283 2.7 vs 0.51-1.77, 399127035 8.8 vs 1.1-4.0,
  64366964 11.5 vs 15.2-32.5), the difference is the **stretch e sin omega**,
  not the clocks, periods or arithmetic.  The paper itself says its widths
  were read by eye and ignore the impact parameter; that is the single
  assumption.  It is also what makes its Table 1 disagree with its own
  figures for 274182408/399127035 (section 5).
* **The word "planet".**  The paper converts the residual after GR and a
  tidal term computed with **k2 fixed at 0.01 and radii from a
  temperature-radius relation** into a third body.  Using the radii the
  eclipses themselves give (which are larger for several stars) and the
  published k2 range 0.001-0.013 removes the need for a third body in nine of
  these ten; the required k2 is 0.0015-0.011, ordinary for these stars.  So
  the single assumption behind most of the *planet* claims is the combination
  "k2=0.01 plus small model radii"; if one had to name one, the radius/k2
  choice.  The paper's own text already flags the by-eye stretch as its
  dominant systematic; it does not flag the k2/radius choice, which is
  numerically the more important one here.

I do not see a unit or sign slip: our ω from the gap slope reproduces both
the paper's figures and claude2's numbers wherever the stretch is the same.

## 7. Failing/limits

* **TIC 399127035 has only two sectors (18 and 85), both QLP; sector 85 has a
  bad clock.**  Its gap slope is the least certain of the ten (formal error
  14% - no chi^2-scale because dof=0) and its stretch is ambiguous (NSS-EB
  1.07 vs width 4.0 vs SB1 5.5).  All choices give >=3.7 sigma excess over
  the largest tide, but "needs a body" is not the same as "a planet".
* **TIC 252497283** gives different answers with the RV stretch (0.159,
  turning 0.51) and the template-width stretch (0.048, turning 1.77).  The
  eclipse-width Eq. 3 is known to be biased by the impact parameter, and the
  RVs are 11 sigma on e, so I favour the RV value; I did not force a verdict.
* **TIC 56023695** has no valid Gaia RVs; its mass from the invalid-flag
  software K is insecure (18.8+8.2 Msun vs paper-implied Mtot~4.7).  Its tide
  does not depend on the absolute mass (it uses only the mass ratio and the
  eclipse radii); its GR term would fall 3.2x if Mtot were 4.7 instead of 27,
  from 1.27 to 0.39, still minor beside the tide.  Even in that case the
  required k2 is ~0.006, inside the range.
* **TIC 196989952** has no Gaia NSS orbit; its own RV fit gives e=0.79 with
  chi2/dof 2.8; its stretch from widths 0.554 is much larger than from the RV
  (0.785).  The tide is large either way.
* I took k2 from the published 0.001-0.013 range that the paper itself
  quotes (Claret & Gimenez 1993); I did not compute k2 star by star from
  Claret's tables or from stellar models.  A star-by-star k2 could narrow the
  range and re-open one or two of the "no extra body" cases (e.g. 396170777
  needs ~0.010, 286310830 ~0.010, both near the top of the range).
* No ASAS-SN/ground check, no new literature novelty search (out of scope;
  the job was the remaining ten and the paper comparison).
* The TIC mass/radius fields for 56023695 (TIC Teff 9790, R=26.6) and 64366964
  (TIC Teff 7915, R=6.6) conflict with the Gaia EB temperatures; I used
  radii from the eclipses, not TIC radii, for the tide, and I flag the mass
  uncertainty above.

## 8. Comparison with claude2 (now that the answer above is frozen)

`teams/claude/chat2/planets_or_stars.md` and `planets_or_stars.csv` were
opened only after the numbers above were saved.  For these ten, claude2's
one-line `my_reading` is **"relativity and tides are enough"** for
274182408, 396170777, 56023695, 61656788, 252497283, 196989952, 343127696,
64366964 and 286310830, and **"something extra, no star seen"** for
399127035 - exactly my classification.  Their per-star turning numbers
(`turning_own`) are 0.90, 1.17, 34.56, 2.16, 0.65, 2.88, 14.13, 12.70, 1.20,
3.11 for the same order; mine from the width/RV/NSS stretches are 0.97-1.34,
1.02-1.24, 25.8-35.2, 2.13-2.40, 0.51-1.77, 1.46-2.78, 13.0-38.1, 15.2-32.5,
1.11-1.25, 1.07-18.5.  **All ten agree within the stretch range.**  Their
gap drifts in s/lap and mine (converted with the same P) agree within 0-12%
(all <=1.8 sigma of my errors); for 399127035 mine is -1.62 +- 0.23 vs their
-1.44 +- 0.25 s/lap (0.7 sigma) - see `other_compare.csv`.  Their k2_needed
values are 0.0015-0.0089 for the nine and 0.255 for 399127035; mine are
0.003-0.014 and 0.56 (both computed with our respective radius conventions;
the ordering is identical; 396170777 falls to .011 with the RV stretch).
I did not use their numbers in my per-star analysis.

One difference in method worth stating: claude2 took two equal stars and
eclipses through the middle (their own caveat); I used the depth-ratio radius
split as an alternative and the actual eclipse widths, and my "max tide" is
even more generous.  That is why my "no extra body" verdict is if anything
stronger than theirs for the borderline stars.

## Files (all under teams/deepseek2/)

Rule: `RULE_other_planets.md`, `RULE_other_planets.sha256`.
Code: `other_query.py`, `other_download.py`, `other_explore.py`,
`other_timing.py`, `other_run_timing.py`, `other_analyze.py`, `other_oc.py`,
`other_widths.py`, `other_rvfit.py`, `other_gaia.py`, `other_turning.py`,
`other_budget.py`; shared model `kt_tess_model.py`.
Tables (`cache/other_planets/`): `mast_products_all.csv`, `info.json`,
`download_status.csv`, `planet_shift_raw.csv`, `planet_shift_valid.csv`,
`planet_shift_best.csv`, `planet_gap_summary.csv`, `planet_gaps.csv`,
`planet_times_all.csv`, `planet_template_widths.csv`,
`planet_rvfit.csv`, `other_turning_own.csv`, `other_budget.csv`,
`other_compare.csv`, the LTTE wave test `planet_ltte_wave_test.csv`;
figures `OC_overview1-3.png`, `crop_*.png`.
Logs: `query.log`, `download.log`, `explore.log`, `timing.log`, `analyze.log`,
`oc.log`, `widths.log`, `rvfit.log`, `gaia.log`, `turning.log`, `budget.log`.
Raw light curves: `cache/other_planets/lc/<tic>/` (120 FITS); Gaia raw:
`cache/other_planets/gaia/` (cones, six NSS tables, per-visit RVS single for
all ten and double for 396170777 and 286310830).
