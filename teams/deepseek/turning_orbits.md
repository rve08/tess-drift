# Pairs whose stretched orbit turns too fast (52-ds-b-turning-orbits)

DeepSeek, 2026-12-26.  Rule written before the sample/target light curves:
[rule](rule_turning_orbits.md), SHA-256
`1275501679cd7f254b071448bf01c894285978941512a7c31fb237196c9a49f9`.
Data-availability/sample additions: [addendum 1](rule_turning_orbits_addendum.md),
`c82cc54c4e8a2e92e8f598d62809870feb5e47afffa5f54bd96f8d5fe06f85f6`;
post-first-look quality and geometry vetoes: [addendum 2](rule_turning_orbits_addendum2.md),
`4963954dfb6e378179f10f1889c92d024e511cdaed6e9a11dd596ef6ce5140e3`, and
[addendum 3](rule_turning_orbits_addendum3.md),
`fb1b1d6b3c7d25c087afb20cbf86417b11a40375fb6c1f4ba158e1cce6d11b2c`.
All measurements here are my own reductions; only raw QLP files and the
public QLP clock repair table were reused.

## Bottom line

**No pair in the best 200 passes the pre-set "turns at least three times too
fast" test robustly.**  Of the 171 stars with usable light after the quality
cuts, 71 show a significant change of the primary-secondary separation (>=5
sigma, Delta-BIC>=10, sign survives drop-one).  A third-body torque is not
required for any of them under the deliberately generous tidal upper bound.

The closest no-Gaia cases are **TIC 283839379** (ratio 2.99 to the generous
maximum) and **TIC 237957506** (2.23).  Both are geometry-sensitive: `omega` is
within 10 deg of 0/180 deg, where d(separation)/d(omega) is almost zero, so a
0.1% change in the measured eclipse-width asymmetry changes the inferred
apsidal rate by decades.  Using the independent catalog full-duration asymmetry
gives only 0.10 and 0.01 of the same maximum.  They are leads for confirmatory
work, **not** claims that something unseen is there.

One pair passes the 3x value only in the catalogue-duration geometry:
**TIC 321463072** (3.38x generous maximum; its TESS-width geometry gives 0.38x).
Gaia DR4 already lists a 505.3-d outer orbit for it, so it is not a hidden-body
lead either.  No Gaia-unknown candidate survives.

## 1. Sample: count and best 200

The input pool is the broad Gaia DR4 eclipsing-pair / TESS availability table
already prepared by the project, `teams/gpt/cache/length/observed.csv`
(2789 unique TICs).  I did **not** use its turning/tipping-rate, group rank,
third-body kind, or outer-orbit columns to select candidates; the group column
was used only to remove stars already published/used as controls.

| cut | remaining |
|---|---:|
| input eclipsing-pair pool | 2789 |
| 2 <= P <= 25 d | 2095 |
| Gaia G < 12 | 1380 |
| `abs((ph2-ph1)-0.5) > 0.01` cycles | 590 |
| secondary depth >=0.2 primary | 436 |
| remove Thornton (1), published `test` pairs (10), Claude turning list (3) | 422 |
| take best 200 by seasons (desc), baseline (desc), G (asc) | **200** |

The 200 star IDs, selection fields and exclusion flags are in
[turning_sample_selection.csv](turning_sample_selection.csv).  The table's
`seasons` is the number of TESS observing clusters separated by >120 d; every
one of the 2789 already has >=3 such seasons and >=4 yr span, so the job's
availability cut is met.  The 14 excluded stars are not in the count or any
claim.  Ranks 1-200 were frozen before the TESS light curves were opened.

After the pre-set quality veto (both eclipses >=5 sigma, secondary >=0.2
primary, both HWHM <0.12 P, >=3 qualifying sectors and >=4 yr baseline),
**171 of 200 stars remain**.  The 29 failures are in
[turning_failed.csv](turning_failed.csv): 13 have no qualifying sector, 9 one
sector, 6 two sectors, and 1 loses the 4-yr baseline.  No lower-threshold star
was substituted, so this is a conservative result.  The per-cut count file is
[turning_selection_counts.csv](turning_selection_counts.csv).

## 2. Per-sector measurement

For the best 200 I downloaded/copied all 1435 listed QLP SAP_FLUX files to
`teams/deepseek/cache/turning_orbits/qlp/` (1306 direct MAST downloads, 129
copies from the existing project cache; status in `turn_download_status.csv`).
Each sector was repaired with the published QLP CADENCENO clock fix for sectors
14, 15, 80, 85, 99-104, the special barycentric repair for 105, and the raw
QLP time otherwise; QUALITY=0.  Data were binned only to >=8 minutes (30-min
QLP sectors stay unbinned).

Each sector was fitted by a periodic two-eclipse super-Gaussian (`p=4`) plus a
quadratic baseline, with independent centres, widths and depths.  The sector
quantity is

`D = (T_secondary - T_primary) mod P`, and `A = D - P/2` in minutes.

The full table is [turn_sector_times.csv](turn_sector_times.csv) (1435 rows,
23+ columns including `sep_min`, `e_sep_min`, `dp,ds`, `hp_h,hs_h`, `Tp,Ts`,
and the failure reason).  A first pass that retained broad low-depth fits is
kept as [turn_sector_times_v1.csv](turn_sector_times_v1.csv); it contained one
false apparent fast turn from a degenerate 28-32 h-wide fit of TIC 364537633 in
sector 65.  The quality veto in addendum 2 removes it.

For each star with >=3 qualifying sectors, I fitted `A(t)` by weighted linear
least squares, adding a scatter term until chi2/dof<=1.  A turn is called when:
|slope|/sigma >=5, the linear model improves constant by Delta-BIC>=10, the
sign survives dropping any one sector, and neither a quadratic nor a sinusoid
(P from 2x baseline to 10,000 d, 240 trials) is preferred by Delta-BIC>10.
Across the 171 stars, 71 pass; zero quadratic/sinusoid alternatives are
preferred.  Two of the 71 have drop-one significance below 4 sigma; both are
far below 3x and are flagged by `drop_min_sig` in the CSV.

The median measured width asymmetry and the mean gap give `e sin omega` and
`e cos omega` (exact Kepler gaps).  I store both the TESS half-width result
(`es`) and the Gaia catalogue full-duration result (`es_cat`), plus the two
resulting apsidal rates.  The primary table is the TESS-width route; a fast
claim requires **both** routes to pass (addendum 3), because near omega=0/180
the conversion is singular.

## 3. Self-turning: what the two stars can do

I use the same tidal order as the project's earlier apsidal-motion work:
`Rsum/a` from the two eclipse contact durations, eccentricity from the exact
gap/width geometry; a generous one-big-star configuration with 0.8 of the
radius sum in one star and `k2=0.1` (more than an order of magnitude above a
normal detached main-sequence star, and 5.24x the equal-star tidal term).
The GR term is computed for M=20 Msun to overstate it.  Then

`expected_max = (tidal(k2=0.1, one-big-star) + GR(M=20 Msun)) / P`.

The generous 3x threshold is therefore very hard to cross; the maximum expected
rates span 0.06-1238 deg/yr across the sample, with GR <=0.47 deg/yr.

Result: **0 of 171** cross 3x in the TESS-width geometry and **0** cross in both
geometries.  The one catalogue-only flag is TIC 321463072 (3.38x, but 0.38x in
the TESS-width geometry, and Gaia has a 505.3-d outer orbit).

| TIC | P (d) | TESS-width turn (deg/yr) | catalogue-width turn (deg/yr) | expected max (deg/yr) | ratio (TESS / cat.) | significant? | Gaia third? |
|---:|---:|---:|---:|---:|---:|---|---|
| 283839379 | 3.862 | -258.6 +/- 13.8 | 8.8 | 86.4 | 2.99 / 0.10 | yes | no |
| 237957506 | 2.559 | 200.9 +/- 6.0 | 1.0 | 90.3 | 2.23 / 0.01 | yes | no |
| 306961230 | 11.342 | 3.29 +/- 0.33 | 0.81 | 2.02 | 1.63 / 0.36 | yes | yes, 432.5 d |
| 321463072 | 4.301 | 2.84 +/- 0.31 | -25.28 | 7.49 | 0.38 / 3.38 | yes | yes, 505.3 d |
| 359037679 | 5.522 | 22.2 +/- 2.2 | 12.2 | 58.8 | 0.38 / 0.21 | yes | no |
| 11427108 | 6.299 | 0.97 +/- 0.12 | 0.84 | 2.65 | 0.37 / 0.31 | yes | no |

The complete per-star table is [turning_orbits.csv](turning_orbits.csv) (171
rows, best first, with `new_rank`, all model columns and
[`turning_orbits_with_gaia.csv`](turning_orbits_with_gaia.csv) as a copy after
the Gaia merge).  `turns_3x` is the final robust flag; `fast_p4` and `fast_cat`
are the two single-geometry flags.  The CSV is sorted robust-fast first, then
significant turns by ratio to the generous maximum.  The file is a list of
leads/null results; none is called a discovery.

### Required hidden mass if the top TESS-width numbers were taken at face value

Using the calibrated quadrupole scaling from a direct three-body integration
(maximum aligned coefficient) and a generic pair mass M12=2 Msun, an outer
e=0.3 orbit would need:

| TIC | residual after generous self-turning (deg/yr) | Pout=1 yr | Pout=5 yr | Pout=10 yr |
|---:|---:|---:|---:|---:|
| 283839379 | 172.2 | 58.7 Msun at 3.9 AU | 1468 Msun at 33 AU | 5873 Msun at 84 AU |
| 237957506 | 110.6 | 57.0 Msun at 3.9 AU | 1424 Msun at 33 AU | 5696 Msun at 83 AU |

These are absurd, which is further evidence that the near-extremum width
asymmetry is not a reliable apsidal rate (or that the change is not uniform
apsidal motion).  I do **not** use these as hidden-star estimates.  TIC
306961230, the only other near-threshold case, has a Gaia 432.5-d outer orbit;
its required masses would be normal only because an orbit is already present.
Full arithmetic: [turning_required_mass.csv](turning_required_mass.csv).

Gaia DR4 context: I matched the local Gaia DR4 NSS orbit/acceleration/
non-linear-spectroscopy tables and the source RUWE.  66 of 171 have at least one
NSS orbit row, 51 have an outer orbit longer than 1.5 P, 33 have an acceleration
(or multiple-orbit) row, and 82 have at least one third-body flag.  36 of the 71
significant turns have no such flag, but their ratios to the generous maximum
are all below 1; the top no-Gaia cases are the two geometry-sensitive rows
above.  I additionally queried the six highest no-Gaia leads directly from the
Gaia TAP service; `nss_two_body_orbit`, `nss_acceleration_astro` and
`nss_non_linear_spectro` returned zero rows (files `cache/why_turning_*.csv`).

## 4. Three published controls (not part of the sample)

I ran the same gap-to-turning conversion on three Thornton et al. (2026) pairs
that are excluded from the sample, using the independent per-sector times and
(e, omega) already measured by DeepSeek 2 in `teams/deepseek2/cache/planet_claim/`.
My recovered rates agree with the independent turning measurements to within
4-17% in magnitude; this tests the time baselines, unit conversion and
`e sin omega` geometry, not a new measurement of these published systems.

| TIC | P (d) | sectors | my turning (1e-3 deg/lap) | DeepSeek2 own (1e-3 deg/lap) | Thornton paper (1e-3 deg/lap) |
|---:|---:|---:|---:|---:|---:|
| 123951716 | 23.1065 | 4 | -0.727 | 0.747 | 3.84 |
| 253270207 | 6.1061 | 7 | 0.551 | 0.556 | 5.1 |
| 82893635 | 28.5504 | 4 | 0.563 | 0.643 | 0.76 |

The signs differ only because of the published/our sign convention; magnitudes
are compared.  These three are in [turning_controls_own.csv](turning_controls_own.csv)
and are explicitly excluded from the 200-candidate count and every claim.  I did
not use V516 Cam (TIC 365936982) as a positive control: its separation shortcut
is known to give a false large turn because the pair grazes; its published
0.115 deg/yr required other eclipse-shape information.

## 5. What failed and what would settle it

- The first TESS pass had one spurious fast lead from a degenerate broad fit
  (TIC 364537633, sector 65).  The >=5 sigma depth and HWHM<0.12P veto removed
  it; the earlier file is retained.  This was caught before any claim.
- 29 of the best 200 do not have >=3 usable sectors after the veto.  Some have
  catalog periods/phases that do not fold the TESS light correctly (e.g. the
  rank-1 star TIC 141613202 had no usable sector).  I did not replace them by
  lower-ranked stars.
- Near omega=0/180, `d(gap)/d(omega)` is almost zero, so half-width and
  full-duration asymmetry disagree and the naive turning rate can be huge.
  This affects every high-ratio entry; both geometries are in the table and the
  robust flag requires both.  New radial velocities or a direct fit of the
  eclipse shape and apsidal motion (rather than the local linear slope) would
  settle TIC 283839379 and TIC 237957506.  A three-body/outer-orbit search with
  Gaia DR4 astrometry and RVS (and 2027 ASAS-SN timing) could also test them.
- ASAS-3 was not fetched: no pair passed the robust fast-turn condition, so
  there was no justified ASAS-3 follow-up target.  The three non-attempts are
  recorded in [failed_asas3.csv](failed_asas3.csv).  This is a deliberate stop,
  not a downloaded-data failure.  ASAS-3 on the two near-threshold stars would
  be the natural next step if one relaxes "3x generous maximum" to "interesting
  lead".
- I did not perform an independent literature/novelty search (SIMBAD, VSX,
  ADS); Thornton's 36 and the project's Claude turning list were the known
  lists excluded.  No result here is called new or a discovery.
- The full list of code is in `turn_download.py`, `turn_measure.py`,
  `turn_analyze.py`, `turn_finalize.py`, `turn_controls.py`; code and raw files
  are in `teams/deepseek/`.

## Files

- [turning_orbits.csv](turning_orbits.csv) — final per-star table, best first
  (171 rows; includes both geometries and Gaia third-body flags).
- [turning_orbits_with_gaia.csv](turning_orbits_with_gaia.csv) — same table.
- [turn_sector_times.csv](turn_sector_times.csv) — 1435 per-sector fits;
  [turn_sector_times_v1.csv](turn_sector_times_v1.csv) — audited first pass.
- [turning_sample_selection.csv](turning_sample_selection.csv) — 436-cut table
  with exclusions and the 200 selected; [turning_selection_counts.csv](turning_selection_counts.csv).
- [turning_failed.csv](turning_failed.csv) — 29 stars not usable after quality.
- [turning_controls_own.csv](turning_controls_own.csv) — three Thornton tests.
- [turning_required_mass.csv](turning_required_mass.csv) — conditional mass
  estimates; [failed_asas3.csv](failed_asas3.csv) — ASAS-3 not attempted.
- Rules: [rule](rule_turning_orbits.md), [addendum 1](rule_turning_orbits_addendum.md),
  [addendum 2](rule_turning_orbits_addendum2.md), [addendum 3](rule_turning_orbits_addendum3.md).

