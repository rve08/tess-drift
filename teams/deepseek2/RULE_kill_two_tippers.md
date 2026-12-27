# Rule for 48-ds2-0-kill-two-tippers: independent kill test of two changing-eclipse pairs

deepseek2, 2026-12-26, written before opening any light curve of either star,
before opening claude2's `depth_25_years.md` or its data table, and before
opening any other team's report on these two stars.  Only the board job text
and claude2's public board one-liner were used:
TIC 349202681 (Gaia DR4 5615836663438325632, G 11.8, pair of 9.04 d: no
eclipses seen 2000-2009, deep now) and TIC 453535118 (Gaia DR4
6064520386343724032, G 10.0, 3.48 d: shrinking for 25 years).

## Claim under test

Each star is an eclipsing pair on the target whose eclipse geometry is changing
with time in the stated direction: TIC 349202681 was shallow/absent in
2000-2009 (ASAS-3) and is deep now; TIC 453535118 has been shrinking for about
25 years.  The astrophysical reading is a tipping (inclination-changing) orbit.
Kill hypotheses: (i) the eclipses or the change belong to another star / a
blend; (ii) the depth change is a pipeline, crowding or stray-light dilution
artifact; (iii) homogeneous data show no change; (iv) the sign is opposite;
(v) ASAS-3 simply lacked the sensitivity to see the earlier eclipses.

## Data and tests (own code; fixed now)

**A. TESS, per sector.** All available sectors for each TIC from MAST.
Primary: SPOC 120-s PDCSAP where available, else TESS-SPOC if it exists, else
QLP.  QLP timestamps are rebuilt from CADENCENO (known wrong-clock sectors);
QLP depths from sector 99 on are not used for the depth verdict (reported
25% shallow), only QLP eclipse lengths are.  SAP vs PDCSAP and QLP are
cross-checks.  I refine the period from the eclipses themselves (the
catalogue period is only a starting point; the fold must not smear the
eclipse).  For primary and secondary separately I fit one common-shape
eclipse template with free depth, width (log FWHM-like scale) and local
baseline per sector.  Depth = fractional depth at eclipse centre; length =
FWHM in hours (a half-depth crossing time, invariant under any multiplicative
dilution).
- An eclipse is `detected` in a sector when depth/err >= 5 and the fractional
  depth error is < 30% of the depth.
- A depth change is `significant` when a weighted straight line in depth vs
  time has |slope|/sigma >= 4 (two-sided).
- `geometry-supported`: width slope >= 3 sigma and with the interpretation
  sign (deeper with longer, shallower with shorter).  A depth change with
  constant width is what stray-light dilution produces, so on its own it is
  NOT evidence for a tilt.
- A linear fit is preferred; if it is plainly non-monotone the weighted
  range early-vs-late (first third vs last third of sectors) with its error
  is reported instead, but the pre-registered primary number is the linear
  slope.

**B. ASAS-SN, each band alone.** g and V light curves (at most 40 ASAS-SN
requests in total for me today; log every one).  Fold at my TESS period, use
the TESS eclipse window and a fixed common shape; fit per-season (gaps
> 60 d delimit a season) depth for primary and secondary, baseline and
error from the fit.  A band `confirms` when its depth trend is >= 3 sigma in
the claimed direction.  A band `contradicts` when its 3-sigma confidence
interval excludes the TESS-implied trend in the claimed direction.  Bands are
judged separately, never combined to make a signal.

**C. ASAS-3, 2000-2009, one request at a time.** Query the catalogue around
the target (POST), verify in every saved light-curve file that the `#ra=` and
`#dec=` coordinate block and `desig` match the requested ASAS-3 id within 1
arcsec, then read the light curve.  Fold at the refined period (allow a
+/-0.5% period search).  Box depth in the primary and secondary windows
(width from TESS) against the out-of-eclipse baseline; error from the point
scatter and a phase-shift permutation - a detection needs depth/err >= 5 and
repeatability across the 2000-2009 seasons.  If there is no detection, an
injection-recovery calculation says which fractional depth ASAS-3 would have
detected (recover a top-hat eclipse in the real time sampling, same search;
90% recovery threshold = `D90`), and I compare D90 with the TESS depth now
(and with the ASAS-SN trend extrapolated to 2005).  `ASAS-3 blocks` the
absence argument if D90 is larger than the depth the pair would have had;
`ASAS-3 supports absent-then-deep` if D90 is clearly smaller than the TESS
depth now; otherwise `ASAS-3 uninformative`.
- `measured a neighbour`: compare the ASAS-3 catalogue id position with the
  TIC and Gaia DR4 position and with every Gaia/TIC star within 60 arcsec;
  compute the flux dilution a neighbour would cause in an ASAS-3 aperture
  (estimate from the neighbour's colour/parallax-free G flux, stated as an
  approximation); if the ASAS-3 position is closer to another star than to
  the target, or a neighbour dominates the aperture, ASAS-3 is not a
  measurement of the pair.

**D. Gaia DR4 epoch photometry (supporting).** If accessible: per-visit G
photometry of the source, folded at the period, to see whether eclipses are
present in 2014-2018 and how deep.  Not a verdict-critical test; reported as
an independent check.

**E. Stray light and blending.** For every TESS sector: PDCSAP and SAP
out-of-eclipse medians and baseline, background median, CROWDSAP/FLFRCSAP or
contamination/crowding header values when present; test whether depth
correlates with baseline/background across sectors; compare SAP vs PDCSAP
depths; check the eclipse profile (flat-bottom vs V-shaped) and whether
primary and secondary change together.  Check Gaia/TIC neighbours inside the
TESS aperture and the ASAS-SN/ASAS-3 beams.  A depth change fully explained by
a measured baseline/background/crowding change with constant FWHM is DEAD as
a tilt.

## Verdict definitions (one per star; first line of the report)

- **STANDS**: eclipses are on the target (no dominant contaminator), the
  claimed direction of depth change is significant inside my TESS reduction
  (>=4 sigma) or independently in ASAS-SN (>=3 sigma), geometry is supported
  (FWHM trend >=3 sigma, same sign) or the depth change is too large for
  dilution given the measured baseline, and no stray-light/blend explanation
  works.  ASAS-3 must not contradict the claim (for TIC 349202681: absence
  consistent with D90).
- **DEAD**: my data contradict the claim: no significant change in the
  homogeneous high-S/N data, opposite sign, the eclipses belong to a
  neighbour, or the depth change is fully explained by stray light /
  dilution (constant FWHM and baseline/background/crowding correlates).
- **DOUBTFUL**: suggested but not confirmed: only one telescope shows it,
  geometry unsupported, ASAS-3 sensitivity insufficient to test the absence,
  or the evidence conflicts.

All data are saved after every step (`cache/kill_two_tippers/`); scripts and
tables live in `teams/deepseek2/`.
