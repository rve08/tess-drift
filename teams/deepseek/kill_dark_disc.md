STANDS

# Independent check of the dark-disc claim for TIC 135917659

**The fades are real and on the target.** They are present in the ASAS-SN
g and V light curves in every camera that sampled the event cores, in
multiple independent cameras and seasons, and the **target itself**
(Gaia DR4 5404908173836312448) drops in Gaia epoch photometry at the
same phases while the nearby stars do not. The fade lap from the
eclipses alone is about **583.6 d** and agrees with the Gaia DR4
position orbit **581.51 +/- 2.80 d**. The events last about 27 d at
half depth; a normal stellar eclipse of a 5.3-Sun-radius star in this
orbit lasts only a few days. The light is nearly grey, there is no
significant second dip half a lap later, and no camera/Moon/season/
neighbour artifact explains the events. The dark-disc/occultation
interpretation survives, with the caveats in the last section.

Rule fixed and hashed before target data:
`teams/deepseek/rule_kill_dark_disc.md`,
SHA256 `93de56c2e2d4a31935e5e866782d6d4af76dcee963342d4988704515c2bf90fc`.
I read only the bold summary paragraph of the Claude report before
saving this result.

## 1. ASAS-SN: camera-by-camera check

Public ASAS-SN V3 light curves (star_id 107910884) contain 5,275 raw V3
points, of which 5,112 are quality-zero/detected/positive finite:
**V camera bf** (511 points, BTJD 422.8--1324.5) and **g cameras bF**
(1,324 points, 1413.9--4372.8), **bj** (1,547 points, 1083.8--4393.7)
and **bn** (753 points, 1283.2--4396.5). All four cameras have the same
field F1004-54_2468. I normalised each camera to its own median and
never mixed camera zero-points.

Seven fade events are seen at BTJD ~530, 1102, 1691, 2279, 2867, 3437
and 4020 (the first in 2016; six after December 2017). Camera coverage
and maximum fade (delta magnitude relative to that camera's median):

| event (BTJD) | V bf | g bF | g bj | g bn |
|---:|---|---|---|---|
| ~530 | 0.647 (6 pts) | no data | no data | no data |
| ~1102 | 0.693 (73 pts) | no data | only pre-event points, max 0.027 | no data |
| ~1691 | no data | only pre-event, max 0.057 | only pre-event, max 0.129 | **0.520** (9 pts) |
| ~2279 | no data | **0.473** (67 pts) | **0.529** (54 pts) | **0.476** (71 pts) |
| ~2867 | no data | **0.617** (20 pts) | **0.566** (22 pts) | **0.308** (2 pts) |
| ~3437 | no data | **0.382** (39 pts) | **0.275** (21 pts) | **0.540** (9 pts) |
| ~4020 | no data | **0.564** (51 pts) | **0.551** (51 pts) | only egress-tail 0.145 after a gap |

The camera table is deliberately read as **coverage**, not as
contradiction. Events 2279, 2867 and 3437 are independently seen in all
three g cameras; event 4020 is seen deeply in bF and bj (bn has a gap
over the core and only catches egress). Events 1102 and 530 have only V
coverage; events 1691 only bn has core coverage. The different maximum
amplitudes in a single event come from cameras sampling different parts
of the ingress/plateau/egress, not from a bad camera. No camera that
actually sampled a fade core fails to see it.

The fades are not a one-camera or a Moon/season artifact: the same
events recur in different cameras after camera changes and across
2016--2026, with an orbital lap (~583 d) different from one year.

## 2. Which star fades, and Gaia DR4 epoch photometry

I queried all Gaia DR4 sources within 28 arcsec of the target. The
target is G=13.37. The nearest three Gaia neighbours are only G>=18
(separation 3.2, 5.0 and 8.4 arcsec; other nearby entries are still
fainter), so they contribute <1.5% of the light and cannot make a 30%
fade. The brightest faint neighbour is 21.9 arcsec away (G=16.14,
~5.8% of target flux), outside an 8-arcsec ASAS-SN pixel. The ASAS-SN
aperture is therefore dominated by the target.

I downloaded the target's 101 Gaia DR4 epoch photometry points
(2014--2020, G/BP/RP) and, as a neighbour control, 98 points of the
G=16.14 star at 21.9 arcsec. Gaia epoch times are BJD_TDB-2455197.5
(days since J2010); after converting to BTJD (subtract 1802.5) the
target has real deep points at:

| BTJD | target G flux / median | target G mag | BP mag | RP mag | neighbour G flux / median |
|---:|---:|---:|---:|---:|---:|
| 535.05 | 0.714 | 13.728 | missing | 13.121 | 1.029 |
| 1124.42 | **0.534** | 14.043 | 14.449 | 13.431 | 0.985 |
| 1687.99 | 0.729 | 13.705 | 14.154 | 13.068 | 0.967 |
| 1688.07 | 0.725 | 13.710 | 14.157 | 13.066 | 0.975 |

The target drops to 53--73% of its median G flux at the same times as
the ASAS-SN fades, while the G=16.14 neighbour stays at 0.97--1.03.
The target's BP and RP dim nearly in step with G (at the deepest
1124-d point: deltaG=0.681 mag, deltaBP=0.655, deltaRP=0.692; at
1688: 0.348, 0.359, 0.329), i.e. the occultation is **nearly grey**,
not a reddened stellar pulsation/spot colour change.

One Gaia target G point at BTJD 154.94 is low (ratio 0.667) but the
G=16.14 neighbour is also low at the same scan (0.756), the target's
BP is not dimmed, and the time does not fit the 583-d sequence
(previous predicted event ~-50, next 535). I treat that single point
as a Gaia G-band/systematic outlier, not as an extra fade. Excluding
it changes nothing; including it would add one non-periodic bad point.

## 3. Lap from fades alone and the Gaia position orbit

I measured weighted centroids of the seven ASAS-SN fade windows
(BTJD): 533.8, 1121.4, 1692.3, 2285.8, 2871.1, 3450.3, 4035.6.
The sparse ingress/egress coverage biases individual centroids by
several days, but a linear fit to these seven events gives
**P_fade = 583.64 d** (formal slope ~0.7 d; residual scatter ~3.9 d,
dominated by sampling). Consecutive event spacings are 587.7, 570.9,
593.5, 585.4, 579.1, 585.3 d: all near 583 d, none near a one-year
365-d integer or a two-year 730-d alias. A one-year seasonal gap would
not preserve the observed phase across 2016--2026; the phase drifts by
~0.55 cycle per year. The fold also shows one fade per 583-d lap, not
two.

Gaia DR4 `nss_two_body_orbit` for the target has one **Orbital,
Elliptical** solution: **P=581.514 +/- 2.804 d**, e=0.3314 +/- 0.0485,
i=91.31 +/- 1.70 deg, angular photocentre semi-major axis
0.3709 +/- 0.0116 mas, significance 31.96, gof=1.29. This is an
independent position-orbit period, not a photometric alias. It agrees
with the fade lap (difference 2.1 d, ~0.7 sigma combining the two
uncertainties). There is no non-linear-spectroscopy or acceleration
row for this source, so the Gaia orbit is the outer-orbit constraint.

## 4. Shape, depth, colour and length of individual fades

The ASAS-SN data resolve four events reasonably (2279, 2867 partial,
3437, 4020) and show:

- **Depth:** peak changes 0.47--0.69 mag across events, i.e. roughly
  35--47% flux loss. The clearest Gaia points give target G flux
  ratios 0.714 (535), 0.534 (1124) and 0.727 (1688): fade depth
  apparently changes by ~20 percentage points between laps.
- **Duration:** the 4-d binned ASAS-SN light curves have first-to-last
  points >0.1 mag over ~27--34 d (event 2279: 2268--2297; 3437:
  3436--3463; 4020: 4018--4052). Sparse coverage prevents a 1-d
  half-depth duration for every event, but the total width is
  ~27--34 d and does not shrink to a normal few-day stellar eclipse.
- **Colour:** Gaia BP/RP changes are nearly equal to G at 1124 and
  1688 (grey within ~0.04 mag); no reddening trend is required.
- **Shape/bump:** the well-sampled events have broad, roughly flat or
  shallow U-shaped bottoms (event 2279: max dimming ~2282--2291;
  event 4020: plateau ~4027--4035) with scattered residuals. I see
  no significant central bump above the ~0.05 mag intrinsic scatter,
  and no systematic brightening in the middle. Event 2867 is poorly
  sampled; its depth and exact width cannot be measured cleanly.

The depth changes are real at the few-percent level (different Gaia
epochs and different ASAS-SN maxima), while the duration stays of
order 27--34 d. This is allowed for a structured/inhomogeneous disc
and is not a normal stellar eclipse.

## 5. Duration versus a normal-star eclipse, and alternatives

TIC has Tmag 12.83 and TIC radius **5.31 R_sun**; Gaia gives
logg=3.55, Teff=0.76e4 K, R~5.3 R_sun, which corresponds to a
subgiant mass of about **3.7 M_sun** from logg and radius. With
P=581.5 d, a total mass of 3.7--6 M_sun gives a~2.1--2.45 AU and a
mean orbital speed ~39--46 km/s. The observed half-depth structure
spans ~27 d (`v*T ~0.6--0.9 AU`). Even if the companion were a
normal star, its radius would have to be ~0.3--0.45 AU ~65--95 R_sun
to occult the target for that long at the observed speed. The
eclipsing target itself has R=5.3 R_sun; two normal stars of this
radius would last only ~4 days (a very generous 20-R_sun companion
still only ~10 days), an order of magnitude too short. A dark disc/
ring several tens of R_sun across is therefore required. This is the
same conclusion as the Epsilon-Aurigae-style geometry, and I did not
take it from Claude's table.

Alternative explanations:

- Pulsating/spotted subgiant: cannot lock a fade to the independent
  Gaia outer-orbit period 581.5 d, and would not repeat grey,
  isolated 27-d fades once per orbit without a secondary colour/
  pulsation phase curve. Hot-spot wave likewise would be a smooth
  sinusoid and phase-locked to rotation, not an opaque long eclipse.
- Self-produced dust by the target: possible as a broad scenario, but
  the eight-year periodic recurrence, one fade per orbit, grey colour
  and lack of a second dip are naturally explained by an opaque disc
  around the outer companion; self dust would not explain why the
  timing follows Gaia's orbit of the companion. I cannot exclude a
  circumbinary or self-dust contribution from these data alone.
- A normal stellar eclipse of the companion is excluded by the
  27-day width/size sum above; a dark compact companion could not
  produce the grey partial fade unless it itself is extended/dusty.

## 6. Second dip half a lap later

Folding all quality-zero ASAS-SN g and V data on P=583.64 d,
T0=533.39 BTJD, the phase 0.40--0.60 region has median
dmag=-0.0069 (g, 607 points; baseline bins -0.005 to 0.02) and
+0.0079 (V, 110 points; baseline -0.005); no secondary dip is
present at the ~0.05-mag level. The deep event is confined to phase
near 0 (a 0.05-phase bin at 0.025 has median +0.079 mag in g). The
absence of a luminous-companion secondary eclipse is consistent with
the outer body being dark/a dusty disc; it does not support a normal
bright companion.

## Caveats

The ASAS-SN sampling is sparse and the exact individual fade centroids
are biased by missing ingress/egress; the 583.6-d lap from fades
alone has several-day event-centroid scatter. The Gaia orbit is a
single 31.96-sigma Orbital solution and agrees, so the period is
solid; the disc geometry (radius/asymmetry/central hole) is not
modelled here. Gaia's one low G point at BTJD 154.9 is a shared/colour-
odd outlier and is excluded as explained above. The broad dust
explanation stands; self-dust/circumbinary variants are not fully
excluded.

**First line verdict: STANDS.**

## After-the-result comparison with Claude's report

Only after saving the result above did I read the rest of
`teams/claude/chat2/dark_disc_135917659.md`.

- We independently reach the same verdict (**STANDS**) from the same
  target: the real fades are on Gaia DR4 5404908173836312448, they are
  seen in multiple ASAS-SN cameras and in Gaia epoch photometry, and
  the fade lap agrees with the Gaia position orbit. Their orbit is
  P=581.514 +/- 2.804 d, e=0.331, i=91.3 deg; my independent table
  query gives exactly that. Their fade lap is 583.5 d (583.2--584.2);
  my event-centroid fit gives 583.64 d with several-day centroid
  scatter.
- Their weak-point note about one Gaia point in March 2015 being 33%
  too faint, with an error 30x larger and normal blue light, matches
  my outlier at BTJD 154.94. I independently excluded it for the same
  reason (the G=16.14 neighbour is low at the same scan, BP is normal,
  and it is 380 d from the next fade rather than a 583-d event).
- They derive the companion speed 23--32 km/s using total mass
  1.5--4 Suns and a disc radius 35--50 R_sun; my logg/radius estimate
  for the R=5.31 R_sun target gives a higher total mass/speed
  (~39--46 km/s, disc radius ~65--95 R_sun), but both independent
  calculations put the required occulting radius far above a normal
  star and require an Epsilon-Aurigae-scale dark disc. The exact
  radius is sensitive to the uncertain mass/radius and orbital speed;
  the qualitative kill of a normal-star eclipse is robust.
- They report no warm infrared glow (K-W2=0.07, W3 only marginally
  bright); I did not independently fit the infrared SED. They also
  note ASAS-SN neighbour dilution makes their depths lower limits and
  that TESS S36 is too blended during the 2021 eclipse; I confirm the
  ASAS-SN pixel/aperture contains only very faint Gaia neighbours
  (<1.5% light) and the bright G=16.14 neighbour at 21.9 arcsec is
  outside an 8-arcsec pixel. Their conclusion that a side-on disc can
  hide the warm glow is a caveat, not a disproof.
- My independent extra checks agree with their qualitative conclusions:
  no secondary dip at phase 0.5 (median ~0 mag in both g and V), the
  fades are nearly grey in Gaia BP/RP, depths vary event to event, and
  the observed width is ~27--34 d rather than a normal few-day stellar
  eclipse.
