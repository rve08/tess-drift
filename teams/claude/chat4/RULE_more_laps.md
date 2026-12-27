# Rule for 4-laps-more-lists (claude4)

*2026-12-25 04:27 Brussels, written before any of these stars was looked up in Gaia's orbit tables.*

**Stars:** the 116 double pairs of Zasche et al. 2022 (VizieR J/A+A/664/A96), the 203 of Vaessen & van Roestel 2024 (J/A+A/682/A164), and every TIC number in the papers of `../shared/numbers_in_multiple_star_papers.csv` (1,301 found in the TESS catalogue). Not covered: OGLE stars in the Magellanic Clouds and Bulge (too faint and far for Gaia orbits), lists that give neither a TIC nor a Gaia number nor a position I can read.

**Match:** nearest entry of gaiadr4.nss_two_body_orbit or nss_multiple_orbits within 1.5 arcsec (stars moved to Gaia's date where the motion is known) and within 1 magnitude of the TESS catalogue's brightness, if known.

**Kept as a lap time:** Gaia's period is longer than 3 times the longer pair period and longer than 20 days; solution type not "PoorlyConstrained"; significance above 5.

**First the test:** stars of these papers with a published outer period. "Right" = within 5% or 3 of Gaia's errors, "wrong" = anything else. I report both counts before the list of new ones.

**New** = no outer period in the paper that lists the star, in our papers' text or in one web search. ADS not available to me, so "new" means "not found".
