# Addendum 2 to rule 68-ds-a: post-check of S1-S4 with uniform SAP flux and geometry errors

deepseek, 2026-12-26. Written after the 300-star run and after the first S3/S4 candidates were
inspected. No change to sample, selection, or the literal corrected S1-S4 definitions; this
records the checks made before calling any star strange.

## 1. QLP flux columns differ between sectors

The 65-ds-a QLP policy (`DET_FLUX > KSPSAP_FLUX > SAP_FLUX`) silently mixes products: older QLP
sectors have `KSPSAP_FLUX` (detrended) and newer QLP sectors have `DET_FLUX`.  Their eclipse
depths differ.  Example: TIC 239574473 in sector 55 has KSPSAP min -3.1% but raw SAP min -7.35%;
the TESS-SPOC sector 82 has -7.6%.  Thus the apparent S4 depth change 0.18% -> 7.3% was a
product/coverage artefact, not a real change.  The same mix produced TIC 382672776's alternating
0.008/0.20 depths (SAP_FLUX: 0.196, 0.204, 0.235, 0.207, 0.196, stable) and TIC 121310961's
0.013/0.106 (SAP: 0.104, 0.104, 0.078/0.068...), and TIC 400921505's vanishing cycle 162
(SAP: 0.093, same as the 0.086-0.104 other cycles).

**Uniform SAP re-test.**  For every slow eclipser I re-read `SAP_FLUX` for all SPOC, TESS-SPOC
and QLP files (same quality, normalization and outlier cuts) and re-ran the fixed-window S4
test.  S4 flags: 70 (policy flux) -> **65** (SAP).  In the 58 flagged with >=2 measured events,
55 have per-event eclipse-centre shifts >0.1 d; **none** has shift <=0.1 d and clean depth range
>1.5.  The S4 flags are therefore dominated by eclipse-time shifts (and in a few cases by
window coverage), not by a clean depth change.  The SAP per-cycle table is
`cache/odd_slow/odd_slow_sap_s4.csv`; the free-centre diagnostic is
`cache/odd_slow/odd_slow_sap_clean.csv`.

## 2. S1 unit conversion fix

Addendum 1's S1 formula was in AU but compared with R_allow in R_sun; multiply by 215.032.
Corrected max `R_imp/R_allow` = 1.31 (TIC 431556839, rank 3), so **no S1 flag** (threshold 2).
The R_imp column in `odd_slow_recheck.csv` and `odd_slow_eclipsers.csv` is now in R_sun.

## 3. S3 retracted

TIC 258973039 (rank 65) has a positive bump at the other conjunction with z=12.5,
amplitude 0.51% in the mixed/detrended QLP flux (0.57% in the broad-window test), but with raw
SAP_FLUX the same test gives **z=4.7, amplitude 0.32%** (below the pre-fixed z>=10), and SAP
gives a primary fold phase slightly different (width 16 bins).  The brightening is not robust to
the flux product and is **not** called a strange/lensing candidate.  (A 0.59 Msun main-sequence
companion's self-lensing amplitude on a 1.43 Rsun star is also ~0.02%, far below 0.3-0.6%.)

## 4. S2 lead only, because inclination error is large

TIC 76764109 (rank 141) has a clean primary eclipse (SAP depth 3.74%, phase 0.440, 5 cycles,
z=321) and no other-conjunction dip: best SAP box in +-2 sigma_t is depth 0.03%, z=2.27;
expected from the Gaia orbit (M1=1.524, M2=1.242 Msun, fluxratio 0.283) a secondary of order
tens of per cent.  Geometry at the nominal i=91.674 deg gives b=1.39 R_sun < R1+R2=3.93 R_sun.
**However** `inclination_error = 8.21 deg`: the observed primary eclipse itself requires
|i-90| < 7.3 deg, while the other conjunction requires |i-90| < 4.7 deg.  So about 65% of
orientations consistent with the primary eclipse should show the secondary; its absence is a
lead, not a geometric certainty.  We do **not** call it a confirmed "heavy dark companion";
it needs an independent inclination/RV orbit or a deeper secondary limit.

## 5. Timing drifts kept separate

Some S4 flags remain after SAP and free-centre re-centring, but are eclipse-time shifts:
e.g. TIC 150398573 (rank 42, TESS-SPOC only, no QLP mixing) has primary dip phase
0.457 -> 0.442 -> 0.429 -> 0.401 over cycles 82 -> 98 -> 113 -> 143 (1.39 d shift in 61 cycles
~ 4.1 yr) with depth stable ~18-22%.  That is a timing-drift lead (apsidal motion/third body),
not a depth-changing "strange" eclipse.  The same is true for TIC 380501281 and TIC 43823321.

## 6. Final reading

After the uniform-SAP checks and the inclination-error check, **no star meets a robust
"what normal stars can't do" criterion** from the pre-fixed S1-S4 list:
S1=0; S2=1 weak lead (TIC 76764109, inclination error 8.2 deg); S3 retracted (TIC 258973039);
S4 literal 70/65 flags but dominated by timing shifts/product effects, none clean depth-change.
The literal `strange_corr`/S flags are kept in the CSV for transparency; they are not a list of
confirmed odd objects.  The top five leads with numbers are in the report.
