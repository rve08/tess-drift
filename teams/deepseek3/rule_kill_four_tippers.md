# 51-ds3-b kill four tippers: RULE FROZEN BEFORE DATA

deepseek3, 2026-12-26 12:05 UTC. Written before opening any light curve, Gaia
row, ASAS-3 file or `teams/claude/chat2/depth_25_years.md` for
TIC 311730600 (claimed P ~1.75 d), TIC 343482122 (~1.10 d), TIC 386212252
(~3.28 d; 25 arcsec neighbour of magnitude 12.1) and TIC 115396972
(~19.81 d).  The only input read was the board job text and the examples of
method, `teams/gpt/kill_450662599.md` and
`teams/deepseek2/kill_two_tippers.md`.  I will not open the claude2 report
until the verdict section and the numbers behind it are written.

## What is being tested

Claude2 says these four pairs are tipping over (changing eclipse lengths and/or
depths).  I test with my own reductions whether a real, internally coherent
change in the eclipses is present.  "STANDS" means an own measurement supports a
real change; "DEAD" means the claimed change is not present and my precision
excludes it; "DOUBTFUL" means the data cannot decide or the signal is marginal.

## Data and cuts

- MAST TESS products for the four TIC ids (SPOC, TESS-SPOC, QLP; no TARS).
  One light curve per sector: shortest available cadence, preference
  SPOC > TESS-SPOC > QLP.  SPOC/TESS-SPOC use PDCSAP_FLUX and quality==0; QLP
  uses DET_FLUX if present, else KSPSAP_FLUX, else SAP_FLUX, with the standard
  quality mask.  QLP sectors in the known bad-time list use my
  `qlp_time.true_time` CADENCENO repair (`teams/deepseek3/qlp_clock/`).
- A light curve is usable for eclipse fitting if it has >=200 good points and
  covers at least one eclipse.  I do not veto a sector because of a stray-light
  background alone; lengths are dilution-invariant.  The out-of-eclipse
  baseline is a low-order polynomial per sector.
- **QLP depths from sector 99 on are not used** (quick-look depths are known to
  be too shallow).  QLP *lengths* from those sectors remain usable, and
  TESS-SPOC/SPOC PDCSAP depths are usable at any sector.
- One telescope/pipeline at a time for every depth trend.  A depth comparison
  between TESS and ASAS/ASAS-SN/Gaia is never a verdict input.  ASAS-3, if used,
  is queried one request at a time with the documented HTTP spacing, and every
  block's `#ra=`/`#dec=` is checked against the TIC position; no neighbour is
  substituted for the target.

## Eclipse measurements per sector (my own model)

- The period is refined first from the TESS eclipse centres; the working
  period comes from the strongest periodic eclipse signal in the TESS data,
  not from any claude2 number other than the approximate period in the job text.
- In every usable sector I fit primary and secondary eclipses simultaneously:
  a low-order polynomial baseline plus two generalized-Gaussian eclipses
  `A * exp(-|(t-t0)/h|^p)`, exposure-averaged with a 7-node Gauss-Legendre
  integral over the exposure time.  Fitted per sector: centres, depths A, half
  widths h, widths exponent p (bounded 1.2--6), and baseline.  The primary
  FWHM is `2 h (ln 2)^(1/p)` and likewise for the secondary.  A profile is kept
  only if both eclipses are covered and fitted with finite errors.
- The **length test is first and decisive against dilution**: it is the
  half-depth width (FWHM) of each eclipse, in minutes/hours.  A multiplicative
  flux dilution cannot change it.  Trends are weighted straight-line fits of
  per-sector FWHM against time, using the larger of the fit error and the
  sector-to-sector scatter.  A length change is called present if a slope is
  >3 sigma and not driven by one sector (drop-one-sector leaves >3 sigma and
  the same sign), in either eclipse; if only one eclipse changes it is still
  recorded but is weaker.
- The **depth test is second**: only within one homogeneous TESS data set
  (TESS-SPOC/SPOC PDCSAP; or QLP SAP for sectors <99), weighted straight-line
  slope of primary and secondary flux depths against time, same >3 sigma and
  drop-one rule.  A depth change is not called a real tipping if the
  simultaneous length change is absent or opposite in sign; that is the
  dilution/background warning sign.
- Also recorded, not used as verdict: per-sector out-of-eclipse baseline
  change, sky background median/p95, cadence and provenance, rebinning a
  200-s sector to 600/1800/6000 s and refitting as a cadence check, and drop-one
  sector fits.

## Verdict rule (fixed now)

For each TIC, in order:

1. If there is no usable TESS time coverage or fewer than 3 sectors with both
   eclipses well fitted: **DOUBTFUL** (not tested).
2. **STANDS** if the primary or secondary FWHM shows the >3-sigma,
   drop-one-robust change (length has priority), or if the depth within one
   homogeneous TESS pipeline shows a >3-sigma drop-one-robust change AND the
   corresponding FWHM change is present in the same sense (real geometry
   change, not dilution).  The exact claude2 numbers are not a threshold.
3. **DEAD** if the same-telescope data are precise enough to exclude a change
   at 3 sigma in both length and depth (or show a significantly opposite-sign
   depth change with no length change), with at least four usable sectors and
   the drop-one check.
4. Otherwise **DOUBTFUL**.

The headline is one line per TIC at the top of the report, saved before
opening `teams/claude/chat2/depth_25_years.md`.  After that only, I append a
clearly marked comparison and do not change the saved verdicts.  All writes
are under `teams/deepseek3/`; the only shared edit is an appended `LOG.md`
line.
