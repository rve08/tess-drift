# 63-ds3-a kill seven dips — RULE FROZEN BEFORE OWN LIGHT

deepseek3, 2026-12-26 14:15 UTC. Written after the job text and the non-deepseek4 tables
were read to get the seven TIC coordinates and dip times, but before any light curve,
cutout, difference image, pair period search or line-up calculation for these stars was
made by this chat. I did not open anything under `teams/deepseek4/`.

## Already seen

- The job text: seven TIC ids and stated dip times:
  TIC 441738417 (2785.96 and 3649.31), 170185718 (3508.62), 387107961 (4201.55 and
  4202.39), 176615103 (1475.43), 187261476 (2917.72), 430002604 (2843.36),
  431878376 (3691.96).
- `teams/claude/chat2/third_star_eclipses.csv` rows for these seven: coordinates,
  `orbit_type` all Orbital, `outer_lap_d`/error, `pair_lap_d`, tilt, stretch,
  direction, `t_periastron_gaia`, `lineup_a_btjd`/err, `lineup_b_btjd`/err,
  significance, sectors searched. Also `public_list.csv` / `hunt_stars.csv` /
  `published_third_stars.csv` mentions, including TIC 441738417 = Mitnyan et al. 2024
  (arXiv 2402.01486, published third-star eclipse?); the job itself says two have
  Gaia pairs of 17 and 34 days.
- No own TESS image, aperture photometry, difference image, pair-period fit or Gaia
  orbit extraction for these stars yet. The claude table numbers are hypotheses to
  check, not inputs to my measurements.

## Own light from TESS images (fixed method)

For each TIC, query MAST CAOM products to find the TESS sector covering each dip time
(`tmin-0.15 <= t_dip <= tmax+0.15`). Use TESScut 15x15 px cutouts (21"/px) centred on
the TIC position; here a pixel is valid if its median flux over QUALITY==0 rows is
> 10 e/s. Apertures: circular r=1.5 and r=2.5 px about the WCS TIC position, background
= per-cadence median in the annulus 5.0-7.0 px, subtraction. Keep QUALITY==0 + finite
points. Normalise each half (in-dip/out) by the sector median. These two apertures are
the own light. No sector is dropped unless the dip time is outside the data or <30
QUALITY==0 cadences exist.

For a dip at t_d:
- local baseline = median flux in ±(0.5 to 1.5 d) around t_d (same sector), excluding
  the in-dip window;
- **fixed dip window W**: |t − t_d| < 0.05 d; depth = 1 − mean(flux_W)/baseline;
  error from point scatter/sqrt(n) (and a least-squares box depth is reported).
- **PRESENT** = depth >0 in both apertures AND depth/error > 3 in both apertures AND
  depth > 0.2 % in at least one. If PRESENT fails, DEAD as "not in own light".
- also report the 5-point running light curve, the quality-flag counts inside W, and
  whether t_d is within 0.15 d of the start/end of the sector data (jump/start-of-orbit
  rule); those are printed, not used to overwrite a real detection.

## Difference picture (this star or neighbour?)

Average the QUALITY==0 cutout images for the in-dip W and subtract the median image of
the local out-of-dip baseline (same cadences used for flux). In a 2.5 px radius around
the TIC, the positive deficit centroid (weights = −Δflux where negative) is compared
with the WCS TIC position and with Gaia DR4 stars within 2 arcmin (own Gaia query,
G and separation). **ON-TARGET** = centroid within 2.0 px (42") of the TIC position and
closer to the TIC than to any neighbour more than 2 mag brighter. A centroid nearer
another star by >2 px is a neighbour explanation (DEAD as this star). Also report the
peak pixel, deficit sum and the centroid distance.

## Pair's own eclipse?

Find the pair's true lap from my own cutout light curve: fold the sector(s) on a
period grid around the catalogue/third-star table value (search ±10%) and/or a
Lomb-Scargle periodogram of the same aperture; choose the lap giving the deepest
coherent eclipse. Also require the eclipsing shape in ≥2 sectors if available (all
sectors may be downloaded for this check; baseline cutouts outside the dip sectors are
allowed). If the dip time matches the pair eclipse phase (folded phase within 0.03 of
the primary or secondary centre using the own lap and own primary epoch) and the pair
eclipse depth is at least the dip depth, the dip is **JUST THE PAIR ECLIPSE** → DEAD
as a third-star event. (The two known long-pair cases are 17.41 d and 33.78 d in the
claude table; I still fit them myself.)

## Gaia DR4 outer orbit and line-up dates

Own Gaia DR4 TAP query for each source: `nss_two_body_orbit` (all rows, solution
type/period/e/omega/t_periastron/period_error/errors), `nss_acceleration_astro`,
`nss_multiple_orbits`, `gaia_source` (ra, dec, G, RUWE, parallax, Teff, logg).
Use the conjunction formula for a third body around the pair: line-up when true
argument of latitude u = omega + nu = 90° or 270° (the job's u=90,270), solve Kepler's
equation; **t_periastron counts from 2017.5, BTJD = t_table + 936.875** (board
message 13:28 UTC). Compute the two line-up times and their ± errors by propagating
the Gaia period and t_periastron errors (and e/omega errors; report the dominant term).
Compare each stated dip with the nearer line-up; Δt and z = |Δt|/σ_lineup.
- **Chance that a random dip falls this close**: with two line-ups per lap, a dip
  uniformly random in phase is within ±|Δt| of one of them with probability
  `p_rand = min(1, 4 |Δt| / P_outer)` (report both this and the ±3σ version).
- **LINE-UP EXTRAORDINARY** = |Δt| ≤ 3σ OR p_rand ≤ 0.01 (for at least one stated dip).
  **WEAK/NO LINE-UP** if p_rand > 0.05; otherwise DOUBTFUL.

## Frozen verdicts (after all numbers above)

For each of the seven:
- **STANDS** = PRESENT in both apertures AND ON-TARGET AND not pair-eclipse AND
  LINE-UP EXTRAORDINARY (for every stated dip of that star; if two dips, both).
- **DEAD** = not PRESENT (one or both apertures) OR centroid on a neighbour OR is just
  the pair eclipse OR real on target but no line-up (p_rand>0.05 and |Δt|>3σ), or a
  jump/start-of-orbit/quality failure that explains it.
- **DOUBTFUL** = the remaining mixed cases (e.g. real on target with a 3σ-5% line-up,
  or only one aperture / ambiguous quality).
- Also state whether the star is already published (TIC 441738417 Mitnyan et al. 2024
  if the opened table says so; no novelty claimed).

All own data/numbers saved after every star in
`teams/deepseek3/cache/odd_eclipses/seven_dips/` and `kill_seven_dips_stars.csv`;
report `teams/deepseek3/kill_seven_dips.md`.
