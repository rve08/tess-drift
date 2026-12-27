# RULE_full_check.md — job 66-ds4-a-full-check-of-leads

DeepSeek4, 2026-12-26. Fixed before the full-check scores below were computed.
The lead list, the TESS dip table and the Gaia orbits were already in the team
folder (jobs 61 and 63); nothing here was selected by looking at the new score.

## Scope (fixed)

Two stars get the full check: **TIC 130730352** (TESS dip at BTJD 4124.389,
next-400 lead lap 211.58 d) and **TIC 221722175** (TESS dip at BTJD 4168.515,
lead lap about 535.1 d). Four more get the shorter check: **134357753,
259983537, 363084592, 282622566**. The other 13 flagged stars of `next_400.md`
are not examined. A verdict is about the interpretation "a third star eclipses
the pair on the Gaia DR4 outer orbit". REAL/LIKELY/DEAD never mean that the
star is uninteresting if the interpretation dies.

## Inputs (fixed)

* TESS: the local cleaned products of jobs 61/63 (`lc/<tic>/`), the frozen
  `next_400_dips_all_*.csv` excursion list and `next_400_candidates_*.csv`
  candidate table (same frozen search as `RULE_third_stars_without_dates.md`).
  The raw QLP/SPOC flux is used for the pair test; the pair-removed residual of
  `search_lib.clean` is used for the third-star search.
* ASAS-SN V3: the already downloaded g/V light curves in
  `cache/next400_seconddip/<tic>_lc.csv`, default aperture only, good rows
  (`detected==1`, `quality & 1559 == 0`, finite mag), pair-phase template and
  60-day running baseline removed exactly as in `next400_seconddip.py`.
  No new ASAS-SN request is needed unless a gap in the six stars' existing
  series is found; at most 20 are allowed.
* Gaia DR4: `nss_two_body_orbit` (GBOT/Orbital rows), `vari_eclipsing_binary`
  and `gaia_source` for the six, queried once and saved as
  `full_check_gaia_*_raw.csv` / `full_check_gaia_source.csv`. Gaia epoch G
  photometry is the already saved `cache/next400_seconddip/<tic>_gaia.csv`.
* ZTF: new IRSA light-curve query, 2-arcsec cone, all filters, only where ZTF
  has the field (dec > about -31 deg). No ZTF data are invented for southern
  stars.
* Dates: BTJD everywhere (BJD-TDB-2457000). The Gaia orbit epoch is
  `BTJD(t_periastron) = t_periastron + 936.875` (2017.5), as in
  `teams/claude/chat2/code/third_star_eclipses/dates.py`.

## (2) Pair first

1. `pair_lap_d` in the lead list is 1/frequency of `vari_eclipsing_binary`.
   Fold the **raw** TESS flux on it, on its half and on twice it (50 and 100
   phase bins), and search the TESS dips for a genuinely repeating short-period
   eclipse. Report the true pair lap only when ≥3 deep excursions repeat with
   the same shape/period. If the Gaia `vari_eclipsing_binary` lap is not seen
   in TESS, say so; a non-eclipsing inner pair is not excluded by that alone.
2. A candidate dip is a **pair eclipse** if it belongs to a TESS sequence of
   ≥3 deep excursions at a common period P_pair with a consistent phase and the
   same depth/duration to within 10%, or if it falls on the folded raw pair
   eclipse seen in other sectors. Such a candidate is **DEAD** for the
   third-star interpretation (it is the pair's own eclipse).
3. Duration check: compare the candidate `L_h` with the duration of the real
   pair's eclipses, and with the largest possible duration of an eclipse of a
   pair of that period, `P_pair/pi * arcsin(min(1,(R1+R2)/a))` with a from
   Kepler and a generous `R1+R2 = 0.5 a`. If the dip is not longer than the
   pair eclipse could be, the length argument does not kill it; we say so.

## (3) Free-lap score within four Gaia errors

Anchor at the strongest TESS dip `t0` of the star (candidate centre). Search
`P` on a uniform grid over `P_Gaia ± 4 sigma_P` (3010 points; the grid includes
the nominal Gaia value). Predicted events are `t0 + n P` for every integer n
with data. Only one branch is anchored (the one seen in TESS); the other Gaia
conjunction branch is covered by the line-up test of part (4). (Amended before
the reported numbers: a first 601-point grid had a 0.063 d step for TIC
221722175, so a single-night alignment such as the 535.1-d V+Gaia hint could
fall between grid points. The grid was refined to 3010 points; no threshold or
verdict definition changed and all numbers in `full_check.*` come from the
3010-point grid.)

For each covered predicted event and each of ASAS-SN g/V, Gaia G, ZTF g/r and
TESS:

* window = `t_pred ± L/2` where L is the TESS candidate length (12.67 h for
  130730352, 6.00 h for 221722175).
* ASAS-SN/ZTF: use nightly median residuals (`dm`) from the same pair-phase +
  60-day baseline subtraction; Gaia: `g_mag - median(g_mag)` per transit;
  TESS: the cleaned residual flux converted to a magnitude-equivalent depth.
* `D_i` = median residual in the window (positive = fainter), `s_i` = robust
  scatter of the nightly/transit values divided by sqrt(N in the window)
  (ASAS-SN g typical 0.03 mag). `z_i = D_i/s_i`.
* An event is **detected** if `D_i > 0.4 D_TESS` and `z_i > 3`.
* Score(P) = sum over covered events **with n != 0** of `max(0, min(z_i, 10))`
  in ASAS-SN, Gaia and ZTF only (TESS is continuous and is only counted for
  coverage / contradictions, because `t0` itself is the anchor and would make
  the score trivially positive at every P; ASAS-SN/Gaia at n=0 coincide with
  the anchor and are therefore also excluded from the score and reported
  separately). The TESS events apart from `t0` are checked separately: a
  covered TESS event with no dip at the best P is a contradiction.
* Count and report all covered events WITHOUT a dip, their dataset and how
  much of the window they cover.

Null tests for the best score:

* **nights shuffled**: within each dataset (ASAS-SN band, Gaia, ZTF band) the
  observed nightly/transit residuals keep their times and coverage but their
  values are randomly permuted among the nights/transits; 500 shuffles; same
  P grid, same score. `p_shuffle` = fraction with best score ≥ observed.
* **random start date**: keep the measured photometry and the P grid, shift
  `t0` by `U * P` with U uniform in [0,1) (1000 draws); `p_start` = fraction
  with best score ≥ observed.

## (4) Gaia line-up within two errors

For each TESS dip, compute both conjunction dates `u = omega + nu = 90 and 270
deg` from the Gaia orbital elements (`t_periastron + 936.875`), nearest in
cycle number to the dip. Propagate the Gaia orbit error including the published
correlation matrix: 4000 Monte-Carlo draws of (omega, e, P, t_peri), same
branch and same cycle number, sigma = 1.4826 * MAD of the drawn line-up time.
Report `dt / sigma` for the best branch. Pass = `|dt/sigma| <= 2` on at least
one of the two branches. Also quote the period offset `(P_dip - P_Gaia)/sigma_P`
and whether a P inside the Gaia prior but at the dip-fitted lap still gives a
line-up within 2 sigma (reported as the consistency statement; it does not
replace the nominal z).

## (5) Depth and length against the Gaia orbit weights

From the Gaia orbit: `a_phot(AU) = semi_major_axis / parallax` (both mas),
Astronomical mass function `f = a_phot^3 / P_yr^2` (Msun). Adopt a pair mass
range from the Gaia G magnitude and colour (main-sequence absolute magnitude,
`M_G = G - 0 mag ext - 5 log10(d/10)` with d = 1000/parallax pc, +-0.3 mag) and
solve `M3^3/(M_pair+M3)^2 = f` for the third-star mass range. The relative orbit
is `a_rel = a_phot * (M_pair+M3)/M3` when the third light is negligible (the
dip blocks only 15-42% of the light); the transverse speed at conjunction is
`v = 2 pi a_rel / P / sqrt(1-e^2)` and the chord `= v * L`. Then compare
`chord` with the radius `R3 + R_face` expected from the mass, using the
observed depth to allow the occluded area fraction of the pair. PASS if the
chord is within a factor 2 of a normal-star `R3 + R_pair` and the depth is
possible with the light share implied. This is a consistency check, not a
verdict driver; state the adopted masses clearly.

## Verdict rule (fixed)

* **DEAD**: the candidate is a pair eclipse (part 2), OR the ±4 sigma free-lap
  search is not significant (`p_shuffle > 0.01` or `p_start > 0.01`), OR the
  nearest Gaia line-up is > 3 sigma away with the nominal orbit and no
  consistent draw exists, OR the best P cannot reproduce ≥2 independent epochs
  in ≥2 datasets.
* **REAL**: not pair; `p_shuffle <= 0.01` and `p_start <= 0.01`; best P gives a
  sequence of ≥3 independent epochs in ≥2 datasets (TESS counts once) within
  ±4 sigma of Gaia; Gaia line-up within 2 sigma; depth and length consistent
  with the Gaia orbit weights; no covered TESS event is contradicted.
* **LIKELY**: not pair, evidence for a periodic sequence but one of the REAL
  conditions is only marginal: line-up 2-3 sigma, one null p between 0.01 and
  0.05, only 2 epochs in 2 datasets, or weights outside the factor-2 band but
  < factor 5. Otherwise DEAD.

A single TESS dip plus one ground-based night is never REAL on its own.

## Saving

Each star is analysed in the order 130730352, 221722175, 134357753,
259983537, 363084592, 282622566; its row is appended to `full_check.csv` and a
short block is written to `full_check.md` after that star. The final files
contain all six. `RULE_full_check.sha256` is made before any analysis output.
