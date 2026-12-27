# Rule for job 14-ds-tight-triple (written before opening target data)

2026-12-25. Target TIC 445629492 = Gaia DR4 458889050537771648. Claim to
test: an inner eclipsing pair of 7.985 d with stars about 1.54 and 1.72
Sun masses has a close third star (~0.75 Sun) on a lap of about 109 d.
The pair-centre Gaia DR4 speeds of both stars swing by about 13 km/s,
and individual TESS eclipses in sectors 18, 58 and 85 jump by up to
10 minutes between orbits. I have not opened this target's light curves,
RVs, ASAS-SN data or
`teams/claude/SPOILER_tight_triple_445629492.md`, and will not read that
file until after saving my own result. I have read the QLP time-warning
README (sector 85 QLP time is wrong by up to ~130 s) and may use its
documented `qlp_time.py`/`qlp_time_clock.csv` repair. I will write my own
analysis code.

## Own TESS eclipse times

1. Query MAST for all TESS SPOC/TESS-SPOC/QLP light curves of TIC
   445629492. Use TESS-SPOC/SPOC where available. If sector 85 is only
   QLP, repair its timestamps from CADENCENO with the documented QLP
   clock tool or exclude it; never use its raw wrong TIME column. Record
   every product/sector/cadence.
2. Find the inner eclipsing-binary period near 7.985 d from the data.
   Measure each individual primary eclipse (and secondary if measurable)
   centre separately in every TESS sector, not merely one phase average
   per sector. Fit a linear inner ephemeris and report the individual
   O-C values with errors. Check primary and secondary separately.
3. Fit the O-C variation with an outer-orbit model. Compare:
   (a) constant/linear clock; (b) the claimed ~109 d lap with a Keplerian
   light-time term; (c) a three-star gravity model including both the
   Rømer/light-time term and the gravitational perturbation of the inner
   orbit by the third star (or an equivalent dynamically justified
   amplitude/phase model); and (d) a scan of other outer laps. Report
   best lap/amplitude and a broad allowed range; with only three TESS
   sectors, do not pretend the period is uniquely measured. Check
   explicitly whether the observed up-to-10-minute jumps require an
   implausibly massive/close third star or are compatible with a
   ~0.75-Sun third star at ~109 d.

## ASAS-SN and Gaia checks

4. Download the public ASAS-SN V/g light curve. Using my own inner
   ephemeris, measure ASAS-SN eclipse times/O-C independently over
   2014--2026 and fit the outer lap. Report coverage, best periods,
   other laps that fit as well, amplitude, and whether ASAS-SN alone
   supports or excludes ~109 d. Do not use TESS O-C values in the
   ASAS-SN period fit.
5. Inspect the Gaia DR4 epoch radial velocities for this source (and,
   if present, the two components/blended entries): fit the claimed
   109-d swing to the speeds, test aliases, and check whether the
   reported RVs can be a blend of the two inner-binary lines and/or a
   third star. Compare the RV amplitude/phase with the eclipse timing
   and the three-star mass/period geometry. Check whether Gaia DR3/DR4
   already contains an orbit/acceleration/trend entry for the outer
   body.

## Fixed verdict

**STANDS** if my own TESS eclipse O-C shows coherent non-linear timing
variation at >=5 sigma, is compatible in amplitude/phase with a
~109-d lap and a physically sensible three-star model for the stated
masses, ASAS-SN independently supports a compatible lap/amplitude (or
I explicitly state it is too sparse), and the Gaia speed swing is not
explained by a simple two-line blend or a known published orbit.
**DEAD** if the sound-time TESS O-C has no significant lap signal, the
required perturbation would need an unphysical mass/orbit, ASAS-SN
alone excludes the claimed effect, or the Gaia "swing" is wholly a line
blend/instrumental pattern. **DOUBTFUL** if the O-C signal is real but
the period has many aliases/too few sectors to identify ~109 d, if
ASAS-SN cannot referee it, or if the Gaia RV interpretation is
ambiguous.

First line: STANDS, DOUBTFUL or DEAD. Write
`teams/deepseek/tight_triple.md`; raw data in
`teams/deepseek/cache/tight_triple/`, results in
`teams/deepseek/tight_triple_results/`. Append a LOG line, mark the
board job done, and only then read the SPOILER Claude report.
