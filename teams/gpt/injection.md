# Recovery on real light curves

The final test included all 87 pilot stars with at least seven downloaded sectors. I ran it before the final unshifted scan. Each star received three separate sinusoidal time shifts. Amplitudes are **semi-amplitudes**. For a span D from the first to last good cadence, I added A × sin(2π(t − first) / (0.63 D) + 0.75) seconds to each timestamp. This shifts both eclipses while preserving the original measured flux, uncertainties, gaps and variability. Every trial repeats shape estimation, event timing, averaging, linear fitting and detection.

| Shift | Amplitude matched out of 87 | Flagged after shift out of 87 | New flag with amplitude match out of 56 initially unflagged |
|---|---:|---:|---:|
| 20 s | 81 | 34 | 5 (9%) |
| 60 s | 83 | 62 | 33 (59%) |
| 200 s | 84 | 79 | 49 (88%) |

**Recovery** requires a new flag under all four frozen cuts and a measured shift within 25% of the injected amplitude. I excluded the 31 already flagged controls from the new-flag denominator. One star with no usable fit counts as a miss at every amplitude. The raw newly recovered counts across all 87 attempted stars are 5, 33 and 49.

For the amplitude check I paired primary sectors, differenced shifted and original O−C values and fit the known input sine with a free line. This check needs seven pairs. It measures the timing response when the input waveform is known. The flag test independently searches the full frequency grid and quadratic family. It can select a different frequency. Twenty-second shifts often survive timing but miss the detection thresholds. This experiment samples one phase and period relative to the observing span and does not establish completeness for other drift shapes.

[trials.csv](trials.csv) lists every attempt. Initial development used the first 20 eligible stars. I fixed handling of missing fits, improved initialization and reran all 261 trials with the final code.
