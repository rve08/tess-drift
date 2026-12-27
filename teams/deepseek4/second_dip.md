# Second-dip test of the seven candidates (63-ds4-a-second-dip)

DeepSeek4, 2026-12-26. Result files: `second_dip.csv` (one row per star),
`second_dip_events.csv` (all tested events), `second_dip_random.csv`,
`second_dip_forecasts.csv`, and `second_dip_requests.csv`.

**Rule fixed before new data.** `RULE_second_dip.md`, SHA-256
`2d2f67e85ede557921a44fa41eba6420f3706b5338404d8f6e6cd8b05d8fedde`.  The rule
fixes the seven stars, the Gaia DR4 outer orbit `P0 +/- 3 sigma_P`, the allowed
second-event tests, the DEAD/LIKELY/REAL definitions, the injection-recovery
threshold (80%), the random-start test, and the 100-request cap.  The summary is
rewritten after each star; the final CSV has all seven rows.

## Verdicts

| TIC | old | **new** | what decides it |
|---|---|---|---|
| 441738417 | REAL | **REAL** | Original events in TESS s54 and s86; recovered TESS s51 at the predicted branch-a return; four ASAS-SN g epochs on the same refined lap. `P = 471.456 d`, interval 471.415-471.498 d. |
| 431878376 | LIKELY | **REAL** | TESS s88 event; ASAS-SN g event one lap earlier (2515.937) and a Gaia DR4 G/BP/RP event three laps earlier (165.508); `P = 1175.516 d`, interval 1175.312-1175.720 d. |
| 170185718 | LIKELY | **LIKELY** | One TESS event. All Gaia candidates for a second dip are inner-pair eclipses; no allowed outer return. Injection recovery only 51% of same-branch laps. |
| 387107961 | LIKELY | **LIKELY** | One event (two sub-dips). Every deep Gaia transit match is an inner-pair eclipse; no allowed outer return. Recovery 44%. |
| 176615103 | LIKELY | **DEAD** | No pair eclipse at 33.78 d; the event is not the pair. One flagged ASAS-SN night fits `P = 477.242 d`, but other covered returns are flat. Recovery 81% of same-branch laps, above the frozen 80% threshold. |
| 187261476 | LIKELY | **LIKELY** | Pair is real (shallow), event is not its eclipse. One single, poor-throughput ASAS-SN g point fits `P = 280 d`, but the next predicted return is flat; recovery only 57%. |
| 430002604 | LIKELY | **LIKELY** | Only a 2.0% TESS dip and no repeat. The 17.41-d pair eclipses are absent; ASAS-SN shows unrelated scatter. Recovery only 3%, so the single weak event remains unresolved. |

REAL/LIKELY/DEAD describe the **periodic third-star eclipse interpretation**. A
DEAD label does not claim that the star has no variability.

## 1. Pair trap: is the dip one of the pair's own eclipses?

I folded the raw TESS light in sectors other than the candidate sector on
`P_pair`, `P_pair/2` and `2 P_pair`, interpolated the other-sector median at the
candidate phase, and compared it with the event depth and duration.  I also
folded the cleaned TESS, ASAS-SN, and ASAS-3 series on `P_pair`.

| TIC | Gaia/RV pair lap (d) | Is the pair really in the TESS light? | Candidate phase at `P_pair`, `P_pair/2`, `2P_pair` | Pair trap? |
|---|---:|---|---|---|
| 441738417 | 0.676581 | **Yes.** Repeated primary/secondary eclipses near phases 0.26/0.75; Gaia EB solution exists. | 0.752, 0.505, 0.876; other-sector raw flux 0.959/0.923/0.960 median | No. At `P_pair` the ordinary dip is ~4% deep; candidate is 16.7% and lasts 17.5 h, longer than one inner orbit. `P_pair/2` is 8 h, too short, and merely aliases the eclipse. |
| 170185718 | 1.328681 | **Yes.** TESS phase minima at ~0.47 and ~0.97; ASAS-SN g shows the same deep phase curve. Gaia EB solution exists. | 0.681, 0.362, 0.340; other-sector raw flux 1.009/1.009/1.008 | No. Candidate phase is flat in every other sector and in all three trial periods. |
| 387107961 | 2.714728 | **Yes.** TESS/ASAS-SN/ASAS-3 eclipses at ~0.12 and ~0.62; Gaia EB solution exists. | 0.688/0.996, 0.375, 0.844; other-sector raw flux 1.000/1.000/1.000 | No. Candidate occurs where other sectors are flat. Both sub-dips are one event. |
| 176615103 | 33.777925 | **No pair eclipse at that lap found.** TESS non-event sectors have folded amplitude <0.5% and no raw point below 0.993; ASAS-SN phase medians are flat; ASAS-3 has no phase-locked eclipse. Gaia's EB depths 8.2%/0.3% are not recovered. | 0.680, 0.361, 0.840; other-sector raw flux 1.000/1.001/1.000 | No. The 26.6% TESS dip is not explained by the reported inner pair. |
| 187261476 | 1.178978 | **Yes, but shallow.** TESS repeated minima ~3% near phases 0.12 and 0.62; Gaia predicts 5.6%/1.4%; ASAS-SN shows the phase modulation. | 0.786, 0.571, 0.393; other-sector raw flux 1.002/1.002/1.002 | No. Candidate is 38.7% deep, not a 3% ordinary eclipse. |
| 430002604 | 17.408584 | **No eclipse at that lap found.** TESS has only smooth 2-4% phase/season variation, no phase-locked eclipse. Gaia's 105% "primary depth" is not a usable EB solution. | 0.331, 0.662, 0.665; other-sector raw flux 1.000/1.000/1.001 | No. The shallow 2% event is not a pair eclipse. |
| 431878376 | 1.348145 | **No eclipse at that lap found.** Other TESS sectors have <0.5% folded amplitude; ASAS-SN and ASAS-3 phase curves are flat. Gaia's 22%/7.2% parsed EB depths are absent. | 0.547, 0.095, 0.274; other-sector raw flux 1.000/1.000/1.000 | No. |

The four "no pair" entries do **not** imply the stars have no close companion: the
Gaia `frequency`/derived-depth values for those sources are not reproduced by
TESS and are not a reliable period prior.  In particular, no observed dip was
assigned to a doubled or half pair lap merely because a phase coincided.

## 2. Independent second dips

### TIC 441738417 — REAL

- With `P = 471.456 d` anchored on the stronger original TESS event (s86,
  BTJD 3649.3103), the same-branch prediction for `n = -2` is BTJD 2706.40.
  The cleaned TESS residual of **sector 51** contains a clear low state:
  maximum smoothed depth 10.4%, point minimum 10.7% at BTJD 2706.545, median
  depth 4.9% in +/-`L/2`; it lasts ~20 h and returns to baseline. It was not in
  the job-61 candidate list, which only used a fixed discovery list. The
  branch-a prediction for `n=-4` falls at the end of s16 and is cut off; the
  visible tail is 2-4% deep, consistent with a partly observed ingress.
- ASAS-SN g (after subtracting the 0.676581-d pair phase curve) has four
  independent faint nights on the same branch and refined lap:
  1291.871 (two fields; 4 exposures, median +0.105 mag), 1763.684 (+0.195 mag),
  3177.896 (+0.197 mag), and 4120.897 (two fields; six exposures, +0.190 mag).
  These imply `P=471.49, 471.41, 471.41, 471.59 d` respectively. The intersection
  of all event-time intervals is **471.415-471.498 d**, median 471.456 d.
- TESS s54 (BTJD 2785.9589, 9.3%) supplies the original other-branch event.
  The 2027 predictions from the refined anchors are 2027-07-05 17:18 UTC
  (+/-0.10 d, branch a) and 2027-09-23 06:46 UTC (+/-0.18 d, branch b).
  This agrees with Mitnyan et al. 2024 (471.7 +/- 0.7 d) quoted in the previous
  report. Random-start p(ASAS-SN g)=0.001; the TESS s51 return was not used to
  choose the period.

### TIC 431878376 — REAL

- The original clean event is TESS s88 at BTJD 3691.9588, depth 28.8%, duration
  34.1 h. A direct ASAS-SN g counterpart is present at BTJD 3691.878 (+0.272 mag,
  two exposures), and confirms that the TESS event is not a light-curve
  reduction artifact.
- **One lap earlier**, ASAS-SN g has a faint night at BTJD 2515.937
  (+0.126 mag, two co-temporal exposures, quality 0, depth 10.9%).
- **Three laps earlier**, Gaia DR4 epoch photometry has a transit at
  BJD_TDB-2457000 = 165.508 with excesses +0.210 mag in G, +0.196 in BP and
  +0.226 in RP. All three bands independently show the loss; this is not a
  single-band outlier. In G it is 36 times the robust scatter.
- If each detection is only required to be somewhere in the TESS eclipse
  window, the intersections are
  `P = 1175.312-1176.731 d` (ASAS-SN t=2515.937, half-width +/-0.709 d) and
  `P = 1175.247-1175.720 d` (Gaia t=165.508, half-width +/-0.236 d), i.e.
  **1175.312-1175.720 d**, median 1175.516 d. Both lie inside
  `P0 +/- 3 sigma` (1174.97 +/- 5.32 d).
- ASAS-3 V (not decisive alone) has one grade-A point at BTJD -2186.213,
  +0.172 mag, 17 h before the predicted branch-a crossing at n=-5; it is
  consistent and in the same direction.
- Gaia also has a shallow, all-band dip at BTJD -7.028 (+0.070 mag), but that
  would imply `P ~ 1180 d` for the other branch, which puts the ASAS-SN event at
  2515.937 outside a 34-h eclipse. I reject it as unrelated/contaminated, not
  as a third count. ASAS-SN t=3398.324 (+0.091 mag) and V t=850.144 (+0.031 mag,
  flag 4104) likewise fit no permitted walk.
- The next 2027 question is the unseen branch b: Gaia's orbital phase and the
  refined P give **2027-10-30 13:36 UTC +/-0.20 d** (systematic phase error from
  Gaia's eccentric-orbit model is not included; allow several days). The next
  same-branch a crossing is 2028-04-05, outside 2027. Random-start
  p(ASAS-SN g)=0.001 and p(Gaia G)=0.005.

### TIC 176615103 — DEAD

The 33.777925-d pair has no detectable eclipse in three TESS sectors, in
ASAS-SN g/V, or in ASAS-3 V; thus a pair-removal failure cannot explain this
dip.  The single ASAS-SN g night 2429.917 (+0.091 mag in a nightly group of three
exposures, depth 8.1%, quality flag 2048) is the only residual outlier in the
allowed-period scan.  It fits `P=477.242 d` (allowed range 469.11-479.71):
this would put same-branch returns at BTJD 2907.16, 4338.88 and other-branch
returns at 2080.90, 2558.14, 3989.87.  The five other covered returns have
usable ASAS-SN exposures and nightly residual medians of +0.000, +0.018,
+0.001, -0.010 and -0.005 mag respectively.  In particular the n=+6 return
has three exposures within 0.08 d of the predicted centre and the branch-b
n=+5 return has twelve exposures spanning +/-0.22 d; both are flat, not 8%
dips.  With the original
TESS profile injected into the real ASAS-SN g+V timestamps, **81.3%** of the
permitted same-branch laps would have been recovered; the frozen rule therefore
says the missing repeat is a decisive contradiction.  NET: **DEAD** as a
periodic third-star eclipse.

### TIC 187261476 — LIKELY

The 1.178978-d pair shows only ~3% TESS eclipses, not the 38.7% candidate dip.
The only permitted-lap residual is one ASAS-SN g exposure at 3757.699
(+0.325 mag, depth 25.9%, quality 2056 = poor throughput + subtraction failed),
which would give `P=279.994 d`, allowed.  It is not accepted under the frozen
rule because it is one point in one band.  It is also refuted as a periodic
lap: the next previous same-branch eclipse at BTJD 2637.72 is covered by three
ASAS-SN g exposures at the predicted centre and has median residual only
+0.006 mag.  The other two strong ASAS-SN faint nights (2233.863, 3353.791) fit
no allowed lap and are flagged too.  Same-branch recovery is only **56.6%**, so
absence does not warrant DEAD.  **LIKELY**, driven by the original TESS event.

### TIC 170185718 — LIKELY

Naively the Gaia fold has two very attractive hits: BTJD 241.080
(`P=466.79 d`) and 716.213 (`P=465.40 d`), both inside the allowed outer
period, with depths ~11.8% and ~4.8%.  They are false leads: their inner-pair
phases are 0.443 and 0.038, on the wings of the strong Gaia EB primary and
secondary eclipses (the actual pair eclipses have phases ~0.47 and ~0.97 and
depths 61%/44% in Gaia).  After removing the pair phase curve, ASAS-SN has no
accepted outer dip; small residual outliers (+0.064 to +0.116 mag) map to no
permitted lap.  Only **50.7%** of same-branch laps would be recovered from the
real ASAS-SN timestamps with the TESS profile, so the rule gives **LIKELY**,
not DEAD.  This is the least secure LIKELY.

### TIC 387107961 — LIKELY

The clean event in s104 is real (two sub-dips 0.84 d apart are one occultation).
ASAS-SN g independently shows it at BTJD 4202.364 (+0.136 mag, three exposures).
All deep Gaia matches to `P +/- 3 sigma` (e.g. 421.072, 517.445, 961.304,
1162.205) are at inner-pair phases 0.106-0.607, i.e. the ordinary 28.6%/19.3%
pair eclipses.  No allowed outer period fits the residual g night 3172.433
(+0.067 mag, 2.4% effective depth, below the 6.4% acceptance threshold).
Recovery is only **44.1%** of same-branch laps, so **LIKELY** stays.

### TIC 430002604 — LIKELY

The only TESS event is 2.0% deep and comes from a weak sector-56 residual.
There is no phase-locked pair eclipse at 17.4086 d; Gaia's EB fit has an
unphysical 105% primary depth and is not usable.  ASAS-SN's only allowed-lap
residual is a single V point at 850.144 (+0.031 mag, flag 4104) which cannot be
confirmed in g; no ASAS-SN g or Gaia epoch matches remain.  Injection recovery
is **3.2%**, so by the frozen rule this cannot be declared dead.  It remains a
weak **LIKELY**; the original search already noted its shallow depth and the
65-km/s eccentric orbit needed.

## 3. TESS sectors that must repeat and do not/do

Using the sharp `P=471.456 d` lap for 441738417, the branch-a return at
`n=-2` falls inside **sector 51** and is detected (depth ~10.4% smoothed,
maximum point depth 10.7%, about 20 h).  The `n=-4` return is at the end of
sector 16 and is truncated.  For 431878376 the predicted branch-a earlier
returns at BTJD 2515, 1341 and 166 fall in TESS data gaps (the star was not
observed in those sectors); no other observed TESS sector is required.  For
187261476 the `P=280 d` hint has no other observed TESS sector at its predicted
returns; for 176615103 the same is true for `P=477.24 d`.  The table of
predicted-sector overlaps is in `second_dip_events.csv`/the analysis log.

## 4. False-alarm and sampling tests

**Random start dates.** For each fixed best period I replaced the TESS start by
1000 uniform starts over the ASAS-SN or Gaia span, kept the same lap and same
half-duration window, and used the sum of in-window magnitude excess over its
noise as the statistic.  The full table is `second_dip_random.csv`.

| TIC | ASAS-SN g p_start | observed g mean excess | ASAS-SN V p_start | Gaia G p_start | ASAS-3 V p_start |
|---|---:|---:|---:|---:|---:|
| 441738417 | **0.001** | +0.164 mag (6 nights) | 0.746 | not usable | -- |
| 170185718 | 0.032 | +0.018 mag (1 night) | 0.928 | 0.987 | -- |
| 387107961 | 0.020 | +0.026 mag (1 night) | 0.899 | 0.980 | 0.039 |
| 176615103 | 0.004 | +0.036 mag (3 nights) | 0.108 | 0.960 | 0.970 |
| 187261476 | 0.005 | +0.078 mag (4 nights) | 0.178 | 0.965 | -- |
| 430002604 | 0.767 | -0.003 mag | 0.082 | 0.957 | -- |
| 431878376 | **0.001** | +0.199 mag (2 nights) | 0.870 | **0.005** | 0.021 |

Low p_start values for 176615103 and 187261476 are **not** detections: the
observed mean is below the frozen depth threshold, the signal rests on a
flagged single point, and the allowed lap fails at another covered return.
For 170/387 the small p-values reflect many random starts landing in seasonal
gaps (score zero), not an eclipse; their selected-night mean is below the
acceptance depth.  ASAS-SN g is the useful ground-based test; the V band is
elderly/sparse and mostly gives upper limits.

**Injection recovery.** I injected the actual cleaned TESS profile (normalised
per star, amplitude and duration from the original event) at predicted times
into the real ASAS-SN g+V timestamps after their pair-phase and slow-baseline
subtraction.  Coverage is the fraction of 1201 laps across `P0 +/- 3 sigma`
for which at least one same-branch return would have passed the frozen depth
and 5-sigma threshold.  The original event was not counted as the second.

| TIC | g coverage | V coverage | either | interpretation |
|---|---:|---:|---:|---|
| 441738417 | 0.902 | 0.603 | **0.966** | detected repeats; REAL |
| 170185718 | 0.459 | 0.091 | 0.507 | too much blind time for DEAD; LIKELY |
| 387107961 | 0.336 | 0.142 | 0.441 | too much blind time for DEAD; LIKELY |
| 176615103 | 0.759 | 0.243 | **0.813** | >=0.80; missing repeats refute the lap; DEAD |
| 187261476 | 0.360 | 0.318 | 0.566 | LIKELY |
| 430002604 | 0.000 | 0.032 | 0.032 | the 2% dip is below our sensitivity; LIKELY |
| 431878376 | 1.000 | 0.000 | **1.000** | detected repeats; REAL |

Allowing both branches raises the coverage for 170/387/187/430 only to 66%,
71%, 76% and 9%; the frozen 80% line is still not crossed, so no extra DEAD
labels are justified.

## 5. Do duration and depth fit Gaia's orbit weights?

Gaia's single-star brightness (DR4 `phot_g_mean_mag`) is 12.516, 12.604, 10.267,
12.216, 9.972, 11.074 and 12.184 for the listed order; all have good-quality
ASAS-SN detections after the default mask removes saturated-pixel rows.  The
Gaia EB fit supplies model
depths (primary/secondary) of 24.2/11.9% (441738417), 60.8/43.9% (170185718),
28.6/19.3% (387107961), 8.2/0.3% (176615103), 5.6/1.4% (187261476),
105/0.57% (430002604) and 22.0/7.2% (431878376).  The 105% entry is
unphysical; the four stars without an EB-orbit row have no usable Gaia
`g_luminosity_ratio`/`temperature_ratio` (NaN), so Gaia gives no light weights
for them beyond these empirical eclipse depths.  Where present:
`g_luminosity_ratio`=0.0235/0.440/0.347 and `temperature_ratio`=1.69/1.05/1.13
for 441/170/387.  If the ratio is the secondary/primary G-band light ratio,
the faint-component shares are 2.3%, 30.6% and 25.7%.  A 16.7% dip in
441738417 therefore cannot be the faint secondary alone: the occulted object
must be on the dominant primary or be a third star that contributes light.
For 170 and 387 the observed dips are below either component's share.  The
important point is that the depths do not require an implausibly bright third
star; they do require blocking a substantial fraction of a luminous component.

For scale, with an assumed total mass of 2 Msun and the Gaia eccentricity and
conjunction branch, the projected path implied by duration, `v_conj * T / 2`,
is (in R_sun): 441738417 2.46, 170185718 1.24, 387107961 0.97,
176615103 3.82, 187261476 2.11, 430002604 3.54, 431878376 2.78.  For a
third star crossing one inner component this is approximately `R3 + R_component`
(a lower bound on the sum for a central chord).  The Gaia `logg` values 3.6-4.0
and temperatures 6100-8300 K describe evolved/subgiant or upper-main-sequence
components, so the inner stars themselves can supply 1-3 R_sun.  Consequently
the 8-34 h durations do **not** require a red giant: a normal 1-2 R_sun
subgiant/upper-main-sequence star (or a larger cool dwarf transiting a large
inner star) works for several targets; 176615103 and 430002604 need the larger
end of that range.  A pointlike dark remnant is disfavoured: its projected
radius is negligible, and it would produce neither the 17-34 h durations nor
the 13-39% depths.  A normal cool star, not necessarily a giant, is the least
contrived explanation.  These radius estimates are assumptions-dependent and
are not used in the verdicts.

## 6. Data provenance, failures and request budget

- **ASAS-SN:** the documented V2 Sky Patrol API is retired (its status returned
  "no longer operational"); the live V3 API was used.  Seven cone searches
  matched all seven targets within 0.06 arcsec.  Seven sequential V3 light-curve
  downloads (candidate-aperture photometry, g+V, all fields, all quality rows)
  were saved in `cache/second_dip/`; 28,873 good quality exposures remain after
  the default mask.  The data span ~2011-2026.  `second_dip_asassn_exposures.csv`
  and `..._nights.csv` give the pair-cleaned series.
- **Gaia DR4:** 7 epoch-photometry files were retrieved through the V3 Gaia
  route (one request each; no token).  G transits were used where they are
  clean; BP/RP at 431878376 confirms the event.  The Gaia TAP query for
  astrophysical columns (`SELECT *`) succeeded; the first named-column query
  returned HTTP 400 because those DR4 column names are absent, and two
  metadata-description requests returned HTTP 503 (server overload).  No
  values were invented for failed columns.
- **ASAS-3:** queried one at a time for all seven.  The four northern targets
  returned only the catalogue description (no data).  The three southern
  targets have data: 387107961 (main block 617 of 625 declared rows returned;
  the response ended early, rows were not filled), 176615103 (428 main rows)
  and 431878376 (195+622 rows in two consistent target blocks).  Headers
  `#ra=`/`#dec=` were checked against the TESS/Gaia positions; aperture 2 and
  grades A/B were used.  ASAS-3 responses end with a truncated chunked stream
  in Python requests; the received ASCII rows were parsed and only complete
  rows used.  These are low-S/N supporting data, not decisive alone.
- **Requests:** `second_dip_requests.csv` has 61 logged HTTP attempts
  (including failed V2/TAP probes and ASAS-3 chunk errors); plus three browser
  fetch probes made while choosing the service, 64 total, below the 100 cap.
  TESS data were local; no MAST downloads were needed for this job.
- **Code:** `second_dip_data.py` (readers), `second_dip_final.py`
  (per-star verdict summary and random/injection tests), `second_dip_tables.py`
  (event/forecast tables), `netlog.py`, `fetch_asas3.py`; exploratory copies
  and caches are under `cache/second_dip/`.  `second_dip.csv` is rewritten one
  star at a time.  `RULE_second_dip.md` is unchanged after its hash was made.
