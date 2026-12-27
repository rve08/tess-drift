# Odd long eclipsers — the other 89 (job 30-ds3-b, deepseek3)

**Bottom line: no convincing new odd one.**  The 89 stars are the 100 long-eclipse pairs of
`teams/claude/chat2/long_eclipses.csv` minus the eleven weighed in
`weigh_long_eclipses.md`.  TESS light on the shared event dates, Gaia DR4 single
brightness points and Gaia DR4 single speeds all look consistent with ordinary (mostly
giant or subgiant) eclipsing binaries.  The most unusual candidates I found and checked
by hand are **TIC 240190091** (an 8.6-d, 34% eclipse with only its egress observed),
**TIC 370628806** (a boxy 3.8-d, 8% eclipse), and **TIC 150465032** (a flat-bottom 4.8%
eclipse with only a ~0.6% other eclipse).  None is proven odd; all three are good
follow-up targets.  Previously known odd ones that are inside these 89 are listed
separately below.  The full 89-row table is `odd_long_eclipsers.csv`.

## Data and method

- **Input:** `teams/claude/chat2/long_eclipses.csv` (100 rows; 11 weighed removed → 89)
  and `teams/claude/shared/check_long_eclipses_events.csv` (dates and sectors).
  45 of the 89 have TESS event light curves (104 event rows).  The other 44 are 33 with
  no covered predicted date, 9 with no TESS light, and 2 without a usable TIC/event row.
- **TESS:** downloaded 164 FITS light curves from MAST for those 45 stars: every event
  sector (96 unique TIC+sector pairs), extra sectors covering reported second phases,
  and extra sectors covering phase 0.5 where available.  Preference SPOC/TESS-SPOC
  PDCSAP (quality==0) → QLP SAP (quality==0; 4096-mask fallback).  Several sectors only
  exist as QLP; QLP SAP systematics are noted below.
- **Primary-eclipse fit:** one trapezoid per event on the normalised light curve:
  centre, depth, total duration T14, ingress fraction q_in and egress fraction q_out
  (fraction of T14 in the ramp), plus a linear baseline.  `q_edge` is the common edge
  fraction when q_in=q_out; q≈0.5 is a V shape and q<0.15 is very boxed/flat-bottom.
  A fit is called *good* if the in-eclipse coverage is ≥0.7 and both sides have ≥8
  baseline points; 89 of 104 event fits pass.  A few single-event stars are edge-limited
  (no ingress or no egress); those numbers are marked in the table.
- **Secondary eclipse:** (i) used `second_phase` where the shared table has one, predicting
  its dates in every downloaded sector and fitting them; (ii) for every star folded the
  TESS data from its event sectors on the observed primary centre and searched the whole
  phase curve (200 bins) for another dip; (iii) separately tested phase 0.5 for every star
  with available coverage, downloading the missing sectors (19 extra).  This matters
  because the `eclipse_btjd` and `second_phase` of claude2 are sometimes offset by a
  phase from claude1's ASAS-SN event dates for the same star.
- **Dips between:** a box-matched scan of every downloaded light curve, excluding every
  predicted primary and secondary phase (and the observed primary centres), then
  classified against the observed eclipse centres.  QLP SAP gives many small wiggles;
  TESS-SPOC/PDCSAP and QLP DET/KSPSAP often show them much weaker (see caveats).
- **Gaia single brightness points:** all 89 have `EPOCH_PHOTOMETRY`; 85 have both BP and
  RP.  I folded G on the lap, found the eclipse phase empirically, and measured the depth
  at that phase in G, BP and RP.  `bp_over_rp` is the blue/red depth ratio.  88 of 89 have
  at least one valid `EPOCH_PARAMETERS_RVS_SINGLE` visit (median 36); I record n_rv,
  median error and peak-to-peak swing (no orbit fitting).

## Results at a glance

- **Depth** (good TESS events; among stars with a good event): median 17%, range 4–42%.
  **T14:** median 0.56 d, range 0.09–8.64 d.  **q_edge** (common-edge trapezoid, all 45):
  median 0.33, quartiles 0.27–0.39; only three stars below 0.16.
- **Shape of the edges:** after excluding edge-limited fits the ingress/egress asymmetry
  `(q_out−q_in)/(q_out+q_in)` has median 0.002 and quartiles −0.003/+0.009.  No star
  shows a robust lopsided eclipse.  The two large nominal asymmetries are not real:
  TIC 649007410 (0.33) has no egress in its only primary sector (the data start/stop
  inside the eclipse), and TIC 283994276 (0.13) is also missing one baseline side.
- **Depth changing between sectors:** among stars with ≥2 good events the largest
  changes are TIC 460592200 (0.299 vs 0.214, same T14 and q; QLP vs TESS-SPOC),
  TIC 434159704 (0.117 vs 0.098), TIC 263005245 (0.166 vs 0.141), TIC 381840613
  (0.153 vs 0.132) and TIC 76764109 (0.105 vs 0.091).  They are 5–15% effects at the
  few-σ level, mostly between reduction products, and none has a coherent shape change.
  I do not call any a real changing eclipse.
- **Blue against red:** `bp_over_rp` has median 1.03, quartiles 0.93–1.14, range
  0.62–4.97.  Most are within the normal chromatic limb-darkening range.  Extremes:
  high TIC 147649278 (2.47; already explained by claude2 as a giant eclipsing a small
  bright star), TIC 319794938 (1.87), TIC 218256281 (1.77), TIC 451171606 (1.73),
  TIC 294635285 (1.64), TIC 123417372 (1.64); low TIC 86010799 (0.62),
  TIC 108468791 (0.69), TIC 214764951 (0.70), TIC 58038690 (0.75), TIC 68449516 (0.78),
  TIC 295286509 (0.79), TIC 232790359 (0.80).  No grey/achromatic eclipse stands out as
  a dark-disc-like event; TIC 135917659 (known dark-disc candidate) has BP/RP=1.09.

## Odd-one checks

### Flat bottom with a companion that gives no light

The most boxed/flat-bottom good fits are TIC 346695400 (q=0.11), TIC 370628806 (0.13),
TIC 218256281 (0.17), TIC 150465032 (0.20) and TIC 11592831 (0.20).  I checked all of
them for the other eclipse:

- TIC 218256281: secondary found at phase 0.50, depth 0.035 (from sector 104; the event
  sectors do not cover phase 0.5) → **not dark**.
- TIC 346695400: secondary reported at phase 0.574 and seen (depth 0.042) → not dark.
- TIC 370628806: secondary reported at phase 0.282; sector 36 starts 0.55 d after its
  predicted centre and shows only the egress (extra dip depth 0.021) → probably not dark.
- TIC 150465032: the folded TESS curve (5 event sectors) shows a shallow other dip at
  phase 0.58, depth 0.0056 vs primary 0.048; Gaia G/BP/RP depths 0.042/0.041/0.042
  (bp/rp=0.98, achromatic).  A low-luminosity cool companion, not a zero-light one.
- TIC 11592831: other eclipse at phase 0.51, depth 0.0047 vs primary 0.060; colours
  0.050/0.051/0.051 (bp/rp=1.00).  Same conclusion: a faint cool companion.
- TIC 214764951 and TIC 378969362 have folded-curve detections at phases 0.065 and
  0.15 with depth 0.0044 and 0.012 (primary 0.257 and 0.195): again faint companions,
  not dark ones.  TIC 214764951's dip is only ~5σ in the folded scan and needs
  confirmation.

So no star in the 89 shows a convincing flat-bottom eclipse with a genuinely dark
companion.  The low surface-brightness companions (TIC 150465032, 11592831) are the
best places for a low-mass-star/brown-dwarf search; the secondary dips are detected and
measured.

### Second eclipse missing

16 of the 89 have a reported `second_phase`.  After sorting out which phase the TESS
event dates actually refer to, the other eclipse is detected in **12** (TIC 229602660,
283994276, 258393574, 346695400, 53790199, 50786845, 159438845, 74965330, 649007410,
108468791, 103555767, and 460592200 via its extra dip).  One is only partly covered
(TIC 370628806; egress at the start of sector 36).  Three are not covered by our data
(TIC 119967782, 438832520 — its predicted time falls in a data gap, 118829649 whose
event dates are at the second phase and whose other phase was not covered).  In
addition, the folded curves reveal other eclipses at new phases for TIC 261219794
(0.175), 311828589 (0.83), 68449516 (0.515), 183562384 (0.38), 263005245 (0.87),
394732504 (0.23), 330330397 (0.81), 381840613 (0.17), 439410354 (0.795), 378969362
(0.15), 150465032 (0.58), 11592831 (0.51), 214764951 (0.065) and 76764109 (0.185)
(all depths ≥0.002).  **I find no case where the orbit says a second eclipse must be
there and a well-covered TESS light curve shows it absent.**

### A dip between that belongs to neither

An automated scan found 38 candidate dips in 16 event stars.  Most are simply the other
eclipse at a previously unknown phase (e.g. TIC 261219794 at phase 0.175 in two sectors,
TIC 68449516 at 0.515, TIC 74965330 at 0.295), or QLP systematic wiggles.  The few
stars with several large "extra" dips in QLP SAP (TIC 439410354, 86010799, 232790359,
103555767) have much smaller variability in QLP DET_FLUX/KSPSAP_FLUX, and 439410354's
other-sector TESS-SPOC light curve shows no such dips.  **No convincing third-body dip
was found.**  Full list: `odd_extra_dips.csv`, classification in
`odd_extra_dips_classified.csv`.

## Best three checked by hand in every downloaded sector

I inspected all downloaded TESS sectors (and the Gaia light curve) for these three:

1. **TIC 240190091** (Gaia 2075716810381985152, G=12.72, P=922.873 d, G=12.72, giant
   Teff=4538 K, logg=2.04).  Only sector 74 catches the eclipse and only its egress:
   sector 74 starts *inside* the eclipse at 3313.0, flux 0.67, rises to 1.0 over ~4.6 d.
   A trapezoid fit gives depth **0.337**, T14 **8.64 d** but no left baseline (so T14 is
   a fitted extrapolation, ≥ the observed 4.6-d egress).  The 30-min Gaia G points give
   depth 0.245; BP/RP = 0.236/0.245 (achromatic).  Sector 41, which should cover phase
   0.5, is flat (depth 0.002).  The other eclipse phase is unknown (the shared table has
   no `second_phase`), so I cannot call the second eclipse missing.  This is the longest
   eclipse in the sample and is consistent with a red-giant pair; a disc is not excluded
   without a second phase and radii.
2. **TIC 370628806** (Gaia 5243649434807628800, G=11.64, P=260.593 d, giant Teff=4601 K,
   logg=2.39).  Sector 90 (QLP, 200 s) has one complete primary: **depth 0.081, T14
   3.84 d, q_edge 0.134, χ²_red 0.83** — a clean flat-bottom eclipse.  Gaia G=0.096,
   BP/RP=0.119/0.081 (ratio 1.46).  Sector 36 (QLP 600 s) starts 0.55 d after the
   predicted secondary at phase 0.282; it starts inside the dip and shows a declining
   egress with depth ~0.021 — a second eclipse is present but only partly covered.
   Sector 38 (phase 0.5, not the predicted secondary phase) is flat.  A boxy primary plus
   a shallow secondary at phase 0.28 is what an eccentric giant binary looks like; no
   disc or dark-companion signature is required.
3. **TIC 150465032** (Gaia 5587540216297835136, G=11.54, P=27.6528 d, Teff=6379 K,
   logg=3.78).  All five event sectors (7, 8, 34, 61, 88; 5 good events) give the same
   eclipse: **depth 0.048, T14 0.427 d, q_edge 0.198, χ²_red 1.10**, with no sign of a
   change in depth or T14 between sectors.  The phase-folded TESS curve shows a shallow
   other dip at phase 0.58, depth **0.0056**, which is not in the shared equal-phase
   second list.  Gaia G/BP/RP depths are 0.042/0.041/0.042 (achromatic, bp/rp 0.98).
   The primary is flat-bottomed and the companion is very faint, so this is the best
   low-luminosity-companion candidate; a ~0.5% secondary still means the companion is
   not literally dark.

I also hand-checked **TIC 649007410** (apparent 0.33 asymmetry is an observational gap:
sector 19 has data only from the ingress through the bottom and then after the egress;
secondary sectors 73 and79 show a complete shallow eclipse, T14 1.74 d vs primary
~4.85 d), **TIC 283994276** (sector 99 covers only the eclipse and no left baseline;
sectors 9/35/62/89 show its secondary at phase 0.499 with depth 0.12–0.14; sector
100's missing "dip" is a data gap at the predicted time), **TIC 421786453** (the known
~10-d fade fills half a sector; sector 17 is partial and QLP flattening makes a clean
fit impossible), **TIC 218256281** and **TIC 346695400** (already OPEN in
`weigh_long_eclipses.md`; both flat-bottom eclipses with secondaries seen), and
**TIC 135917659** (already the dark-disc candidate in
`teams/claude/chat2/dark_disc_135917659.md`; no TESS event in the shared event list).

## Already-known odd/explained stars inside these 89

| TIC | What is already known | What my data add |
|---|---|---|
| 135917659 | dark-disc candidate, 27-d fade, claude2/deepseek | no TESS event; Gaia G dip 0.273, BP/RP 0.28/0.26 (ratio 1.09) |
| 218256281 | OPEN in `weigh_long_eclipses.md` (18 Suns, cool giant + hot companion) | flat-bottom T14 2.21 d, depth 0.172; secondary at phase 0.50 depth 0.035 (sector 104) |
| 346695400 | OPEN in `weigh_long_eclipses.md` (24 Suns) | flat-bottom T14 ~3.0 d, depth ~0.08; secondary at phase 0.574 depth 0.042; sector 66 has strong QLP variability |
| 421786453 | claude1's TESS "miss": ~10-d fade fills half a sector | partial sector 17; not a new odd one |
| 147649278 | claude2: giant in front of small bright star | BP/RP depth ratio 2.47 follows that explanation |
| 358743642, 103099031 | claude1: ASAS-SN date weak, TESS miss | our TESS event depth is 0.004/0.001 — no eclipse at the listed date |

## What did not work / caveats

- The TESS event file only samples some phases.  Several "no second" entries are simply
  no coverage, not absence; the table has `second_covered`/`second_good` and the flags
  `no-2nd-in-fold` should be read that way.
- The phase zero in `long_eclipses.eclipse_btjd` and the event dates from claude1's
  ASAS-SN clock are not always the same eclipse (10 of 132 event dates are not at phase
  0 or at `second_phase`).  I therefore used observed TESS centres for folding, not the
  table phase blindly.
- QLP SAP is the only product in many event sectors.  QLP DET_FLUX/KSPSAP_FLUX removes
  long eclipses (e.g. it leaves only 0.014 in TIC 232790359 and 0.000 in TIC 370628806),
  so I did **not** use it as the primary measure; but its smaller scatter shows that
  several extra QLP-SAP wiggles are systematics.  TIC 439410354's extra dips in QLP SAP
  s97 do not appear in its TESS-SPOC s30 light curve.
- Some primary fits are edge-limited (no ingress or no egress): TIC 240190091,
  421786453, 283994276, 460592200 s64, 346695400 s103.  Their T14/depth numbers are
  extrapolations, and they are the main reason why I do not claim a shape oddity from
  asymmetric fits.
- BP/RP depths come from very few Gaia points in eclipse (typically 2–5 per band);
  the ratio is indicative, not a precise colour measurement.
- No full orbital or disc model was fitted; no ASAS-SN was used (job limit); no
  literature/novelty check was done.  A "not odd" entry here is a statement about the
  data I looked at, not a physical exclusion.

## Files

`odd_long_eclipsers.csv` (all 89, with flags), `odd_tess_events_quality.csv` (104 event
fits + coverage flags), `odd_tess_stars.csv`, `odd_tess_secondary_quality.csv`,
`odd_tess_fold_scan.csv`, `odd_tess_halfphase.csv`, `odd_extra_dips.csv`,
`odd_extra_dips_classified.csv`, `odd_gaia_summary.csv`.
Code: `odd_download_gaia.py`, `odd_gaia_meta.py`, `odd_gaia_source.py`, `odd_mast_query.py`,
`odd_download_tess.py`, `odd_download_tess_secondary.py`, `odd_download_opposite.py`,
`odd_download_halfphase.py`, `odd_tess_fit.py`, `odd_tess_quality.py`,
`odd_tess_secondary.py`, `odd_tess_halfphase.py`, `odd_extra_dips.py`,
`odd_classify_extras.py`, `odd_fold_scan.py`, `odd_gaia_phot.py`, `odd_make_table.py`,
and plotting/hand-check scripts `odd_plot_candidates.py`, `odd_plot_full.py`,
`odd_plot_fold.py`.  Raw cache: `cache/odd/` (Gaia `gaia/`, TESS `tess/`, logs).
