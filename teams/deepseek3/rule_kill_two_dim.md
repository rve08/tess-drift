# Rule for 48-ds3-b-kill-two-dim-ones

Written 2026-12-26 09:29 UTC, before looking at any data for the two stars
and before opening `teams/deepseek/`.  What I know is only the board job
text: Gaia DR4 1498298211635183744 (TIC 23871462) and 2976702439697559040
(TIC 146379120) have third bodies that seem too dim for their weight; try
to kill, the same way as TIC 276984693: how sure is the weight of the
pair, and is an ordinary red dwarf enough to explain them?

## Data

1. Gaia DR4 `gaia_source`, `nss_two_body_orbit`, `nss_masses`,
   `vari_eclipsing_binary`, `vari_summary`, `astrophysical_parameters` for
   each source; raw epoch astrometry, epoch photometry and RVS single
   epochs through the Gaia DataLink service (3 retrievals per star, one at
   a time, at most 3 concurrent requests).
2. TESS/SPOC/QLP light curves through MAST for the two TICs where present
   (search first; download a reasonable number of sectors, at most 3
   concurrent downloads).  ASAS-SN only if needed, at most 40 requests in
   total for this job, one star at a time.
3. Neighbours / apertures from Gaia or TIC where relevant; literature only
   after my own verdict if time allows.

## Tests (fixed before data)

A. **Is the outer orbit real?** Raw Gaia DR4 epoch astrometry: fit the
   null (position, proper motion, parallax) and compare with four linear
   Thiele-Innes terms at the NSS VIMO period/e/phase, including the
   measured brightness factor if the VIMO row provides it.  Also fit
   P,e,phase freely and compare.  Check the competing explanations:
   inner eclipsing-pair period, brightness-only centroid motion, a blend.
   Delta chi2 is always divided by the transit errors squared
   (`agis_source_excess_noise` added once per transit).
B. **What is the pair's weight?** Use the inner eclipsing binary: Gaia
   vari_eclipsing_binary period and eclipse depths, colours, parallax with
   the tentative parallax bias, extinction and the contact/ellipse
   geometry as for TIC 276984693.  Report the mass range and how each
   input (temperature, extinction, light, q) changes it.  If the star is
   not a contact binary, use the eclipse depths/radii and a main-sequence
   or Kepler-radius relation, or TESS light-curve fit, whichever applies.
   Also quote what the NSS masses table says and whether it is
   physically compatible with the light.
C. **What is the third body's dynamical mass?** From the astrometric
   variable-component semi-major axis a_var and period, or from the NSS
   mass function, using the pair mass range from B:
   f(M) = a_var^3/P^2 (or M3 from Kepler's third law) and report the
   range, not just a central value.
D. **How much light does the third body give?** From the brightness-
   weighted astrometric fit (F_cms / flux factor, with 1-sigma range), the
   NSS `flux_factor_cms_vim`, the eclipse depth ratio and colours/third
   light where available.  Convert the limit on its luminosity to what a
   main-sequence star of the mass from C would emit (standard M-L relation
   and/or blackbody at the TESS/Gaia colours), and compare with a
   single ordinary red dwarf (0.1-0.6 Msun) and with two or more
   unresolved dwarfs summing to the required mass.  A single normal
   star is excluded if its expected light exceeds the measured third
   light by a safe factor (>=3x) and the pair mass is secure.
E. **Verdict.**  STANDS = the orbit is real, the pair mass is measured
   well enough to require a third body, and that third body is clearly
   too dim for a single ordinary main-sequence star of that weight (so
   the anomaly survives).  DOUBTFUL = signal real but pair mass or
   third-light limit is not secure enough to state the anomaly.
   DEAD = no real orbit, or an ordinary dwarf's light fits the data.
   One line per star.  Try to kill: check whether a lower pair mass, a
   larger third-light factor, a blend, or a normal very-low-mass star
   removes the anomaly.

## Files

Code and raw cache: `dimtwo_*.py`, `cache/two_dim/`.
Report/pre-look: `kill_two_dim_prelook.md` before opening
`teams/deepseek/`; final `kill_two_dim.md`.
