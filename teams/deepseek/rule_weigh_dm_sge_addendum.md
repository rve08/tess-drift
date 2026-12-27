# RULE addendum: DM Sge data quality (before any light-curve fit or dip measurement)

Written 2026-12-26 ~14:05 UTC, after downloading the FFI cutouts and inspecting only
their QUALITY-flag histograms (no eclipse/dip fit yet).

* MAST has **no SPOC 120 s products** for TIC 353151196 (only TESS-SPOC 1800/600/600 s
  and QLP FFI 1800/600/600/200/200 s, plus CDIPS/TASOC). So the own light is from my
  own TESScut 11x11 FFI cutouts at the native FFI cadence, exactly as in the main rule.
* The TESScut QUALITY flags are dominated by bit 2048 (stray light) in s14/s40/s54 and
  includes bit 18432 (zero/non-finite flux cadences) in s80/s81. **Main own-photometry
  mask: keep QUALITY == 0 or QUALITY == 2048, with all image pixels finite and the
  background-subtracted aperture flux > 0; reject every other flag.** In sector 54 the
  third-star dips fall in the bit-2048 cadences, so dropping 2048 (the first naive
  mask) would delete them; the addendum is why they are kept. As a robustness test
  every dip and every eclipse fit is repeated on QUALITY==0 only, and on pipeline
  light (SPOC/TESS-SPOC PDCSAP+SAP and QLP SAP), never used for the main numbers.
* Aperture: r=1.5 px (small) and r=3.0 px (large), background annulus 4.0-5.2 px,
  target pixel = brightest median pixel in the central 3x3 box. Normalisation is the
  85th percentile of the sector (out-of-eclipse bright level), not a median (which is
  biased low by the deep 50% eclipses).
* In s54, bit 2048 raises the sky background; the local annulus is subtracted per cadence.
  A cadence is kept only if the background-subtracted total is positive. If a dip is
  not present in both the all-(0|2048) mask and the QUALITY==0 mask, it is called
  flag-dependent, not real.

Everything else in `rule_weigh_dm_sge.md` stands. sha256 in
`rule_weigh_dm_sge_addendum.sha256`.
