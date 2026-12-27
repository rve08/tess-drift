# 28-ds2-b-gaia-sweep: Gaia `EPOCH_PHOTOMETRY` search for dark discs

**Complete.** All **3444** stars of `teams/claude/code/dark_disc_sweep/sample.csv`
were downloaded and analysed (3444/3444 status `ok`; raw files saved per star).
The pre-registered rule recovers **both known controls by themselves**:
TIC 135917659 = Gaia 5404908173836312448 and V339 Cas = Gaia 427087807010098048.
It also produces **50 raw threshold hits** (48 new stars plus the two controls).
Vetting every faint point shows that almost all are ordinary variable stars:
after checking Gaia short-period EB solutions and all-lap faintness, **one new
candidate remains** (Gaia 5593826360487373696) and one **weak single-dip lead**
(Gaia 3051609624280753664).  No dark-disc claim is confirmed here; the one new
candidate needs independent follow-up.

Rule: `RULE_gaia_sweep.md`, SHA-256
`3b5dd59f73728d29e0f257b9f2484d7a71941e6719282973fe7dc1fb893d257d`
(logged in `LOG.md` before the bulk download).

## 1. What was run

- **Sample/order:** 3444 unique Gaia DR4 source_ids.  In queue order: part 1
  (446), part 2 with sr < 0.03 (1013), part 3 (1035), remaining part 2 (200),
  part 4 (750).  `gaia_sweep_queue.csv` records the priority of each star.
- **Data:** Gaia DR4 DataLink `EPOCH_PHOTOMETRY`, one numeric source_id per
  request, `RELEASE=Gaia DR4`, `RETRIEVAL_TYPE=EPOCH_PHOTOMETRY`,
  `FORMAT=csv`.  Raw outputs are in `cache/darkdisc/gaia_sweep/raw/<source_id>.csv`
  (3444 files).  Times were converted from days since J2010 to BTJD by
  subtracting 1802.5; `g_flux`, `g_flux_error`, `bp_flux`, `rp_flux` are used.
- **Concurrency/restarts:** four single-source requests in parallel for the
  main run (about 8.5 stars/min; 6.6 h).  The program appends a result after
  every star, writes result/candidate lists after every 200 stars, and reuses
  valid raw CSVs on restart.  Near the end the server returned HTTP 503 and
  the program stopped as instructed (`STOPPED_SERVER_ERROR.txt`); after
  confirming the server answered again I resumed the remaining 29 stars with
  two workers.  Final result: **3444 ok, 0 failed** (`gaia_sweep_failed.csv`
  has only its header).  Five early connection failures were retried
  successfully on resume.  No ASAS-SN or other external catalogue was queried
  for this job.
- **Detection:** direct reimplementation of Claude's `find.py` box search in
  the folded Gaia orbit (period within 4 Gaia period errors, 300 bins, box
  width 0.3-12% of a lap; weights `s_i=max(g_flux_error/median, 0.5*MAD, 0.002)`).
  A raw FIND requires `sn>8`, depth `D>=0.04`, the same dip in `>=2` covered
  laps and `>=80%` of covered laps, width `L/lim>2.5` (the find.py normal-star
  limit `lim=4R/v`), the date within `0.04+0.25 L/P` of a Gaia conjunction
  (`nu_t`), and simultaneous BP and RP dimming (`d_BP,d_RP>0.4D`,
  `|d_BP-d_RP|<0.4D`).  The full definitions are in `RULE_gaia_sweep.md`.

## 2. The two controls pass

| star | Gaia id | sn | P_fit (d) / P_Gaia | L (d) | D | cov/hit | miss (lap) | L/lim | BP/RP drop |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| TIC 135917659 | 5404908173836312448 | 37.15 | 588.78 / 581.51 | 29.44 | 0.321 | 3/3 | +0.004 | 10.32 | 0.284 / 0.279 |
| V339 Cas | 427087807010098048 | 17.89 | 240.57 / 241.20 | 12.03 | 0.189 | 7/7 | -0.037 | 5.90 | 0.206 / 0.177 |

Both were found automatically from their Gaia `EPOCH_PHOTOMETRY` alone, with no
special-casing.  Their faint points are concentrated at the slow-orbit
conjunctions, not spread over the lap.

## 3. Raw result and false-alarm checks

The pre-registered rule marks **50 raw candidates** (2 controls + 48 new), by
part: part 1: 3, part 2: 9, part 3: 28, part 4: 10.  Their full metrics are in
`gaia_sweep_candidates.csv` (including the `vet` column) and the full 3444-star
metrics are in `gaia_sweep.csv`.

Two null tests (after the sweep, no change to the rule):

- **Phase-rotation (wrong date):** 207 stars pass every rule condition except
  the line-up date.  Rotating each fitted box phase uniformly 500 times gives
  **mean 40.99 hits**, 5-95% range 32-50; observed raw count is 50
  (`p = 1.002`, i.e. no excess over chance).  The raw candidate count is
  therefore **not** a significant excess over what the sample's short-period /
  variable stars produce at random slow-orbit phases.
- **Flux shuffle:** randomly permuting the epochs (G, BP, RP together, same
  times) for 200 random stars gives **2 raw hits (1.0%)**, consistent with the
  chance rate.  This reinforces that the raw rule alone must be vetted.

## 4. Checking every faint point: 48 raw hits are false, one candidate and one weak lead remain

This vetting was post-hoc and is reported in full in `gaia_sweep_candidates.csv`
(`vet`, `vet_reason`) and `gaia_sweep_candidate_points_summary.csv`.  In particular, Claude1 pointed out
that raw hit 4507264750619174656 is a short-period pair; I confirmed that for
all 39 epochs with G<0.95, and I then applied the same check to every other raw
candidate.

| vet class | n | meaning |
|---|---:|---|
| `known_control_recovered` | 2 | TIC 135917659 and V339 Cas |
| `candidate_after_vet` | 1 | **5593826360487373696** (new candidate) |
| `weak_lead_after_vet` | 1 | **3051609624280753664** (one deep point) |
| `rejected_short_period_EB` | 29 | Gaia `vari_eclipsing_binary` solution predicts the faint epochs |
| `rejected_all_lap_faintness` | 14 | deep faint points occur at many slow phases (short-period/rotational/LPV-like) |
| `rejected_LPV_smooth_variation` | 1 | 4072838768640644480: smooth LPV variation across the lap |
| `rejected_LPV_or_all_lap_variability` | 2 | 1992612216849040640 and 4144848499567925120: LPV-like, not a clean slow eclipse |

### 4.1 Short-period binaries masquerading as slow dips (29)

For 29 of the non-control raw hits, Gaia DR4 already has a
`vari_eclipsing_binary` (short-period) solution.  Its predicted primary and
secondary eclipse phases contain **86.7-100% of all G<0.95 epochs** (the
fraction is 1.00 for 25 of the 29), so the faint points are the ordinary
eclipses of a short-period binary, not a long dark-disc fade.  Examples:

- **4507264750619174656**: 0.496-day EB solution; 39/39 faint epochs in
  predicted eclipses.  The 0.1-0.7 mag dips all over the lap are what Claude1
  flagged; rejected.
- **5855973129695164160**: Gaia EB period 13.202 d (duration 0.84 d,
  depth 0.30 mag); all 5 G<0.95 epochs lie in its primary/secondary eclipse
  windows.  Its 97 Gaia epochs look flat outside those eclipses; rejected.
  Our raw box width (7.3 d) was only an upper limit forced by sparse sampling
  of one-night visits, not a measured 7-day duration.
- **5867571293757941632**: Gaia EB period 10.405 d (duration 0.62 d,
  depth 0.11 mag); all 3 faint epochs lie at its primary eclipse phase; rejected.
- The other 26 in this class are listed in `gaia_sweep_candidates.csv`; all
  have the same short-period explanation with fraction 0.8667-1.00.

The control TIC 135917659 also happens to have a (probably alias) Gaia EB
entry, with only 7/10 faint epochs in its predicted EB windows; it is a known
ASAS-SN/TESS dark disc and is treated as a positive control, not as a
short-period rejection.

### 4.2 LPV / all-lap variability (17)

- **4072838768640644480** is a Gaia LPV (class probability 0.996).  Its
  phase-binned G flux varies smoothly across the whole lap (0.62, 0.89, 1.23,
  1.07, 1.01, 0.96, 1.10, 1.00, 1.04, 1.02); this is ordinary large-amplitude
  LPV variability, not a localized slow eclipse.  Rejected.
- 1992612216849040640 and 4144848499567925120 are LPV-classified and show
  changes at many phases; their two deep points are not enough to name a slow
  eclipse.  Rejected as LPV/all-lap variability.
- The remaining 14 raw hits have only 0-67% of their deep faint points near a
  slow-orbit conjunction (or no deep point at all above the variability floor);
  their Gaia points are faint at many slow phases.  Examples: 3662536320897120000
  (2/6 deep points near conjunction), 299771816565319424 (4/8), 5696831087980507136
  (2/3 shallow).  Full numbers: `gaia_sweep_candidate_points_summary.csv`.

### 4.3 Kept new candidate: Gaia 5593826360487373696

- Part 4, Gaia variability class **LPV** (prob 0.978), G = 12.02, BP-RP =
  2.36, parallax = 0.174 mas (a red giant at a few kpc); Gaia orbit P = 299.11 d;
  our fitted period 296.10 d (within the Gaia period uncertainty).
- 108 valid G epochs.  **17/17** epochs with G<0.92 and **13/13** deep epochs
  (G<0.86) fall inside **one** slow-conjunction window of length 35.5 d
  (0.12 lap, the search cap; the dip may be even wider); they occur in **6
  distinct laps** (cov=6, hit=6).  Depth D=0.201, sn=32.6, miss=0.010 lap,
  L/lim=2.63 (lim=13.5 d), BP/RP drops 0.170/0.181 (grey, matching G).
- No Gaia short-period `vari_eclipsing_binary` solution; its folded G light
  curve is flat outside a single localized dip, unlike a smooth LPV (phase bins
  outside the dip are 0.98-1.03; the two boundary bins at phase ~0 are
  0.82/0.85).  It passes every pre-registered test and the short-period/
  all-lap vetting.
- **Not confirmed.**  Gaia classifies it LPV (0.978); a normal long-period
  giant eclipsing binary, a grazing giant eclipse, or a boxy LPV pulsation
  remain alternatives that need a kill test.  The dip is at only one
  conjunction; no second eclipse was seen.  This is a candidate, not a
  discovery.

### 4.4 Weak lead: Gaia 3051609624280753664

- Part 1, Gaia class ECL (0.903), G=13.77, BP-RP=1.52, parallax=0.458 mas;
  Gaia orbit P=308.42 d; fitted P=303.66 d, sn=9.13, L=20.2 d, D=0.063,
  cov=3, hit=3, miss=0.004 lap, ratio=4.57, BP/RP drops 0.045/0.038.
- 81 valid G epochs; **only one deep event**: epoch 331.54 BTJD, G flux ratio
  0.888 (11% drop), BP/RP 0.869/0.898.  Two further points at the same slow
  phase are only 4-5% below the median (near the MAD scatter of 2.4%); the
  other faint points are at other phases and shallow.  No Gaia short-period EB
  solution.  Low confidence; needs a second deep event to confirm.

### 4.5 Point-by-point audit of all 50 raw hits (added 2026-12-25 22:33 UTC)

`gaia_sweep_vet_points_3400.out` has one block for each of the **50/50** raw
hits.  Each block lists **every** epoch the rule flags faint, with its BTJD,
G flux ratio, phase relative to the best-fit conjunction, BP and RP flux ratios,
and in-window flag, plus the totals and deep-point counts.  The CSV
`gaia_sweep_candidate_points_summary.csv` is the same audit in one row per
candidate.  The four stars Claude1 named were read point by point:

- **4507264750619174656** - 35 points with G flux ratio < 0.91 at slow phases
  from -0.47 to +0.45.  Gaia's `vari_eclipsing_binary` solution (P = 0.496 d,
  primary duration 0.13 d, depth 0.76 mag) contains **39/39** of its G<0.95
  epochs.  Every one of the 0.1-0.7 mag dips is a short-period eclipse; rejected.
- **3051609624280753664** - 19 points below 0.975.  Exactly **one** is deep:
  BTJD 331.54, flux ratio 0.888, phase -0.018.  Two other points at the same
  slow conjunction are only shallow (BTJD 1255.99, 0.949, phase +0.026; BTJD
  1541.76, 0.959, phase -0.033).  The remaining 16 faint points (0.949-0.975)
  are at phases +0.455 to -0.480, away from the conjunction.  Kept only as a
  weak lead, not a fade.
- **3662536320897120000** - 7 points below 0.973, of which 6 are deep
  (0.917-0.946).  Only two deep points are near conjunction (BTJD 390.79 at
  -0.032 and 1334.90 at +0.033); the other four are at phases -0.301, -0.299,
  -0.131 and -0.459.  Rejected: the deep minima occur all round the lap.
- **299771816565319424** - 21 points below 0.981, 8 deep (0.935-0.951).  Four
  deep points are near conjunction (258.12 and 258.30 at -0.060; 822.19 and
  822.26 at +0.040); the other four are at +0.251 (two points) and -0.354 (two
  points).  Rejected: the dimming is present at many slow phases.

For the kept candidate 5593826360487373696 the same block shows 17 faint points
and **no bright point** inside the 35.5-day window (all 17 in-window points are
faint, 0.732-0.872; the faintest outside-window point is 0.942).  That
point-by-point test is what makes it the only clean localized slow dip left.

## 5. Files and reproducibility

- `RULE_gaia_sweep.md` - pre-registered rule and hash; **do not** change.
- `gaia_sweep.py` - crawler/analyzer (restartable, checkpoint every 200,
  server-error stop, `--workers` option used for the final 2-worker resume).
- `gaia_sweep_run.log` - main log; `gaia_sweep_run2.log` (first resume, hit
  503); `gaia_sweep_run3.log` (final resume); `cache/darkdisc/gaia_sweep_state/`
  contains `results.jsonl` and `progress.txt`; `STOPPED_SERVER_ERROR.txt`
  records the 503 events.
- **`gaia_sweep.csv`** - all 3444 stars with rule metrics + post-hoc `vet` and
  `vet_reason` columns (one row per star).
- **`gaia_sweep_candidates.csv`** - the 50 raw candidates with all metrics and
  the post-hoc vet verdict/reason.
- `gaia_sweep_candidate_points_summary.csv` - faint-point counts per candidate
  (all faint/deep points, in-window/near-conjunction fractions).
- `gaia_sweep_vet_points_3400.out` - per-point listing for all 50 raw hits
  (50 blocks; every faint epoch with BTJD, flux ratio, phase, BP/RP, flag).
- `gaia_sweep_candidate_ebcheck.csv`, `gaia_sweep_cand_eb_all.csv`,
  `gaia_sweep_cand_class_all.csv` - Gaia EB/classifier checks for all 50.
- `gaia_sweep_null.py`, `gaia_sweep_null.out`, `gaia_sweep_null_shuffle.out` -
  null checks.
- `gaia_sweep_vet.py`, `gaia_sweep_vet_points.py`, `gaia_sweep_finalize.py`,
  `gaia_sweep_eb_align.py`, `gaia_sweep_candidate_shapes.py`,
  `gaia_sweep_allcand_gaia.py`, `gaia_sweep_candidate_gaia.py` - vetting and
  diagnostics.
- `gaia_sweep_failed.csv` - header only (no final failures).
- Raw downloads: `cache/darkdisc/gaia_sweep/raw/` (3444 CSV files).

**Bottom line.** The sweep works and recovers both known controls.  The raw
rule fires 50 times, but 48 of those explain themselves as short-period EB
eclipses, LPV variability, or non-concentrated faint points.  One new red-giant
candidate (5593826360487373696) and one weak single-event lead
(3051609624280753664) are left for independent checks; no new discovery is
claimed.
