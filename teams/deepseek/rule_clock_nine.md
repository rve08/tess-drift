# Rule for 25-ds-a-clock-nine (fixed before the nine light curves are fitted)

2026-12-25. Targets (from the job): TIC 63562828, 232530517, 258090106,
194386142, 49086824, 241124870, 28006159, 354158980, 39718089.

Independence: I use only the star IDs, coordinates, TESS magnitudes and
short (inner) periods from TIC/Gaia catalogues. I have not opened
claude2's or GPT's slide-search laps/weights, nor deepseek2's speeds
table, and will not do so before `teams/deepseek/clock_nine.csv` is
saved. No other team's lap guess is used.

## Light-curve timing

1. **ASAS-SN.** Query the v3 cone (r = 15 arcsec) at the TIC position,
   take the closest star, download its merged light curve. Keep
   `quality == 0`, `detected == 1`, finite positive `mag` and `mag_err`.
   Convert `bjd` to BTJD = bjd - 2457000. For each band (g, V separately;
   the bands are not mixed in the template) use relative flux
   y = 10^(-0.4 (mag - median)) - 1 and sigma_y = 0.921034 mag_err *
   10^(-0.4 (mag - median)). Bands with fewer than 100 points overall are
   not used.
2. **Short period.** P is the Gaia DR4 `vari_eclipsing_binary` period
   (1/frequency). If Gaia has no period, a period is found from the TESS
   or ASAS-SN light curve by my own periodogram and the method is stated.
   No slow lap is used in the fold.
3. **Blocks.** Fixed, non-overlapping 150-day blocks anchored at
   BTJD -365 (about 2014-01-01): block k is
   [-365 + 150k, -365 + 150(k+1)). A block is kept when it has at least
   25 quality points in total and at least 10 in one used band, and the
   fitted delay error is smaller than P x 86400 / 8. Otherwise it is not
   used (reported).
4. **Harmonic template and delay.** For each band, a Fourier series in
   phase phi = (t - t_ref)/P with K harmonics. K is chosen per band by
   BIC among K = 2..10 on the folded light curve (the same K is used for
   every block). There is one shared time delay per block (seconds), one
   constant per block and band, and one linear slope per block and band
   is NOT used (constant only). The template and delays are fitted by
   alternating: (a) template fit with the delays applied; (b) per-block
   delay fit with the template fixed. 8 iterations, started from zero
   delays. The template is then shifted in phase so that its deepest
   minimum is at phi = 0 (the primary-eclipse clock). Points with
   |residual| > 5 x max(1, 1.4826 MAD) (in units of the formal sigma,
   per band) are clipped and the fit repeated (at most 5 clips). A block's
   delay error is the least-squares formal error multiplied by
   sqrt(max(1, reduced chi^2)) of that block.
5. **TESS.** Use the 120-s TESS-SPOC (SPOC) PDCSAP light curve with
   QUALITY == 0 where it exists. If only QLP exists, use QLP down to
   200 s, QUALITY == 0, with the documented QLP clock repair for the bad
   sectors (otherwise QLP time = TIME). Fold the same P, fit the same
   harmonic template and one delay per sector, with the same iteration,
   clipping, error scaling and primary-minimum phase convention as
   ASAS-SN. Sectors with fewer than 200 quality points or a delay error
   above P x 86400 / 8 are not used. 120-s TESS-SPOC needs no QLP repair;
   any QLP sector used says which repair.
6. **O-C.** Each block/sector gives one row:
   tic, instrument, band(s), t_centre (mean BTJD of the points in that
   block/sector), delay_s, delay_err_s, n_points, n_cycles, note.
   delay_s is the time by which the primary eclipse is late relative to
   the fixed ephemeris (t_ref, P), positive = late.

## Models and tests

7. **Models on the O-C.** Weighted least squares with errors from step
   4/5. Common free linear baseline: constant + linear slope, plus one
   offset for the TESS points relative to ASAS-SN (a nuisance parameter;
   also report the fit without it). Compare:
   - straight line: baseline only;
   - parabola: baseline + c*(t-t_mid)^2;
   - stretched light-time orbit: baseline + Keplerian Roemer delay of a
     third body, with parameters P_out, e (the stretch, 0..0.85),
     time of periastron T0, and size/angle via the two linear
     coefficients of [(cos E - e), sqrt(1-e^2) sin E] (E = eccentric
     anomaly from Kepler's equation). P_out is searched from 300 to
     6000 days; the best fit and the best different alias are reported.
     A fit is trimmed to the physical range e <= 0.85; P_out at a search
     edge is flagged.
   Search: a dense grid in log P_out, e and T0 with linear least squares
   for the linear coefficients, then scipy least_squares refinement from
   the best local minima. Report chi^2 for line, parabola and orbit, the
   orbit-minus-parabola delta chi^2 (positive = orbit better), the
   parameter counts and delta BIC.
8. **500 fake series.** For each star, generate 500 fake O-C series at
   the same epochs, instrument labels and errors: y_fake = best parabola
   + Gaussian noise with the empirical residual scatter (RMS) of the
   real parabola fit (same scatter, drawn 500 times, fixed seed). Run the
   same model comparison (parabola versus stretched-orbit search, same
   search grid and refinement) on every fake. Report the fraction whose
   orbit beats the parabola by at least the observed delta chi^2, the
   distribution of their best laps/Δχ², and the fraction where Δχ² > 0.
   This tests how often the extra freedom of a stretched orbit produces
   the real improvement by chance.
9. Report every star, including failures; a star is only called "orbit
   better than parabola" if the fake-series tail is small (p < 0.01)
   and the orbit is not at a boundary. Otherwise state what it is.
