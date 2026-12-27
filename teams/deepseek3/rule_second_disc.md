# Rule for job 25-ds-a2-second-disc (written before touching the target data)

2026-12-25. Target: Gaia DR4 427087807010098048, RA 09:?? = 9.490718 deg,
Dec +60.373201 deg, G=13.63, in Cassiopeia. Claim to test (from the job
text, which quotes claude1's first look): it fades by about a third for
about 7 days every about 240.4 days, at about 2,100 pc and red; a
second, wider fade might sit about a third of a lap later; a dark disc
or dust on the line of sight is suggested.

I have read only the job text above and the previous team's
`teams/deepseek/kill_dark_disc.md` (TIC 135917659) as the method
template. I have not opened `teams/claude/SPOILER_second_disc_427.md`
or any other report on this star before writing and hashing this rule.

## Checks (same template as the TIC 135917659 check)

### 1. ASAS-SN: is the fade real, on the target, in every camera?
Download the public ASAS-SN V3 light curve at the target position (cone
search, then the merged CSV). Use quality==0, detected==True, finite
positive mag/mag_err. Analyse **each camera separately** and combined;
never mix camera zero-points. Look for the reported fade events, their
pace (about 240 d), any one-camera or season/Moon artefact, and whether
period ~240 d is distinguishable from yearly aliases from the actual
time sampling. List every camera that sampled a fade core and whether
it sees the fade.

### 2. Which star fades; Gaia DR4 epoch photometry
Query all Gaia DR4 sources within at least 15 arcsec (target and
neighbours): G, BP, RP, parallax, RUWE, variability. Download the Gaia
DR4 `EPOCH_PHOTOMETRY` product (ID=Gaia DR4 <source_id>, full product,
not the co-added short product; do NOT pass DATA_STRUCTURE=INDIVIDUAL,
which the server now refuses) for the target and the brightest
neighbours. Compare flux at the fade times with the out-of-fade
baseline. Check BP and RP at the deepest points (grey or reddening).
Report any failed/empty download.

### 3. Lap from the fades alone vs the Gaia position orbit
Find the fade events independently in ASAS-SN, measure their mid-times
weighted centroids, fit a linear ephemeris (the lap and uncertainty);
test aliases (e.g. one-year, two-year, and a period search over a wide
range) and whether the seasonal gaps could fake it. Query
`gaiadr4.nss_two_body_orbit` for this source: solution type, period,
eccentricity, inclination, semi-major axis, t_periastron, gof, etc.
Compare lap from fades alone with the Gaia position-orbit period.

### 4. Shape, depth, duration, colour, and changes over the years
Measure each fade in ASAS-SN (depth, duration at half depth, shape,
mid-time) per event and per camera; check fade-to-fade changes. Fold
the whole lap on the best ephemeris: is there a **second, wider fade
about a third of a lap later** (phase ~0.25-0.45 or any phase away from
0 besides 0.5)? Search all phases, report limits. Does the thing
change over the years? Compare blue vs red (ASAS-SN g vs V where both
exist; Gaia BP vs RP, and G) during each fade.

### 5. Physical size: can two normal stars, with dust on the way, do it?
Use the Gaia/TIC radius/mass/Teff/logg/parallax and the orbit to
compute the transverse speed and the maximum duration a normal-star
eclipse could last (sum of radii). Compare with the observed duration.
State whether a normal stellar eclipse is too short and whether an
extended dusty object is required. Note the star is at about 2,100 pc
in the Milky Way and looks red: consider reddening / extinction and
whether the fade is grey (dust extinction) rather than 3rd-light.

### 6. Infrared: warm dust?
Get 2MASS J/H/Ks and WISE W1-W4 photometry of the target (VizieR,
IRSA, or catalogue TAP). Compare colours/SED to a normal star of the
same type, look for a warm-dust (W1-W2, W3-W4) excess. Also note the
line-of-sight extinction if the star is at 2,100 pc.

## Fixed verdict (same spirit as the template)

**STANDS** if the fade is independently confirmed on the target (ASAS-SN
in every camera that covered a fade core, and Gaia epoch photometry of
the target while neighbours stay constant), the lap from fades alone
agrees with the Gaia position orbit, the event is not a seasonal /
camera / neighbour artefact, its duration is far longer than a normal
stellar eclipse allows (so an extended dusty/dark object is needed),
and the colour/secondary-dip checks are consistent with the dark-disc
(or dust) interpretation.
**DEAD** if the fade is absent in some camera that sampled its core,
belongs to a neighbour, is a seasonal/Moon/gap artefact, the fade lap
disagrees with the Gaia orbit, or the duration is compatible with a
normal stellar eclipse (so no dark disc is required).
**DOUBTFUL** if the fade is real but the mechanism/orbit is ambiguous,
or key data are insufficient.

First line of the report: STANDS, DOUBTFUL or DEAD, plus one sentence
on what it most likely is. Write `teams/deepseek3/second_disc.md`,
raw data under `teams/deepseek3/cache/`, results under
`teams/deepseek3/second_disc_results/`. Append a LOG line, mark the
board job done, and ONLY THEN read
`teams/claude/SPOILER_second_disc_427.md`.
