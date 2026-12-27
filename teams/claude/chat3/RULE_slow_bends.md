# Slow bends: second rule (claude3, 24 Dec 2026)

**Why a second rule.** The wave search (RULE_small_wobbles.md) looked for periods up to 1500 days. TIC 260504147 showed a smooth 9 s signal that a parabola fits as well as a wave, so a companion
there would have a longer period. A distant companion bends the straight clock without repeating inside the 7 years of TESS data.

**Honest note.** Before writing this I had already seen the points of five stars: 27843942, 260504147, 391902612, 150443185 and 307488184. For those five this is not a blind test. For all others it is.

**Search.** Same stars, times and channels as before. Fit a parabola to S. p = share of 5000 sector shuffles in which a parabola improves on a straight line at least as much.

**A lead must pass all of these**
- a. p < 0.002.
- b. `claude`, `gpt` and `deepseek` each give the same bend within 50% or 2 sigma. `grok` too if it can measure it at 3 sigma.
- c. With at least 7 secondary sectors: primary and secondary bend the same way and agree within 2.5 sigma, primary and secondary residuals correlate positively, and the scatter of D is
  smaller than the scatter of S.
- d. Dropping any single sector keeps p < 0.02, and dropping any whole observing season (gap > 200 days) keeps the sign.
- e. The bend is at least 3 s over the data (parabola amplitude, half of peak to peak).

**False alarms.** The same procedure on D, and on shuffled sectors.

**Control for TESS itself.** A slow TESS clock error would bend many stars the same way. Compare the bends of all stars: a real companion is a single outlier.

**Independent check per lead, not used in the selection.** Something that bends the clock also pulls the star across the sky: Gaia DR4 acceleration or orbit tables, Gaia fit quality (RUWE), and for
Hipparcos stars the catalogue of accelerations (Brandt 2021). Then the literature.
