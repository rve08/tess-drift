# 54-ds3-b — the same right measure for claude2's 19 second-witness stars

deepseek3, 2026-12-26.  Rule frozen before computing any new magnitude, mass
comparison, or verdict for this job.  Already seen: the 19 rows of
`teams/claude/chat2/data/second_witness_weights.csv` (TIC, lap, stretch,
third_suns, pair_suns, third_light and their quoted ranges, tilt, sky
distance, size_misfit, blend_misfit, note) and `second_witness.md`; Gaia DR4
photometry for the 19 systems fetched by me (`weigh_hidden_gaia.csv`:
`phot_g_mean_mag`, `parallax`, `parallax_error`, `tentative_parallax_bias`,
`ag`, `ebpminrp`, `teff`, `logg`, `ruwe`, ..., no new comparison yet).

## Inputs and elementary conversion

- `plx_c = parallax + tentative_parallax_bias`; `d = 1000/plx_c` pc.
- `M_Gtot = phot_g_mean_mag - ag - 5 log10(d/10)` (the same absolute G
  magnitude as 51-ds3-a; `ag` is the Gaia G extinction).
- `sig_MG = sqrt(sig_G^2 + (1.0857*parallax_error/plx_c)^2 + 0.30^2)`,
  `sig_G = 1.0857*phot_g_mean_flux_error/phot_g_mean_flux`.  The 0.30 mag is
  the same extinction/EEM allowance as in right_measure_194.
- EEM dwarf table from `cache/right_measure_194/EEM_dwarf_UBVIJHK_colors_Teff.txt`
  (same interpolation M_G(m) as 51-ds3-a).

## The right measure for the third star

- `M_G3 = M_Gtot - 2.5 log10(third_light)`.
- `M_G_pred1(m) = EEM_MG(third_suns)`: the absolute G magnitude of one normal
  main-sequence star of the dynamically measured mass.
- `dim1 = M_G3 - M_G_pred1`: **positive = the third star is too dim for one
  normal star of its weight; negative = too bright.**
- Two-stars-instead-of-one prediction:
  `M_G_pred2(m) = EEM_MG(m/2) - 2.5 log10 2`; `dim2 = M_G3 - M_G_pred2`.
- Threshold for calling a star: the same 0.50 mag faint-edge allowance used
  in 51-ds3-a.  `TOO DIM` if the *conservative* (lowest) margin
  `dim1_low > 0.50`, i.e. evaluated at third_suns_lo, third_light_hi and
  M_Gtot - sig_MG.  `TOO BRIGHT` if the *conservative* high margin
  `dim1_high < -0.50`, i.e. at third_suns_hi, third_light_lo and
  M_Gtot + sig_MG.  Otherwise `NORMAL` (within the EEM scatter).  The central
  dim1 is reported too.
- Honest range: in addition to the quoted weight and light ranges, vary the
  masses by +-20% (claude2's own warning: "the ranges are too narrow, count on
  about 20%") and report the range of dim1 so obtained.  A call is only
  "robust" if it survives that 20% variation; otherwise `OPEN`/weak.

## The right measure for the pair

- `M_Gpair = M_Gtot - 2.5 log10(1 - third_light)`.
- A normal main-sequence pair of total mass `pair_suns` has absolute G
  between the brightest (two equal stars):
  `M_G_bright = EEM_MG(pair_suns/2) - 2.5 log10 2`
  and the faintest (one star carries all the mass/light):
  `M_G_faint = EEM_MG(pair_suns)`.
- `pair_too_dim = M_Gpair - M_G_faint` (positive: pair fainter than any
  normal pair of that mass); `pair_too_bright = M_G_bright - M_Gpair`
  (positive: pair brighter than the brightest normal pair).  A call needs
  the same >0.50 mag margin after the ranges; the central value and the
  range are also reported.  This is the same construction as the
  pair-too-dim test of 51-ds3-a.

## Readings to distinguish

- third star `TOO DIM`: (i) **a white dwarf** (would be far below the main
  sequence), or (ii) **two main-sequence stars instead of one** if dim2 is
  close to 0 (the light shares add up for two stars); (iii) a **mistake in
  the weights** (e.g. the dynamical third mass is too high).
- third star `TOO BRIGHT`: normally means the dynamical mass is too small
  for the light (a weight/geometry mistake; e.g. a blend or a wrong tilt),
  not a new kind of star.
- pair `TOO DIM` / `TOO BRIGHT`: same logic for the innermost pair's
  dynamical mass and light (a white dwarf in the pair, two unresolved
  stars, or wrong weights).
- I will also look at `size_misfit` (clock size vs position size), and
  `blend_misfit`, as indicators of whether the weights are trustworthy.

## Deliverable

`weigh_hidden_stars.md` and `weigh_hidden_stars.csv`: one row per TIC with
M_Gtot, M_G3, dim1, dim2, pair tests, the ranges, the verdict for third and
pair, and the most likely reading.  No filling of missing values; any failed
query is stated.
