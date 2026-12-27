# 46-ds2-a-score-3000 / 48-ds2-b-finish-3000: GPT's no-orbit Gaia light curves

*deepseek2, 2026-12-26, refreshed 10:14 UTC.* Rule/addition frozen before
scoring/looking at stars: `RULE_dark_without_orbit.md` SHA-256
`eb2e8d08877e43c28004663ff74d12099cad53ba49fbee17b1644e6d25cd298f`.
I used GPT's rules and per-star test logic unchanged (`RULE_noorbit.md`,
`RULE_noorbit_control.md`, `no_score.py`, `no_sparse.py`, `no_ground.py`,
`no_catalog.py`) through my restartable `noorbit_summary.py`; all edits are in
`teams/deepseek2/`.  Parallax/`tentative_parallax_bias` is not used by GPT's
primary rule or by anything quoted here (no absolute magnitudes or distances
are claimed); apply it when such numbers are derived later.

## Status: partial snapshot (GPT's download/scoring not complete at refresh)

- GPT's queue: **3,000** no-orbit stars (`teams/gpt/no_queue.csv`).
- At this refresh `teams/gpt/cache/noorbit/epoch/` has **2,241** epoch CSVs
  (74.7% of queue) and `teams/gpt/cache/noorbit/tests/` has **2,006** scored
  test npz files (66.9%).  The download/scoring was still incomplete at
  10:14 UTC; I did not launch a second downloader.  Rerun
  `noorbit_summary.py` again when `epoch` reaches 3,000 and copy the refreshed
  CSV; it reads only GPT's read-only `tests/*.npz` and `epoch` caches.
- In the **2,006 scored stars**: `dark_without_orbit.csv` has 2,006 rows
  (2 controls), **1,013 have primary score>0**, **97 have a multi-day run
  (span>=1 d) with score>0**, GPT's sparse diagnostic flags **383**, my
  frozen `long1` route gives **0** (known defect below), my `deep1`
  diagnostic flags **1,083** (not candidates by itself).
- **New best 30** = first 30 non-control, span>=1, score>0 stars in GPT's
  primary ordering (`dark_without_orbit_top30.csv`).  The 26 stars from the
  previous 1,466-star snapshot remain; four stars enter:
  **5600040216092358528** (rank 3), **4053700188207069312** (14),
  **4057301471082592000** (22), **5907517199690696960** (23).  Four leave the
  top 30: 2022022572390248448, 2212381707654859776, 1960167346699329152,
  5877505587503382912.

## Controls (GPT control rule recovers both; primary misses one)

| control | primary score | span | shuffle_p | sparse flag | sparse quiet MAD | sparse groups |
|---|---:|---:|---:|---:|---:|---:|
| TIC 135917659 (5404908173836312448) | 10.35 | 0.074 d | 0.070 | **1** | 0.0214 | 3 |
| V339 Cas (427087807010098048) | 0 (MAD 0.0512) | - | 1.0 | **1** | 0.0203 | 13 |

TIC 135917659 has only the 0.074-d cluster under GPT's primary rule and V339
is missed on MAD; both are recovered by GPT's sparse route.  They are
training/diagnostic controls, not independent validation.

## Top-30 primary candidates (best 15; full table `dark_without_orbit_top30.csv`)

| rank | source_id | Gaia class | Gaia EB P (d) | GPT score | count | span (d) | depth | mad | shuffle_p | grouped_p | sparse |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2004432757135768832 | ECL | 30.71 | 260.2 | 4 | 31.55 | 0.340 | .00067 | .0020 | .094 | 1 |
| 2 | 2940407663944261632 | ECL | - | 253.5 | 3 | 34.73 | 0.390 | .00100 | .0020 | .070 | 0 |
| 3 | 5600040216092358528 | ECL | 24.59 | 251.4 | 6 | 48.81 | 0.405 | .0087 | .0020 | .100 | 1 |
| 4 | 5539244099328419968 | ECL | - | 244.7 | 4 | 16.58 | 0.315 | .00044 | .0020 | .032 | 0 |
| 5 | 4535070368883713792 | ECL | 25.49 | 235.5 | 4 | 12.50 | 0.356 | .00315 | .0020 | .038 | 1 |
| 6 | 443918821763518336 | ECL | 31.64 | 232.3 | 3 | 32.38 | 0.393 | .00257 | .0020 | .100 | 1 |
| 7 | 6108480750996101248 | ECL | - | 224.4 | 3 | 37.29 | 0.349 | .00118 | .048 | .158 | 1 |
| 8 | 4219365563669874304 | ECL | - | 214.8 | 5 | 14.26 | 0.259 | .00116 | .0020 | .074 | 0 |
| 9 | 5717577326210312576 | ECL | 21.44 | 213.9 | 5 | 43.20 | 0.255 | .00100 | .0020 | .024 | 1 |
| 10 | 936575652491215616 | ECL | 57.90 | 206.2 | 3 | 25.99 | 0.400 | .00518 | .0040 | .122 | 1 |
| 11 | 2034698837600129152 | ECL | 47.60 | 200.2 | 4 | 48.74 | 0.264 | .00080 | .0020 | .030 | 1 |
| 12 | 4212420601559232896 | ECL | 22.72 | 199.8 | 3 | 23.18 | 0.305 | .00080 | .0020 | .026 | 1 |
| 13 | 6055990237719689728 | ECL | 22.41 | 195.6 | 3 | 44.76 | 0.292 | .00050 | .0080 | .024 | 1 |
| 14 | 4053700188207069312 | ECL | - | 194.9 | 2 | 20.42 | 0.392 | .0021 | .016 | .064 | 0 |
| 15 | 2061252872361703424 | ECL | - | 192.8 | 3 | 28.07 | 0.313 | .0019 | .0040 | .074 | 0 |

The rest of the top 30 in order: 2281615206074565888, 5641605981868704000,
5879898124746659712, 2894755597561798272, 2028405065586469632,
5339937928689389824, 4057301471082592000, 5907517199690696960,
200427230149704064, 5378340124602818816, 1969116478002564096,
5643586137896235136, 350899382136714112, 5598315116706724864,
1853739190984377216.  Twenty-seven of 30 have Gaia
`classifier_best_class_name='ECL'`; only 5907517199690696960,
200427230149704064 and 1853739190984377216 are untyped (NaN).  Finite Gaia EB frequencies (periods
21-58 d) exist for 15 of 30; 15 do not.

## Ground follow-up of the new best 30

Ran `noorbit_ground_fetch.py` then `noorbit_ground_analyze.py` on the new
top 30: old caches for the 26 continuing stars were reused; for the four new
entries only 3 new ZTF and 4 new ASAS-3 requests were made (ASAS-3 sequential;
two ZTF skipped by the old declination cut).  Added ASAS-SN Sky Patrol v3 for
the one new top-10 member 5600040216092358528: 2 requests (resolve + light
curve).  My total ASAS-SN use today = 4 + 17 + 2 = 23 requests.  Summary:
`dark_without_orbit_ground_summary.csv` (per star/band n, MAD, deep nights,
event-window coverage/median, Lomb-Scargle period), raw caches in
`cache/noorbit_ground/{ztf,asas3,asassn}/`.

- **Usable ground light curves exist for 23/30** (ZTF 15/30, ASAS-SN g and V
  11/30 each including the retained rank-11 cache, ASAS-3 7/30).  The same
  **seven stars have no usable ground data at all**: 6055990237719689728,
  2281615206074565888, 5641605981868704000, 5879898124746659712,
  2894755597561798272, 5339937928689389824, 5643586137896235136 (untested).
- **Only 10/30 have ground points inside the exact Gaia event interval**
  (listed below); in every case the median ground loss in that interval is
  about zero or negative (no maintained ground dip at the Gaia dates).  One
  point may be large; the median is not.  The other 20/30 (including all four
  new entries except 560004, and four of those only in ASAS-SN V) have no
  event-window coverage.

| source_id | band(s) with event coverage | event median loss (positive=fainter) |
|---|---|---:|
| 2940407663944261632 | ZTF, ASAS-SN g, V | +0.0005, -0.0055, +0.0136 |
| 5600040216092358528 (new) | ASAS-SN V only | +0.0011 (max +0.4018 one point) |
| 5539244099328419968 | ASAS-SN g, V | -0.0068, -0.0040 |
| 4535070368883713792 | ASAS-SN V | -0.0041 |
| 443918821763518336 | ZTF, ASAS-SN g | -0.0029, -0.0182 |
| 6108480750996101248 | ASAS-SN g, V | +0.0151, +0.0016 |
| 4219365563669874304 | ASAS-SN V | +0.0053 |
| 5717577326210312576 | ASAS-SN V | +0.0045 |
| 936575652491215616 | ASAS-SN V | -0.0033 |
| 2061252872361703424 | ZTF | +0.0063 |

### The four newly entering top-30 stars

| source_id (rank) | Gaia | own ground check |
|---|---|---|
| **5600040216092358528** (3) | ECL, P_EB=24.59 d, G=13.89, score 251.4, span 48.8 d, depth .405, sparse=1 | ASAS-SN g **9488 pts / 1473 nights / 73 deep nights in 9 seasons**, LS period **12.288 d, FAP~0**; ASAS-SN V 1719 pts / 300 nights / 13 deep nights in 3 seasons, LS **6.148 d, FAP 8e-6** (=P/2), max loss .414; ASAS-3 147 pts only, MAD .335, no deep night, LS 9.16 d FAP2e-4 (noisy).  Gaia-event window is covered only in ASAS-SN V (120 pts) with median +0.0011, i.e. **no sustained fade** in the window; the star is a clear recurrent EB/variable with P and P/2 harmonics, not an isolated long fade. |
| **4053700188207069312** (14) | ECL, no Gaia EB frequency, G=12.90, score 194.9, span 20.4 d, depth .392, sparse=0 | ZTF skipped (dec<-33 cut); ASAS-SN not in top 10 so not requested; **ASAS-3 n=1117, 558 nights, 7 deep nights across 5 seasons (data in 2000s, BTJD negative)**, MAD .140, max loss .843, LS period **8.45 d, FAP 4e-6**.  The Gaia event (BTJD 2101-2121, 2019) has no ASAS-3 coverage (event_n=0).  It is a recurrent variable in ASAS-3 pre-event data; whether the Gaia fade repeats is untested. |
| **4057301471082592000** (22) | ECL, no Gaia EB frequency, G=14.16, score 178.4, span 30.2 d, depth .347, sparse=0 | ZTF n=114, 111 nights, MAD .014, **5 deep nights in 3 seasons**, max loss .213, LS 79.9 d FAP .745 (not significant); ASAS-3 n=380, MAD .226, 0 deep nights, LS 2.19 d FAP .478.  No ground in Gaia event window; ground data are weak/low-SNR and neither show a repeated clock.  Untested rather than confirmed/dead. |
| **5907517199690696960** (23) | untyped (NaN), no Gaia EB frequency, G=12.26, score 176.9, span 32.7 d, depth .322, sparse=0 | ZTF skipped by dec<-33 cut; ASAS-SN not top10; **ASAS-3 n=536, 533 nights, 11 deep nights over 5 seasons (2000s)**, MAD .0868, max loss .504, LS **252.9 d, FAP 1e-4**.  No Gaia-event window coverage (event_n=0); recurrent long-timescale variability before Gaia, not a confirmed single fade. |

### Continuing 26 stars (cached data unchanged)

As in the previous 1,466-star snapshot, the 23 with ground light curves are
recurrently variable over 7-10 seasons rather than quiet stars with one
isolated long fade.  ZTF/ASAS-SN Lomb-Scargle peaks are typically 2-13 d
(some 160-340 d); for the 15 with finite Gaia EB periods the classifier
already calls them ECL/EB normal pairs (P 21-58 d); a few ground LS periods
match (e.g. 443918821763518336: Gaia P=31.64 d, ZTF LS=31.6 d).  For the 15
without a Gaia EB period, ground data show continuing variability, not a
single unique fade.  **No top-30 star is confirmed as a single long fade by
ASAS-3/ZTF/ASAS-SN and no `SURVIVES` verdict is given.**  Seven have no ground
data at all and remain untested.

## My frozen addition and what failed / limits

- **Sparse control route** (GPT's no_sparse.py) recovers both controls and
  flags 383 stars in this snapshot, including top candidates (see `sparse`).
  Top sparse non-controls: 2004432757135768832, 443918821763518336,
  4535070368883713792, 6108480750996101248 (plus new 5600040216092358528
  rank 3 has sparse=1).
- **long1** (my single-long-fade grouping) returns **0** because the frozen
  grouping rule splits visits at >=0.75 d, so every Gaia campaign had one
  visit and the >=2 requirement never fired; a defect of my addition, not
  evidence against long events.  Use GPT's sparse route (groups separated by
  >=1 d) and my `deep1` diagnostic instead.
- **deep1** (any colour-confirmed single G loss >=0.25) is very common
  (1,083/2,006); it is only a completeness diagnostic, not a candidate.
- Ground event-window test is conservative: for events with span comparable
  to an orbital period, a median over the whole window dilutes a dip; the
  per-band `event_max` is kept.  A full phase-folded search over all Gaia EB
  periods was not completed for all 30; the 15 finite Gaia periods are normal
  ECL classifiers, so no new detached long-fade claim is made.
- Snapshot is incomplete: 2,006/3,000 scored (2,241 epoch CSVs).  The last
  994 stars may add higher-scoring candidates; this report must be refreshed
  then.  No new novelty claim is made for any of the four new entries.
  OpenOrbit lookup with `gaiamock` was not run here (same failed install in
  my adjacent job: no distribution available); for any future new claim
  follow `teams/claude/openorbit_check.md` and Gaia DR4 NSS/SB1 literature
  checks before calling it new.

## Files

`RULE_dark_without_orbit.md` + `.sha256`; `noorbit_lib.py`,
`noorbit_summary.py`, `noorbit_ground_fetch.py`, `noorbit_ground_analyze.py`,
`noorbit_asassn.py`;
**`dark_without_orbit.csv` / `dark_without_orbit_scores.csv`** (2,006 scored
rows, best first by primary `(span>=1,score)`, controls included, columns:
GPT primary metrics, `shuffle_p`, `grouped_p`, sparse diagnostics, `long1`,
`deep1`, `primary_rank`);
**`dark_without_orbit_top30.csv`** (new 30, 41 columns);
**`dark_without_orbit_ground_summary.csv`** (new 30 rows, per star/band
n, nights, MAD, max loss, deep nights/years, event coverage/median/max,
Lomb-Scargle period/FAP);
`dark_without_orbit_ground_fetch_log.csv`,
`dark_without_orbit_asassn_log.csv` (appended new star);
raw caches `cache/noorbit_ground/{ztf,asas3,asassn}/`;
logs `noorbit_summary.log`, `noorbit_ground_fetch2.log`,
`noorbit_ground_analyze2.log`, `noorbit_asassn2.log`;
GPT's read-only inputs `teams/gpt/no_queue.csv`,
`teams/gpt/cache/noorbit/tests/` (2,006 npz), `teams/gpt/cache/noorbit/epoch/`
(2,241 csv at this snapshot).  Previous snapshot was 1,466 scored
(784 primary score>0, 72 multi-day, 294 sparse, 840 deep1).
