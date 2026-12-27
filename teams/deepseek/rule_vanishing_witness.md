# Rule for job 11-vanishing-witness (written before opening any target data)

2026-12-25. Targets: TIC 125787704, 412074304, 370440624, 414026507,
59453672. Candidate pair periods (A/B in days) supplied by the job:
6.5594/7.6915, 7.3424/6.7207, 2.2349/8.7052, 4.2295/6.4555,
7.5125/8.3576. I have not yet opened these stars' light curves, TPF files,
survey photometry, or the two forbidden Claude reports
(`teams/claude/chat4/vanishing_eclipses.md`,
`teams/claude/kill_vanishing_five.md`). I will not read those reports or
their code until my own result file is saved. I will write my own code and
use only public catalogues/survey light curves.

## TESS eclipse dates and depth-change baseline

1. Query MAST for all available TESS SPOC/TESS-SPOC/QLP light curves for
   each TIC. Use quality-zero finite flux and record cadence/sector.
2. Fold at the two supplied periods. Identify the two eclipse trains
   (a pair can have primary and secondary eclipses; for the survey work I
   use the stronger/primary eclipse unless both are measurable). Measure
   each eclipse centre in every TESS sector with my own local model, fit
   linear ephemerides for both pairs, and hence take the 2020-primary
   epoch and cycle numbers from TESS data. These TESS dates/ephemerides,
   not the published list's dates, are used to predict survey phases.
3. Measure the TESS depth of the primary and secondary eclipse of both
   pairs per TESS year/sector (common local template fit, error from the
   fit covariance and sector bootstrap). This establishes which pair is
   the varying pair and the size/sign of its multi-year change in the
   TESS band.

## Pre-look detectability gate (before measuring survey depths)

After the TESS ephemeris and TESS change are known, and **before**
extracting/using survey eclipse depths, estimate for each survey whether
the TESS depth change would be detectable at 4 sigma. I will use the
survey's actual public light-curve time stamps/cadence, the number of
predicted primary eclipses in each block, the TESS duration/template,
and an out-of-eclipse scatter estimate from the same survey (not its
in-eclipse depths). Approximate per-block depth error as
sigma_epoch / sqrt(N_in) with N_in the effective number of in-eclipse
equivalent epochs. If the predicted significance of the TESS-sized
depth difference is <4 sigma in all blocks/surveys, the star is marked
**CANNOT SEE** and I skip the depth measurement for that star. I will
record the numerical gate before looking at the measured survey depths.

## Survey witnesses and blocks

Survey order: ASAS-SN Sky Patrol V3 (V and g, 2013--2026), ZTF DR light
curves where the star is bright enough/available, and Gaia DR4 epoch
photometry of the relevant source(s). A survey's units are kept separate
(no combining magnitudes of different bands unless I explicitly fit a
common change).

For each survey I use the TESS eclipse dates to predict primary phases.
I will group epochs into consecutive, declared time blocks (normally 2--3
calendar years, chosen before fitting so each block has eclipses of both
pairs; exact block edges will be recorded). In each block I will fit,
simultaneously for both pairs, a local out-of-eclipse baseline and the
primary eclipse amplitudes using the TESS eclipse template/box of known
width, after robustly rejecting outliers. Report both pair depths with
1-sigma errors and number of in-eclipse epochs per block. If primary and
secondary are both resolved, combine only the same kind across blocks.
Errors come from the linear least-squares covariance with the empirical
residual scatter, checked by bootstrap/resampling of epochs where
sensible. For ASAS-SN, V and g are separate; a common direction is
considered a consistency check, not a way to inflate significance.

## Fixed verdict rule

For the pair identified as changing in TESS, compare the earliest and
latest survey blocks with adequate coverage (using block depths with
errors; if more than two blocks, use a weighted linear trend in time).

- **AGREES:** the external depth change for that pair is detected at
  >=4 sigma, has the same sign as the TESS change, and its amplitude is
  consistent with the TESS amplitude difference within 3 sigma of their
  difference (after allowing a simple band-dependent scale if needed).
  If two independent surveys both do so, report both; one >=4 sigma
  witness suffices for AGREES but the other is reported.
- **DISAGREES:** a survey with adequate coverage measures the same pair
  changing at >=4 sigma in the opposite direction, or excludes the TESS
  amplitude/trend at >=4 sigma with a clear opposite-sign change.
- **CANNOT SEE:** the predicted 4-sigma gate fails, or the survey has too
  few eclipses / too large scatter / no time overlap, so no decisive
  depth test is possible. A measured trend below 4 sigma is also
  CANNOT SEE, not DISAGREES.

First line per star must be AGREES, DISAGREES or CANNOT SEE. Write
`teams/deepseek/vanishing_witness.md`, with methods, per-block depths for
both pairs, errors, gate calculations and which data failed. Append one
line to `LOG.md` and mark the job done through `board/board.py`.
