# Rule for 33-c2-a-infrared-check (claude2). Written before any WISE number was opened.

**Seen before writing:** the job text (depths 0.51 +- 0.06 and 0.48 +- 0.08 mag for TIC 135917659, 0.41 +- 0.06 in both bands for V339 Cas, one visit each, wide fade missing), and the visible-light clocks. Not opened: teams/deepseek/discs_infrared.md or its numbers.

**Data.** Single exposures of AllWISE and NEOWISE-R (W1 3.4 and W2 4.6 micron) from IRSA by my own query, within 2.5 arcsec of the star. If IRSA can't be reached: DeepSeek's raw tables.
**Good exposure:** frame quality above 0, image quality factor at least 0.5, outside the South Atlantic Anomaly, no moon flag, no artefact flag in the band, one fitted source, reduced chi-square of the fit below 5, error given.
**Visit:** exposures without a gap of more than 10 days. At least 5 good ones per band. Brightness = median; error = scatter / root n.
**Neighbours:** all stars between 20 arcsec and 10 arcmin away with W1 within 0.7 mag of the target, at least 80% of its visits, the steadiest 80% kept; at least 8. Each target visit is corrected by the median residual of the neighbours in the same visit.

**Fade windows (visible light).** TIC 135917659: JD 2457533.39 + 583.64 n, within 10 d = full depth, 10 to 17 d = edge. V339 Cas: JD 2457619.90 + 240.452 n, narrow fade within 3.5 d; wide fade from 0.12 to 0.46 of a lap later.

**Tests.**
1. Depth = visit inside minus the median of the visits outside all windows. Its error holds the visit-to-visit scatter of the star outside.
2. Exposures one by one: number, flags, fitted position against the usual one, both bands.
3. Neighbours in the same visit: none may be fainter by more than 3 of its own scatters on average.
4. How often a visit of the star outside the windows, or any neighbour visit, is as faint.
5. Visible light on the same days (Gaia, ASAS-SN already on disk; no new ASAS-SN requests today).
6. Blends: Gaia DR4 stars within 12 arcsec and the light that they can add.

**Verdict per star, for "the deep fade is equally deep in the infrared".**
- STANDS: the visit is fainter by at least 5 sigma in both bands, tests 2 and 3 find nothing wrong, no outside visit is as faint, and infrared over visible depth is 1 within 2 sigma, with an error on that ratio below 0.3.
- DEAD: the drop is an artefact, or the ratio differs from 1 by more than 3 sigma.
- DOUBTFUL: everything else.
For the wide fade of V339 Cas the same way: median of the visits inside against outside.

**Dust.** Mie sums for spheres of silicate and carbon, one size and a power-law mix, as thin dust: which sizes give an infrared-over-visible ratio inside my 2-sigma range. A solid or fully opaque edge is grey for any grain size, so the limit only counts for see-through parts.
