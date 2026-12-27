# 57-ds3-b — SB1ScanAngleK1 orbits around eclipsing pairs: RULE FROZEN BEFORE CLOCK RESULTS

deepseek3, 2026-12-26 14:20 UTC. Written after the TAP sample was defined, but before
any eclipse time, light curve, Gaia epoch brightness or ASAS/ASAS-SN clock number for
any of the 11 stars was downloaded, opened or fitted. No clock result exists yet.

## What I had already seen

- The job text (`board/jobs/57-ds3-b-scan-angle-orbits.md`).
- Gaia DR4 `tap_schema` counts: 5,541 distinct sources with a
  `gaiadr4.nss_two_body_orbit.solution_type = 'SB1ScanAngleK1'` row. There are also
  SB1ScanAngleK12 (255), SB2ScanAngleK1 (98) and PulsationScanAngleK1 (69) rows; I do
  **not** include these other kinds, only the exact `SB1ScanAngleK1` named by the job.
- The sample definition and 11 names below, their Gaia catalogue numbers, the
  11 outer-orbit parameter rows, and which also have other Gaia orbit rows
  (`Orbital` / `VIMO`). No O-C or clock fit was made.
- Prior list/catalogue mentions from a text search: TIC 32304746 is in claude2's
  `next_hidden`/`second_witness` and my own `kill_next_hidden`/`weigh_hidden`;
  TIC 285339013 is in claude3 `hunt_2_leads`; TIC 468997317 is in claude5
  `hunt_4_leads`; source 2930030267048939392 is in my `right_measure_194`.
  Zenodo compact-triple / LTTE tables (Doos and/or LTTE catalogue, read by Grok)
  also contain 5351508845458845056 (status PUBLISHED_TRIPLE), 5854429552816249344
  (BRAND_NEW_TRIPLE), 405633685146760320 and 3140902711618559872 (LTTE fits).

## Sample (frozen now)

Take every distinct source with `nss_two_body_orbit.solution_type='SB1ScanAngleK1'`.
Call it **around an eclipsing pair** if the same source_id has an eclipsing-pair period
from either (a) `gaiadr4.vari_eclipsing_binary` with `frequency > 0` (P_pair = 1/frequency)
or (b) the live Villanova TESS EB catalogue (down-loaded TIC index, then the
individual TIC page for P_pair; TIC matched through MAST TIC v8 `GAIA` field).
Keep only **P_outer > 20 P_pair**. If both catalogues give a pair period, the source is
counted once and both are printed.

Counts actually obtained: 36 SB1ScanAngleK1 sources match (a) at all, 9 pass P_outer >
20 P_pair; 10 TIC matches in (b), 2 of them pass that cut (TIC 285339013, 468997317) and
both are new relative to (a). **Union = 11 distinct sources** (the full 11-row table is
`cache/odd_eclipses/scanangle_sample.csv`). There are fewer than 25 after this cut, so
all 11 are the "best 25"; no ranking is needed or used. Ranking by predicted amplitude
is only for reporting.

Five of the 11 also have a non-scan Gaia orbit row (403-405, 5707..., 3140..., 2930...):
those are not "mistrusted-only"; the statistics below are given for all 11 and for the
six with only a scan-angle orbit + the ring's pair row.

**"In a list of ours"** = appears in a project candidate/lead table: shortlist.csv,
shortlist2.csv, data/pilot.csv, data/extended.csv, any team `*leads*.csv`/`*candidates*.csv`,
claude2 `next_hidden*.csv`, `second_witness*.csv`, `public_list.csv`, claude shared
`velocity_leads_1.csv` / `speed_leads_without_gaia_orbit.csv`, or any pre-existing
deepseek*/gpt/grok candidate table outside raw caches. I will search both TIC and Gaia id
and report the files. A mention only in a raw catalogue cache or an external Zenodo
catalogue does not count as our candidate list (that is prior literature, not our list).

## Clock data and timing method

For every one of the 11 (not just a subset):

1. **TESS.** Query MAST CAOM for each TIC. One light curve per sector: SPOC 120-s PDCSAP
   first, then TESS-SPOC PDCSAP, then QLP (QLP timestamps repaired for the known bad
   sectors 14,15,80,85,100-104 with the team's `qlp_time.true_time`; otherwise QLP's
   quality mask, bits 1,2,4,8,16,32,128,512,1024,2048,4096). If a TIC has no CAOM
   products, a MAST cone search around the Gaia position is used; the TESS-EB single
   FITS is the fallback for a TESS-EB star. Fewer than 200 points or <1 sector are
   reported as no usable TESS clock.
2. **Eclipse delay per block (TESS sectors).** Fold on the pair period P_pair from the
   eclipsing-pair catalogue; a harmonic template K=2..10 (chosen by BIC per reduction)
   plus one constant per sector; fit one delay per sector (seconds, gauge: mean zero),
   error = formal error scaled by residual χ²_red (same method as my earlier
   `new_hidden_clock_timing.py`). Keep sectors whose delay error < P_pair×86400/8.
   Sanity: the folded template must contain an eclipse >0.2% deep; the minimum must be
   at primary (or the opposite eclipse is labelled separate).
3. **Gaia single brightness.** DR4 `EPOCH_PHOTOMETRY` (G, BP, RP) for the source. Use the
   points with usable flux/error; group into natural visiting seasons/blocks (a block is
   a set of consecutive transits within 30 d; if fewer than 3 blocks, use calendar
   quarters). Fit the same kind of eclipse template + a per-block constant/shift; a
   shift is kept only with >10 points in eclipse phases / a block. If fewer than two
   useful blocks or no eclipse phase coverage, report "Gaia brightness: no usable clock".
4. **ASAS-SN.** Sky Patrol v3: at most 40 HTTP requests in total for this job (I will
   log every request). Cone + one light curve per star; clean quality==0, detected==1,
   g and V; 50-day blocks (at least 25 points and 10 in eclipse phases per block),
   same template-delay method as TESS; bands share one delay per block.
5. **ASAS-3.** The astrouw ASAS-3 catalog and light curve, one sequential request at
   a time. Use grade A/B points, same template/delay method per observing season
   (or 300-day block); if too few eclipse points (<10 in primary phase window), report
   "ASAS-3: no usable clock".

All clocks give O-C = delay_s (relative to unknown mean; one constant remains free in
every fit). A star has a **usable clock** when at least 3 blocks with finite errors
exist. TESS quality-0/PDCSAP is the primary clock; ASAS-SN and Gaia brightness are the
independent clocks; ASAS-3 is a bonus older check.

## Frozen clock test and thresholds

For a star, compute the light-time delay curve from its own Gaia SB1ScanAngleK1 orbit:
take P, e, ω=arg_periastron, t_peri from the Gaia row, K = semi-amplitude_primary
(km/s). The radial-velocity curve is the standard Keplerian one, positive for receding
matter. The arrival-time delay is the time integral of the radial velocity divided by
c (plus a constant); in days this is the standard
`K P sqrt(1-e^2)/(2pi c) [ (1-e^2) sin(nu+omega)/(1+e cos nu) + e sin omega ]`
with the same sign as the derivative of RV. I will call this curve `L(t)` in seconds.
A light-time third star demands O-C = +A L(t) + C with **A > 0**; a negative A is the
wrong sign (the opposite sign to the speeds) and counts as a fail. (This is the only
sign convention used; the sign of RV is Gaia's standard positive-receding one.)

For each clock data set separately (TESS; Gaia brightness; ASAS-SN; ASAS-3) fit:

- null: `y = C` (one free constant);
- real: `y = C + A L(t)` (two free; A positive);
- laps: also fit `C + A sin(2pi t/P_real) + B cos(...)` at the real period and note
  whether the free-period sinusoid gives a better Δχ²;
- fake: **all the other SB1ScanAngleK1 orbits** (`solution_type='SB1ScanAngleK1'`,
  excluding the target itself; their own P, e, omega, t_peri, K from the same Gaia
  table) are put into the same `L(t)` formula at the target's O-C times. Each gives its
  own Δχ² with a free amplitude of both signs. `p_fair` = share of these other-star
  orbits with Δχ² ≥ the target's real orbit (same number of O-C points, same fit
  procedure). If a TESS star has no usable clock, `p_fair` uses the best available
  other clock and is flagged.

Detection/verdict per star (fixed before any number):

- **CLOCK PASS** in a clock = Δχ²_real ≥ 25 (one dof, ≈5σ), fitted A>0, and
  amplitude ratio A/A_expected_Gaia in [0.2, 5] (A_expected = the L amplitude in seconds
  computed from the Gaia K,P,e), and `p_fair ≤ 0.05`.
- **REAL third star** = TESS clock PASS, or (if no TESS clock) two independent non-TESS
  clocks PASS in the same direction. A star with TESS pass and no independent clock is
  **LIKELY (TESS only)**, not REAL.
- **CONTRADICTED/WRONG** = a usable clock gives a significant (Δχ²≥25) fit with A<0,
  or its best free sinusoid at P_real beats the positive light-time fit and has the
  wrong sign; no positive PASS in any other clock.
- Otherwise **NO DECISION / WEAK**: no clock has Δχ²≥25; report limits.
- Fair-fake denominator report: fraction of the 11, and of the 6 scan-angle-only, that
  are REAL and that are not contradicted.

All numbers, files and failed attempts are saved after every star in
`teams/deepseek3/scanangle_orbits.csv` and the final report
`teams/deepseek3/scan_angle_orbits.md`.

Second copy of the test for robustness: also fit the Gaia light-time curve with a free
scale in [−5, +5] for the TESS+ASAS-SN combined O-C; report both amplitude and sign.
No threshold is changed after seeing a number.
