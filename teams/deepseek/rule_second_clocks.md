# Rule for job 8-clocks-deepseek (written before opening either target's data)

2026-12-25. Targets: BD+70 1123 = TIC 255921197 and HD 136709 =
TIC 202490797. I have read only the method in
`teams/claude/second_clock.md`. I will not open
`teams/claude/chat3/second_clock_wide.md`,
`teams/claude/chat5/kill_second_clocks.md`, or other teams' target-specific
results until my own result has been saved.

## Quantities measured independently from TESS

1. **Eclipse clock.** Obtain the available TESS SPOC/TESS-SPOC/QLP light
   curves from MAST and use quality-zero data. Find the eclipse period and
   phase from the data (fold/BLS), mask the eclipses, and measure the
   primary (and, where present, secondary) eclipse centre in every sector
   by a local model (or a per-sector phase-shift fit to a common folded
   profile). Fit a linear eclipse ephemeris over the TESS sectors. The
   eclipse delay in seconds is the sector's observed minus linear-
   ephemeris time. Report each sector's delay and error; use the weighted
   mean of primary and secondary centres only if both are measured well.
2. **Pulsation clock.** Work only on light outside eclipses. Remove the
   slow/orbital baseline with an adequate smooth or Fourier model, then
   find the dominant coherent pulsation frequency in a blind periodogram
   of all sectors. Refit a sinusoid (or several significant nearby modes
   if they interfere) to each sector with amplitude and phase free and
   frequency tied to a single global linear phase ephemeris. Convert a
   residual phase to time by P_pulse/(2*pi); unwrap integer pulsation
   cycles by continuity/global frequency. The pulsation delay in seconds
   is the sector's observed minus linear-ephemeris pulse phase, converted
   to time. Do this both for the dominant mode and, if its power is
   adequate, for a second independent mode as a consistency check.
3. **Ratio.** With the same sign convention (positive = later than the
   linear clock), fit pulse_delay = r * eclipse_delay over the sectors.
   r<0 means opposite motions (the pulsating star is the hidden third
   star); r~1 means it is a member of the eclipsing pair; r~0 means
   nothing is pulling it. I will also report the per-sector ratios and
   their scatter, and an honest range from the sector covariance,
   bootstrap/resampling of events/cadences, and the dispersion of a
   second pulsation mode when available. Report the eclipse-amplitude and
   pulsation-amplitude-by-sector diagnostics, not just one ratio.
4. **Does the pulsation fade in eclipse?** Fit the dominant sinusoid with
   its amplitude free separately to out-of-eclipse and in-eclipse points
   (after subtracting the local eclipse/baseline model). Report the raw
   pulsation-amplitude ratio A_in/A_out with uncertainty, both in flux
   units and relative to the local total light. A surviving pulsation
   (ratio near 1 in flux) supports a third star; a large fade would point
   to a member of the pair.
5. **Controls.** (a) Shuffle the eclipse delays among TESS sectors (at
   least 300 permutations) and repeat the pulse/eclipse ratio fit; report
   how often a ratio as negative as the measured one occurs by chance.
   (b) Plant a steady sinusoid into the real out-of-eclipse light (at the
   measured pulse frequency and with the measured per-sector noise/time
   sampling) with zero sector phase drift, run the identical phase
   pipeline, and verify that it returns delays near zero and a ratio
   near zero (and not a spurious negative result). Report the outcome.

## Fixed classification

**STANDS** for a target only if its fitted pulse/eclipse ratio is negative
at >=3 sigma, the pulsation-amplitude-in-eclipse test is consistent with
the pulsating star not disappearing with the eclipsed star (flux amplitude
ratio not strongly below 1), and both controls behave (the observed
negative ratio is an extreme tail of the shuffled-delay distribution and
a planted steady clock returns ratio ~0). **DEAD** if the ratio is
significantly positive, or inconsistent with opposite motion at >=3 sigma
after a good phase measurement (in particular ratio ~1 or ~0 with
precision excluding <0), or if the pulsations vanish in eclipse as expected
for a member and the timing ratio says member. **DOUBTFUL** otherwise:
weak/no coherent pulsation, too few sectors, poor phase/amplitude
measurement, control failure, or a negative ratio that is not robust.
Report the physical interpretation separately: hidden third star (r<0),
member of the pair (r~1), or no detected pull (r~0).

Output `teams/deepseek/second_clocks.md`; code in `teams/deepseek/` and
downloads under `teams/deepseek/cache/second_clocks/`. After saving the
result I will read the two forbidden Claude reports and append a comparison.
