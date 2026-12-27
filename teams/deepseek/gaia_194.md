# Gaia DR4 VIMO orbits around eclipsing pairs: 194-star audit

## Result in one paragraph

The TAP query reproduces Claude1's **194** VIMO rows. The paper's
`flux_factor_cms_vim` is indeed the third star's light share divided by
its mass share, as Claude1 guessed. Using a deliberately broad
main-sequence pair-mass envelope, **143/194 have factor < 1** (the
third star is darker than its fair mass share), **51/194 have factor > 1**
(the third star is brighter than its mass share; the pair is relatively
dark), and **none** has an impossible implied third-light share above
1 (maximum 0.75). Five stars have factor + 2 sigma below 0.2 before any
follow-up. The five best by this rule are listed below; they are
**low-third-light candidates**, not discoveries. The known controls
TIC 190498704 and TIC 122501841 come out with mass/light values close to
Claude2's independent weights.

## Literature and the flux factor

Arenou et al. 2026, arXiv:2612.04623, "Gaia DR4: Astrometric Binary
Processing", is in `cache/gaia_194/paper/`. Its VIM section
(`main.tex` lines 304--308) gives, for a constant component C and a
variable component V,

`Fbar_cms = (1 + M_C/M_V)/(M_C/M_V) * F_C/Fbar`

`= (M_tot/M_C) * (F_C/F_tot) = (F_C/F_tot) / (M_C/M_tot)`.

If the close pair is the variable component and the steady third star
is C, this is exactly **third-star light share / third-star mass share**.
The same factor is in the VIMO equations (lines 312--350). The paper
defines `semi_major_axis` for VIMO as `a_V`, the variable component's
semi-major axis relative to the barycentre (Table 4, lines 950--968),
and notes that `ref_flux_g` was accidentally left unpopulated for VIMO
(lines 951 and 1071--1078); its value **is** tabulated in the appendix
(lines 1085--1151), and I parsed it for all 194.

The paper treats VIM/VIMO generically; I found **no explicit discussion
of eclipsing pairs as VIMO variable components or of dark third bodies
found this way**. Its dark-companion statements (abstract, introduction
and conclusions) concern the orbital/acceleration non-single-star
samples in general: a few thousand substellar companions and a few dozen
candidate black holes/neutron stars. It does not claim these 194 VIMO
objects as dark companions.

## Data and fixed calculation

- Sample: `gaiadr4.nss_two_body_orbit` with `solution_type='VIMO'`,
  joined to `vari_eclipsing_binary` on `source_id`, `period > 20 d`
  and `period * frequency > 5`. Count = **194**, no duplicates.
- All 194 orbit rows, matched eclipsing-binary rows, and Gaia source
  metadata are in `cache/gaia_194/vimo_orbits.csv` and
  `vimo_gaia_source.csv`.
- **Thiele-Innes limitation:** all four Thiele-Innes columns are NULL
  for all 194 VIMO rows, and there are zero VIMO rows in
  `nss_two_body_orbit_supp`. Table 4 of the paper lists only `a_V` /
  `semi_major_axis` for VIMO, not Thiele-Innes elements. I therefore
  use the tabulated `semi_major_axis` and its error directly. See
  `rule_gaia_194_addendum.md`.
- `a_V_AU = semi_major_axis_mas / parallax_mas`.
- Mass function `f_M = a_V_AU^3 / (P/365.25)^2` in solar masses.
- Pair weight: main-sequence envelope from dereddened absolute G:
  `M_G0 = G - A_G - 5 log10(d_pc/10)`,
  `L_G/Lsun = 10^(0.4(4.67-M_G0))`,
  `M_pair_lo = L_G^(1/4.5) * 10^(-0.16/4.5)` and
  `M_pair_hi = 2^(1-1/3.0) L_G^(1/3.0) * 10^(0.16/3.0)`.
  The midpoint is the geometric mean. This is intentionally an
  approximate normal-star envelope, not an isochrone fit.
- Solve `M_C^3/(M_V+M_C)^2 = f_M` for the third-body mass with
  `M_V = M_pair`; range uses the pair envelope and `a_V`, parallax and
  period errors. Then `f_M3 = M_C/(M_V+M_C)` and predicted third-light
  share `f_L3 = flux_factor_cms_vim * f_M3`.

Fixed rule and hashes: `rule_gaia_194.md` (SHA256
`d203eec6...`), `rule_gaia_194_addendum.md` (`c81720f9...`).
The rule was written before mass/light analysis. The calculation is in
`gaia_194_analyze.py`; the merged best-first table is
`gaia_194.csv` (194 rows, all columns).

## Whole-sample result (same tests on all 194)

| Quantity | Result |
|---|---|
| VIMO orbit period | 335.8--3765.8 d; 121 have P>1500 d, 82 have P>2000 d |
| Period fractional error | 67/194 >5%; 31/194 >10% |
| `flux_factor_cms_vim` | 0.0938--1.8590, median 0.6096 |
| Factor error | relative error <=9.9%; factor SNR >=10.1 for all |
| Factor <1 ("darker than fair share") | **143/194** |
| Factor >1 ("brighter than fair share; pair relatively dark") | **51/194** |
| factor + 2 sigma <0.2 | **5/194** |
| factor + 2 sigma <1 | 143/194 |
| factor - 2 sigma >5, or implied third light >1 | **0/194** |
| Implied third-light share | 0.02--0.75; no value above total light |
| Orbit significance | 5.02--94.14; 31/194 have significance <8 |
| Orbit gof | -0.80--22.42; 7/194 >15, 4/194 negative; none >25 |
| Eclipsing-pair period near 1 yr (within 5%) | 1/194: Gaia 6631123879452891648, P=356.67 d, factor 0.743; excluded from promoted five |
| Eclipsing-pair period within 20% of 1 yr | 4/194 total (337.27, 335.84, 356.67, 385.19 d); all listed in CSV |
| IPD multi-peak or odd-window flags | 0/194 |
| Gaia neighbourhood non-self entries | 3 entries for 3 stars; one probable 1.84-arcsec match at 1103184722468004224; two ~1.95-arcsec probable-false entries |
| Gaia epoch photometry | 194/194 downloaded; 48--204 visits each |
| Out-of-eclipse epochs | 5--139 per star; 36 have <20 occupied 20-phase bins, 11 have <10 out epochs |
| Outside-eclipse Fourier residual >=0.02 mag and >=20 sigma | **34/194** flagged; includes candidate 5 below |
| Evolved/compact-brightness flag (`logg<3.5`, `BP-RP>1.5`, or `M_G0<-1`) | 22/194 |

`ruwe` and `astrometric_excess_noise` are blank for 173/194 because
these stars have VIMO rather than five-parameter astrometry; I do not
use those blanks as a detection. All three secondary eclipse depths
missing from Gaia are left blank and counted as missing, not filled.

The factor is the whole-sample discriminator: 143 are below one, not
just the five extreme ones. "Too bright" in the ordinary factor >1
sense is 51 stars (the pair is the relatively dark part); the stronger
inverted case (factor lower bound >5 or inferred third light > total
light) is **0/194**.

## Best first: top 12 of the 192 non-control stars

The full 194-row table, with all orbit, error, distance, colour, depth,
photometry and flag columns, is `gaia_194.csv` sorted best first.

| new rank | Gaia DR4 source_id | G | d (pc) | P_orb (d) | e | a_V (mas) | factor | M_pair (Msun) | M3 range (Msun) | third light | orbit sig | class |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 5006222783685872768 | 12.47 | 260 | 3347.0 ± 339.9 | 0.29 | 4.16 | 0.094 ± 0.009 | 1.23 | 0.23--0.49 | 0.020 (0.014--0.028) | 6.1 | dark_for_weight |
| 2 | 1498298211635183744 | 12.12 | 216 | 2035.7 ± 63.2 | 0.66 | 4.31 | 0.103 ± 0.010 | 1.20 | 0.32--0.52 | 0.026 (0.020--0.033) | 10.5 | dark_for_weight |
| 3 | 170744436288594560 | 12.81 | 245 | 2968.7 ± 232.2 | 0.50 | 4.49 | 0.124 ± 0.010 | 1.22 | 0.27--0.51 | 0.029 (0.022--0.038) | 8.5 | dark_for_weight |
| 4 | 3515945406297212416 | 8.79 | 221 | 2744.7 ± 111.3 | 0.76 | 7.34 | 0.141 ± 0.008 | 2.52 | 0.70--1.37 | 0.039 (0.031--0.050) | 17.5 | dark_for_weight |
| 5 | 2193616755020113536 | 12.46 | 298 | 1177.51 ± 1.23 | 0.15 | 4.30 | 0.158 ± 0.012 | 1.32 | 0.85--1.27 | 0.070 (0.058--0.083) | 18.7 | dark_for_weight |
| 6 | 2976702439697559040 | 13.03 | 442 | 2876.4 ± 162.4 | 0.48 | 3.19 | 0.179 ± 0.016 | 1.42 | 0.42--0.76 | 0.051 (0.039--0.066) | 12.6 | underluminous |
| 7 | 101358960442870528 | 11.80 | 327 | 1942.4 ± 71.3 | 0.40 | 3.89 | 0.203 ± 0.018 | 1.58 | 0.54--0.98 | 0.064 (0.049--0.082) | 13.1 | underluminous |
| 8 | 1508443474143703424 | 14.05 | 570 | 1873.2 ± 37.1 | 0.79 | 1.93 | 0.213 ± 0.017 | 1.26 | 0.43--0.70 | 0.065 (0.052--0.080) | 15.6 | underluminous |
| 9 | 1909061668281227264 | 14.32 | 440 | 2312.7 ± 131.2 | 0.45 | 4.23 | 0.218 ± 0.016 | 1.12 | 0.64--1.14 | 0.095 (0.075--0.118) | 13.9 | underluminous |
| 10 | 2912997594978306432 | 10.84 | 1099 | 2112.8 ± 75.7 | 0.24 | 1.48 | 0.230 ± 0.014 | 4.17 | 1.08--2.47 | 0.065 (0.048--0.086) | 16.6 | underluminous |
| 11 | 4597156663759579520 | 12.93 | 1055 | 2854.1 ± 177.9 | 0.66 | 1.65 | 0.230 ± 0.022 | 2.12 | 0.63--1.37 | 0.070 (0.051--0.095) | 8.1 | underluminous |
| 12 | 1301244424900340736 | 13.01 | 392 | 2827.7 ± 266.9 | 0.15 | 3.26 | 0.234 ± 0.021 | 1.38 | 0.31--0.77 | 0.062 (0.042--0.088) | 6.1 | underluminous |

The upper tail of "third brighter than fair share" runs from factor
1.04 to 1.86; the five largest are Gaia 3022431678050877824 (1.859),
513317899767551232 (1.756), 6284813760063464320 (1.719),
232284926731659136 (1.718) and 5311728308600036608 (1.686). Even the
largest implies only 0.75 of the total light from the third star, so
there is no over-total-light inconsistency.

## Five best: detailed follow-up

All five passed the same VIMO checks. None has an IPD multi-peak or
odd-window flag, and `dr3_neighbourhood` has only its self-crossmatch
within 5 arcsec; there is no resolved Gaia neighbour in the slit table.
Gaia IDs below are Gaia DR4 `source_id`; no TIC mapping was made for
the whole sample.

### Independent epoch-astrometry fit (`gaia_194_best5_astrom.py`)

I flattened valid AGIS CCD centroids to one transit position and matched
the separate `EPOCH_PHOTOMETRY` visits by `transit_id`. I fitted, in one
weighted linear model, source position, proper motion, parallax and
`a_V [1 - f_cms Fbar/F(t)] G(t)`. The astrometry file's own `g_mag` is
constant for every visit, so my first attempt at this fit was
degenerate; the successful fit uses the independently measured
`g_flux` of each visit. The recovered values are:

| rank | source_id | transits | a_V astrometry (mas) | Gaia a_V | f_cms astrometry | Gaia f_cms | chi2/dof |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | 5006222783685872768 | 66 | 4.157 ± 0.042 | 4.164 | 0.093 ± 0.009 | 0.0938 | 2.17 |
| 2 | 1498298211635183744 | 102 | 4.392 ± 0.044 | 4.309 | 0.127 ± 0.009 | 0.1033 | 3.51 |
| 3 | 170744436288594560 | 84 | 4.458 ± 0.048 | 4.489 | 0.119 ± 0.008 | 0.1242 | 3.39 |
| 4 | 3515945406297212416 | 68 | 7.429 ± 0.061 | 7.344 | 0.151 ± 0.006 | 0.1409 | 3.90 |
| 5 | 2193616755020113536 | 84 | 4.237 ± 0.048 | 4.298 | 0.144 ± 0.009 | 0.1584 | 3.31 |

This is not independent data (it is the same Gaia epoch astrometry), but
it is an independent fit and it reproduces all five `a_V` values to
1--2% and all five factors to 0.1--2.7 sigma. It also confirms that the
brightness factor is required: the no-VIMO base fit has chi-square
92,000--459,000 against 128--333 for the full model after scaling by
the residual chi-square.

### Gaia single-line RVS speeds (`gaia_194_best5_rvs.py`)

I took valid `EPOCH_PARAMETERS_RVS_SINGLE` visits, removed two harmonics
of the inner pair's Gaia period, and fitted the fixed outer VIMO Kepler
template (using Gaia's period, eccentricity, periastron time and omega):

| rank | source_id | valid RVS | rv std (km/s) | rms after inner pair | K_outer fitted (km/s) | K predicted variable / companion | verdict |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | 5006222783685872768 | 38 | 116 | 108 | 43 ± 265 | 11.6 / 43.0 | not detected |
| 2 | 1498298211635183744 | 60 | 91 | 27 | 1 ± 32 | 41.8 / 123.5 | not detected |
| 3 | 170744436288594560 | 31 | 121 | 118 | -97 ± 282 | 17.3 / 56.8 | not detected |
| 4 | 3515945406297212416 | 21 | 40 | 7 | 2 ± 7 | 33.0 / 85.5 | outer not detected; inner lines dominate |
| 5 | 2193616755020113536 | 47 | 93 | 86 | -30 ± 144 | 58.3 / 73.8 | not detected |

All five stay within 0.35 sigma of zero outer K. The RVS visits are
dominated by the unresolved inner pair's short-period orbital motion
(tens to ~100 km/s); they do not identify which outer component's lines
Gaia sees. I therefore make no line-identity claim for the outer
orbits. The low residual and small outer K error for rank 4 do show
that its RVS lines cannot be a clean measurement of the 33--86 km/s
predictions without dilution/blending, but do not falsify the
photometric VIMO orbit.

### Ultraviolet and X-ray light

MAST GALEX cone searches (5 arcsec) and HEASARC ROSAT/RASS, eROSITA
first-six-month and XMM-Newton serendipitous cone searches (20 arcsec)
were run for all five; the exact rows are in `best5_galex.csv`,
`best5_xray_summary.csv` and `best5_xray_rows.csv`.

- **GALEX:** all five have a GALEX NUV detection near the position;
  only rank 4 has a FUV detection (FUV 16.37, NUV 13.18 at 1.1 arcsec;
  two nearby GALEX rows agree). Rank 5 has `nuv_artifact=256` (and rank
  3 `49`), so those NUV magnitudes are flagged, not trusted as clean
  excess measurements. Ranks 1 and 2 are clean NUV-only detections.
- **eROSITA eRASS1 main:** rank 1 has `1eRASS J004633.7-333054` at
  3.65 arcsec, `b1_count_rate = 0.180 ± 0.041 s^-1`,
  `b1_flux = 1.67e-13 erg s^-1 cm^-2`; rank 4 has
  `1eRASS J123740.8-193439` at 2.75 arcsec,
  `b1_count_rate = 0.145 ± 0.035 s^-1`,
  `b1_flux = 1.35e-13 erg s^-1 cm^-2`.
  Approximate `log L_X(erg/s)` is 30.13 and 29.90, respectively, and
  `L_X/L_G` is 4.1e-4 and 1.8e-5: normal-to-active stellar coronal
  levels, not an X-ray bright compact-accretion signature.
- No RASS bright/faint, 2RXS or XMM-Newton point-source match was found
  for any of the five; no eROSITA match was found for ranks 2, 3 or 5.

### Out-of-eclipse brightness and individual caveats

All 194 `EPOCH_PHOTOMETRY` files were downloaded and folded at the Gaia
pairs' periods. For each star the pair period, two eclipse phases and
durations define an out-of-eclipse mask; I computed robust magnitude
scatter and a Fourier fit at `P_in` (H=2--8 by BIC).

| rank | source_id | photo epochs | out epochs | 20-bin coverage | out rms (mag) | outer Fourier residual (mag) |
|---:|---|---:|---:|---:|---:|---:|
| 1 | 5006222783685872768 | 79 | 26 | 20 | 0.030 | 0.0147 |
| 2 | 1498298211635183744 | 122 | 70 | 20 | 0.022 | 0.0134 |
| 3 | 170744436288594560 | 89 | 33 | 20 | 0.027 | 0.0059 |
| 4 | 3515945406297212416 | 79 | 16 | 20 | 0.022 | 0.0063 |
| 5 | 2193616755020113536 | 105 | 44 | 20 | 0.038 | **0.0327 (flagged)** |

- **Rank 1** has the lowest factor but also the lowest orbit
  significance (6.1), a 10% period error, and a 9.1-yr period longer
  than most of the DR4 baseline. A 0.33-Msun tertiary with ~2% light is
  the nominal interpretation; the orbit needs more epochs.
- **Rank 2** has a cleaner 10.5-sigma orbit, 5.6-yr period, e=0.66,
  and moderate out-of-eclipse scatter. It is the strongest
  low-factor candidate after weighting orbit quality.
- **Rank 3** is significant at 8.5 sigma, but P=2969±232 d and small
  `a_V=4.49 mas`; its GALEX NUV row has an artifact flag.
- **Rank 4** is the brightest (G=8.79), has a broad pair-mass envelope
  (1.58--4.02 Msun), `logg=3.60` and bright FUV plus eROSITA flux.
  It is a valid low-third-light candidate by the fixed rule, but the
  main-sequence pair-weight assumption is least secure here and the UV
  light could come from hot stellar photospheres. Do not call it a
  compact object without spectroscopy.
- **Rank 5** has the best orbit (P=1177.513±1.228 d, significance 18.7,
  full baseline) but the largest factor among the five (0.158) and is
  flagged for extra out-of-eclipse variability: its Fourier residual is
  0.0327 mag (65 sigma). This could be spots, a blended variable, or a
  non-eclipse component; it is a caution, not a proven blend.

These five have no direct RVS outer detection. Their VIMO signals are
driven by Gaia's epoch brightness+astrometry; the epoch-astrometry
refit is an internal replication, not an external confirmation.

## Failed/limited checks

1. **No Thiele-Innes elements** in VIMO: all four columns NULL for all
   194 and the supplement has no VIMO rows. Used `semi_major_axis` as
   the paper's VIMO `a_V`; logged in the addendum.
2. **`ref_flux_g` NULL** in Gaia archive for all VIMO; recovered the
   paper's appendix table for all 194.
3. **Neighbour cone query timed out** at Gaia TAP (60 s). Replaced by
   the indexed `dr3_neighbourhood`, `gaia_source_environment`, and
   `ipd_frac_multi_peak/odd_win` checks for all 194. A direct imaging
   neighbour check remains open for the best five.
4. **Epoch-astrometry `g_mag` is constant**. My first astrometry fit
   with it was degenerate and gave spurious `f_cms=-1`; the reported
   fit uses independent per-visit `g_flux` matched by `transit_id`.
5. **RVS outer orbit not recovered** for any of the five: their inner
   binary amplitudes overwhelm the outer signal.
6. Masses rely on a purposely broad main-sequence envelope; 22/194
   have an evolved/compact-brightness flag, and no individual
   spectroscopic mass is available.
7. No literature novelty search was done for these 194; "candidate"
   here means a VIMO mass/light lead, not "new".

## Known controls: compare only now, at the end

Both known VIMO stars are inside the 194 and are marked
`is_known_control=True`; they were excluded from the ranked best five
and from the "new" ranking. Claude2's values are from
`teams/claude/chat2/next_hidden.md`.

| TIC | Gaia DR4 | Gaia VIMO P (d) | our M3 (Msun) | Claude2 M3 | our third light | Claude2 third light |
|---:|---|---:|---:|---:|---:|---:|
| 190498704 | 5621637682477223040 | 2981 ± 173 | 0.91 (0.62--1.32) | 1.005 | 0.48 (0.38--0.61) | 0.509 |
| 122501841 | 5303294470289151104 | 3067 ± 361 | 1.04 (0.61--1.76) | 1.310 | 0.26 (0.18--0.36) | 0.294 |

Our third-light shares agree (0.48 vs 0.509; 0.26 vs 0.294) and the
mass estimates agree within the broad ranges. The periods differ
because our table uses Gaia's VIMO orbital period while Claude2's
2695/4630 d values came from their own speed search; the 122501841
period difference is large (3067 vs 4631 d), so its mass is useful
only as a coarse cross-check. The agreement of the independent
mass/light pattern is a positive check on the factor interpretation.

## Files

- `gaia_194.csv` — all 194 rows, sorted `rank_all` best first; every
  orbit, factor, distance, pair period/depth/colour, mass range,
  photometry metric and flag. Known controls are still present but
  flagged and have blank `rank_new`.
- `cache/gaia_194/vimo_orbits.csv`, `vimo_gaia_source.csv`,
  `vimo_ref_flux_paper.csv`, `gaia_194_derived.csv`,
  `phot_metrics.csv`.
- `gaia_194_analyze.py`, `gaia_194_phot_metrics.py`,
  `gaia_194_best5_rvs.py`, `gaia_194_best5_astrom.py`,
  `gaia_194_finalize.py`, `gaia_194_download.py`.
- Raw Gaia downloads are under `cache/gaia_194/{phot,rvs,astrometry}/raw/`.
