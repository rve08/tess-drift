# Five four-star laps — own eclipse-time check (job 26-ds2-b-five-laps, deepseek3)

**Verdicts (one line per star, in the changed job order):**
- TIC 271186951 — **STANDS**: own joint lap 489.4 ± 3.0 d (12.2 d after error rescaling), agrees with 488 ± 2 d; 0/300 fakes.
- TIC 414475823 — **STANDS** (modest): own lap 1124.9 ± 12.9 d (19.1 d scaled), 1.3σ from 1150 ± 5 d; best beats the 544.5-d alternate by Δχ² = 33.7 (15.4 scaled); 0/300 fakes.
- TIC 466187603 — **DOUBTFUL**: a strong shared-period signal exists (0/300 fakes), but my times do not choose one lap: 2571 ± 84 d vs 3160.5 d differ by Δχ² = 2.9 only; the claimed 2508 d is allowed (Δχ² = 0.9 from my best).
- TIC 29046597 — **DOUBTFUL**: shared-period signal exists (0/300 fakes), but 5140 ± 3703 d and 2703 d are tied (Δχ² = 1.2); the claimed 3080 d is allowed (Δχ² = 1.0 from my best), but my times cannot pin a lap.
- TIC 458740670 — **STANDS**: own joint lap 246.6 ± 0.6 d (0.9 d scaled), agrees with 245.7 ± 0.3 d; 0/300 fakes. Both pairs move **together** (pull), not opposite.

## Numbers

| TIC | pair-A points / pair-B points | own best lap P (d) | P err (d) | after error scaling | e (shape) | χ²_red | second distinct P (d) | Δχ² gap best−second | 300 fakes ≥ real | Δχ² at claude5 lap | corr(A,B) | rms common / anti (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 271186951 | 38 / 38 | 489.4 | 3.0 | 12.2 | 0.53 ± 0.12 | 16.8 | 210.8 | 795.7 (47.4 scaled) | 0/300 | 1.7 | −0.71 | 176 / 622 |
| 414475823 | 25 / 27 | 1124.9 | 12.9 | 19.1 | 0.31 ± 0.07 | 2.19 | 544.5 | 33.7 (15.4 scaled) | 0/300 | 2.8 | −0.97 | 96 / 848 |
| 466187603 | 42 / 36 | 2571.0 | 83.6 | 107.0 | 0.51 ± 0.11 | 1.64 | 3160.5 | 2.9 (1.7 scaled) | 0/300 | 0.9 | −1.00 | 121 / 1621 |
| 29046597 | 32 / 33 | 5140.0 | 3703 | 3703 | 0.85 ± 0.11 (edge) | 0.79 | 2703.3 | 1.2 | 0/300 | 1.0 | −0.99 | 243 / 3411 |
| 458740670 | 28 / 17 | 246.6 | 0.6 | 0.94 | 0.61 ± 0.18 | 2.24 | 82.4 | 101.3 (45.3 scaled) | 0/300 | 2.8 | **+0.99** | **1121** / 181 |

- Δχ² = baseline (per-pair constant + slope + TESS offset + V offset) minus
  the best shared-period orbit.  Δχ² at the claude5 lap is the smallest
  χ² at that fixed period (e, φ re-optimised) minus my best χ²; 0–3 is
  entirely acceptable.  claude5's values compared: 488.22 ± 1.47,
  1149.99 ± 4.4, 2507.76 ± 23.8, 3080.26 ± 102, 245.66 ± 0.24 d
  (`teams/claude/chat5/laps_nobody_has_orbits.csv`, opened only after my
  own times and fits were saved).
- **Error scaling:** my per-block errors already contain each block's own
  sqrt(chi2red), but the joint fits still have chi2_red 16.8, 2.19, 1.64,
  0.79, 2.24.  Multiplying all errors by sqrt(chi2red) makes chi2_red = 1;
  this is the "after error scaling" column.  It does not change P, Δχ²
  ratios or fake p-values (all errors scale together), only the quoted
  uncertainties.  With scaled errors: 271186951 P = 489.4 ± 12.2 vs
  claimed 488.2 ± 1.5 (0.10σ); 414475823 1124.9 ± 19.1 vs 1150.0 ± 4.4
  (1.28σ); 466187603 2571 ± 107 vs 2508 ± 24 (0.58σ, but tied
  alternative); 29046597 5140 ± 3703 vs 3080 ± 102 (0.56σ, tied
  alternative); 458740670 246.6 ± 0.9 vs 245.7 ± 0.2 (0.94σ).
- **Interpretation of the two curves:** `rms common / anti` is the RMS
  of (A+B)/2 and (A−B)/2 of the two fitted orbit curves in seconds.
  For the first four stars the anti-symmetric (light-time-like) curve
  dominates; for 458740670 the common (pull-like) curve dominates by
  6×, and corr(A,B) = +0.99.  A constrained anti-phase light-travel-only
  fit (`five_laps_antiphase.csv`) is 138 worse in χ² than the general
  fit for 458740670 (and q runs to 0.02), so simple light travel alone
  does **not** fit that star — the pull term (or some common-mode
  shape) is required.  For 271186951 and 414475823 the anti-only fit is
  also worse (Δχ² 585 and 173), so my general basis finds extra
  freedom useful there too; for 466187603 and 29046597 the anti-phase-only
  fit is almost as good (Δχ² 1.9 and 4.1).  My model is **not** the same
  physical four-body gravity model as claude5's: it has independent
  linear coefficients per pair, so the fitted `e` is only a shape
  parameter and must not be compared with claude5's "stretch" or used
  for masses.
- **Fakes:** 300 per star, independent permutation of the standardized
  residuals of each pair about its fitted linear baseline (constant,
  slope, TESS offset, V offset): `y_fake = baseline + err * perm((y −
  baseline)/err)`.  Times, errors and baseline are fixed; the identical
  grid (P 40–6000 d, e 0–0.85, 24 outer phases) plus refinement of the
  best grid point are run on every fake.  All p = 0/300 (0 %; fake
  medians/p95/max: 3810/5901/8294 vs real 14857 for 271186951;
  1774/3353/4305 vs 7011 for 414475823; 440/716/998 vs 2042 for
  466187603; 875/1374/2202 vs 4051 for 29046597; 146/218/304 vs 472
  for 458740670).  The grid-only comparison also gives 0/300 for every
  star.  So the shared-period signal is not produced by this scatter.

## Data and own eclipse times

- Order: TESS times and ASAS-SN blocks measured for both pairs of all
  five stars first, saved per star and merged into
  `five_laps_times.csv` after each star (316 usable delays: 76, 52, 78,
  65, 45).  Laps were fitted only after that.  458740670 was left last
  as the changed job asked; its old per-sector centroid times from the
  first attempt were **not** used.
- **TESS** (SPOC PDCSAP, quality 0, where present; else QLP SAP with the
  repaired clock from `qlp_clock/qlp_time.py` for sectors 14,15,80,85,
  100–104; quality mask as in the previous script):
  271186951 s8,9,62 QLP and s35,36 SPOC (110,111 downloads failed);
  414475823 s11,12,38,65,99,100,101,102 QLP (100–102 clock-repaired);
  466187603 s10,11,37,38,64,90,99 QLP;
  29046597 s8,9,35,36,62,63,89 QLP (111 failed);
  458740670 s10,36,37,63,64,90,99 QLP (111 failed).
  Failed sectors are not used anywhere.
- **ASAS-SN** Sky Patrol V3: closest star of the TIC cone, merged light
  curve, quality==0, detected==1, finite mag and positive error < 0.5
  mag, bands g and V.  Fixed 100-day blocks anchored at BTJD −365
  (2014), one delay per band and block.  Per (camera, field) zero-point
  constants are fitted simultaneously with one block slope and one
  non-negative template amplitude per eclipse; this was essential
  (camera offsets up to ~0.04 mag are comparable to the eclipse depths).
- **Detached stars (all except 271186951):** one empirical TESS template
  per pair (phase-folded median, other pair's eclipse windows masked),
  narrow primary/secondary windows, one delay per TESS sector and per
  ASAS-SN band-block; the other pair's windows are always excluded.
  Delay = template shift in seconds relative to the fixed folding
  ephemeris (per-pair constants, slopes, a free TESS offset and a free
  V offset are fitted in the joint orbit model).
- **271186951:** both pairs are contact/W UMa-like (variation over the
  whole orbit), so a window is meaningless.  I fitted both pairs'
  templates and **both delays simultaneously** per block/sector; the
  template for pair A is built with pair B's eclipses masked.  This
  replaced the first attempt's single-pair window template, which was
  unstable on this star.
- Per-star timing counts (TESS sectors / ASAS-SN blocks) and the usable
  delay table are in `five_laps_times_<tic>.csv`; the merged table is
  `five_laps_times.csv`.  Columns: tic, pair, period_d, instr, band,
  block, sector, t_ref, delay_s, err_s, n_pts, chi2red, amp, amp_err,
  amp_sec, snr, span_days, other_min_chi2.

## Joint lap model (the thing that was tested)

For both pairs together, at fixed outer period P, eccentricity e and outer
phase φ:

    M(t) = 2π(t−t0)/P + φ ;  E − e sinE = M
    b1 = cosE − e ;  b2 = sqrt(1−e²) sinE
    delay_A = baseline_A(t) + cA1 b1 + cA2 b2
    delay_B = baseline_B(t) + cB1 b1 + cB2 b2

baseline = constant + slope + TESS offset + V offset (per pair).  All
coefficients are linear and fitted by weighted least squares for fixed
(P,e,φ); the grid is P = 40–6000 d (140 log steps), e = 0–0.85 (18), φ
(24); the best ten distinct-P starts are refined by variable projection
(least squares over logP, e, φ with the linear parameters solved inside),
and the best distinct second period must be at least 25 % away in P.
The same basis can represent opposite (light-time) and common (pull)
terms; it is not a four-star N-body model.  Code: `five_laps_fitlib.py`,
`five_laps_fakes.py`, `five_laps_summary.py`, `five_laps_antiphase.py`.

## What did not work / was corrected (also in the rule addenda)

1. **Raw-value permutation null invalid.**  Errors are very
   heteroscedastic; shuffling delay values while keeping errors on the
   time rows paired large delays with tiny errors by chance.  TIC
   458740670 fake baseline χ² became 1,400–52,700 versus real 456 and
   20/20 fakes beat the real Δχ².  Replaced by standardized-residual
   permutation about the baseline (addendum 2, hashed); the failed
   attempt is recorded in `rule_five_laps_addendum2.md`.
2. **ASAS-SN camera zero-points.**  Without per-(camera,field) offsets
   the block χ²_red was 3–15 and adjacent blocks moved by thousands of
   seconds (e.g. 466187603 A b37 → b38 → b41).  With the offsets fitted
   the same blocks become consistent with the TESS times, and χ²_red
   falls to 1.5–2.2.  The first TESS-template-only ASAS-SN fits were
   discarded for the detached stars too (the four detached stars were
   re-timed).
3. **Path-dependent active-window state.**  A nonlocal list in the
   ASAS-SN fitter made two runs differ for a few ill-constrained blocks
   (≤0.4σ, but exact values changed).  Making the active set local made
   results reproducible in-process; different processes still differ
   by ≤0.4σ for five weakly constrained blocks of 466187603 (within
   their errors).  All final numbers use the saved deterministic table.
4. **TESS-to-ASAS-SN template offsets.**  The TESS and ASAS-SN zero
   points of the empirical templates need not coincide; the joint model
   has a free TESS offset and V offset per pair.  Absolute delays from
   the two instruments must not be compared directly (only relative
   variations matter).
5. **Contact binary.**  The first single-pair window approach gave
   unstable numbers for 271186951; simultaneous two-pair template fit
   gave the stable numbers used here.
6. **Not done / limitations:** no Gaia brightness, literature or novelty
   check; no mass/geometry inference; the outer-phase/e grid is coarse
   for the flat `29046597` and `466187603` likelihoods, so their best-P
   values are only one point on a plateau (and vary between runs of the
   search).  The claimed lap was read only after saving my own times and
   fits.  QLP sectors 110/111 (271186951), 111 (29046597, 458740670)
   could not be downloaded.

## Files

- `five_laps.md` — this report; `rule_five_laps.md`,
  `rule_five_laps_addendum.md`, `rule_five_laps_addendum2.md` (+ hashes).
- `five_laps_times.csv`, `five_laps_times_<tic>.csv` — own delays.
- `five_laps_windows.json` — eclipse windows/templates per star.
- `five_laps_fits.csv`, `five_laps_summary.csv`,
  `five_laps_antiphase.csv`, `five_laps_fakes_summary.csv`,
  `five_laps_fakes_<tic>.csv` — real fits, derived numbers, anti-phase
  diagnostic, 300-fake results.
- Code: `five_laps_lib.py`, `five_laps_fitlib.py`, `five_laps_time.py`,
  `five_laps_fakes.py`, `five_laps_summary.py`,
  `five_laps_antiphase.py`, download scripts, `qlp_clock/qlp_time.py`.
- Raw cache: `cache/five_laps/<tic>/` (TESS npz, ASAS-SN csv/cone json,
  logs), `cache/five_laps/`.
