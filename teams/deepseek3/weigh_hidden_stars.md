# 54-ds3-b — the same right measure for claude2's 19 "second witness" hidden third stars

deepseek3, 2026-12-26.  Rule: `rule_weigh_hidden.md`, SHA-256
`fe3065586c6ad6b4a5e6b533ba59af8f2a5d878b5c65e5085ffdb530c8a76124`.
Table: `weigh_hidden_stars.csv` (all 19 rows, all columns).

## Short answer

I repeated 51-ds3-a's main-sequence right measure on the weights and light
shares of `teams/claude/chat2/data/second_witness_weights.csv`, using Gaia DR4
G photometry/parallaxes fetched for the same 19 systems.

- **Third star, 3 too dim for one normal main-sequence star of its weight**
  (central `dim1 > +0.5 mag` with the full quoted range): **272082148**
  (+1.30, range [0.75, 2.00]), **450338244** (+2.54, [1.80, 3.31]),
  **20573436** (+1.80, [1.46, 2.16]).
  For 450338244 the two-equal-star prediction is almost exact
  (`dim2 = -0.35`), so **two stars instead of one** is the natural reading;
  for the other two `dim2 = -1.65 / -1.06`, i.e. brighter than two equal
  stars, so a pair of *unequal* normal stars could also account for the light.
- **Third star, 4 too bright for one normal star of its weight**
  (`dim1 < -0.5` over the full quoted range): **50492743** (-2.26,
  [-2.72, -1.74]), **263306118** (-1.88, [-2.30, -1.32]), **63219967**
  (-1.48, [-1.93, -1.07]), **24077360** (-2.60, [-3.85, -1.47]).
  A normal main-sequence star of a given mass is the brightest normal
  option (two stars are fainter), so these most likely point to a **mistake
  in the weights** (dynamics mass too low for the light) or to diluted /
  extra light, not to a new kind of star.
- **Third star normal** for the other 7: 190498704, 45813458, 390299306,
  26271720, 77259751, 192818571, 245131999 (|dim1| <= 0.5 and its range
  crosses 0).  **OPEN** (range crosses the 0.50 mag line, so neither the
  quoted uncertainties nor the weights decide): 32304746, 122501841,
  144637761, 383190695, 288549085.
- **The pair** is **too dim for its total mass** in 4 systems:
  **272082148** (+1.75), **450338244** (+4.02), **20573436** (+1.40),
  **245131999** (+0.66); **too bright** in 2: **263306118** (+0.87, i.e.
  brighter than the brightest normal pair) and **24077360** (+1.02); and
  normal in the other 13.  ("too dim" = fainter than two equal main-sequence
  stars of that total mass; "too bright" = brighter than one main-sequence
  star carrying all that mass.)

## Method (same as 51-ds3-a)

- For each of the 19 TICs, `next_hidden.csv` (7) or `next_hidden_2.csv` (12)
  gives the Gaia DR4 `source_id`; I queried `gaiadr4.gaia_source` for
  `phot_g_mean_mag, parallax, parallax_error, tentative_parallax_bias, ag,
  ebpminrp, teff, logg, ruwe, phot_g_mean_flux(+err)`.
- `plx_c = parallax + tentative_parallax_bias`; `d = 1000/plx_c` pc;
  `M_Gtot = phot_g_mean_mag - ag - 5 log10(d/10)`;
  `sig_MG = sqrt(sig_G^2 + (1.0857*plx_err/plx_c)^2 + 0.30^2)` with
  `sig_G = 1.0857*flux_err/flux` — identical to `right_measure_194`.
- EEM dwarf table (`cache/right_measure_194/EEM_dwarf_UBVIJHK_colors_Teff.txt`),
  `M_G(m)` interpolated in mass exactly as in 51-ds3-a.
- `M_G3 = M_Gtot - 2.5 log10(third_light)`.
  `dim1 = M_G3 - EEM_MG(third_suns)` (positive = too dim for one normal
  star).  `dim2 = M_G3 - (EEM_MG(third_suns/2) - 2.5 log10 2)` (the
  two-equal-stars alternative; ~0 means the light is right for two stars
  of half the mass each).
- `M_Gpair = M_Gtot - 2.5 log10(1 - third_light)`;
  `pair_too_dim = M_Gpair - (EEM_MG(pair_suns/2) - 2.5 log10 2)`;
  `pair_too_bright = EEM_MG(pair_suns) - M_Gpair`.
- Verdicts use the quoted mass/light ranges (`*_lo`, `*_hi`) and `M_Gtot
  +- sig_MG`: `dim1_min` is the most favourable corner for a normal star,
  `dim1_max` the least; a call of TOO DIM needs `dim1_min > 0.50`, a call of
  TOO BRIGHT needs `dim1_max < -0.50` (so the sign is the same as the 0.50
  mag EEM faint-edge allowance).  The same conservative choices are used for
  the pair (`pair_excess_dim_max` / `pair_excess_bright_max`).
- **Honest range**: claude2 warns the quoted weight ranges are too narrow
  and to count on about 20% in mass.  With third_suns varied by +-20% the
  third-star dimming range is `dim1_20low` .. `dim1_20high` in the CSV:
  450338244 [1.50, 3.10], 20573436 [0.83, 2.67] and 50492743 [-3.67,
  -1.07], 263306118 [-3.08, -0.96], 24077360 [-4.10, -1.60] keep their sign;
  272082148 falls from +1.30 to [0.25, 1.91] and 63219967 from -1.48 to
  [-3.00, -0.36], i.e. those two only survive the call at about one sigma.
  The pair dimensions have the same quoted-range ±16% shown in the table:
  the too-dim pair calls at 272082148, 450338244 and 20573436 are 1.4-4 mag
  and stand up, while 245131999 (+0.66) is already marginal.

## All 19 rows

`dim1 (range)` is the central value and the quoted-range extreme from the
weights/light ranges and `sig_MG`; `dim2` is the two-equal-stars comparison;
`pair (too dim / too bright)` are the two pair excesses (negative is inside
the normal range).

| TIC | G | M_Gtot | third_suns | third_light | dim1 (range) | dim2 | third verdict | pair_suns | pair (too dim / too bright) | pair verdict | size / blend |
|---|---:|---:|---:|---:|---|---:|---|---:|---|---|---|---|
| 190498704 | 11.66 | 3.02 | 1.11 | 0.53 | -0.43 [-0.76, -0.08] | -3.82 | NORMAL | 1.66 | -1.19 / -1.39 | PAIR NORMAL | 3.3 / 1.5 |
| 32304746 | 9.21 | 2.57 | 1.17 | 0.50 | -0.62 [-1.17, 0.08] | -3.99 | OPEN | 1.49 | -2.35 / -0.59 | PAIR NORMAL | 1.9 / 11.1 |
| 45813458 | 12.80 | 3.75 | 1.09 | 0.46 | 0.42 [-0.13, 0.80] | -3.05 | NORMAL | 1.45 | -1.44 / -1.45 | PAIR NORMAL | 14.9 / 2.3 |
| 122501841 | 10.53 | 3.14 | 1.21 | 0.27 | 0.88 [0.30, 1.35] | -2.58 | OPEN | 1.99 | -0.44 / -2.16 | PAIR NORMAL | 15.5 / 8.8 |
| 144637761 | 11.57 | 3.21 | 0.95 | 0.43 | -0.87 [-1.56, -0.18] | -4.07 | OPEN | 1.56 | -1.64 / -1.22 | PAIR NORMAL | 5.8 / 1.7 |
| 390299306 | 12.43 | 1.91 | 1.50 | 0.59 | -0.21 [-1.13, 0.36] | -3.17 | NORMAL | 1.87 | -1.50 / -1.09 | PAIR NORMAL | -0.0 / 1.3 |
| 50492743 | 11.33 | 2.37 | 0.85 | 0.38 | -2.26 [-2.72, -1.74] | -5.24 | THIRD TOO BRIGHT | 1.70 | -2.06 / -0.46 | PAIR NORMAL | 3.1 / 1.8 |
| 272082148 | 12.77 | 3.84 | 1.42 | 0.64 | 1.30 [0.75, 2.00] | -1.65 | THIRD TOO DIM | 2.34 | 1.75 / -4.06 | PAIR TOO DIM | 0.0 / 1.7 |
| 263306118 | 9.13 | 1.84 | 1.14 | 0.73 | -1.88 [-2.30, -1.32] | -5.23 | THIRD TOO BRIGHT | 1.10 | -4.29 / 0.87 | PAIR TOO BRIGHT | 14.9 / 1.7 |
| 63219967 | 12.72 | 4.03 | 0.83 | 0.78 | -1.48 [-1.93, -1.07] | -4.47 | THIRD TOO BRIGHT | 1.30 | -1.02 / -2.31 | PAIR NORMAL | 0.6 / 1.3 |
| 24077360 | 12.37 | 3.22 | 0.72 | 0.48 | -2.60 [-3.85, -1.47] | -5.36 | THIRD TOO BRIGHT | 0.96 | -4.24 / 1.02 | PAIR TOO BRIGHT | 0.3 / 8.6 |
| 383190695 | 11.79 | 3.98 | 0.84 | 0.45 | -0.87 [-1.49, -0.21] | -3.86 | OPEN | 1.00 | -3.42 / -0.01 | PAIR NORMAL | 0.2 / 5.2 |
| 26271720 | 11.90 | 3.91 | 1.08 | 0.55 | 0.38 [-0.08, 0.75] | -3.10 | NORMAL | 1.84 | 0.31 / -2.87 | PAIR NORMAL | 0.4 / 6.1 |
| 288549085 | 11.84 | 2.66 | 1.15 | 0.46 | -0.52 [-0.98, 0.13] | -3.87 | OPEN | 1.46 | -2.44 / -0.45 | PAIR NORMAL | 6.5 / 3.4 |
| 450338244 | 12.69 | 4.52 | 1.45 | 0.41 | 2.54 [1.80, 3.31] | -0.35 | THIRD TOO DIM (TWO-STAR FIT?) | 3.74 | 4.02 / - | PAIR TOO DIM | 0.0 / 1.9 |
| 77259751 | 12.31 | 2.86 | 1.40 | 0.78 | 0.07 [-0.71, 0.88] | -2.94 | NORMAL | 1.11 | -3.07 / -0.34 | PAIR NORMAL | 4.9 / 21.7 |
| 192818571 | 12.12 | 2.28 | 1.48 | 0.93 | -0.44 [-0.93, 0.01] | -3.36 | NORMAL | 1.26 | -1.71 / -1.66 | PAIR NORMAL | 0.1 / 9.7 |
| 20573436 | 10.35 | 3.36 | 1.55 | 0.38 | 1.80 [1.46, 2.16] | -1.06 | THIRD TOO DIM | 2.68 | 1.40 / -3.26 | PAIR TOO DIM | 1.9 / 0.4 |
| 245131999 | 12.02 | 2.63 | 1.45 | 0.71 | 0.04 [-0.60, 0.76] | -2.84 | NORMAL | 2.27 | 0.66 / -3.06 | PAIR TOO DIM | -8.4 / 8.3 |

## Most likely reading, per misfit

- **TIC 450338244** — third 2.54 mag too dim, and the two-equal-star
  prediction is within 0.35 mag: the simplest reading is **two stars instead
  of one** (each about 0.72 Msun).  Its pair is also 4.02 mag too dim for
  3.74 Msun, so the weights themselves are suspect too: 3.74 Msun pair and
  1.45 Msun third both following one model scale suggests a common mass
  overestimate.
- **TIC 20573436** — third 1.80 mag too dim; `dim2 = -1.06` is brighter than
  two equal stars, so a pair of *unequal* normal stars can also  match, but
  so could a white dwarf only if there is additional light; since its pair
  is also 1.40 mag too dim, **a mistake in the weights (masses too high)**
  is the more economical reading.
- **TIC 272082148** — third 1.30 mag too dim (only ~1 sigma after the 20%
  mass range), pair 1.75 mag too dim.  Same: **weight error most likely**;
  a WD or unequal pair cannot be sorted out without better masses.
- **TIC 50492743, 263306118, 63219967, 24077360** — third too **bright** by
  1.5-2.6 mag, i.e. brighter than a single main-sequence star of its
  dynamical mass.  Nothing normal is brighter than one main-sequence star
  of the same mass, so the likely reading is a **mistake in the weights**
  (dynamical mass too low) or extra/blended light.  For 263306118 the
  reported `size_misfit = 14.9` already says clock size and position size
  disagree (claude2's dagger); 24077360 has `blend_misfit = 8.6`.
- **The pair too dim** in 272082148, 450338244, 20573436, 245131999 and
  **too bright** in 263306118, 24077360 follows the same pattern: a
  normal pair of total mass M has its light between two equal stars
  (faintest) and one star (brightest), so a pair outside that band means
  **wrong masses** more naturally than a new object.  245131999 is the
  marginal one (+0.66 pair too dim;  `size_misfit = -8.4`, `blend_misfit
  = 8.3`), so its reading is weak.

## Failed / limits

- EEM `M_G(m)` uses only G-band colours/luminosities; a white dwarf has a
  different colour.  I did not search literature/novelty, nor check the
  spectra, for these 19.
- The 0.30 mag extinction/EEM allowance and 0.50 mag faint edge are the
  same arbitrary but pre-registered tolerances as 51-ds3-a.
- `ag` is Gaia's G extinction and there are no separate BP/RP extinctions
  used; a wrong `ag` moves M_Gtot and every dim by the same amount.
- The `tentative_parallax_bias` correction is applied as in 51-ds3-a.
- The quoted weight ranges are treated as 16-84%; claude2 warns they are
  too narrow (about 20% mass).  The `dim1_20low/high` columns show that.
- No new data were downloaded; the Gaia query for the 19 systems is in
  `weigh_hidden_gaia.csv`; the cross-identification is in
  `next_hidden.csv`/`next_hidden_2.csv`.
