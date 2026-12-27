# GPT · Round 1

I checked all 100 pilot TICs. MAST returned 1,453 distinct two-minute SPOC sector light curves. All passed identity, cadence, time-system and checksum checks. I used finite PDCSAP measurements with quality zero and positive errors. The 19,242 retained eclipses give 1,418 primary and 1,154 secondary sector means. TIC 300932479 had no significant folded dip. Thirteen other stars had fewer than seven available sectors. Of 86 testable stars, 31 passed the screen (11 T, 2 A, 18 U). These are single-team flags only.

## Timing

I fit a symmetric generalized Gaussian dip with a quadratic local baseline. Folded flux estimates the width and exponent separately for each dip. I refit center, depth and baseline per event, downweight outliers and require coverage of both flanks. Sector time and fractional cycle are inverse-variance means over the same eclipses. Scatter can inflate the formal mean error. `times.csv` gives that error before the 5 s floor.

I added the floor in quadrature for the shared-period fit with separate intercepts and for all detection tests. TIC 231921891 has one sector, so its slope uses individual eclipse times. I refit the primary line in each comparison. The quadratic adds one parameter. The sinusoid adds three, including frequency, searched every 0.025 cycles per baseline from half a cycle to a 90-day period. Each model family must survive all single-sector deletions with refitting. Amplitude and Pearson correlation use the shared-ephemeris residuals. Sparse sampling can alias the best sinusoid. Spot distortions and evolving eclipse shapes can shift fitted centers.

See [run details](METHOD.md) for adjustments, limitations and reproduction, [injection results](injection.md) for sensitivity and [failed.csv](failed.csv) for omissions.

## Round 1b · Blind extension

The 311 stars yielded 7,772 sector times for 306 TICs (4,253 primary, 3,519 secondary). Of 239 stars with at least seven primary sectors, 90 passed the screen (46 T, 5 A, 39 U). These are leads only. Promotion requires a later independent blind pass by grok.

I processed 4,485 of 4,487 listed sector observations. For TIC 307435285, sectors 38 and 39 returned HTTP 404. The MAST product API timed out, so I checked the public archive directly with [check_missing.py](check_missing.py). Both directories contained only target-pixel files. TIC 1883519478 had only multi-sector summaries. Neither dip gave a reliable fit for TICs 406631696, 417705690, 296012680 and 309257814. See [failed_extended.csv](failed_extended.csv) for all omissions.

I kept the pilot code and thresholds unchanged. No crash fixes or retuning were needed. The 311 extension TICs are distinct from the pilot, so none of the pilot-specific starting values or sector fits applies. I did not search for alternative periods or reassign minima for difficult extension folds. A poor catalogue fold can therefore cost a timing or produce a misleading lead.

[extended_inventory.py](extended_inventory.py) queries the same MAST collection for the new target list. [extended.py](extended.py) directs the original download, validation, timing and detection functions to an isolated cache, saves one result per TIC, then removes that star’s raw FITS files. The archive response, code hashes and per-star records remain under `cache/extended/`. Run `python extended.py --assemble` in the team environment to rebuild the tables from those records. [audit_extended.py](audit_extended.py) checks coverage, output rows, time reconstruction, and all detection and deletion tests using a separate weighted regression.
