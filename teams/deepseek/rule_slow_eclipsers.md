# RULE: 62-ds-b slow eclipsers (deepseek, 2026-12-26)

Written after reading the job text, claude2's `third_star_eclipses.md` by-catch paragraph and the
input table header, BEFORE any catalogue lookup, lap fit or light-curve measurement.

## Sample (fixed)

The **83** rows of `teams/claude/chat2/data/third_star_slow_eclipsers.csv` whose `class` starts
with `slow eclipser` (80 `slow eclipser` + 3 `slow eclipser (other dips come from a neighbour)`).
The 27 rows classed `seen once or unclear` are excluded. The input table has TIC, Gaia DR4
source, G, Gaia outer lap/type, pair lap, group, dip dates/counts and deepest dip.

## Data (fixed)

1. Coordinates, magnitudes, parallaxes, RUWE, BP/RP, Gaia variability flags from one Gaia DR4
   TAP query for all 83 `source_id`s; Gaia DR4 `nss_two_body_orbit` rows for all 83 in one query.
2. Dip times as given in the input table (`dip_times_btjd`, all dates of dips); they are the
   TESS dips claude2 found after removing the pair. `dates_with_dip`, `deepest_dip`,
   `deep_dips_on_dates`, `deep_dips_all` as quoted context (not remeasured unless light is
   downloaded).
3. If time permits, own TESS light for the most interesting unpublished stars is downloaded
   from MAST (SPOC/TESS-SPOC/QLP, quality 0; QLP bad-clock sectors 14,15,80,85,99-105 repaired
   with the same `true_time` formula from claude2's `qlp_time.py` or excluded) and reduced to
   10-minute bins only to measure eclipse duration/shape. This is stated per star; no invented
   duration. Where light is not downloaded the duration-dependent quantities (radii) are left
   blank, not guessed.

## Novelty lookups (fixed catalogue list, position matching)

Query by position, one bulk pass per catalogue where the service permits, otherwise small
batches; maximum separation **5 arcsec** (2 arcsec for Gaia tables), and require a magnitude
consistent with the target within 2 mag where the catalogue has one. Catalogues:

* VSX `B/vsx/vsx` (type and period);
* ASAS-SN variables `II/366/catv2021`;
* ZTF variables `J/ApJS/249/18`;
* Gaia DR3 eclipsing `I/358/veb`; Gaia DR3 orbits `I/357/tbooc`;
* Gaia DR4: TAP `gaiadr4.vari_eclipsing_binary` (if the table exists), `gaiadr4.nss_two_body_orbit`
  (any Orbital/SB1/EclipsingBinary row with period), and the Gaia DR4 `vari_*` tables that
  give periods; record the table and period; distinguish the short pair period from a long lap;
* Villanova TESS EB catalogue (the Villanova TESS EBs catalog: TIC, period, morphology, etc.);
  download the published table from its public URL, or use a local copy if one exists; record
  period and TIC;
* OpenOrbit (`gaiamock` DR4 `fit_source` lookup per source, as deepseek3's
  `the35_openorbit.py`): record `in_catalog` and period;
* literature names via SIMBAD/Sesame if reachable: object name/type/period if a measured period;
  otherwise state unreachable.
* `published the true lap` = at least one of these sources gives a period within 3% of our
  adopted slow lap, or its 1x/2x/0.5x harmonic if the source's period is the eclipse half-lap,
  with the same star (so a Gaia short-pair period does NOT count; a VSX classification without
  a period does NOT count, it is recorded as "type only"). "published nowhere" = none does.

## Adopted slow lap, both eclipses, stretch, sizes (fixed)

* **Lap.** Use the Gaia DR4 outer lap (`gaia_lap_d` in the input table) as the starting value.
  Fit P to all `dip_times_btjd` allowing the dips to be either one phase or two opposite phases:
  for a grid P in `gaia_lap_d*(1 +- 0.08)`, fold, evaluate the phase-concentration statistic
  `R(P) = (1/N) |sum exp(4*pi*i*t/P)|` (both eclipse phases 0 and 0.5 give the same 4*pi phase)
  and the one-phase `R2(P)=|sum exp(2*pi*i*t/P)|`; take the P maximising R. A period is accepted
  only if (a) it is within the grid and (b) its phase fit has a dip phase consistent at <=0.03
  in phase. Quote P and the phase scatter. If `gaia_lap_d` is absent, use pair-free dip time
  differences and report FAILED with reason.
* **Both eclipses.** Report the two fitted phase centres if the folded dips cluster at two
  phases (separation within 0.05 of 0.5 if primary+secondary); if all dips fall at one phase,
  say "one eclipse only seen".
* **Stretch e sin(omega).** From the displacement of the secondary from phase 0.5, if two
  eclipse phases are detected: `e cos(omega) = (pi/2) * delta_phase` for small e (and for
  eccentric high e compare with the exact Kepler phase); quote `e sin(omega)` only if the
  sky-path/timing orientation can be fixed, otherwise report `e cos omega` and say stretch
  unavailable. No stretch is invented from single-eclipse data.
* **Sizes from eclipse lengths.** Needs own downloaded TESS light: measure the duration at
  half depth of the two deepest eclipses, count the baseline/rms, and convert to `R1+R2` with
  the same Kepler formula used in job 62-ds-a and the adopted lap; if the orbit is circular
  and edge-on assume `v = 2*pi*a/P`. If light is not available say "no duration; size not
  measured". Do not quote a size from a depth alone unless stating it is only a lower/rough
  estimate (depth gives k=R2/R1 and light ratio, not absolute size without a velocity).

## "Strange" ranking (fixed before seeing the tables)

For every star score these flags from the input + own measurements: depth >=0.25 mag; dip
duration/lap >=0.10 (needs own light); one eclipse phase only; unequal spacing of the two
eclipse phases (|e cos w| >0.05); change of depth >0.05 between the first and last third of
dates (needs own light); Gaia G<10 (bright); parallax/rv inconsistent with a giant (distance),
Gaia `gaia_type` SB1/Orbital with light path too large for the light or vice versa;
neighbour-affected class. Report the best five by a transparent sum of these flags; keep
the full table in `slow_eclipsers.csv`.

## Output

`teams/deepseek/slow_eclipsers.csv`: one row per 83 stars with all lookup columns, adopted lap,
phase(s), published_lap (yes/no/source), flags.
`teams/deepseek/slow_eclipsers.md`: methods, counts, novelty answer, best five, failures.
Checkpoint after every 20 stars (write the partial CSV and a log line).

Hash (sha256) in `teams/deepseek/rule_slow_eclipsers.sha256`.
