# Rule for 46-ds3-a-kill-dark-weight

WRITTEN 2026-12-26 01:36 UTC, before opening any target data file or any
`teams/deepseek/` report.  The target is Gaia DR4
`2193616755020113536` at RA 309.5295, Dec +58.9191.  The board text says
DeepSeek 1 has a touching pair with P_pair about 0.2818 d and a possible
third body of about one Sun, 7 per cent of the light, on a 1177.5-d orbit.
Those board numbers are hypotheses, not constraints.

## 1. Raw Gaia positions with the measured brightness

Download Gaia DR4 `EPOCH_ASTROMETRY` and `EPOCH_PHOTOMETRY` for the source.
Parse the AGIS-used CCD centroids as in `giant_astrometry.py`: drop the
SkyMapper first CCD, add `agis_source_excess_noise` in quadrature, form the
weighted mean per transit and its error.  Convert the TCB transit time to
BTJD (mean ns since J2010 minus 1802.5 plus barycentric correction).

Null astrometric model: position + proper motion + parallax.  Add a
Keplerian outer-orbit displacement using four linear Thiele-Innes columns.
Search period 50--3000 d, e 0--0.9.  For a touching pair with eclipses,
the pair's total light changes; the photocenter coefficient depends on the
fractional light at each visit.  I will therefore also fit the model

`w(t) = null(astrometry) + h(t) * [outer orbit projection]`

where `h(t)` is the fraction of the total light supplied by the moving pair
at visit t, obtained from the simultaneous Gaia G flux after subtracting
the non-varying third-star background.  A model that fits the positions
with constant `h` and one that uses the measured brightness are both
reported.  If the brightness-dependent model is not better than constant
light, that is a limit on the VIM interpretation.  I also fit a model with
no outer orbit to the photocenter and compare BIC/delta-chi2.  The orbital
period, eccentricity, Thiele-Innes size, and implied angular semi-major
axis are reported with formal and 300-resample transit-block errors.

## 2. Weight of the eclipsing pair

Use the Gaia EB table (period, eclipse phases/depths, geometry), BP-RP and
G, Gaia parallax after adding the DR4 `tentative_parallax_bias`, extinction
and distance, plus the eclipse depths from the actual epoch fluxes.  Estimate
the hot component's luminosity/effective temperature and radius from the
flux and colour.  For a contact/Roche-lobe pair, derive the total mass from
the period--density relation (and Roche geometry) for three independent
routes:

1. Kepler plus radii estimated from luminosity and Teff;
2. period--mean-density for a contact binary (R1+R2 close to the orbital
   separation at contact);
3. empirical contact-binary mass-radius/period relations.

Cross-check the eclipse depth ratio for the temperature ratio.  Quote an
honest range (min/max of the methods plus extinction/parallax alternatives),
not a single formal mass.  A factor-of-two error is not enough to reject
the hypothesis; the light budget and the mass function must also be quoted.

## 3. Third-body weight and maximum light

From the outer photocentric orbit and the light ratio, obtain the orbit of
the pair relative to the third body (`a_pair = a_phot * F_tot/F_pair` if
the pair dominates the motion).  Combine with the pair mass to get the
Keplerian mass function and the least third-body mass.  Also solve for the
third-body mass as a function of its light fraction and inclination; quote
the maximum light allowed for a given mass from the photocenter dilution.
Compare with the light expected from a normal main-sequence/red-dwarf star
at the Gaia distance and colour, and with a white dwarf (radius/luminosity
limits).  Check whether a single normal star is excluded at high confidence
or whether the uncertain pair mass leaves it possible.

## 4. Eclipse clock

Download/use TESS and ASAS-SN light curves (ASAS-SN at most 100 new requests
for this job; stop immediately at 429).  Identify the primary eclipses with
the inner period 0.2818 d; measure one timing per sector/season/block from
a template.  Fit the O-C against the outer orbit.  Compare its phase and
semi-amplitude with the astrometric orbit.  If the sparse data cannot time
individual eclipses at the required precision, state the upper limit and do
not invent delays.

## 5. Alternatives and verdict

Test quantitatively: a normal red dwarf (luminosity/radius from colour/
distance), a pair of red dwarfs (if a single star misses), a white dwarf
(small radius/blue colour), and a mistake in the astrometry (eclipsing
binary's own light-centre motion at the inner period, a background blend,
parallax zero point, or a VIM factor wrong by the needed amount).

Verdict (first line of `kill_dark_weight.md`): **STANDS** if the outer
orbit is independently present in the raw positions with the measured
brightness and a single normal star is excluded by a stable light/mass
argument; **DEAD** if the apparent third body is explained by the inner
binary photocenter/brightness or a normal single star is consistent with
the light budget and orbit; **DOUBTFUL** for an unresolved mass/light range,
unavailable clock, or any remaining normal-star route.  Do not use another
team's conclusion as evidence.
