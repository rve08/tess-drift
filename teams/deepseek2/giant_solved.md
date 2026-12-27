# 43-ds2-a-solve-giant: TIC 150085705 / Gaia DR4 5593826360487373696

*deepseek2, 2026-12-26.*  Rule and hash written **before** any new data:
`RULE_giant_solved.md` SHA-256 `9f4b8003880f9d75894bf1fe72f45c68bff5440b09211a2254faaf592f9674db`;
correction of the in-front sign test written before fitting:
`RULE_giant_solved_addendum.md` SHA-256
`1dc6ea1e58218ef5985a5467df80517afcd35badfc541bd7e7841dfb139eec3b`.
Claude1's SPOILER was opened only after `giant_solved_own_numbers.md` was
written (both sides nearly independent agree).

## Verdict (first lines)

**STANDS — the 299-d Keplerian orbit of the giant is secure.** Own fit to
Gaia DR4's 48 single RVS speeds: P = 298.68 d, e = 0.369, K = 57.7 km/s,
omega = 189.6 deg, jitter 5.7 km/s.  A faint companion is required by the
mass function f(m) = 4.78 Msun (companion >= 5.6 Msun for M1 >= 0.5, 12.2
Msun if the giant is 7.29 Msun).  The RV-determined omega makes the giant
behind / companion in front at the fade, not the other way round.

**DOUBTFUL as a *dark-companion eclipse* explanation of the fade:** the
required size in front is R2 >= ~61-91 R_sun for the shortest observed
duration (25.6 d) and ~110-146 R_sun for the 35-d FWHM — far too large for a
normal dark star of 12 Msun; a large opaque disc/cloud is needed.  In
addition, the light-centre to RV-reflex ratio is consistent with a dark
companion only at the GSP-Phot distance, d <= ~4.22 kpc (GSP-Phot 4263 pc
fits, r = 1.01); the direct Gaia parallax distance 5731 pc implies r = 1.36,
i.e. negative companion light at ~8 sigma.  TESS sector 34's detrended QLP
flux is flat where ASAS-SN/Gaia show ingress (raw SAP has only a 4-5% late
drop); nearby-star dilution is excluded, so either the QLP spline removed the
35-d dip or TESS disagrees.  ASAS-3 (2000-2009) saw no dip; DASCH plates are
inconclusive.  These caveats do not erase the orbit, but they keep the
eclipse interpretation from being certain.

## 1. New data and RV fit

Fetched by own code (`giant_solved_download.py`): Gaia DR4 DataLink
`EPOCH_PARAMETERS_RVS_SINGLE` (48 visits; `obs_time_rv` 1765.07-3566.66
days since J2010.0; **BTJD = obs_time_rv - 1802.5**, giving -37.43 to
1764.16 BTJD; `obs_time_bary_corr` is NOT BTJD and was not used),
`EPOCH_ASTROMETRY` (109 rows), `EPOCH_PHOTOMETRY` (108 rows).  Files:
`cache/giant_solved/5593826360487373696_*.csv`.
RV model: `v = gamma + K[cos(nu+omega)+e cos(omega)]`; exact Kepler solver;
weighted least squares first, then fitted Gaussian jitter added in quadrature
(so chi2/dof ~1).  Global search over 300 random starts in P=250-350 d.
Bootstrap: 1,000 residual resamples (jitter included in weights).  `out`
removes the 7 visits inside the pre-set |phase|<=0.0594 box (BTJD 162.18,
470.34, 753.83, 753.90, 1061.71, 1358.05, 1676.72; their RVs are 82.0, 59.3,
83.8, 84.7, 74.9, 82.9, 35.3 km/s).  An earlier draft used the raw J2010
times as BTJD; corrected before this final report (all fit parameters are
unchanged, conjunction times moved by 10.45 d).

| model | n | P (d) | e | omega (deg) | K (km/s) | gamma | jitter | chi2 | RMS | f(m) Msun | a1 (AU) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 48 | 298.676 [298.234,299.120] | 0.3694 [0.3499,0.3919] | 189.61 [186.11,193.02] | 57.72 [56.51,59.23] | 68.27 | 5.67 | 48.15 | 5.89 | 4.776 [4.506,5.097] | 1.473 |
| out | 41 | 299.215 [298.888,299.564] | 0.3365 [0.3172,0.3545] | 199.97 [196.54,203.18] | 56.75 [55.73,57.83] | 66.45 | 3.82 | 40.95 | 4.09 | 4.731 [4.516,4.979] | 1.470 |

Brackets are 16-84% bootstrap.  Leave-one-visit-out K = 57.47-58.30
(2.5-97.5%).  Wider exclusion cuts (|phase| > 0.10 or 0.12, 40 or 34 visits
left) give K 56.6 or 55.9, P 299.2-299.5, omega 199-201, e 0.35-0.37,
f(m) 4.62 or 4.32: the orbit does not hang on the in-fade visits.  The seven
in-fade visits have mean residual +5.3 km/s to the all-fit (jitter 5.7 km/s;
mean 3.0x their formal errors).

## 2. Who is in front and when

The RV omega decides (the astrometric omega has the omega/omega+180
ambiguity).  With the RV elements, the conjunction where the giant is on the
far side (companion in front) is `nu + omega = 90 deg`:
- all fit: t_front = **1079.38 +- 2.18 BTJD** (2017-11-21 21:09 UTC);
  t_back = 1160.91 +- 1.96.  Old photometric box centre T=1066.93:
  T - t_front = -12.45 d (0.0417 P); T - t_back = -93.98 d.
- out fit: t_front = **1072.61 +- 2.50 BTJD** (2017-11-15 02:45 UTC);
  t_back = 1162.62 +- 1.42; T - t_front = -5.68 d.
- ASAS-SN dip centre from a box-centre scan: 1074.11 (g), 1075.31 (V).
  Then the offsets t_front - centre are +5.27/+4.07 d (all) or
  -1.50/-2.70 d (out).  Both fits and both ASAS-SN centres are inside the
  pre-set front-match window 0.07 P = 20.9 d by a wide margin.  The back
  conjunction is 94-96 d farther: the branch is unambiguously **front**.
The RV-fit phase at the old T gives v(T)-gamma = -6.2 km/s (all) and
-11.8 km/s (out); with the corrected times this is not used as a sign test
(see the addendum).  The RV omega is the decider; the in-window RV values are
35-85 km/s.  The 6-12 d offset of the photometric centre from conjunction is
plausible for a lopsided disc / stream (Claude1 reported the same 12 d).

## 3. Least companion mass

f(m) = 4.776 Msun [4.51,5.10] (all).  With sin i = 0.99975:

| M1 (Msun) | 0.5 | 1 | 3 | 7 | 9 |
|---|---:|---:|---:|---:|---:|
| M2 (Msun) | 5.65 | 6.38 | 8.65 | 11.98 | 13.36 |
| 16-84% | 5.38-5.98 | 6.10-6.72 | 8.33-9.04 | 11.59-12.44 | 12.94-13.86 |
| M_tot | 6.15 | 7.38 | 11.65 | 18.98 | 22.36 |

For M1 = 7.29 (GSP-Phot): M2 = 12.19, M_tot = 19.48; M1 = 8.94 (FLAME):
M2 = 13.33, M_tot = 22.27.  The floor for any M1 >= 0 is f(m) ~4.8 Msun.
With sin i fixed from Gaia's i=88.730 deg the out-fit values are 5.61, 6.34,
8.60, 11.92, 13.30.  Using the 2.5% lower mass-function limit 4.20 gives
lower M2 by ~10% (5.1 at M1=0.5 to 12.2 at M1=7).

## 4. Size of the thing in front

With the all-fit elements and M1=7.29/M2=12.19: a_rel=2.353 AU,
r_conj=2.166 AU, v_sky=86.5 km/s (out: 80.4 km/s; M1=8.94: 90.5 km/s).
Point-companion central duration `2 R1/v` = 9.9 d for R1=53.15 R_sun (or
12.3 d for R1=66); an equal-size companion gives `2(R1+R2)/v` = 19.8 d
(53+53) or 24.6 d (66+66).  The observed durations are longer: 25.6 d span
of faint Gaia phases, 35.5 d old box, and 35.2 d (g) / 31.7 d (V) FWHM from
the new trapezoid fit.  `R2_min = max(0, v_sky D/2 - R1)`:

| D (d) | R1=53.15 all/out | R1=66 all/out |
|---:|---:|---:|
| 25.6 | 84.4 / 74.7 | 71.6 / 61.8 |
| 35.5 | 137.6 / 124.1 | 124.8 / 111.3 |
| 35.2 | 136.0 / 122.6 | 123.2 / 109.8 |

With M1=8.94 these rise ~5-6%.  Even the shortest duration needs an
**opaque object of radius >= ~61-91 R_sun**; the 35-d width needs
~110-146 R_sun.  A normal 12 Msun star is far smaller (or, if a red
supergiant, far too luminous).  This is the strongest physical objection to
a dark-companion eclipse; it points to a large dust/disc occultor (an
epsilon-Aurigae-like disc is the natural reading, as Claude1 notes) or to a
non-eclipse origin.  A compact black hole alone cannot make a 35-d eclipse.

## 5. Light of the companion: reflex path vs light-centre path

Own RV reflex a1 = 1.473 AU (sin i ~1).  Gaia NSS photocentric
semi_major_axis = 0.349226 +- 0.009178 mas.  Equal a_phot = a1 requires
d = 4225 pc (bootstrap 16-84 4136-4311, 95% 4043-4407).  For a dark
companion (L=0) and r=a_phot/a1 <= 1:
`L = (1-r)/(r + M1/M2)`.

| d (pc) | a_phot (AU) | r | L = F2/F1 (M1=7.29) |
|---:|---:|---:|---:|
| 3000 | 1.048 | 0.711 | +0.220 [0.198,0.247] |
| 4000 | 1.397 | 0.947 | +0.034 [0.012,0.056] |
| **4263 (GSP-Phot)** | **1.489** | **1.011 [0.976,1.043]** | **-0.007 [-0.026,+0.015]** |
| 4500 | 1.572 | 1.064 | -0.038 [-0.059,-0.019] |
| 5000 | 1.746 | 1.184 | -0.103 [-0.122,-0.083] |
| **5731 (parallax)** | **2.001** | **1.357 [1.312,1.403]** | **-0.183 [-0.200,-0.165]** |
| 6500 | 2.270 | 1.537 | -0.252 [-0.269,-0.235] |

So the light budget is consistent with a **dark companion at the GSP-Phot
distance (4263 pc; r=1.011)** where the answer is L = -0.007 +- 0.02, i.e.
companion light below ~2%.  At the direct Gaia parallax distance (0.174478
+- 0.007765 mas = 5731 pc) r=1.36 requires *negative* light at ~8 sigma.
No non-negative companion light can fix that in a pure Keplerian two-body
orbit (blended light reduces both the photocentre and the flux-weighted RV
by the same factor).  Either the parallax is biased/perturbed, or the
two-body interpretation is incomplete.  GSP-Phot's 4263 pc has formal
range 4224-4310 pc (the distance that goes with R=53 R_sun); the parallax
distance is 5731 +- 255 pc (R~66 R_sun if L_flame).  This tension is not
resolved by the data.

## 6. Fade in ASAS-SN: shape, laps, second dip

ASAS-SN C file, detected==1 finite mag only: g n=5780, V n=774.
- Depth at old T: g 0.2777 +- 0.0053 (51.5 sigma); V 0.2544 +- 0.0161
  (15.3).  Box-centre scan best at BTJD 1074.11 (g, depth 0.2912) and
  1075.31 (V, 0.2609).
- Symmetric trapezoid on |phase|<0.2: g D=0.331, c hit the +0.099 bound,
  h=0.005 (min), tau=0.108, FWHM=35.2 d, chi2=14960 (red 6.8).  `c=0.099`
  and the minimum `h` mean the symmetric trapezoid is not a good
  description; V: D=0.269, c=0.000, h=0.0259, tau=0.0543, FWHM=31.7 d.
- Asymmetric trapezoid strongly improves the fit: g D=0.342, c=0.0157,
  h=0.0065, tau_in=0.121, tau_out=0.0815, FWHM=34.2 d, lopsided +0.39;
  d-BIC(asym-sym) = -847 (g), -197 (V); but V lopsided = -0.26 (opposite
  sign to g).  **No consistent fixed lopsided shape**; the asymmetry
  differs between bands and the per-lap half-depth widths scatter 9-41 d
  (g) and 12-27 d (V).  The sign flip and the strong per-lap depth changes
  mean the wings are contaminated by the giant's own 0.07-mag variability.
- Pure sinusoid at P on local data: R2=0.438 (g), 0.545 (V), but
  d-BIC(trapezoid - sinusoid) = -13463 (g), -4535 (V): a localized dip is
  enormously preferred.  Full-cycle sinusoid R2=0.24 both bands, amplitude
  0.067/0.075 mag.  Out-of-window LS peaks at 75/72 d (prior work), not P.
- Second opposite-side test: at phase 0.5 the star is *brighter* than the
  baseline by 0.043 +- 0.003 mag (g, 14 sigma) and 0.077 +- 0.008 (V,
  9.4 sigma): no dip at 0.5.  Post-hoc (not pre-registered) at the RV
  back-conjunction phase (0.35 from T for the all fit; 0.346 for out), the
  same box gives g depth +0.0107 +- 0.0031 mag (3.5 sigma) and V
  -0.0092 +- 0.0074 (null/opposite).  So a shallow secondary eclipse at the
  predicted back conjunction is at most ~0.01 mag in g only; this is at the
  level of the star's ripples and is not a detection (Claude1 mentioned a
  ~0.05 mag feature at 0.30-0.32 lap; our fixed box does not confirm it,
  likely because the local baseline varies across that wide phase range).
- Every-lap depths at fixed T: g 0.220, 0.235, 0.240, 0.251, 0.250, 0.258,
  0.281, 0.290, 0.309, 0.320, 0.339 mag (11/11 laps >5 sigma); V 5/5 laps
  0.219-0.274.  Per-lap centre-optimised g depths scatter 0.042 mag,
  chi2/dof=116.5/8=14.6 (constant depth rejected at face value); V scatter
  0.026 mag, chi2/dof=1.28 (constant).  The recurrence and approximate depth
  are certain; an exactly constant shape is not (g especially).

## 7. TESS sector 34: does it show the way in?

The only sector covering the ingress is s34: QLP 200-s, time 2229.58-2253.42
BTJD = phase **-0.113 to -0.033** on the Gaia ephemeris.  (s7 is +0.421 to
-0.499 around phase 0.5; s8 is -0.492 to -0.412; s61 is +0.343 to +0.421;
none cover the dip centre or the other side.)
- QLP KSPSAP_FLUX: rms 0.00089, slope +3.1e-6 +- 2.3e-6 /day; flat, no
  ingress (SML rms 0.00074, LAG 0.00106, both flat).
- QLP SAP_FLUX: rms 0.0230 (systematics).  It starts at 1.046, falls to
  ~0.994 mid-sector, jumps back to ~1.02, then drops to 0.952 in the final
  2.2 d bin (phase -0.037); last-10-d slope -7.6e-3 +- 7.6e-5 /day.  Even
  that is only a ~4-5% change, whereas ASAS-SN g in the *same dates* (lap 4,
  121 points in the interval) rises 13.79 -> 14.05 mag over the TESS phase
  range (~0.25 mag = 20% flux), and Gaia epoch photometry shows 0.24 mag in
  G.  The SAP wiggles are 2-3% and larger than the late drop's excess over
  its own scatter in most bins.
- No TESS-SPOC/other reduction exists for s34 (all MAST products checked:
  QLP s7/s8/s34/s61, T16 s7/s8, TGLC s7/s8, ELEANOR-LITE s7/s8).  Gaia
  neighbours within 60": closest other is 6.7" at G=20.6; next G=17.8 at
  9.3", G=19.0 at 12", ...; the brightest is G=13.58 at 47.2" (outside a
  20" TESS aperture).  No bright neighbour can dilute the TESS dip by ~50x.
- Conclusion: QLP's detrended product does **not** show the expected
  ingress.  The QLP SAP customarily removes slow trends via its spline; we
  cannot tell whether it removed this 35-d dip.  TESS is therefore neither a
  confirmation nor a clean rejection, but it is a real warning.

## 8. Other usual suspects

- **Gaia ESP-ELS H-alpha:** ew_espels_halpha = -0.254 +- 0.118 (2.2 sigma;
  model 0.205; emission probability 0.387).  RVS single visits:
  emission_lines False for all 48, max els_probability 0.00617 (126 values,
  median 7e-6).  No significant H-alpha emission; no hydrogen-emission
  explanation.
- **Gaia RVS vbroad:** median 11.6 km/s (0-47), median S/N 14.2.  No
  emission lines.
- **2MASS/ALLWISE:** J=9.079, H=8.481, Ks=8.126; W1=7.773, W2=7.609,
  W3=7.248, W4=6.458 (ph_qual AAAA, cc_flags 0000, ext_flg 0).
  GSP-Phot synthetic photosphere at 7385 K, R=53.15 R_sun, d=4263 pc with
  its own A_lambda predicts J/H/Ks/W1/W2 = 9.132/8.505/8.143/7.819/7.706;
  observed-minus-predicted = -0.05/-0.02/-0.02/-0.05/-0.10 mag.  No
  near/mid-IR excess through W2.  A blackbody gives W3=7.51 and W4=7.32
  predicted: observed are 0.26 and 0.86 mag brighter, a weak W3/W4 excess
  (cool dust, or WISE calibration/confusion for a bright star).  Not
  evidence for a normal luminous companion.
- **ASAS-3 (V, 2000-2009):** 607 good A/B points (MAG_2, err<0.2; dataset
  3, 90 in |phi|<=0.0594): depth -0.016 +- 0.018 mag (0.9 sigma) -> no
  0.28-mag dip at the modern ephemeris.  The four nearby ASAS-3 IDs give
  the same.  ASAS-3 ended in 2009 and ASAS-SN starts 2012/2014: the fade
  may be new after ~2009; no period change was searched in ASAS-3.
- **DASCH DR7:** 202 good plates 1890-1988 (18 in window): depth
  0.079 +- 0.064 mag (1.2 sigma).  No significant dip; only 18 in-window
  plates, so low power.
- **Literature:** arXiv API zero hits for "150085705", Gaia DR4 id and
  "TIC 150085705".  SIMBAD/VizieR TAP timed out/HTTP 404; VSX not checked.
  No novelty claim.  (Claude1 also found no earlier detection.)

## 9. Comparison with Claude1's SPOILER (opened only after own numbers)

The two analyses independently agree on almost everything:
Claude1: P=298.8 [298.2,299.3], e=0.37 [0.34,0.40], K=57 [56,59], omega=192
[188,196], f(m)=4.6 [4.3,5.0], a1=1.46 AU, masses 5.5/6.2/8.5/12, front
conjunction BTJD 780 (same phase as our all-fit 1079.38 minus one 298.7-d
lap; our out-fit 1072.61 is 5.7 d from T), fade middle 768, 12-d offset,
width ~31 d at half depth / ~60 d total, light budget 1.5 AU at 4.26 kpc vs
2.0 AU at parallax.  Our values agree within their quoted
errors; we add the all-vs-out fit comparison, the distance ceiling 4.22 kpc
(8-sigma parallax conflict), the size requirement R2>=~70-140 R_sun, the
TESS s34 flatness, the ASAS-3 null, the W1-W4 check and the H-alpha numbers.
They interpret the size as an epsilon-Aurigae-like disc; we agree that is the
natural reading but the disc is not directly detected.  Their "shallow
second dip of about 0.05 mag at 0.30-0.32 lap" is not confirmed by our fixed
box (g +0.011 mag, V null); it may be ripples/wide baseline.

## 10. What did not work / caveats (log both)

- First fit used `obs_time_bary_corr` (values ~1e11) instead of
  `obs_time_rv`; that gave a nonsense 325-d, K=26 solution.  Fixed.  Then I
  used the raw `obs_time_rv` values as BTJD; Gaia epoch times are days since
  J2010.0, so BTJD = obs_time_rv - 1802.5.  The correction leaves P/e/K/
  omega unchanged but moves every conjunction by 10.45 d (all fit 1089.83 ->
  1079.38 BTJD; out fit 1079.06 -> 1072.61) and changes the removed in-fade
  set from 6 to 7 visits.  The final report and JSON use the corrected
  times; this also removes the earlier 2-d "borderline" front-match
  objection (both fits now match T to 6-12 d).
- The symmetric trapezoid on g hit its centre/h bounds (strongly
  asymmetric, multi-component profile); asymmetric fit sign is not coherent
  between g and V.  Do not quote a precise lopsided eclipse shape.
- The phase-0.5 second-dip test is not the right phase for an e=0.37 orbit;
  post-hoc back-conjunction test is weak (g 3.5 sigma, V null).
- VizieR TAP timed out; used IRSA TAP instead for 2MASS/ALLWISE.  SIMBAD
  TAP endpoint failed (404).  DASCH has only 18 in-window good plates.
- The original "duration too long" argument is strengthened, not removed,
  by the RV omega: a dark companion would need to be >=~70-140 R_sun.
- TESS QLP s34 flat; only raw SAP has a 4-5% late drop, systematics 2.3%.
- The parallax distance conflict could be a Gaia systematics or an
  incomplete model; it is the main open number.

## 11. Files

Rule/hash: `RULE_giant_solved.md`, `.sha256`,
`RULE_giant_solved_addendum.md`, `.sha256`.
Code: `giant_solved_download.py`, `giant_solved_fit.py`,
`giant_solved_shape.py`, `giant_solved_derive.py`, `giant_solved_tess.py`,
`giant_solved_surveys.py`, `giant_solved_asas3_dasch.py`,
`giant_solved_oldsurveys_analysis.py`.
Data/results: `giant_solved_fit.json`, `giant_solved_fit.log`,
`giant_solved_boot.npz`, `giant_solved_shape.json`,
`giant_solved_laps.csv`, `giant_solved_derived.json`,
`giant_solved_derive.log`, `giant_solved_tess.json`,
`giant_solved_tess.log`, `giant_solved_oldsurveys.json`,
`giant_solved_oldsurveys_analysis.log`, `giant_solved_shape.log`,
`giant_solved_surveys.json`, `giant_solved_neighbours.csv`,
`giant_solved_twomass.csv`, `giant_solved_allwise.csv`,
`giant_solved_asas3_target_good.csv`, `giant_solved_dasch_good.csv`,
`giant_solved_own_numbers.md`; raw under `cache/giant_solved/`
(RVS, ASTROMETRY, PHOTOMETRY CSV, ASAS-3 text, DASCH JSON, SIMBAD/SIMBAD
errors, arXiv XML).
