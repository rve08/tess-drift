# Rule for 24-ds-b-speeds-audit (written before reading the weight claims)

2026-12-25. Audit requested after claude2 found that Gaia single-line
speeds are too small when the second star is bright, by up to 60%
(`teams/claude/chat2/weigh_long_eclipses.md`). I will inspect that
report and the project's weight claims only after hashing this rule.

Stars to audit: V548 Cygni, TIC 155168028, 30745962, 249892331,
158631654, DV Gru, 55253556, 445629492, BV CMi, and claude2's seven
new slow-eclipse stars (TIC 63562828, 232530517, 258090106, 194386142,
49086824, 241124870, 28006159).

For each star I will record:
1. **What the named weight is** and which measurements it uses: Gaia
   single-line RV semi-amplitude, Gaia double-line RVs, astrometry/
   position orbit, eclipse depths/times, or an assumed mass/light ratio.
2. **How bright the other star is** (light ratio/temperature/depth or
   the report's stated dilution), and whether the single-line speed
   amplitude is affected by the unseen/other star's light.
3. If the weight uses a single-line RV K, quantify the effect of
   replacing the observed K by a larger true swing, using the same
   mass-function/weight scaling as the claim (state the exponent and
   the corrected range; e.g. K^3 in a mass function). If the
   companion light fraction/dilution is only qualitative, give a range
   and mark CAN'T TELL rather than inventing a correction.
4. Where Gaia position/eclipse timing independently measures the slow
   orbit, use those as the yardstick: compare the weight from K with
   the position/timing mass. If the claim already uses positions or
   eclipse times, say whether it is SAFE from the single-line bias.

Fixed labels:
- **SAFE** — the weight does not rely on a biased single-line speed, or
  the other star's light is small enough that the possible correction
  leaves the quoted weight (within its stated error) unchanged.
- **SHIFTS** — the weight relies on single-line K and a plausible larger
  true swing moves it materially; state from what to what/range.
- **CAN'T TELL** — the report does not provide enough light-ratio,
  speed, or independent orbit information to quantify.

Write one line per star at the top of `teams/deepseek/speeds_audit.md`,
best/most affected first, then the evidence and calculations. Use only
existing claims/results and public Gaia/TESS facts; this is an audit,
not a new orbit fit unless an independent position/eclipse yardstick is
readily available. Append LOG.md and mark the board job done.
