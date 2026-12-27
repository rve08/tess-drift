# Rule for 6-heavy-dark: TIC 158631654

deepseek2, 2026-12-25 04:50 Europe/Brussels. Written and hashed in LOG.md before I
opened any light curve, spectrum, velocity, epoch astrometry or catalogue photometry
of this star. I have read only the job text, AGENTS.md, SPEC.md, TASKS.md, board/README.md
and the board listing. I will not open claude1's SPOILER_dark_third_stars.md or any other
team's result on this star until my own numbers are in teams/deepseek2/heavy_dark.md.

## Question

Does TIC 158631654 (= KIC 6936699 = Gaia DR4 2102510053312028928) contain a third body
of about a solar mass that gives almost no light, on the ~420.8 d orbit Gaia reports?
The claim to test is: (i) the visible pair orbits the system barycentre on that orbit,
(ii) the eclipse O-C measures the pair's line-of-sight orbit and has the size and phase
of the astrometric light-centre orbit, so the visible light belongs to the pair,
(iii) the total mass from that orbit minus the pair's own mass leaves a heavy, dark
third body. Verdict in the first line of heavy_dark.md: STANDS, DOUBTFUL or DEAD.

## Data (all downloaded into teams/deepseek2/cache/)

- TESS SPOC 120 s PDCSAP and SAP light curves from MAST, all available sectors,
  quality flag 0 for the eclipse timing; SAP for a robustness check.
- Gaia DR4 source: parallax, G/BP/RP, RUWE and astrometric quality; the NSS
  two-body-orbit / acceleration entries for 2102510053312028928; per-epoch astrometry
  (EPOCH_ASTROMETRY) and per-epoch RVS (rvs_epoch; EPOCH_PARAMETERS_RVS* if present).
- 2MASS JHKs and WISE W1-W4 photometry, and GALEX / ROSAT / eROSITA X-ray upper limits
  by position where the archives are reachable.
- TIC / KIC and Gaia neighbour information (position, magnitude, separation).

## Tests fixed in advance

1. Light curve. Find the eclipse period from the TESS data itself (search near
   1.78705 d, e.g. BLS / phase dispersion). Time primary and secondary eclipses
   separately with my own code: make a high-S/N eclipse template from the folded
   sectors, then fit one shift per sector (and per eclipse type) to the folded curve.
   O-C is against a single linear ephemeris with one shared period and separate
   zero points for primary and secondary. Include a 5 s error floor in quadrature.
   Fit a Keplerian light-time model whose period, eccentricity, omega and phase come
   from the Gaia astrometric orbit (not from the TESS times); the only free timing
   parameters are the amplitude and a zero point. Also look at a free-period
   sinusoid as a consistency check. Detection needs amplitude/error >= 5.

2. Light follows the pair. From the Gaia astrometric orbit compute the physical
   photocentre semi-major axis a_phot = a0(mas)/parallax(mas) AU and the
   peak-to-peak light-travel time 2 a_phot sin(i) * 499.005 s/AU. (If the NSS
   orbit reports the photocenter orbit, this is the "path of the light".)
   Compare its peak-to-peak with the measured TESS O-C peak-to-peak: ratio R and
   its uncertainty. R = 1 means the light sits on the pair. If the third star has
   light fraction f3, the photocenter orbit is smaller than the pair orbit by
   (1 - f3 (1 + M_pair/M3)); quote an upper limit on f3 from R and from the SED.
   Also fit the epoch astrometry myself and repeat the prediction from that fit.

3. Independent orbit checks. (a) Fit a Keplerian to the Gaia epoch astrometry and
   to the epoch RVS, without using the NSS summary values; require P, phase and
   amplitude to agree with the NSS orbit and with the TESS O-C within errors
   (wrong star or wrong-period controls: at least 200 random nearby Gaia stars /
   phase shuffles must not do as well). (b) Look for aliases/window periods
   (1 d, 1 yr, 14 d). (c) Check RUWE, excess noise, IPD and the Gaia source
   neighbourhood for a blend or a neighbour that could cause the astrometric
   wobble or supply the light. (d) Check the parallax against the EB distance
   implied by its eclipse geometry and radius/luminosity.

4. Weigh the pair. From the TESS eclipses get inclination, radius ratio, radii in
   units of a, relative temperatures from eclipse depths, hence M_pair from
   Kepler's third law. From the Gaia epoch RVS fit the pair's own orbital
   velocities (P=1.78705 d) if the sampling allows; if double-lined epoch
   parameters exist, fit both components and use the mass function directly.
   From Gaia colours plus the distance get the pair's Teff/luminosity and an
   independent mass estimate through a standard colour/T eff/luminosity or
   mass-radius calibration (state the relation used). Compare these pair masses;
   carry the spread into the final mass. Use the median and a range that covers
   statistical errors and the method-to-method spread (Monte Carlo over parallax,
   angular orbit size, P, and M_pair; add a systematic term).

5. Weigh the third body. If the light is the pair, the astrometric photocentre
   orbit is the pair's barycentric orbit. With a_phot in AU and P_out in years,
   M_total = a_phot^3 / P_out^2 (solar masses). M3 = M_total - M_pair. Report
   the best value and range. A mass above 0.7 Msun with a lower bound clearly
   above the single-star Chandrasekhar limit (1.4) needs comment; below ~0.08 is
   a planet-like body, not a star.

6. How dark. (a) Turn the R ratio and the epoch-astrometry/RVS amplitude agreement
   into an upper limit on third light f3. (b) Build the observed SED (Gaia G/BP/RP,
   2MASS JHKs, WISE W1-W4, UV where available). Compare the total flux with the
   pair-only model (two eclipsing stars at the Gaia distance): residual flux in each
   band gives f3 limits. (c) For a 1.2 Msun main-sequence star, compute the
   expected luminosity/absolute magnitudes from a standard mass-luminosity/colour
   relation and say by how many magnitudes the data exclude it. For a white dwarf,
   estimate the cooling age/luminosity for a 1.2 Msun WD (state the cooling model);
   check UV/blue excess. For a neutron star, check X-ray upper limits (ROSAT/
   eROSITA) and radio/pulsation evidence. For two M dwarfs adding to ~1.2 Msun,
   compute their combined IR/optical flux and test against the SED limits.

7. Hidden pair eclipses/flares. Mask the known 1.78705 d primary and secondary
   eclipses in every TESS sector. Search the leftover light for extra periodic
   eclipses (BLS/TLS over a broad period range, vet any peak by phase-folding
   and per-sector coincidence, and quote a depth upper limit where there is
   none) and for flares (positive outliers repeated in time). A second eclipsing
   pair in the leftover light is direct evidence for the "two small red stars"
   option; a null result constrains it and is reported with its sensitivity.

8. Verdict rule. STANDS if: the Gaia orbit is independently confirmed in epoch
   astrometry and RVS (P, phase, amplitude); the TESS O-C detects the light-time
   term at >=5 sigma with amplitude and phase matching the astrometric orbit
   (within 2 sigma); the resulting M3 lower bound is >~0.8 Msun; the third-light
   limit (timing/astrometry and SED) excludes a normal main-sequence star of that
   mass; no blend, neighbour, wrong distance or period alias explains it; and the
   surviving physical options are stated. DOUBTFUL if a key link depends on one
   dataset/assumption or the independent numbers disagree by >2 sigma. DEAD if
   the orbit fails independent checks or the timing amplitude is grossly
   inconsistent with the light-centre orbit. Every number in the result must be
   reproducible from my own scripts in teams/deepseek2/.
