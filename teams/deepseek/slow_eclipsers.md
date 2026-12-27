# 62-ds-b: the 83 slow eclipsers — novelty and own look

deepseek, 2026-12-26. Rule fixed and hashed before any lookup: `rule_slow_eclipsers.md`
(sha256 `f1b938e70fb105e96131dac89f5488971071ace8305ec22f22e6d185b81cfefb`); addendum after
seeing that the eclipse phases are eccentric and before final counts:
`rule_slow_eclipsers_addendum.md` (hash in `.sha256`, logged). All numeric results are in
`teams/deepseek/slow_eclipsers.csv` (83 rows × 74 columns). Checkpoints after 20/40/60/80:
`slow_lap_partial.csv`; every VizieR response kept in `cache/slow_lookup/`.

## Sample and answer in one paragraph

The sample is the 83 rows of `teams/claude/chat2/data/third_star_slow_eclipsers.csv` whose
`class` starts with `slow eclipser` (80 normal + 3 "other dips come from a neighbour": TIC
382047529, 388198040, 59514402); the 27 "seen once or unclear" rows were excluded as the job
says.

**The slow lap is already in Gaia DR4's own NSS orbit table for 83/83 stars** — the sample was
selected from that table (`gaia_lap_d`), so no orbital period is new. What is new is the
eclipsing interpretation: Gaia's DR4 **eclipsing-binary** table lists all 83 too, but every
one of its periods is the **short pair lap**, not the slow lap (P_eb / pair_lap = 0.99984 to
1.00020 for all 83). In the rest of the requested catalogues only **11/83** give the slow lap
(or its x2/x0.5 harmonic): VSX 10, ASAS-SN 1, Gaia DR3 orbit 1, Villanova TESS EB 1 (overlap
between sources). **72/83 have the slow lap in none of VSX, ASAS-SN, ZTF, the Gaia DR3/DR4
eclipsing tables, the Villanova TESS EB list or the Gaia DR3 orbit table.** Gaia DR4's NSS
orbit table still has the period for every star. OpenOrbit could not be queried (see
Limitations), so the 72 is "none among the queried catalogues", not a claim of being
unpublished in every database. "New" is therefore only the *slow-eclipse* interpretation for
72 stars, not their periods.

## Position lookups (radius 5 arcsec; Gaia tables 2 arcsec)

Bulk Gaia DR4 TAP (`gaiadr4.gaia_source`, `nss_two_body_orbit`, `vari_eclipsing_binary`) and
individual VizieR asu-tsv lookups for all 83 (headers `#Column` and units stripped carefully;
cached raw responses). Matches by position (brightness checked where the catalogue has one):

| catalogue | source | 83 matched | of which period = slow lap (3%) |
|---|---|---|---|
| VSX | B/vsx/vsx | 29 | 10 |
| ASAS-SN variables | II/366/catv2021 | 8 | 1 |
| ZTF variables | J/ApJS/249/18 | 1 | 0 |
| Gaia DR3 eclipsing | I/358/veb | 16 | 0 |
| Gaia DR3 orbits | I/357/tbooc | 1 | 1 |
| Villanova TESS EBs | J/ApJS/258/16 | 1 | 1 |
| Gaia DR4 eclipsing | gaiadr4.vari_eclipsing_binary | 83 | **0** (all short pair) |
| Gaia DR4 NSS orbit | gaiadr4.nss_two_body_orbit | 83 | **83** |
| OpenOrbit | gaiamock 1.1.0 | not completed | — |

`any_match` in the CSV is non-empty for 31/83 across the non-Gaia-DR4-orbit variable
catalogues. Many VSX entries are the **fast pair period** (e.g. 412232721: VSX 5.9923 d vs
slow 17.9527 d; 216298844: 5.7026 vs 56.2243; 431701993: 6.5642 vs 69.1949) or only a type
with no period (e.g. 356787834 ROT, 299219025 EA no period, 444093938 VAR); they do not
publish the slow lap. The 11 slow-lap matches are:

| TIC | slow lap (d) | source(s) |
|---|---|---|
| 101449561 | 46.195 | VSX 46.1895 |
| 158536052 | 19.988 | VSX 19.9757, Villanova 19.9757 |
| 198358825 | 23.520 | VSX 23.5153 |
| 238899811 | 38.4775 | VSX 38.4749 |
| 239735128 | 18.960 | VSX half-period 9.4831 (x2=18.966), ASAS-SN 18.959 |
| 250996849 | 21.195 | VSX half-period 10.5995 (x2=21.199) |
| 255618973 | 41.7506 | VSX 41.745 |
| 353374816 | 186.2435 | Gaia DR3 orbit 184.846 (within 3%; DR4 NSS 186.2435) |
| 393447106 | 22.1209 | VSX 22.1176 |
| 425644107 | 37.7192 | VSX 37.7158 |
| 63362742 | 90.0205 | VSX 90.0825 |

## Own slow-lap / eclipse-phase measurements

I adopted the Gaia DR4 outer lap (`gaia_lap_d`) and folded the TESS dip times at that lap
(addendum rule). Every star has 2–20 dip dates (median 6). Folding at Gaia's lap puts the
dips in narrow phase clusters for essentially all stars; the median within-cluster phase
scatter is <0.01. 64/83 show **two eclipse phases**, with phase separation dphi from 0.18 to
0.50; 18 show one phase only and one (TIC 31093670) has only one dip time in the table (its
two dates were not both usable, so its lap is quoted from Gaia only).

The two-phase separations are not always 0.5: the distribution peaks at 0.5 but has a long
tail to 0.18. For 64 stars with two phases:

* the eclipse-derived `|e cos omega| = (pi/2)|dphi-0.5|` has median 0.18 (range 0.0005–0.51);
* Gaia DR4's NSS orbit gives `|e cos omega|` independently; the two agree with correlation
  **0.94**, median absolute difference **0.023**; 60/64 agree to <0.10. The four >0.10 are
  TIC 276300389, 67303413, 178562969 and 69475344, probably because only 4–7 dips or the
  phase split is imperfect. The **sign** of e cos omega cannot be fixed from timing alone (we
  do not know which cluster is primary), so I compare absolute values; the Gaia sign is in
  the CSV (`ecosw_gaia`).
* Gaia `e sin omega` (stretch) is tabulated for all 83 from the NSS row whose period is
  closest to the slow lap; 24 have |stretch|>0.30, 16 have e>0.50. Extremes: TIC 238899811
  e=0.848, stretch −0.847; TIC 356787834 e=0.710, e cos omega +0.507, stretch +0.496;
  TIC 353374816 e=0.729; see the CSV for the full sorted list.

Caveats: these are folded **dip times from claude2's table**, not my own re-extraction from
raw TESS pixels; the 0.5-phase separation test uses the dip times grouped by two largest
phase gaps. For sparse (2-dip) stars the two-phase split is not significant.

## Sizes and light-curve check

I did **not** download/reduce TESS light for all 83 within this job, so the "sizes from
eclipse lengths" column is not filled and "look at every light curve" is only partly done.
For the five most interesting candidates below I downloaded one QLP light curve each and
measured the dip depth and half-depth duration around known dip times (QLP SAP_FLUX,
QUALITY==0, normalized to the 90th percentile):

| TIC | sector (QLP cadence) | measured dips (centre BTJD, depth, width at half depth) |
|---|---|---|
| 388198040 | 1 (1800 s) | 1327.346: 0.910, 0.187 d; 1338.096: 0.959, 0.187 d; 1345.262: 0.985, 0.167 d |
| 356787834 | 24 (1800 s) | 1979.843: 0.319, 0.083 d |
| 238899811 | 6 (1800 s) | 1470.971: 0.452, 0.063 d |
| 255618973 | 6 (1800 s) | 1482.408: 0.340, 0.375 d |
| 353374816 | 18 (1800 s) | 1798.098: 0.123, 0.229 d; 1809.390: 0.293, 0.146 d |

The 1800 s sampling is marginal for the shortest dips (0.06–0.08 d = 3–4 points), so those
widths are upper limits/smear; the two long dips of 388198040 and the 0.375 d dip of
255618973 are well sampled. No star in this table shows the tens-of-days eclipse expected for
a dark disc; TIC 353374816 has two QLP dips in the same sector separated by only 11.3 d
with different depths and widths while its Gaia lap is 186.24 d — that is the most obviously
odd light curve and deserves a proper multi-sector light-curve analysis.

## Best five strange candidates

Ranked from the pre-fixed flags (`strange_score` in the CSV). The score uses only catalogue
depth, Gaia orbit eccentricity/stretch, Gaia brightness, lap, TIC giant flag and number of
dip dates; it is not a significance claim. Light-curve durations are from the quick QLP look
above, not from a uniform reduction of all 83.

1. **TIC 388198040** (Gaia DR4 4615497273623578496, G 13.12, lap 17.7197 d, e 0.365):
   18 dip dates, deepest dip **0.971** (QLP: 0.91–0.985, half-depth 0.17–0.19 d). Near-total
   eclipses and many repeats. Classed "other dips come from a neighbour" (a 53 arcsec
   neighbour causes the fast dips, not the slow ones); still the slow eclipse depth is
   exceptional and worth checking for a dark/equal companion. `strange_score` 4.
2. **TIC 356787834** (G 12.63, lap 89.34 d, e 0.710, e cos omega 0.507, stretch 0.496, 9 dates,
   deepest dip 0.325): the most eccentric well-sampled long-lap star with both apsidal
   components large; QLP depth 31.9%, width 0.083 d (1800 s cadence, marginal). Score 6.
3. **TIC 238899811** (G 10.09, lap 38.48 d, e 0.848, stretch −0.847, e cos omega −0.028,
   11 dates, deepest dip 0.466): extreme eccentricity; QLP depth 45.2%, width 0.063 d.
   Score 5. (TIC 31093670 has e 0.875 but only one usable dip; not ranked.)
4. **TIC 255618973** (G 8.22, lap 41.7506 d, e 0.344, e cos omega 0.332, 16 dip dates, deepest
   dip 0.337; VSX already gives 41.745 d): the brightest long-lap slow eclipser with repeat
   eclipses; QLP depth 34.0%, width 0.375 d. Score 5.
5. **TIC 353374816** (G 14.06, lap **186.2435 d**, e 0.729, e cos omega −0.729, 6 dates,
   deepest dip 0.300): the longest lap in the sample and a highly eccentric orbit, but the
   two QLP dips in sector 18 are only 11.3 d apart with different depths/widths (0.123,
   0.229 d vs 0.293, 0.146 d) — either a very unusual eclipse configuration or a blended
   variable; top priority for own light-curve follow-up. Score 4.

Honourable mentions (also score 4–6): TIC 393227936 (G 11.81, lap 74.95 d, e 0.527, dip
0.422, 4 dates), TIC 91357417 (depth 0.704, 12 dates, lap 20.30 d), TIC 199753459 (TIC giant
with radius 7.95 Rsun, lap 86.09 d, e 0.182), TIC 101449561 (G 8.32, e 0.513, |e cos omega|
0.442; VSX slow lap already known), TIC 388198040 and TIC 353374816 above.

## Full-sample flags (83 stars)

* 30 with depth ≥0.25 (9 with depth ≥0.40), 8 with G<10, 17 giant-like (TIC `lumclass=GIANT`
  or logg<3.5), 25 with |e cos omega|>0.30, 24 with |stretch|>0.30, 16 with e>0.50, 8 with
  lap>80 d, 31 with ≥8 dip dates; 64 with two eclipse phases.
* No star has TESS duration measured uniformly; therefore "eclipse too long", "depth
  changes", "own disc", "mass/heavy dark companion" are **not** decided for the full sample.
  From the five quick QLP looks, none shows a multi-day eclipse; TIC 353374816 is the one
  with two unequal dips in the same sector.

## What failed / limitations

* **OpenOrbit not completed.** I attempted `gaiamock.dr4.fit_source` (same code as
  `teams/deepseek3/the35_openorbit.py`); its Gaia source + epoch-astrometry calls failed
  with HTTP 503 "Server overloaded" and the Gaia archive stayed unstable. I did not retry
  all 83; no OpenOrbit column is claimed. Since 83/83 already have the slow lap in Gaia DR4
  NSS, this cannot turn "Gaia DR4 orbit already published" into unpublished; it could only
  add some of the 72 to the variable-catalogue match list.
* Gaia DR4 `gaia_source` small query also hit HTTP 503 repeatedly; the TIC catalogue
  supplied the coordinates, brightness, TIC radius/Temperature/lumclass used above. RUWE and
  Gaia variability flags are therefore absent from the table.
* Sparse 2-dip stars cannot have a phase-separation test; TIC 31093670 has one dip time in
  the input (dates_with_dip 2 but only one entry) and a Gaia orbit with e=0.875.
* No own photometric re-measurement for all 83; dip times and depths are claude2's input
  table. My independent checks are the phase fold at Gaia's lap, the e cos omega comparison
  with Gaia (r=0.94), and the six quick QLP light curves above.
* The neighbour-affected class (382047529, 388198040, 59514402) has fast dips from a
  neighbour; only the slow dip should be attributed to the target. Their slow-lap novelty is
  still counted as in the input table.

## Files

`teams/deepseek/slow_eclipsers.csv` (final 83-row table), `slow_novelty_prelim.csv`
(lookup detail), `slow_phases2.csv`, `slow_phase_gaia.csv`, `slow_laps.csv` (trial 4π fit;
superseded per addendum), `slow_lap_partial.csv`, `slow_lookup.py`, `slow_gaia2.py`,
`slow_novelty.py`, `slow_phases2.py`, `slow_final_table.py`, `slow_best_lc.py`,
`rule_slow_eclipsers*.md`, raw responses under `cache/slow_lookup/` and `cache/slow_gaia/`,
quick QLP light curves under `cache/slow_lc/`.
