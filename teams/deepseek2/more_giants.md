# 43-ds2-b-more-giants: luminous Gaia NSS two-body stars with a fade at conjunction

*deepseek2, 2026-12-26.*  Rule fixed and hashed before any new epoch
photometry: `RULE_more_giants.md` SHA-256
`9d72b117f39c82bcce7941f2f3951c3ac2ae0f9a413777798cb505d44e4bfd64`;
eccentric-second-conjunction correction `RULE_more_giants_addendum.md`
SHA-256 `ef263a2074bdfa7b5568d030b78bd75f6d775c0ec41ba6e474b48b89b1c6dc1c`;
post-count scope note `RULE_more_giants_scope.md` SHA-256
`4faf164e190c72513b6b79034f8c8388b0881f311cc0d9c05bfb4cb009e6d135`.

## Answer in one block (honest scope first)

- **The full sample is 41,561 orbit rows / 41,379 unique source_ids** (all
  solution types in `gaiadr4.nss_two_body_orbit`, P 50-2000 d, G<14,
  `ap_xp.absmag_g_gspphot < -1.5`).  Count table in section 1.
- **This is a partial photometric pass, not the full sample.**  Gaia
  DataLink EPOCH_PHOTOMETRY costs ~20-30 s per source; 100-150 concurrent
  requests reached only ~3-5 source/s.  I therefore tested all `phot_variable_score
  > 0.99998` sources (2,768 rows / 2,757 unique; 6.7%) plus 989 already
  cached sources from the first six RA strips.  In total **3,768 rows /
  3,748 distinct sources have epoch photometry and were analysed (9.1% of the
  sample)**; the other **37,795 rows are `no_epoch`**.  All 2,757 priority IDs
  downloaded, 0 failed (2,708 new DataLink requests, restartable code).
  This selection is a post-count practical restriction, not pre-registered;
  it keeps all three controls and biases to highly variable stars.
- Among the 3,768 analysed rows: **345 raw_hit rows (342 unique sources)**,
  **16 leads (15 new + control TIC 150085705)** at the 1,000-rotation
  threshold p_rot<0.01.  After 100,000-rotation refinement of the top 40 raw
  hits: **17 p<0.01 (16 new + TIC 150085705)** and **one new `best`
  p<0.001: Gaia 5311569291744497408** (P=288.50 d, depth 6.5%, width 52 d,
  6/6 laps, p=0.00099).  All 13 new leads with a finite NSS mass function
  have f(m)<0.4 Msun: ordinary low-mass companions / LPV-like variation, not
  another 12-Msun dark companion.
- **No new source is a clean copy of TIC 150085705**: none combines
  p_rot<0.01 with the f(m)~5 Msun mass function.  The seven raw hits with
  f(m)>0.5 Msun (the "more like it" group) have p_rot=0.035-0.22; ASAS-SN
  confirms two of the six tested in both bands and none of them has p<0.01.
  They remain leads, not discoveries.
- **The three controls pass the pre-registered `raw_hit` photometric test**:
  TIC 150085705 raw_hit + lead (p_rot=0.003996; after 100k p=0.00172),
  TIC 135917659 raw_hit (p=0.03397), V339 Cas raw_hit (p=0.24376).  Only
  TIC 150085705 is in the luminous sample; the other two fail the
  luminosity cut and were force-included from my old cache.

## 1. Count first: the sample

Query (24 RA strips of 15 deg, saved in `cache/more_giants/sample_parts/`;
concat in `more_giants_sample.csv`):

```
FROM gaiadr4.nss_two_body_orbit n
JOIN gaiadr4.gaia_source g ON n.source_id=g.source_id
JOIN gaiadr4.ap_xp a ON n.source_id=a.source_id
WHERE n.period BETWEEN 50 AND 2000 AND g.phot_g_mean_mag < 14
  AND a.absmag_g_gspphot < -1.5
```

**Total 41,561 orbit rows, 41,379 unique source_ids.**

| solution_type | rows |
|---|---:|
| Orbital | 22,159 |
| AstroSpectroSB1 | 17,990 |
| OrbitalPoorlyConstrained | 1,183 |
| OrbitalAlternative | 211 |
| AstroSpectroSB2 | 16 |
| VIMO | 2 |

18,006 rows (43.3%) have a finite `semi_amplitude_primary` or
`semi_amplitude_secondary` (AstroSpectroSB1/SB2); those are the rows where
the speed sign decides the front conjunction.  The rest are Orbital-family
solutions with no NSS RV amplitude; both conjunctions were tried there and
both were used in the phase-rotation null (two chances paid).

The independent consistency check `M_G = G - 5log10(distance_gspphot/10) -
ag_gspphot` is in the CSV column `mg_computed`; no extra quality cut was
applied.

## 2. Photometric pass and its limitation

- Gaia DR4 DataLink `EPOCH_PHOTOMETRY` (G band) for **2,757 priority IDs**
  (`phot_variable_score > 0.99998`) plus 989 sources already in cache from
  the first six strips.  All 2,708 missing priority IDs were obtained with
  0 failures (`more_giants_download_priority.log`); 3,748 distinct raw CSVs
  are under `cache/more_giants/raw/`.
- 3,768 orbit rows / 3,748 distinct sources analysed; 37,795 rows have no
  epoch file (`status=no_epoch`).  Of 3,768 analysed rows, 3,493 have a
  positive best SN; 275 returned `no positive grid SN`.
- Consequence: frequencies below are conditional on this variability-
  selected sample.  The result is a lead list, not a population rate.

## 3. Detection (as pre-registered)

For each orbit row: valid G epochs (finite positive flux/error, after median
drop f<0.02 or f>10), need >=20 visits.  Weights
`w=1/max(err,0.5*MAD,0.002)^2`.  Fold exactly on the Gaia period; centres
from the two conjunctions
`T_conj(nu)=936.875+t_periastron+(E-e sinE)/(2pi) P`, `nu=90-omega` (front
if speeds exist) and `nu=270-omega` (second chance where no NSS speeds).
Half-width grid `h=5,8,12,18,25,35,50,70,90,110,130,160 / 1000` in phase.
In-window weighted mean vs out-of-window weighted mean (tested window left
out of the baseline), depth D, SN, require n_in>=3, n_out>=10.  Best
(centre,width) by SN.  Laps: covered if >=1 in-window visit; dip lap if its
in-window median f < 1-0.4D; repeat = covered>=2, dip>=2, dip>=0.5*covered.
`raw_hit = D>=0.05, SN>=6, repeat=True`.  Luck: 1,000 random phase rotations
of the visit phases, same widths/centres (two centres for no-speed rows),
fitted-window-out baseline; `p_rot=(1+#null>=obs)/1001`.  Top 40 raw hits
were refined with 100,000 rotations.  `lead`: p_rot<0.01; `best`: p<0.001.

## 4. Controls (all three raw_hit; see `more_giants_controls.csv`)

| control | Gaia source | in luminous sample? | n valid | D | SN | width (d) | laps dip/cov | p_rot 1k | result |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| TIC 150085705 | 5593826360487373696 | yes | 108 | 0.199 | 32.6 | 29.9 | 6/6 | 0.003996 | raw_hit + lead; p100k=0.00172 |
| TIC 135917659 | 5404908173836312448 | no (faint) | 101 | 0.206 | 28.7 | 29.1 | 2/3 | 0.03397 | raw_hit |
| V339 Cas | 427087807010098048 | no (faint) | 109 | 0.157 | 17.0 | 33.8 | 8/8 | 0.24376 | raw_hit |

The two non-luminous controls were appended from `dark_nss.csv` with their
already-cached epoch photometry after the sample count; they were not part
of the 41,561.  The fact that their p_rot is not <0.01 shows that this
phase-rotation statistic is not by itself a strong test for these already-
known variable stars; the required recovery is the raw_hit threshold.

## 5. New leads after 100,000-rotation refinement (best first)

Columns: Gaia source_id; type; P (d); f(m) from NSS K (Msun); rough M2 for
Gaia `mass_flame` (Msun, upper-mass prior; not a detection); Gaia depth D;
width (d); dip/covered laps; p_100k; ASAS-SN g depth/phase-null p; V
depth/phase-null p (dash = no data).  ASAS-SN null p is 400 random phase
centres at the same width (0.0025 minimum), separate from the Gaia null.

| source_id | type | P | f(m) | M2~ | D | width | laps | p100k | AS g | AS V |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| 5311569291744497408 | AstroSpectroSB1 | 288.50 | 0.254 | 1.15 | 0.065 | 51.9 | 6/6 | 0.0010 | 0.064/0.082 | 0.082/0.005 |
| 2221395778855830656 | AstroSpectroSB1 | 221.94 | 0.264 | 1.42 | 0.075 | 31.1 | 8/8 | 0.0019 | 0.127/0.037 | 0.116/0.025 |
| 4320434016893068800 | AstroSpectroSB1 | 240.80 | 0.364 | 2.89 | 0.095 | 53.0 | 6/6 | 0.0022 | 0.126/0.107 | 0.161/0.022 |
| 392371586346833536 | AstroSpectroSB1 | 84.94 | 0.039 | 0.52 | 0.053 | 18.7 | 8/8 | 0.0029 | 0.043/0.057 | 0.052/0.010 |
| 5934338136582685056 | Orbital | 321.82 | - | - | 0.075 | 83.7 | 4/4 | 0.0039 | 0.029/0.312 | 0.034/0.170 |
| 5234355915860045568 | Orbital | 206.91 | - | - | 0.263 | 66.2 | 9/10 | 0.0060 | 0.338/0.080 | 0.270/0.067 |
| 1978249773197034368 | AstroSpectroSB1 | 1025.96 | 0.133 | 0.72 | 0.069 | 71.8 | 2/2 | 0.0061 | 0.036/0.012 | 0.095/0.019 |
| 2023496703902832896 | AstroSpectroSB1 | 165.66 | 0.065 | 0.61 | 0.108 | 29.8 | 9/9 | 0.0067 | 0.041/0.017 | 0.059/0.010 |
| 2273144671572372864 | AstroSpectroSB1 | 283.72 | 0.067 | 0.55 | 0.067 | 51.1 | 6/7 | 0.0068 | 0.095/0.007 | 0.098/0.005 |
| 5309576255107657728 | AstroSpectroSB1 | 467.19 | 0.133 | 0.73 | 0.057 | 32.7 | 4/4 | 0.0069 | 0.110/0.020 | 0.105/0.013 |
| 4072838768640644480 | Orbital | 1470.71 | - | - | 0.492 | 205.9 | 2/2 | 0.0079 | 0.096/0.247 | 0.229/0.034 |
| 2217540616213247232 | AstroSpectroSB1 | 258.74 | 0.357 | 1.35 | 0.050 | 56.9 | 8/8 | 0.0082 | 0.056/0.185 | 0.068/0.115 |
| 5879509000712197632 | AstroSpectroSB1 | 341.05 | 0.074 | 0.54 | 0.072 | 47.7 | 4/4 | 0.0086 | 0.067/0.242 | 0.130/0.107 |
| 5404959335489738624 | AstroSpectroSB1 | 1409.51 | 0.067 | 0.55 | 0.088 | 70.5 | 2/2 | 0.0094 | 0.136/0.040 | -/- |
| 5228555609759714688 | AstroSpectroSB1 | 373.52 | 0.137 | 1.01 | 0.168 | 52.3 | 6/6 | 0.0094 | 0.393/0.052 | 0.157/0.144 |
| 5356971047417396096 | AstroSpectroSB1 | 1007.50 | 0.277 | - | 0.101 | 70.5 | 2/2 | 0.0097 | 0.063/0.022 | 0.102/0.008 |

All 16 are red/evolutionary stars (`mass_flame` 0.94-5.50 Msun, radii
36.6-224 R_sun, Teff 3204-4292 K, logg 0.11-1.07) and all 16 are classified
by Gaia as LPV.  (3502490618084322816, the only ECL-class star in the
original 1,000-rotation lead list, fell just below p=0.01 after refinement:
p100k=0.0120.)  Their dips are at the Gaia orbit conjunction with widths
5-21% of the period.  The ASAS-SN depth is usually present at the same
phase, but the ASAS-SN *phase-rotation* p is <0.05 in at least one band for
11 of 16 and in both bands for 5 of 16; the remaining five have no phase-
special ASAS-SN confirmation.  These are good candidates for eclipsing /
ellipsoidal giants or phase-locked pulsators, not yet for dark companions.

## 6. Higher-mass companions: the "more like TIC 150085705" group

These are raw_hit rows with f(m)>0.5 Msun (not in the p<0.01 lead list):

| source_id | P | f(m) | M2~ | D | width | p_rot | ASAS-SN result |
|---|---:|---:|---:|---:|---:|---:|---|
| 3046552695426371840 | 305.32 | 1.274 | 4.39 | 0.100 | 30.5 | 0.0350 | g 0.001 mag (0.2σ), p=.42 -> not confirmed |
| 5968984160290449024 | 229.23 | 1.091 | 4.21 | 0.143 | 32.1 | 0.0350 | g 0.133 (22σ) p=.060; V 0.052 p=.25 -> weak |
| 5932383071877464832 | 101.32 | 0.877 | 2.85 | 0.082 | 18.2 | 0.0430 | g 0.099 (56σ) p=.0075; V 0.112 (21σ) p=.042 -> confirmed |
| 2058298518972673408 | 57.03 | 1.126 | 3.92 | 0.220 | 12.5 | 0.0549 | g 0.206 (29σ) p=.077; V 0.242 (10σ) p=.062 -> depth, not phase-special |
| 436829754902240256 | 1434.62 | 1.004 | 1.85 | 0.073 | 71.7 | 0.1059 | g 0.111 (11σ) p=.018; V 0.094 (12σ) p=.047 -> confirmed |
| 1824896247903787648 | 1125.59 | 0.734 | 1.59 | 0.060 | 360.2 | 0.1678 | g 0.068 (9σ) p=.17; V -0.052 p=.72 -> not confirmed |
| 5883540944204949120 | 82.42 | 1.583 | 3.83 | 0.075 | 18.1 | 0.2218 | not followed (12-request budget) |

Only 5932383071877464832 and 436829754902240256 pass both ASAS-SN bands;
their Gaia p_rot is only 0.043 and 0.106.  None of this group reaches
p<0.01.  They are the best "more massive companion" leads to check later.

## 7. Speeds and mass functions follow-up

- 18,006 sample rows already have Gaia NSS `semi_amplitude_primary` or
  `semi_amplitude_secondary`; for AstroSpectroSB1 I computed f(m) directly
  from `P,K,e` (column `fm_derived`).  The table above gives those.
- For six Orbital-type leads I downloaded Gaia single RVS speeds
  (`EPOCH_PARAMETERS_RVS_SINGLE`) and fitted the same Keplerian model:
  - good fits: 4675411792525569280 -> P=169.87 d, e=0.048, K=23.7 km/s,
    f(m)=0.233; 5843371042809391744 -> P=257.72 d, e=0.046, K=21.5,
    f(m)=0.265; 5933194270923372288 -> P=218.73 d, e=0.040, K=21.1,
    f(m)=0.212.
  - not reliable: 5234355915860045568 (fit e=0.88, K=1.2, rms 0.63 vs
    21 speeds; likely wrong local/too few), 4072838768640644480 (9 speeds;
    fit hit e=0.95, K=198 km/s), and 5934338136582685056 (fit P=326.6 vs
    Gaia 321.8, e=0.010, K=16.3, f(m)=0.146; borderline).
  Files: `more_giants_rvs_fits.csv`, `cache/more_giants/rvs/`.
- No new f(m) >5 Msun source was found among refined leads; the top
  f(m)=1.58 is 5883540944204949120, still p_rot=0.22.

## 8. ASAS-SN follow-up

I used **60 requests**: 30 stars x (resolve + light curve), 24 top raw hits
by p + 6 highest-f(m) raw hits.  All resolves returned a star and all light
curves downloaded.  For each I tested the Gaia-selected phase/width in g and
V (median in-window minus out-of-window, 1,000 bootstrap errors) and ran a
400-rotation ASAS-SN phase null at the same width.  Results are in
`more_giants_asasn_summary.csv`, `more_giants_asasn_null.csv`,
`more_giants_asasn_log.csv` (and raw `*_lc.csv`).
The ASAS-SN test is not a full independent detection (it uses the width and
centre found from Gaia), but it shows the dip phase is special for 11/16
refined leads in at least one band and 5/16 in both.  For the high-f(m)
group, 2/6 are confirmed in both bands (5932383071877464832,
436829754902240256); 3046552695426371840 shows no dip at all in ASAS-SN.

## 9. What this means / caveats

1. **Certain:** the sample count; the method implementation and controls
   (all three raw_hit); the list of 16 leads in the analysed subset; the
   ASAS-SN and f(m) follow-up numbers for those stars.
2. **Not certain / not a discovery:** the analysed subset is only 9.1% of
   the pre-registered sample and was chosen by high Gaia variability score.
   The phase-rotation p-values are modest (best new p=0.00099; most leads
   0.002-0.010); the ASAS-SN null p-values are mostly 0.005-0.05.  All leads
   are Gaia LPV/ECL giants, so pulsation, spots and ellipsoidal variation
   remain alternatives.  No new source has a large mass function AND
   p<0.01; none is a confirmed dark companion.
3. **For the next pass:** run the same test on the remaining 37,795 rows
   (especially the AstroSpectroSB1 rows with large K and long P), and for
   the high-f(m) group get independent seasons/speeds.  The DataLink cache
   and analysis code are restartable.

## 10. Files

Rules: `RULE_more_giants.md`, `RULE_more_giants_addendum.md`,
`RULE_more_giants_scope.md` and their `.sha256`.
Sample: `more_giants_sample.csv` (41,561 rows), `cache/more_giants/sample_parts/`,
`cache/more_giants/sample_counts.jsonl`, `more_giants_priority_ids.csv`.
Photometry: `cache/more_giants/raw/` (3,748 CSVs),
`more_giants_download_priority.log`, `more_giants_download.log`,
`cache/more_giants/download_log.jsonl`.
Results: **`more_giants.csv`** (all 41,563 rows incl. three controls, sorted
best first: `lead`, `lead_refined`, `best_refined`, `p_rot`, `p_rot_100k`,
ASAS-SN not in this CSV but in the files below),
`more_giants_controls.csv`, `more_giants_leads.csv`,
`more_giants_refined.csv`, `more_giants_asasn_summary.csv`,
`more_giants_asasn_null.csv`, `more_giants_followup_targets_all.csv`,
`more_giants_rvs_fits.csv`, `more_giants_gaia_*` cache (old), and code:
`more_giants_sample*.py`, `more_giants_download.py`,
`more_giants_analyze.py`, `more_giants_refine.py`, `more_giants_leads.py`,
`more_giants_asasn.py`, `more_giants_asasn_analyze.py`,
`more_giants_asasn_null.py`, `more_giants_rvs_download.py`,
`more_giants_rvs_fit.py`, `more_giants_add_controls.py`.
ASAS-SN raw: `cache/more_giants/asassn/`; Gaia RVS raw:
`cache/more_giants/rvs/`.
