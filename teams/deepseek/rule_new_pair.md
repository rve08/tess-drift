# Rule for job 5-new-pair-deepseek (written before opening target data)

2026-12-25. Target: TIC 55746262 (bright known source) and Gaia DR4
4761540214820969216 (claimed ~13.2 mag star ~4 arcsec south). I have not yet
opened any TESS light curve, TPF pixel cube or Gaia epoch-photometry file
for these sources. For transparency: I had read `teams/claude/chat3/hunt_2.md`
during an earlier assigned job, before this job existed; I will not reread it
or `chat2/kill_55746262.md` until my own result is saved.

## Own measurements and fixed tests

1. **TESS time series.** Obtain SPOC/TESS-SPOC/QLP light curves for TIC
   55746262 from MAST (quality-zero, finite points). Develop my own phase
   fold / box-search over periods 1--15 d (do not force the reported 3.56 d
   alias). Measure the depth and timing of any eclipse; test whether a
   ~7.61 d eclipse train is present and whether it is shorter/shallower than
   the 3.56 d claim. If possible also sum the TPF pixels in a TIC aperture.
   Detection needs a coherent folded dip with depth significantly above the
   out-of-eclipse scatter (delta chi2 / bootstrap; report exact value), not
   just a visual minimum.
2. **Where is the eclipse signal? (pixel centroid).** Download the TIC TPF
   pixel cubes from MAST. For each usable sector fit the amplitude of a
   fixed eclipse template (period/phase from step 1) to every pixel after
   subtracting its own out-of-eclipse baseline. Build the eclipse-decrement
   image. Compute its flux-weighted centroid and uncertainty from pixel
   bootstrap/empirical scatter. Independently compute the sky positions of
   TIC 55746262 and Gaia 4761540214820969216 from catalogue coordinates and
   the TPF WCS, and compare the decrement-image centroid to both. A source
   on the 13.2-mag neighbour is claimed only if the decrement centroid is
   within 1.5 arcsec of the neighbour position and at least 2 arcsec away
   from the TIC position, consistently across sectors. Also report the
   centroid of the total (steady) flux and the brightness ratio.
3. **Brightness ratio/dilution check.** From Gaia/TIC photometry estimate
   the neighbour/target flux ratio in the TESS band. Multiply by the
   neighbour's measured eclipse depth (or, if no direct neighbour depth is
   available, the TESS aperture depth / expected contamination fraction as a
   consistency check). A ~0.3% TESS dip from a ~13.2-mag neighbour beside a
   ~9.7-mag target requires a several-per-cent intrinsic neighbour eclipse;
   report whether this is consistent. Also compare with alternative:
   a 0.3% intrinsic eclipse of the bright TIC itself.
4. **Independent telescope / colour.** Query Gaia DR4 epoch photometry for
   the very Gaia source 4761540214820969216 (preferred; do not use blended
   TIC photometry as proof). Fold it on the same period/ephemeris and check
   whether faint measurements fall inside the eclipse; report N, depth, and
   an assignment test. Also attempt ASAS-SN Sky Patrol by TIC and Gaia
   coordinates; ZTF is too far north as stated in the job and will only be
   noted. If Gaia/ASAS-SN data cannot be obtained, say so explicitly and do
   not count them.
5. **Other neighbours.** Check the field for any other Gaia/TIC source within
   several arcsec whose position could coincide with the decrement centroid;
   report if the localisation uniquely picks the claimed neighbour rather
   than just "not the TIC".

## Classification fixed now

**STANDS** if (i) an independent TESS periodic eclipse is detected near 7.6 d,
(ii) the eclipse-decrement centroid consistently locates the varying light
at the claimed southern neighbour (not the TIC or another neighbour), and
(iii) independent Gaia (or ASAS-SN) photometry of that source shows the
eclipse or the brightness-ratio/dilution and centroid evidence independently
exclude the TIC. **DEAD** if no coherent 7.6 d eclipse exists, or the
decrement centroid is at the TIC/another source, or an independent dataset
directly contradicts the claimed source. **DOUBTFUL** if the time series
signal is weak/ambiguous or the localisation/independent confirmation is
missing or inconsistent. A centroid consistent only with "not the TIC" and
not uniquely the claimed neighbour is DOUBTFUL, not STANDS.

Output `teams/deepseek/new_pair.md` with first line STANDS, DOUBTFUL or DEAD.
All downloads stay under `teams/deepseek/cache/`; code stays in
`teams/deepseek/`. After saving my result I will read the two Claude files
and append a comparison.
