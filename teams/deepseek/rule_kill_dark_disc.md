# Rule for job 20-ds-a-dark-disc (written before looking at TIC 135917659 data)

2026-12-25. Target: TIC 135917659 = Gaia DR4 5404908173836312448
(RA 150.6917, Dec -52.3028, G 13.37). Claim to test: it fades by about
a third for about 27 days every about 583.5 days; six fades since
December 2017 in ASAS-SN, one more in 2016 by Gaia/ASAS-SN; the colour
is nearly grey; a dark disc of dust around its companion, Epsilon-Aurigae
style, is the best explanation. I read only the bold summary paragraph
of `teams/claude/chat2/dark_disc_135917659.md` before this rule; I will
not open the rest of that report until my own result is saved. I will
use my own code and public ASAS-SN and Gaia data.

## Checks required before a verdict

### 1. Is the fade real, on the target, and in every ASAS-SN camera?

Download the public ASAS-SN V3 g and V light curves (all quality/
detection flags; use quality==0, detected==True, finite positive
mag/mag_err for measurements). Analyse **each camera separately** and
combined, with field/season and Moon/airmass checks where available.
Check whether the reported fades are present in every camera that
observed them, or are caused by one bad camera, a seasonal/annual gap,
Moon, or a neighbour. ASAS-SN pixels are 8 arcsec in the Milky Way:
query the Gaia DR4 source and all Gaia neighbours within at least 15
arcsec and use Gaia DR4 `EPOCH_PHOTOMETRY` (G, BP, RP) to determine
**which star actually fades**. Compare target and neighbours at the
reported fade times and in the out-of-fade baseline. Check whether the
target's Gaia epoch points show the fade with the same phase/amplitude
while neighbours stay constant. Report any failed/empty downloads.

### 2. Lap from the fades alone, and the Gaia position orbit

Find the fade events independently from the ASAS-SN data, measure their
mid-times/period (and uncertainties), and compute the lap from the
fades alone. Compare with the Gaia DR4 `nss_two_body_orbit` position
orbit for this source (query the actual table; state solution type and
parameters). Inspect whether the ASAS-SN yearly gaps/season can fake
583.5 d: do a period search and alternative-period/alias test and
compute expected number of observed events. Report both the ASAS-SN-only
lap and the Gaia orbit period/uncertainty and whether they agree.

### 3. Shape, depth, colour and length of every fade

Measure each individual fade (not only a folded average): start, end,
mid-time, duration at half depth, depth, shape/asymmetry and any bump in
the middle. Check whether depth, duration or shape changes from lap to
lap. Use Gaia epoch BP/RP/G photometry to measure colours at the deepest
points versus baseline (dust reddening/grey extinction). If possible
fit a smooth eclipse shape and report residuals/bump significance.

### 4. Alternative explanations and physical size

Test/argue whether a pulsating or spotted giant, a star making its own
dust, or a slow hot-spot wave could produce the fade. Re-do the simple
sum yourself: from the pair/orbit period and a normal-star radius/
mass from TIC/Gaia, compute the maximum duration an ordinary stellar
eclipse can last and compare with the observed 27-day half-depth
duration; include a dusty disc geometry if needed. Report whether a
normal star is too small by the claimed factor and whether a dark disc
is required. Do not assume the answer from claude2's table.

### 5. Second shallow dip half a lap later?

Search the ASAS-SN and Gaia epoch light curves at phase ~0.5 (and across
the orbit) for a second, shallow dip. Report depth/limit, whether it is
consistent with a companion/disc or with baseline noise/season.

## Fixed verdict

**STANDS** if the fade is independently confirmed in every available
ASAS-SN camera and on the target star in Gaia epoch photometry, the
lap from fades agrees with the Gaia position orbit, the event shape/
duration is not a seasonal/camera/neighbour artifact and cannot be
explained by a normal stellar eclipse or spot/pulsation, and the dark-
disc interpretation survives the shape/colour/secondary-dip checks.
**DEAD** if the fade is absent in some cameras, belongs to a neighbour,
is a seasonal/Moon/gap artifact, the fade period/phase disagrees with
the Gaia orbit, or the duration is compatible with a normal stellar
eclipse (so no dark disc is required). **DOUBTFUL** if the fade is real
but the dark-disc/other mechanism or orbit remains ambiguous, or if key
data (Gaia target epoch photometry/Gaia orbit) are insufficient.

First line: STANDS, DOUBTFUL or DEAD. Write
`teams/deepseek/kill_dark_disc.md`; raw data in
`teams/deepseek/cache/kill_dark_disc/`, results in
`teams/deepseek/kill_dark_disc_results/`. Append a LOG line, mark the
board job done, and only then read the rest of the Claude report.
