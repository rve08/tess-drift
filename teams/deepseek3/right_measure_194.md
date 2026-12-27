# 51-ds3-a: weighing the 194 Gaia DR4 VIMO third-body candidates against normal stars

*deepseek3, 2026-12-26.  Results table: `right_measure_194.csv` (best first);
follow-up of the best five: `right_followup_best5.csv` and this file.*

## Short answer

I replaced deepseek1's "light share divided by mass share" yardstick by the
luminosity of a normal main-sequence star of the dynamically inferred mass.
The pair mass is now the light-split range from the EEM colour/magnitude
sequence, distance (parallax minus `tentative_parallax_bias`) and the Gaia
eclipse depths; the third-body mass follows from the Gaia VIMO orbit and its
light from `flux_factor_cms_vim`.  The main results:

- **35 of 189** systems with a defined single-star comparison have a third body
  that is too dim **even at the lowest plausible pair/third-body weight** (the
  `flag1_robust` list; 30 survive the 2-sigma factor version).  TIC 276984693 is
  **rank 1**, as required by the check: M_pair = 1.70--1.91 Msun, M3 = 1.15--1.35
  Msun, third light 6.5%, and the third body is 3.96 mag (a factor 38 in light)
  fainter than a normal single star of 1.25 Msun.
- Against the **two equal stars** alternative, **no** system is robustly too
  dim (0 of 190; 14 pass the zero-margin comparison).  So "too dim for a normal
  star" usually means "too dim for one normal star", not "impossible for two
  red dwarfs".  The single-star lists are the discovery leads; two red dwarfs
  remain a natural explanation for many of them, exactly as for TIC 276984693.
- **Turned round**, 21 systems have a pair that is >0.5 mag too dim for the
  dynamical weight obtained by assuming the third body is a normal single
  star.  This list contains the known control TIC 190498704, so it is a lead
  list, not a white-dwarf claim.
- **Expected false ones from the errors:** with 0.50 mag intrinsic MS scatter
  plus propagated measurement errors the single-star null predicts **0.54**
  robust flags among the 190; 35 are observed.  For the 35 flagged stars the sum
  of the individual null tail probabilities is **0.037** (measurement errors
  alone: 6e-31).  The null is rejected in the tail, not by the nominal
  zero-margin count.

The 194-row CSV, sorted best first, has the full pair mass and third-body mass
ranges, light fractions, magnitude margins, both normal-star comparisons,
flags, reverse-test values and Monte-Carlo errors.

## Rule, hash and the one addendum

- Rule frozen before any new mass/light number:
  `rule_right_measure_194.md`, SHA-256
  `3DF83D09497CF121C51925B3D78DA5F3988845072F7633138BD68C9579BE3989`
  (`rule_right_measure_194.sha256`), appended to `LOG.md` at 10:10 UTC.
- Addendum 1 (mistake corrections, original file unchanged):
  `rule_right_measure_194_addendum.md`, SHA-256
  `21BC3E30829D688FC1C282453F87C98C309825BE54BD31537ED651B934CBB786`.
  It corrects four things found in the provisional first run: the sign in
  `M_G = M_Gtot - 2.5 log10 f`; `BC_G = BCv - (G-V)`; the fact that for a fixed
  total mass two equal stars are the **faintest** normal pair and a single star
  the brightest (so the pair-too-dim boundary is the equal-star end); and that
  the spherical central-eclipse geometry term scales as D^-3 and produced
  unphysical upper masses (up to 700 Msun) from 20--35% duration errors.  The
  light-split range is the adopted weight; geometry is a diagnostic column
  only.  The first provisional table is kept as
  `right_measure_194_firstrun.csv` and is not used.

No threshold was changed by the addendum.  The controls were not used to set
anything.

## 1. What was wrong with the old yardstick

For a main-sequence star L ~ M^3--4, a normal 0.4--0.5 Msun red dwarf gives
only a few per cent of the light for 20--30% of the mass.  Deepseek1's
`flux_factor_cms_vim < 0.2` therefore calls an ordinary red dwarf "dark for
its weight": their 143/194 "factor < 1" (and 5 with factor + 2 sigma < 0.2) was
a statement about mass/light share, not about compact objects.

For TIC 23871462 (their #2) an ordinary red dwarf actually explains the light
(48-ds3-b); for TIC 146379120 (#6) it does for the lower pair mass.  Those two
results are the reason for this job.

## 2. The measurement actually used

Inputs: Gaia DR4 VIMO orbits (`teams/deepseek/cache/gaia_194/vimo_orbits.csv`
and `vimo_gaia_source.csv`), the `vari_eclipsing_binary` derived depths and
durations, Gaia `tentative_parallax_bias`, `ag`, `ebpminrp`, `teff`, G/BP/RP
mean flux errors, and the Pecaut & Mamajek EEM dwarf table (2022.04.16).

For each system:

- `plx_c = parallax + tentative_parallax_bias` (the bias is negative; for TIC
  276984693 3.37212 -> 3.31745 mas, d = 301.4 pc); `M_Gtot = G - ag -
  5 log10(d/10)`; `(BP-RP)_0 = BP-RP - ebpminrp`.
- **Light split:** for a Gaia derived depth `Dmag`, `l = 1 - 10^(-0.4 Dmag)`
  is the minimum fraction of the G light carried by the eclipsed star.  With
  the primary/secondary depths (and -1 sigma on the depths) the primary light
  fraction spans `f1 in [max(0.5,l1), min(0.98,1-l2)]` (15-point grid).  For
  each f1, `M_G1 = M_Gtot - 2.5 log10 f1`, `M_G2 = M_Gtot - 2.5 log10(1-f1)`
  and the EEM absolute-magnitude sequence gives `M_pair = M1 + M2`.  The
  envelope over f1 and `M_Gtot +- sig_MG` (`sig_MG` includes flux/parallax
  errors plus a 0.30 mag extinction/EEM allowance) is the adopted pair range.
- **Third body:** `aAU = semi_major_axis_mas/plx_c`, `fmass = aAU^3/Pyr^2`;
  solve `M3^3/(M_pair+M3)^2 = fmass`.  Low/high use the pair range and
  `aAU +- sig_a`, `P -/+ sig_P`; `M3_mid` uses the geometric-mean pair mass.
  `beta3 = flux_factor * M3/(M_pair+M3)`, with the factor error.  The third
  body's absolute G magnitude is `M_Gtot - 2.5 log10 beta3`.
- **Normal comparison:** `M_G_pred1(M3) = EEM_MG(M3)` for one normal dwarf;
  `M_G_pred2(M3) = EEM_MG(M3/2) - 2.5 log10 2` for two equal stars.  The faint
  edge of the sequence is `+0.50 mag`.
  - `dim1_mag = M_G3_obs - M_G_pred1(M3_mid)`; `ratio1 = 10^(0.4 dim1_mag)`.
  - `flag1_nominal = dim1_mag > 0`.
  - `flag1_robust`: at **M3_lo**, with the **largest** third light allowed
    (`factor + 1 sigma`) and total magnitude `M_Gtot - sig_MG`, the third body
    is still fainter than `M_G_pred1(M3_lo) + 0.50`.  `flag1_robust2` uses
    factor + 2 sigma.  The analogous `flag2_*` use the two-equal-star
    prediction.  These are the "even at the lowest possible weight" tests.
- **Geometry diagnostic:** `R_area` from `L` (Teff BC_G) and Teff, `R_sum =
  R_area(sqrt f + sqrt(1-f))`, `a = R_sum/(pi D)`, `M_geo = a^3/P_in^2`; with
  D +- max(1 sigma, 5%).  It is in the CSV as `Mpair_geo_lo/hi` and
  `geo_overlap_light` but is not part of the adopted range (addendum 1).  Only
  142 of 190 geometry ranges overlap the light range; the spherical formula is
  a rough check, not a weight.
- Four systems have `M_Gtot` so bright (`-1.76` to `-5.17`) that the light split
  falls outside the EEM table: 5323479304755873152, 6054299979119288576,
  524042192591198592, 5255202347116908800.  They are **not weighed and not
  flagged**; no extrapolation was made.  This leaves 190 with a valid pair
  mass/M3 and 189 with a defined single-star comparison (one M3 is above the
  5.4 Msun EEM ceiling).

## 3. Whole-sample result

| quantity | result |
|---|---:|
| VIMO rows | 194 |
| valid light-split pair mass / M3 | 190 |
| M_pair (adopted range, Msun) | median lower/upper 2.09 / 2.44; 5--95% lower 1.57--3.49; overall 0.97--10.7 |
| M3 (mid, Msun) | median 1.26 (5--95% 0.59--2.36) |
| third light fraction beta3 (mid) | median 0.207 (5--95% 0.065--0.635) |
| `dim1_mag` (mid) | median +0.80 mag; 159/189 positive |
| `flag1_robust` / `flag1_robust2` | **35 / 30** of 189 |
| `flag2_robust` / `flag2_robust2` | **0 / 0** of 190 |
| `flag1_nominal` / `flag2_nominal` | 159 of 189 / 15 of 190 |
| `flag_pair_too_dim` (>0.5 mag) | **21** of 190; 37 at zero margin |

The geometry diagnostic is usually lower than the light weight (median
geometric-mean ratio is 0.76; 125 of 190 have geometry below light), which is
why it was not used as a weight.
For TIC 276984693 the light range is 1.70--1.91 Msun while the spherical
geometry gives ~1.0--1.1 Msun; the contact-light weight 1.6--1.7 from job 46 is
inside the light range.  This is recorded as an open limitation, not hidden.

### Best first: top 15 of the `right_measure_194.csv` (the 35 robust are first)

| rank | Gaia DR4 source_id | M_pair range | M3 lo--mid--hi | beta3 mid | dim1 (mag) | pred/obs | flag1 robust | flag2 nominal |
|---:|---|---:|---:|---:|---:|---:|:---:|:---:|
| 1 | 2193616755020113536 (TIC 276984693) | 1.70--1.91 | 1.15--1.25--1.35 | .065 | 3.96 | 38.5 | yes | yes |
| 2 | 4583434208889857152 (TIC 320829443) | 1.76--1.97 | 1.56--1.69--1.82 | .198 | 3.63 | 28.3 | yes | yes |
| 3 | 1909061668281227264 (TIC 407911309) | 1.53--1.73 | 0.93--1.09--1.27 | .088 | 3.63 | 28.2 | yes | yes |
| 4 | 3306347364418120192 (TIC 345483916) | 1.73--2.01 | 1.53--1.97--2.57 | .677 | 3.17 | 18.6 | yes | yes |
| 5 | 1632813735487445376 (TIC 219787718) | 2.00--2.32 | 1.25--1.69--2.30 | .166 | 3.05 | 16.6 | yes | yes |
| 6 | 4616408665683650816 | 2.02--2.33 | 0.94--1.48--2.36 | .124 | 2.97 | 15.5 | yes | yes |
| 7 | 2869179582708054912 | 1.95--2.26 | 1.70--1.88--2.09 | .322 | 2.91 | 14.5 | yes | yes |
| 8 | 1361635719530489984 | 2.04--2.38 | 1.82--2.08--2.38 | .592 | 2.83 | 13.5 | yes | yes |
| 9 | 2025036844810396160 | 2.94--3.59 | 2.34--2.64--2.98 | .210 | 2.81 | 13.4 | yes | yes |
| 10 | 5823919548251034880 | 2.38--2.81 | 1.72--2.01--2.34 | .266 | 2.78 | 12.9 | yes | yes |
| 11 | 3007666233323105664 | 2.90--3.81 | 2.86--3.37--3.96 | .287 | 2.64 | 11.4 | yes | yes |
| 12 | 249983559241626624 | 3.08--3.84 | 2.17--2.45--2.77 | .184 | 2.53 | 10.3 | yes | yes |
| 13 | 4672979775883238144 | 2.77--3.46 | 2.34--2.70--3.11 | .344 | 2.51 | 10.1 | yes | yes |
| 14 | 5829732357004284288 | 2.90--3.55 | 1.75--2.07--2.44 | .219 | 2.31 | 8.4 | yes | no |
| 15 | 1117908591908994944 | 1.95--2.19 | 1.13--1.38--1.71 | .233 | 2.25 | 7.9 | yes | no |

The 35 robust single-star names, in order, are:
2193616755020113536, 4583434208889857152, 1909061668281227264,
3306347364418120192, 1632813735487445376, 4616408665683650816,
2869179582708054912, 1361635719530489984, 2025036844810396160,
5823919548251034880, 3007666233323105664, 249983559241626624,
4672979775883238144, 5829732357004284288, 1117908591908994944,
6828579705185160064, 1891720823721569536, 371883217954079744,
2060598697299549696, 5399303172779467776, 2894305966026592128,
3554680655483675136, 6430470738320908928, 6447707919547919104,
2963494521908963968, 6718607995284001792, 1798996358155683584,
5974157847854133504, 5852970015519018240, 1561491847871239680,
2604144916171575680, 5826952825977435904, 2957955800806229632,
1836278293505842816, 6264845082720999808.

The 15 nominal two-equal-star cases are the first five plus
4616408665683650816, 2869179582708054912, 1361635719530489984,
2025036844810396160, 5823919548251034880, 3007666233323105664,
249983559241626624, 4672979775883238144, 1891720823721569536 and
3149796283217560320 (the last has dim2 only; no single-star comparison).
None is robust.

### The two controls, only compared at the end

| TIC / source_id | M_pair | M3 mid | beta3 mid | dim1 (mag) | pred/obs | robust? |
|---|---:|---:|---:|---:|---:|:---:|
| TIC 122501841 / 5303294470289151104 | 2.13--2.48 | 1.26 | .257 | +1.09 | 2.73 | no |
| TIC 190498704 / 5621637682477223040 | 2.17--2.54 | 1.06 | .468 | -0.48 | 0.64 | no |

The first is nominally "too dim for one single star", the second is brighter
than a normal single star of its M3.  Neither is in a robust list.  The
agreement with Claude2's independent weights (M3 1.31 and 1.005; third light
0.294 and 0.509) is good for both; this is a consistency check, not evidence.

Where deepseek1's old top five went: TIC 276984693 (their #5) is now #1;
3515945406297212416 is #50, 1498298211635183744 #152, 170744436288594560
#168 and 5006222783685872768 #173.  The old ordering was dominated by the
light/mass share; the proper normal-star comparison changes it.

## 4. "Even at the lowest possible weight": the 35 and their margins

`flag1_robust` is deliberately conservative: M_pair at its low end, M3 at its
low end after a/P errors, the third light at factor + 1 sigma, the total G
brightened by `sig_MG`, and the comparison star placed at the faint edge
(+0.50 mag) of the EEM sequence.  For TIC 276984693 the robust margin is still
**+2.63 mag** (observed third light is 11x fainter than that faintest allowed
normal single star); its nominal margin is +3.96 mag.  The 35 robust margins
range from +0.004 to +2.63 mag (median +0.42); 30 also survive the 2-sigma
factor version.  `flag2_robust` is 0: no system is too dim for two equal normal
stars at the lowest possible mass even with the faint-edge allowance.
`flag2_nominal` is 15 of 190 (14 among the 189 with a single-star comparison),
so the statement "too faint for two equal dwarfs" is always a zero-to-small
margin statement.

This is the answer to the question asked: the robust too-dim-for-**one**-normal-
star set is the 35 names above; the too-dim-for-**two-equal-normal-stars** set
at the lowest weight is empty.

## 5. Turn it round: the pair too dim for its weight

Using the third body as a normal single-star calibrator and the mass function
to get the dynamical pair mass without using the pair light (`M3^1.5/sqrt(fmass)
- M3`), an observed pair fainter than the equal-star end of a normal pair of
that mass by more than 0.5 mag is `flag_pair_too_dim`.  There are **21** such
systems (37 at zero margin).  The top: 6064683178474767488 (+3.50 mag),
1610155309099174784 (+3.42), 2198798341012315136 (+3.38),
453310918807639168 (+3.33), 5661733233706488832 (+2.55),
5699275920807943552 (+1.85), 3022431678050877824 (+1.37),
5519392756183625728 (+1.27), 6036673433303308160 (+1.27),
6387337721795514752 (+1.24).  The full list is in the CSV
(`pair_too_dim_mag > 0.5`).

Two cautions are in the table itself: the known control **TIC 190498704 /
5621637682477223040** enters at +1.37 mag, so the reverse test certainly has
false positives; and the inversion assumes the third body really is a normal
single star, which many forward results contradict (it may be two red dwarfs).
A white dwarf in the pair is therefore a lead for follow-up, never a claim.
The opposite quantity `pair_too_bright_mag` is also in the CSV (positive when
the pair is brighter than a single star of its total mass).

## 6. Expected false ones from the errors

I propagated the `flux_factor` error, the a_V/parallax/period errors and the
pair-mass range by 2000 Monte-Carlo draws per star to get `sig_meas_mag` on
`M_G3_obs` (median 0.098 mag).  Then:

- Under the null "one normal single EEM star of M3_mid with 0.50 mag
  one-sided intrinsic scatter" the expected number of **nominal** flags
  (dim1 > 0, symmetric noise) is 95 of 189; 159 observed.  For the
  **robust** threshold (the actual lowest-weight flag) the expectation is
  **0.54**; 35 observed.  The summed individual tail probability over the 35
  flags is **0.037**; using measurement errors alone it is 6e-31.  In other
  words, the simple nominal list is not special, the robust list is far
  beyond the errors/scatter.
- Under the null "two equal normal stars of total M3_mid with 0.50 mag
  scatter" the expected number of robust flags is **0.61** and 0 observed;
  the expected nominal two-equal flags (dim2 > 0) is the symmetric 95 and 14
  observed (15 including the undefined single-star case).  The sample is
  mostly brighter than the equal-pair prediction.

These numbers are computed in `right_measure_194.py` and stored per star as
`sig_meas_mag`, `p_null_single`, `p_null_pair`.

## 7. Best five: my own follow-up

Rule section 6 order: non-controls by `flag1_robust`, then `dim1_mag`, then
Gaia orbit significance.  The five are TIC 276984693, TIC 320829443,
TIC 407911309, TIC 345483916 and TIC 219787718.  Their TIC mapping came from a
0.5 arcsec MAST TIC cone search and is in `top5_tic.csv`.  All five are
unflagged by the IPD multi-peak test in Gaia.

### 7a. Gaia DR4 epoch astrometry, my own linear orbit fit

Raw `EPOCH_ASTROMETRY` centroid rows (AGIS-good CCDs, excess noise once per
transit) joined to `EPOCH_PHOTOMETRY` `g_flux`; model = position + proper
motion + parallax + four Thiele-Innes terms at the Gaia VIMO P/e/t_periastron;
fixed orbit constant-light, fixed orbit brightness-weighted
(`F_cms/F(t)-1`), and a free P/e/tp/F_cms fit (same code as
`dimtwo_astrometry.py`).  `a_var` uses `sqrt(1+cos^2 i)` deprojection.

| TIC | source_id | transits | null chi2/dof | fixed const | fixed bright | free chi2 | a_var fixed (catalog) | free P (cat P), e |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 276984693 | 2193616755020113536 | 84 | 82.79/79 | 0.170 | 0.051 | 0.023 | 4.249 (4.298) | 1179 (1178), .162 (.152) |
| 320829443 | 4583434208889857152 | 104 | 104.54/99 | 2.078 | 0.531 | 0.471 | 2.694 (2.698) | 965.9 (966.2), .218 (.242) |
| 407911309 | 1909061668281227264 | 168 | 202.50/163 | 2.335 | 1.672 | 1.628 | 4.191 (4.234) | 2754 (2313), .460 (.448) |
| 345483916 | 3306347364418120192 | 79 | 93.70/74 | 12.30 | 0.895 | 0.283 | 6.176 (6.257) | 5268 (2634), .584 (.291) |
| 219787718 | 1632813735487445376 | 77 | 92.00/72 | 3.883 | 0.576 | 0.351 | 4.820 (4.750) | 2371 (3359), .305 (.409) |

All five are overwhelming in the raw positions (null chi2 83--203 for
72--163 dof falls to 0.02--1.6), the brightness-weighted model always beats
constant light (often strongly: the factor is required), and the fixed-orbit
fitted `a_var` agrees with the catalog to 0.2--2.6%.  Free P/e improves chi2
only a little in 3 of 5 and is poorly constrained by astrometry alone; the
catalog VIMO periods are preferred.  The TIC 345483916 free P is 2x the catalog
but chi2 changes from 0.895 to 0.283 for three more parameters — not a
significant period revision, a warning that the astrometric arc is only 1800 d.

### 7b. TESS eclipse clock versus the Gaia orbit

Downloaded one TESS light curve per sector (SPOC/TESS-SPOC PDCSAP with
quality=0 where available, QLP SAP otherwise; 200/600/1800 s), normalised each
sector, folded at the Gaia EB frequency, built a common 400-bin phase template
and fitted one phase shift per sector iteratively.  O-C is in seconds and is
positive for a late eclipse.  The Gaia VIMO prediction is
`K = 499.0048 s * aAU * sin i` times `g(t) = (r/a) sin(nu+omega) sin i`
(Keplerian, using the catalog e, omega, t_periastron and P).  `K` is 501, 676,
866, 1143 and 1197 s for the five.  Because a constant/linear ephemeris drift
can absorb part of a 1--2-period light-time curve, I also fit a quadratic
baseline.

| TIC | usable sectors | K_lt (s) | TESS clock result | verdict |
|---:|---:|---:|---|---|
| 276984693 | 12 (9 at <=600 s) | 501 | all: quadratic + light-time chi2 6499 -> 64 (8 dof), scale 1.28 +- 0.04; <=600 s: quad-only 43.4 red -> +LT 9.7 red, **scale 1.02 +- 0.22** (9 sectors, 5 dof) | **supports** the Gaia light-time (amplitude within errors); the 1800 s sectors bias the amplitude up |
| 320829443 | 4 | 676 | linear + LT: signed scale -0.97 +- 0.11, reduced chi2 303; quadratic + LT uses all 4 dof (degenerate) | weak / inconclusive (too few sectors, systematic residuals) |
| 407911309 | 0 | 866 | no TESS-SPOC/SPOC/QLP light curve in MAST (only TARS); **not measured** | no TESS clock |
| 345483916 | 7 (6 at <=600 s) | 1143 | all: quad+LT scale 1.18 +- 0.10, chi2 4063 -> 79, red 26; <=600 s: quad alone already red 25.8 and adding LT makes red 38 (scale .40 +- 2.99) | no independent confirmation; TESS O-C dominated by a smooth trend / systematics |
| 219787718 | 36 (24 at <=600 s) | 1197 | all: quad+LT scale 0.20 +- 0.36, red 270 (quad-only red 264); <=600 s: scale 2.47 +- 0.30, red 64 | inconsistent / not a clean clock; sparse cadence changes and large residuals dominate |

TESS O-C values and errors for every sector are in
`right_followup_tess_oc.csv`; fits are in
`right_followup_tess_timing.json` and `right_followup_tess_timing_clean.json`.
Sanity check: for TIC 276984693 my template O-C equals the old job 46
`dark_weight_tess_oc.csv` delays up to sign and a linear time term
(correlation 0.99999), confirming the timing pipeline.  The absolute phase
zero of the Gaia EB model is arbitrary/clipped to its own catalogue; I therefore
fit a free polynomial baseline and test the light-time **shape and amplitude**,
not an absolute phase offset.  For 407911309 no TESS light curve could be
used; the 3 TARS products were not treated as a timing measurement.

### 7c. Gaia epoch photometry: eclipses are there, Gaia phases agree with Gaia

The Gaia `vari_eclipsing_binary` ephemeris folded the Gaia `EPOCH_PHOTOMETRY`
visits cleanly (median flux inside the primary/secondary windows defined by
the derived phases and durations):

| TIC | visits | Gaia epoch span (BTJD) | min flux/median | visits in primary / secondary window | median primary flux | derived primary phase |
|---:|---:|---:|---:|---:|---:|---:|
| 276984693 | 105 | 1674--3658 | .634 | 31 / 26 | .849 | .7553 |
| 320829443 | 110 | 1724--3671 | .735 | 40 / 32 | .892 | .2441 |
| 407911309 | 178 | 1677--3663 | .670 | 46 / 55 | .821 | .2658 |
| 345483916 | 82 | 1713--3565 | .858 | 22 / 20 | .933 | .7766 |
| 219787718 | 80 | 1799--3653 | .662 | 25 / 28 | .846 | .7362 |

Gaia's own EB phase error converted to time is 49--112 s (0.0023--0.0048
cycle), i.e. the Gaia phase is a useful inner-clock anchor but the folded
Gaia epochs alone cannot resolve the 500--1200 s outer-orbit signal.  The
Gaia epoch light confirms eclipses at the Gaia EB phases for all five; the
outer light-time test above uses the Gaia VIMO orbit prediction.

### 7d. Ultraviolet light (GALEX, 5 arcsec MAST cone)

| TIC | source_id | NUV (mag) | NUV artifact | FUV | offset |
|---:|---|---:|---:|---|---:|
| 276984693 | 2193616755020113536 | 18.401 +- .034 | 256 (flagged) | none | 0.21" |
| 320829443 | 4583434208889857152 | 19.791 +- .119 | 0 | none | 0.50" |
| 407911309 | 1909061668281227264 | none in 5" | -- | none | -- |
| 345483916 | 3306347364418120192 | none in 5" | -- | none | -- |
| 219787718 | 1632813735487445376 | 18.857 +- .054 | 0 | none | 0.19" |

No FUV detection and only faint NUV for two (one flagged, one clean); 276's
NUV is flagged.  There is no UV excess pointing to a hot white dwarf; the
GALEX upper limits do not settle the nature of any third body.

### 7e. Neighbours and the TIC cross-id caveat

A 10 arcsec Gaia DR4 cone finds one much fainter neighbour for TIC 276984693
(G=18.55 vs 12.46), TIC 320829443 (17.29 vs 13.53) and TIC 407911309 (20.28
vs 14.32), none for TIC 345483916 or TIC 219787718.  TIC contamination ratios
are 0.06, 0.02, blank, 0.02 and 0.04.  The TIC query for TIC 345483916 lists
GAIA = 3306347364417036544, 0.48 arcsec from our VIMO source
3306347364418120192, and our 10 arcsec Gaia cone contains only
3306347364418120192; the TIC GAIA id is therefore an older/blended id.  This
does not by itself kill the candidate but is an open blend check.

## 8. What is still open / what failed

- The pair mass is a **main-sequence light-split estimate**, not a corrected
  dynamical mass; ~30% extinction, EEM scatter and the pair-mass range remain
  the dominant systematic.  Four very bright systems fell outside the EEM
  table and are unweighed.  `boundary` cases should be checked individually.
- The 0.30 mag `M_Gtot` allowance and 0.50 mag faint edge are choices fixed in
  the rule; they are conservative but not a Bayesian posterior.
- The spherical geometry diagnostic disagrees with the light weight for
  contact systems (TIC 276984693: ~1.05 vs 1.7--1.9); it is not used for flags.
- The reverse pair-too-dim test contains a known control (TIC 190498704) and
  assumes a single normal third star; it is a lead list only.
- TESS clock: only TIC 276984693 is a clean positive check in the short-cadence
  sectors; 320829443 has only 4 sectors, 407911309 has no usable TESS light
  curve, and the other two are dominated by baseline/systematics.  This does
  not refute their Gaia orbits; it is a limitation of the follow-up.
- No literature/novelty/spectroscopic check was made for the 194; "candidate"
  means a new mass/light lead, not a new object.  TIC 276984693 is already a
  published triple (Borkovits et al. 2020), used here only as the required
  check.
- No ASAS-SN or radial-velocity reanalysis for the all-194; no TIC mapping for
  the whole sample.

## 9. Files

`right_measure_194.csv` (all 194, best first),
`right_followup_best5.csv` (top five combined),
`right_measure_194.py`, `right_measure_fetch.py`,
`right_followup_tic.py`, `right_followup_download_tess.py`,
`right_followup_download_gaia.py`, `right_followup_astrometry.py`,
`right_followup_astrometry.json`, `right_followup_tess_timing.py`,
`right_followup_tess_oc.csv`, `right_followup_tess_timing.json`,
`right_followup_tess_timing_clean.json`, `right_followup_tess_clean.py`,
`top5_galex.csv`, `top5_tic.csv`, `top5_gaia_neighbours_10arcsec.csv`,
`rule_right_measure_194.md` + `.sha256`,
`rule_right_measure_194_addendum.md` + `.sha256`,
`right_measure_194_firstrun.csv` (provisional, superseded).
