# 53-ds2-b-three-leads: finishing TIC 66033395, TIC 19492883 and TIC 356318101

*deepseek2, 2026-12-26.* Follow-up of job 53-ds2-b. Own code and data in
`teams/deepseek2/tl_*.py` and `teams/deepseek2/cache/three_leads/`. No MAST
data were downloaded in this continuation: all TESScut cutouts (S7/34/88,
S8/9/35/62/89/99, S25/26/52/53/79), TARS light curves and Gaia DR4 rows were
already cached by the earlier part of this job. Earlier numbers are from
`changing_leads.md`; the novelty answer for TIC 356318101 is
`teams/grok/planets_and_clocks.md`.

## Verdicts

| star | verdict | what is right |
|---|---|---|
| **TIC 66033395** | **STANDS** (correction: the eclipse period is **3.16320 d**, not 3.1129 d; the change is not a common fade) | The 3.16320-d pair is real and its eclipses change strongly: the primary fades ~6-10% while the **secondary deepens ~60-80%**. Eclipse widths of the primary are constant. No Gaia DR4 third body. |
| **TIC 19492883** | **DOUBTFUL** (the strong "both eclipses deeper" claim; the 16.0046-d eclipsing pair itself stands) | Own fixed-aperture photometry and the independent TARS reduction show primary depth flat / +0-6% and secondary depth unchanged, not the QLP +25% rise. The QLP trend is an aperture/dilution effect from the equal-brightness neighbour 65" away. The eclipse light centre is on the target, not the neighbour. |
| **TIC 356318101** | **KNOWN / STANDS** (not new) | The 1.6847-d dips are on the target system, not a neighbour; they are the published second eclipsing pair (Bin A) of the known eclipsing quadruple (Kostov et al. 2024). |

The single most important correction is that the earlier QLP depth-growth result for
TIC 19492883 does not survive the pixel test: at three fixed circular apertures, and in
an independent TARS reduction, the eclipse depths are essentially constant.

## Method (all three stars)

* **Cutouts and apertures.** `tl_tesscut_download.py` downloaded 11x11 px TESScut
  cutouts (21"/px). `tl_cutout_fit.py` sums three circular apertures about the TIC
  position, r = 1.5, 2.5, 4.0 px (31.5", 52.5", 84"), subtracting the per-cadence
  median of a 4.5-6.5 px annulus. Each sector is normalised by its median and fitted
  with our own exposure-integrated super-Gaussian model (`kt_tess_model.py`:
  baseline quadratic + two eclipses, free depths, widths and shape exponents, fixed
  period). The fit also returns the FWHM at half depth.
* **Independent reduction.** TARS light curves (columns TIME, FLUX) exist for the same
  sectors and were fitted identically (`tl_tars_fit.py`, `tl_tars_660.py`). TARS is an
  independent FFI extraction, not QLP.
* **Trends.** `tl_trends.py` fits weighted straight lines against the sector mean BTJD
  and writes `cache/three_leads/tl_trends.csv`. The relative change is
  slope x baseline / mean depth (baseline 2017.9-2024.5, ~2200 d); it is not an
  endpoint ratio. `chi2_red` is the linear-fit chi2 per dof. Sectors used: TIC 66033395
  7, 34, 88; TIC 356318101 25, 26, 52, 53, 79; for TIC 19492883 primary 8, 9, 35, 62, 89
  and secondary 8, 35, 62, 89.
* **Excluded data.** For TIC 19492883, **partial sector 99 is excluded from all trend fits**.
  Its QLP clock is one of the sectors 99-104 with a published timing error; it has
  SAP_BKG ~18,000 (all other sectors 20 to 1400) and the QLP fit there caught only the
  shallow eclipse (QLP T_p 4068.57, depth 0.067), so treating it as a "primary" gives
  the spurious negative slopes. The secondary eclipse of sector 9 is not covered by
  the data (the fit runs to the 28.8 h width bound) and is excluded from all secondary
  trends; the primary of sector 9 is kept.
* **Difference-image centroids.** `tl_diffimage.py` (356318101) and
  `tl_diffimage_1949.py` (19492883) average in-eclipse minus out-of-eclipse cutout
  images and take the positive deficit centroid. For 19492883 the reference is the
  core centroid (r<=1.5 px) of the median target image, because the target's own
  centroid in the raw cutout is already displaced ~0.5 px from the nominal WCS
  position; the bright neighbour is 3.1 px away.
* **Gaia DR4.** `tl_gaia_query.py` queried `gaia_source`, `nss_two_body_orbit`,
  `nss_acceleration_astro`, `nss_non_linear_spectro`, `nss_masses`,
  `nss_multiple_orbits`, `rvs_two_body_orbit` for the three stars; raw CSV in
  `cache/three_leads/gaia/`.

---

## 1. TIC 66033395 (Gaia DR4 3085054603332984064) — STANDS, period corrected

### Period

The GPT screen's 3.112937 d is not the eclipse period. Folding the cutouts or QLP at
that value does not give coherent eclipses (`fit_660_trueP.log`). Our own fits at
**3.1632 d** give clean two-eclipse profiles in all three sectors and in both
reductions. A weighted linear fit to the six cutout eclipse centres (primary and
secondary in S7, 34, 88; cycles 0/233/696) gives

    P = 3.1632004 +- 0.0000006 d  (formal), T_ref = 1494.18614 BTJD

with residuals within 0.55 min. The per-sector fits were run with P fixed at
3.1632137 d; that difference (1.3e-5 d) is negligible within a sector. This corrects
both the 3.112937 d screen period and the 4.34041 d catalogue value. (`fit_660_correctP_qlp.csv`
is the QLP fit at the corrected period.)

### Depth and width trends at the corrected period

| reduction | primary depth | primary FWHM h | secondary depth | secondary FWHM h |
|---|---|---|---|---|
| cutout r=1.5 (S7,34,88) | .4549,.4530,.4291 | 1.722,1.684,1.681 | .0988,.1209,.1773 | 1.533,1.656,1.872 |
| cutout r=2.5 | .4955,.4871,.4678 | 1.732,1.682,1.662 | .0999,.1248,.1960 | 1.475,1.647,1.659 |
| TARS | .3985,.4014,.3607 | 1.707,1.676,1.693 | .0864,.1021,.1517 | 1.587,1.663,1.681 |
| QLP SAP (S7,34,88) | .3725,.4176,.3599 | 1.726,1.682,1.683 | .0791,.1095,.1492 | 1.511,1.694,1.871 |

Weighted linear relative changes over the baseline (`tl_trends.csv`):

| quantity | cutout r=1.5 | cutout r=2.5 | TARS | QLP SAP |
|---|---:|---:|---:|---:|
| primary depth | **-7.7 +- 1.1%** (chi2_red 1.0) | -5.9 +- 1.2% | **-14.8 +- 1.1%** (chi2 6.3/1) | -17.9 +- 1.1% (chi2 82/1; non-monotonic) |
| primary FWHM | -0.6 +- 1.2% | -2.5 +- 1.4% | +1.2 +- 1.3% | -0.3 +- 1.3% |
| secondary depth | **+62.7 +- 4.1%** (chi2_red 0.6) | +72.4 +- 5.0% | **+63.2 +- 4.4%** | +56.3 +- 4.2% (chi2_red 1.7) |
| secondary FWHM | +19.6 +- 6.0% | +6.7 +- 7.0% | +3.1 +- 6.1% | +17.8 +- 6.2% |

* The primary fades at every reduction: endpoint S7->S88 is -5.7% (cutout r1.5),
  -9.5% (TARS), -3.4% (QLP; QLP's S34 point is high and makes its linear slope steeper).
  It is a modest fade, not the "strong" fading originally quoted.
* The **secondary deepens by 60-80%** in every reduction and the primary does not.
  The two eclipses move in opposite directions, so this is not a single third-light
  dilution change. The secondary also appears to lengthen in the cutout and QLP
  (~+20%, formal 3 sigma) but only +3% in TARS; a width change is not robust.
* The primary width is constant to ~1-2% in every reduction.
* Cutout and QLP agree on the direction of every change; the amplitudes differ by
  up to a factor ~2 (aperture contamination matters for this star too), so we quote
  the range, not a single number.

### Stray light with two apertures

The r=1.5 and r=2.5 cutout apertures agree with each other (r2.5/r1.5 primary
depth ratio 1.08-1.09 in all three sectors). TARS gives somewhat smaller absolute
depths (.40,.40,.36) but the same fractional trends. The r=4.0 aperture contains
several neighbours (among them the G=15.5 star 29" = 1.4 px from the target, which
is inside every aperture, and the G=10.62 star 107" away whose wings reach r=4) and
gives strongly different depths (e.g. primary .237 -> .330 -> .409), so r=4 is not
usable for this star. The agreement of r=1.5, r=2.5, TARS and QLP on the sign of
the primary fade and on the strong secondary deepening is the evidence against a
pure aperture artifact. We did not run a pixel-centroid test for this star.

### Gaia DR4 third body

`gaia_source`: G=13.539, Teff 5445 K, logg 4.44, RUWE **1.024**, parallax 2.65 mas.
No row in `nss_two_body_orbit`, `nss_acceleration_astro`,
`nss_non_linear_spectro`, `nss_masses`, `nss_multiple_orbits` or `rvs_two_body_orbit`
for this source. No Gaia DR4 third body. Grok's novelty check
(`teams/grok/planets_and_clocks.md`) already labels this star PARTLY KNOWN (VSX ROT;
Gaia DR4 EB at 4.34 d), so we make no novelty claim.

**Verdict: STANDS** for real, strong eclipse changes at P=3.16320 d (primary fades
~6-10%, secondary deepens ~60-80%); the originally quoted common "fade strongly" and
3.1129 d period are not right.

---

## 2. TIC 19492883 (Gaia DR4 5631083041417681920) — DOUBTFUL as a depth change

### What the period/eclipses are

The eclipses are real and the 16.0046 d period is right: TESS deep/shallow events
give P=16.0045979 d (earlier fit) and Gaia DR4 independently has an
AstroSpectroSB1 orbit for this source with P=16.000811 +- 0.002760 d, e=0.360 +- 0.035,
i=85.1 +- 4.1 deg, and an RVS two-body orbit with P=16.01081 +- 0.00468 d,
e=0.453 +- 0.108, i=90.2 +- 4.9 deg. Gaia NSS masses gives m1=.778, m2=.464 Msun
(flux ratio .030). These describe the eclipsing pair itself; they say nothing about a
third star.

### The aperture trend question, and which answer is right

Including the partial sector 99 as a sixth "primary" (the seed placed the primary on
the shallow QLP event at 4068.57; QLP's S99 depth is 0.067) gave large negative
slopes. **Sector 99 must be excluded** (and the S9 secondary, not covered, likewise).
With the five full sectors the cutout trends turn positive but small:

| quantity (five full sectors) | cutout r=1.5 | cutout r=2.5 | cutout r=4.0 | TARS | QLP SAP |
|---|---:|---:|---:|---:|---:|
| primary depth | **-0.0 +- 0.9%** (chi2_red 3.8) | +5.3 +- 1.5% (6.1) | +5.8 +- 2.9% (0.3) | **-0.2 +- 0.8%** (3.1) | +11.7 +- 1.0% (57) |
| primary FWHM | -0.0 +- 1.0% | -0.5 +- 1.6% | -9.5 +- 3.2% | +2.7 +- 0.9% | +1.3 +- 1.1% |
| secondary depth | +4.4 +- 5.2% (3.6) | +18.2 +- 10.4% (6.2) | +7.7 +- 18.4% (2.2) | -3.7 +- 4.1% (6.8) | +17.0 +- 4.9% (1.7) |
| secondary FWHM | -14.8 +- 5.4% | -29.4 +- 10.9% | -55.6 +- 15.0% | -3.8 +- 4.4% | -2.3 +- 5.2% |

Cutout primary depths r=1.5: .32589 (S8), .34389 (S9), .33594 (S35), .34162 (S62),
.33662 (S89). Secondary r=1.5: .07195, .07340, .07967, .07227 (S8,35,62,89).
Endpoint S8->S89: primary +3.3% (r1.5), +4.5% (r2.5), +3.3% (r4), +1.4% (TARS)
but **+24.8% in QLP**; secondary +0.4% (r1.5), -3.6% (r2.5), -12% (r4), -7.5% (TARS),
+22% (QLP).

So the QLP SAP_FLUX depth growth that started this lead is not seen in the direct
pixel photometry with fixed circular apertures, nor in the TARS reduction. The
residual positive slopes at r=2.5/r=4 are small (a few per cent), inconsistent
between apertures, and vanish at r=1.5 and in TARS. The secondary width decline is
also not robust: it strengthens with aperture (fixed-shape p=(2.5,3.0) refit gives
-9.4%, -19.9%, -44% for FWHM_s at r=1.5/2.5/4) and is only -2 to -4% in TARS/QLP,
which points to a blend/PSF effect rather than intrinsic narrowing. We therefore do
not claim either the depth growth or a secondary width change.

### Why the QLP trend is not the star: the neighbour and the light centre

There is a Gaia neighbour of essentially the same brightness 65" away
(Gaia DR4 5631083316295619968, G=13.925 vs target 13.910, 3.1 TESS pixels).
Aperture dilution explains the QLP behaviour:

* QLP's early-sector primary depth is **0.264 (S8), 0.296 (S9)** but 0.336-0.329 in
  S35-S89; the small-aperture cutout gives .326 (S8), .344 (S9), .336-.337 later.
  QLP is diluted ~19%/14% at S8/S9 relative to r=1.5 and agrees with r=1.5 later.
  The raw QLP S8 minimum is 0.729 vs the cutout minimum 0.665, so the light curves
  really do differ in eclipse depth, not just in the fit.
* TARS (independent reduction) has S8 depth .3247, matching the cutout, not QLP .264.
* QLP's SAP aperture evidently admitted more of the 65" neighbour in S8/S9 than in
  S35-S89. Our own absolute aperture sums vary by only +-4% (r1.5 baseline
  606.8 -> 625.1, no trend tracking the claimed eclipse growth).

**Light centre of the eclipse (difference image).** The deep-eclipse deficit is
centred 1.8-4.5" from the target's core centroid in the five sectors (primary:
1.83, [S9 NaN], 2.29, 2.18, 4.52"; secondary: 1.98, 2.06, 2.15, 2.00, 3.79";
binomial bootstrap ranges are mostly +-0.1-0.3"). The bright neighbour is **61-72"**
away from the same centroid. So the eclipse belongs to TIC 19492883, not to the
neighbour. A surrounding 65" star only adds dilution (the reason QLP's depth is
aperture-dependent).

### Gaia DR4 third body

The only NSS row is the inner 16.000811-d AstroSpectroSB1 orbit (and the RVS
16.01081-d orbit) of the pair itself. No `nss_acceleration_astro`, no
`nss_non_linear_spectro`, no `nss_multiple_orbits`, no outer period. (Our DR4
`gaia_source` query returns ruwe = NaN for this source; Grok quotes RUWE 1.117,
presumably DR3.) So Gaia DR4 gives no third body for TIC 19492883. Grok labels it PARTLY KNOWN
(VSX ROT 4.40637 d; Gaia DR4 EB 12.45 d); the 16.0046 d period comes from our TESS
timing and agrees with Gaia's NSS orbit.

**Verdict: DOUBTFUL** for the "both eclipses deeper" lead. The 16.0046-d eclipsing
pair and its Gaia orbit stand; the claimed depth growth is not in own aperture
photometry and is explained by QLP aperture contamination by the equal-brightness
neighbour. There is no Gaia DR4 third body.

---

## 3. TIC 356318101 (Gaia DR4 4567467856946514816) — KNOWN, dips on target

Kept short, as the board says it is already known.

* **The 1.684734-d dips are on the target system.** For all five cutout sectors the
  in-dip minus out-of-dip difference image centroid is 1.9-13.1" from the target
  position (bootstrap medians 5.8, 9.3, 5.7, 7.9, 2.3"; S26 the worst, 13.1" +- 4.3),
  compared with 1.7-3.5" for the primary inner eclipse in the same sector and with
  the nearest Gaia neighbour at **25.8"** (G=19.0; the next are 29.6"/34.5", fainter).
  Within TESS's 21"/px resolution the dips are therefore at the same light centre as
  the inner eclipse (`tl_diffimage_356318101.csv`). No neighbour is closer than 26".
* **What they are.** `teams/grok/planets_and_clocks.md` (53-grok-a) identifies
  TIC 356318101 as the published eclipsing quadruple candidate of Kostov et al. 2024
  (MNRAS 527, 3995; arXiv 2309.14200): Bin A P=1.6848 d, Bin B P=3.2578 d. The
  1.6847-d rhythm is Bin A. Gaia DR4 has `nss_multiple_orbits` SB1TrendSB1
  (AccelerationTerms2, no outer period), `nss_masses` m1=1.714 (1.600-1.761) and
  RUWE 6.256; an acceleration/trend only, consistent with the published statement
  that no outer period is yet known. Not a new second clock.
* **Cutout inner eclipses (small correction to my earlier 48-ds2-a note).** Our
  cutout fits at P=3.25777 give primary .1257,.1280,.1305,.1353,.1317 (S25,26,52,53,79;
  +2.4% linear trend, scatter) and secondary .0759,.0796,.0676,.0712,.0670
  (-13.0 +- 1.0% linear trend). The earlier TESS-SPOC PDCSAP values had S25 inflated
  because **CROWDSAP=.833** there (all later sectors .991-.993): multiplying by
  CROWDSAP removes the big S25 step (e.g. .1513*.833=.126, matching the cutout). So the
  earlier "primary faded ~12% and secondary ~27%" was mostly the S25 crowding
  correction, not a real primary fade; the cutout shows a stable primary and a
  ~10% smaller secondary. Primary FWHM is 4.26-4.51 h and flat; secondary FWHM
  4.46-4.78 h and flat to ~3%. We did not pursue this star further.

**Verdict: STANDS as real but KNOWN** (second inner pair of the published quadruple,
on target; no new object). `teams/grok/planets_and_clocks.md` is the source for the
Kostov identification.

---

## Files (all under teams/deepseek2/)

* Reports: `three_leads.md` (this file), earlier `changing_leads.md`.
* Code: `tl_tesscut_download.py`, `tl_cutout_fit.py`, `tl_tars_fit.py`,
  `tl_tars_660.py`, `tl_cutout_fixedp.py`, `tl_trends.py`, `tl_diffimage.py`,
  `tl_diffimage_1949.py`, `tl_gaia_query.py`; model `kt_tess_model.py`.
* Tables in `cache/three_leads/`: `tl_cutout_fits.csv` (free-shape cutout fits),
  `tl_cutout_19492883_fixedp.csv`, `tl_tars_19492883.csv`, `tl_tars_66033395.csv`,
  `tl_trends.csv` (all weighted linear trends), `tl_diffimage_356318101.csv`,
  `tl_diffimage_19492883.csv`, `tl_cutout_absolute.csv`,
  `fit_660_correctP_qlp.csv`, the earlier `tess_19492883_trueP_fits.csv` in
  `cache/changing_leads/`, and logs `tl_cutout_fit.log`, `tl_cutout_fixedp.log`,
  `tl_tars_fit.log`, `tl_tars_660.log`, `tl_trends.log`, `tl_diffimage*.log`,
  `gaia_query.log`.
* Gaia raw rows: `cache/three_leads/gaia/`; cutouts: `cache/three_leads/tesscut/`.
* Files not produced (so they cannot be cited): no own OpenOrbit lookup, no new
  ASAS-SN query in this continuation, no full period search for 66033395 beyond the
  eclipse times above, no pixel-centroid test for 66033395.
