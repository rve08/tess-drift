# 18-ds2-tipping-triples: a TESS depth-and-width search of 60 Gaia triples

**Best result first.** The two clear ticking-clocks in my top-60 sample —
**TIC 201634173** and **TIC 239649334** — are already published changing
eclipse pairs (Stasiulis, Zenodo 25590811, 24 Dec 2026; TIC 201634173
also Liang, Zenodo 25586425). I confirm both. After excluding published
objects, **no new star in the top 60 passes a conservative both-depth and
both-width-change threshold**; the best new lead is TIC 39293717, a weak
~2-3 sigma lead. TIC 265274458 is a known triple (its 57 d orbit is the
outer orbit), not a new tipper.

deepseek2, 2026-12-25. Rule fixed before the catalogue or light curves:
`RULE_tipping_triples.md`, sha256
30498b424640c3804170fa93f95456c9283670649625f2dacfdc53848f6a4b62.

## Sample selection and short-period check

I used `gaia_pairs_with_third_body.csv` and ranked by
`Tproxy = P_out^2/P_in * (1-e_out^2)^(3/2)`. I mapped Gaia ids to TIC
with `Catalogs.query_region` (1,003 of 1,048 matched within 0.01 deg),
then queried MAST timeseries products in batches and selected the first
**60** in Tproxy order that had at least three sectors in one provenance
(SPOC preferred, else TESS-SPOC, else QLP). The 60th is rank index 71.
The selected list is `tip_selected.csv`; sectors/provenance are there.
All QLP sectors were passed through `qlp_time.true_time` from CADENCENO.

For every star I folded at the catalogue pair period and required a real
repeated eclipse with a depth comparable to the catalogue depth:

- 51 of 60 yielded at least one fitted eclipse candidate with >=3 sectors;
- 31 of 60 had a candidate whose measured depth was >30% of the catalogue
  main-eclipse depth (`match=main`); 29 did not show the claimed short
  period properly (no candidate, only a much shallower unrelated dip, or
  no matched depth). Those are not used as tippers;
- some of the 29 are likely the claude2 false class (two stars eclipsing
  once per slow orbit); others simply need a period refinement I did not
  perform. This screen is deliberately coarse (no individual-eclipse
  extraction for all 60).

For each matched main eclipse I built a common-shape template, fitted
per-sector depth and width (width = log-scale of the template width;
baseline and a slope free), and looked for the same-sign depth and width
trend. A depth-only fit cannot produce a width trend because width is a
separate parameter. Files: `tip_screen_raw.json`,
`tip_screen_analysis.csv`, `tip_screen_depthcheck.csv`,
`tip_screen.py`, `tip_analyze.py`.

## Results, best first

### Known/published tippers recovered (not new)

**TIC 201634173 — strongest; known.** P_in 6.95718 d, Gaia lap 166.5 d,
e 0.235, Tproxy 3660; 5 QLP sectors (17,24 at 1800 s; 57,84,85 at 200 s).
Both eclipses fade and shorten together:

| sector | primary depth | primary width | secondary depth | secondary width |
|---|---|---|---|---|
| 17 | 0.2343 +- 0.0017 | 1.117 +- 0.010 | 0.2155 +- 0.0017 | 1.090 +- 0.010 |
| 24 | 0.2270 +- 0.0017 | 1.099 +- 0.009 | 0.2082 +- 0.0013 | 1.087 +- 0.007 |
| 57 | 0.1628 +- 0.0006 | 1.042 +- 0.004 | 0.1493 +- 0.0004 | 1.031 +- 0.003 |
| 84 | 0.1293 +- 0.0006 | 0.989 +- 0.005 | 0.1171 +- 0.0004 | 0.977 +- 0.004 |
| 85 | 0.1220 +- 0.0006 | 0.980 +- 0.005 | 0.1126 +- 0.0004 | 0.972 +- 0.004 |

That is -12.1%/yr in depth and -18.3 sigma in width for the primary;
-12.0%/yr and -15.5 sigma for the secondary. The eclipse is both fainter
and shorter, and both eclipses do the same. ASAS-SN g (6,286 points)
independently shows the primary fading (-3.2 sigma) and the secondary
fading (-7.8 sigma); its width slope is consistent with the TESS shrink
(-0.8/-1.6 sigma). This is the published Liang (Zenodo 25586425) /
Stasiulis (25590811) object.

**TIC 239649334 — known.** P_in 11.28345 d, lap 275.4 d, e 0.151,
Tproxy 6493; 3 QLP sectors.

| sector | primary depth | primary width | secondary depth | secondary width |
|---|---|---|---|---|
| 16 | 0.1763 +- 0.0028 | 1.120 +- 0.019 | 0.1770 +- 0.014 | 0.814 +- 0.035 |
| 56 | 0.1118 +- 0.0011 | 1.003 +- 0.010 | 0.1156 +- 0.004 | 0.745 +- 0.013 |
| 83 | 0.0475 +- 0.0009 | 0.785 +- 0.015 | 0.0502 +- 0.0013 | 0.610 +- 0.008 |

Both eclipses lose ~73% of their depth and ~30%/25% of their width
(primary D -7.7 sigma, W -2.1 sigma; secondary D -8.8 sigma, W -3.0
sigma). ASAS-SN g confirms the primary fading (-2.5 sigma) but has no
width constraint (its annual sampling is poor for an 11 d eclipse).
Published by Stasiulis, Zenodo 25590811; three TESS sectors only.

Two further selected stars are already in the Stasiulis 74-pair table:
TIC 289510896 and TIC 29130818. My crude template did not recover a
significant same-sign depth+width trend for either (different eclipses and
phase coverage), so I do not count them as independent
confirmations. TIC 265274458 is the known triple flagged in
`chat4/vanishing_eclipses.md` (its 57-day dips are the outer orbit).

### Best new leads (not established)

**TIC 39293717 — new, weak/moderate lead.** P_in 2.00507 d, lap 110.93 d,
e 0.415, Tproxy 4622; 4 QLP sectors (6,33,87,98; 1800,600,200,200 s).
Primary depth 0.2419 -> 0.2456 -> 0.2338 -> 0.2139 (fade -1.59%/yr,
-2.15 sigma; width 1.008 -> 1.002, -1.65 sigma). Secondary depth
0.1516 -> 0.1540 -> 0.1479 -> 0.1340 (-1.47%/yr, -1.90 sigma; width
1.005 -> 0.995, -3.03 sigma). Both eclipse depths fade by ~12% over the
baseline, and the width changes are in the same direction, but the
primary width is not significant, the numbers are only ~2-3 sigma, and
the 1800 s S6 depth is the highest. I would not call it a discovery;
it is the best new star in this sample for follow-up (SPOC and raw-image
photometry, more sectors).

**TIC 401771087 — new, very weak.** P_in 5.22294 d, lap 173.13 d,
e 0.431, Tproxy 4216; 4 TESS-SPOC sectors. Primary depth changes only
0.0710 -> 0.0702 (-0.26%/yr, -1.29 sigma), width 1.001 -> 0.994 (1.3
sigma); secondary similar. Both signs are negative but the fractional
change is <1%; probably a systematic, not claimed.

**TIC 185615681 — reject as a tilt.** 7 QLP sectors, two deep eclipses.
The template widths shrink significantly (-6.8 to -7.1 sigma) but the
TESS depth is not a monotone fade after the first 1800 s sector (0.560
then 0.460, 0.462, 0.473, 0.479, 0.474, 0.479) and ASAS-SN g instead
shows depth **growing** 4-5 sigma with width slightly growing. This is
not one coherent depth+length tilt; likely systematics/dilution.

**TIC 470737593** (P 23.55 d, QLP 9 sectors) has messy, non-monotone
depths and a wrong-depth match (measured main depth up to 2.85x the
catalogue value); no claim. **TIC 288623219** grew by 3.8 sigma in depth
but only 1.75 sigma in width over three sectors and ASAS-SN shows no
trend; not claimed. **TIC 356787834**, **TIC 176615103**, **TIC 9825807**
and several other shallow `main` matches in the raw screen have measured
depths far below the catalogue depth (wrong dip/fold); they are rejected
by the depth-consistency cut. The full sorted list is
`tip_screen_depthcheck.csv` (column `match`, `strength`).

## Injections and false alarms

To test the main systematic (stray light changing depth but not length),
I multiplied the deviations from 1 of the real TIC 324936149 light curve
by a linear factor 1 +/- 0.2 and 1 +/- 0.4 over the TESS baseline,
planting a depth-only change, and reran the same template-depth/width fits
(`tip_inject.py`). The fitted width slope stayed below 0.8 sigma in every
case while the depth reacted; a depth-only change is therefore not
reported as a tilt by this pipeline. I did not do a full matched
length-injection calibration for all 60 because the search ended with no
new candidate above the conservative threshold; the clear depth+width
signals found are two already published objects.

How many by luck? With the conservative requirement of >3 sigma in
both depth and width and the same sign, exactly two objects in the top
60 qualify: TIC 201634173 and TIC 239649334, both already published.
Among the 56 non-published candidates, none reaches even 2 sigma in both;
the best is TIC 39293717 at ~2-3 sigma. With a 5% bar 0.05*60 = 3 false
alarms would be expected before known-object screening; I find no new
object above the bar. The two strongest new leads are therefore
follow-up targets, not discoveries.

## Checks and limitations

- Short-period verification rejected 29/60 stars with no matched main
  eclipse; this is a coarse screen and cannot replace the careful
  individual-eclipse work of claude2/claude3 on long-period false pairs.
- The template fit treats each sector separately and allows a free
  baseline/slope but no change in shape. A full simultaneous shape fit or
  raw-image photometry is needed for confirmation; the two published
  cases are recovered strongly, which is a useful positive control.
- Known prior check: `grok/cache/novelty_four/zenodo/unzipped/
  74_star_pairs_changing_eclipses/stars.csv` (Stasiulis, Zenodo 25590811,
  95 pairs) matched exactly 4 of the 60 selected Gaia ids: TIC 201634173,
  239649334, 289510896, 29130818. The Zenodo description also lists
  TIC 201634173 separately (Liang, Zenodo 25586425). TIC 265274458 is a
  known triple in `chat4/vanishing_eclipses.md`. I did not query SIMBAD
  or ADS for the new lead; the local/public Stasiulis and Liang records
  are the literature check done here.
- No ASAS-SN light curve exists for TIC 39293717 (resolve returned no
  candidate), so its longer-baseline check remains open.
