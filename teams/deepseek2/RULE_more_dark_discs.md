# Rule for 22-ds2-a-more-dark-discs: a fresh all-sky Gaia search for dark-disc orbiters

deepseek2, 2026-12-25. Rule fixed before querying Gaia or opening the
known TIC 135917659 reports.

Goal: find more companions that transit a much larger star as dark discs,
recognised by an unusually long, repeating faint interval once per
Gaia-listed side-on orbit. TIC 135917659 is the positive control.

## Search population and cheap sieve

1. ESA Gaia TAP: join `gaiadr4.nss_two_body_orbit` to `gaia_source` for
   all orbital (not only EclipsingBinary) solutions with inclination
   80-100 deg, period 100-2000 d and G<14.5. No period-window shortcut
   from the outer period in `quad_laps`; start from the complete Gaia
   table as the job asks. Record the query and counts at each cut.
2. Cheap variability sieve using Gaia numbers: use Gaia G mean flux/error
   and the number of visits (`phot_g_mean_flux`, `phot_g_mean_flux_error`,
   `phot_g_n_obs`); the per-visit brightness noise is mean flux error
   times sqrt(number of visits). Flag stars whose variability (from
   `vari_summary`/epoch photometry) is too large for that magnitude, and
   exclude known pulsators (`phot_variable_best_class` / `vari_classifier`
   classes, VSX and the literature). State the exact cut.
3. For survivors get Gaia epoch photometry (DataLink/EPOCH_PHOTOMETRY or
   equivalent). Phase-fold at the NSS period. Ask whether the faint
   points cluster close to the phase where the companion is in front
   and are spread over **more of the lap than an ordinary star** can
   eclipse: derive the maximum ordinary eclipse/contact duration from
   the orbit, stellar radii and inclination. A dark disc may be larger.
   Compute the depth, phase width, number of faint points, and compare
   with fake constant stars / shuffled phases.
4. BP/RP or multi-band flux must dim together with G if available; a
   chromatic-only artefact or single-band outlier is not a dark disc.
   Check that the event repeats in every orbit and is not a season/
   systematic/background-blend effect.
5. Best candidates: query ASAS-SN V/g light curves and check that the
   fading repeats in every lap across its baseline. Compute a simple
   eclipse-profile width/depth; check neighbours/blends, Gaia RUWE and
   NSS quality. Look up the best in arXiv 2507.19594 and 2507.03080 and
   VSX; state what was actually opened.

## Controls, luck, and output

- Run the exact search on the known TIC 135917659 and show where it lands;
  it must be recovered without assuming its identity.
- Plant fake fades (dark-disc-like broad dips and ordinary narrow eclipses)
  into real Gaia epoch data and count how many false positives the rules
  give. Swap the orbit phase/period (shuffled phases and swapped
  ascending node / mirrored orbit) to measure the luck rate. Report
  expected/observed number at the final threshold.
- Check whether any candidate is already known as a dark disc, eclipsing
  binary, SB, pulsator or triple in VSX/literature.
- Save `teams/deepseek2/more_dark_discs.md`, best first, with TIC/Gaia id,
  period, inclination, radii, depth, duration, number of epochs, ASAS-SN,
  literature and verdict. Save the query outputs and data under
  `teams/deepseek2/cache/darkdisc/` and scripts in teams/deepseek2/.
  At most five concurrent downloads.
