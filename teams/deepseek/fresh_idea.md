# Fresh-eyes search #3: TESS-pinned inner nodes in Gaia DR4 epoch astrometry

**Best candidate (pilot, tentative): TIC 291145873 = Gaia DR4
1855731952724491520.** I find an inner-period photocentre vector of
**0.100 +/- 0.013 mas** at the TESS inner ephemeris, giving an inner
node axis **PA 70.2 +/- 8.3 deg** (the 180-deg sign is unresolved) and,
for the published outer orbit i_out=48.29 deg, Omega_out=119.65 deg,
two possible true mutual inclinations of **about 61 deg or 119 deg**.
The inner-period fit improves chi-square by 140 for 4 parameters; none
of 300 unrelated trial periods does as well (empirical p=0.0033).
This is a pilot candidate, not a confirmed 3D inclination: only 2 of
the 35 shortlisted stars were measured, the outer path was removed with
a flexible polynomial rather than the full Gaia NSS model, and the
ascending-node sign needs the inner RVS quadrature. The second measured
star failed the same test (p=0.136).

Rule fixed and hashed before sample data:
`teams/deepseek/rule_fresh_idea.md`,
SHA256 `2d6764e3644cade9280d37330455356a7463b908b71291398335fdcbed13d8c0`.
I chose untaken Gemini Search #3 (space RM/tilted spins and Gaia-TESS
vanished/appeared pairs were already taken). This is a short pilot of
that search, not a claim to have completed all 35 stars.

## Sample

From `teams/claude/shared/gaia_pairs_with_third_body.csv` (Gaia DR4
outer-orbit pairs) I selected G<11.5, pair period 3--25 d, outer lap
200--3000 d and >=50 Gaia points: 141 stars. Joining parallax/RUWE from
Gaia DR4 left **35 stars with parallax>2.5 mas**. I downloaded Gaia DR4
`EPOCH_ASTROMETRY` for two bright candidates:

- **TIC 291145873 / Gaia 1855731952724491520**, RA 310.176257,
  Dec 26.079103, G=6.75, parallax=6.663 mas, RUWE=8.17 (the high RUWE
  is the known outer orbit), inner P=3.2394 d, outer P=2299.23 d,
  e_out=0.426, i_out=48.29 deg, Omega_out=119.65 deg; and
- TIC 418292424 / Gaia 554378989702522368, G=7.88, parallax=5.41 mas,
  inner P=5.0453 d, outer P=1347.67 d. It is the second measurement
  and does not pass the empirical p cut (below).

## Candidate TIC 291145873: TESS pin

I downloaded all five TESS SPOC light curves of TIC 291145873 (sectors
14,15,41,55,82). Folding at the outer-orbit-adjusted inner ephemeris
gives a deep primary eclipse near phase 0 (depth 0.119 in normalized
flux, FWHM 4.43 h) and a shallow secondary near phase 0.50 (depth
~0.024). Measuring 37 individual primary events (one partial event
excluded) and fitting the known outer lap P_out=2299.23 d gives
**P_inner = 3.2394094 d, T0=1684.0255 BTJD**, with an outer-clock
semi-amplitude of 438 s and timing rms 24 s. The weaker secondary was
not individually timed; its folded phase/depth was used only for the
eclipse mask.

For Gaia I used the DataLink product
`EPOCH_ASTROMETRY` (CSV) with explicit `RELEASE=Gaia DR4`. The file has
138 transits; 104 have at least one usable AL CCD centroid, and after
masking phases within 0.06 of the primary and secondary eclipses **82
transits** remain. I averaged the valid CCDs per transit
inverse-variance weighted, and fitted the along-scan centroid (mas)
with:

- a flexible smooth one-dimensional sky path of degree 8 in normalized
  time projected onto the scan (`x^k cos psi`, `x^k sin psi` for both
  sky axes), plus a free coefficient for `parallax_factor_al`; and
- four inner terms, `cos(phi)*{cos psi,sin psi}` and
  `sin(phi)*{cos psi,sin psi}`, with `phi=2*pi*(t-T0)/P_inner` fixed
  by TESS. No inner-period or inner-phase search was done.

The fit gives a small cos(phi) vector (amplitude 0.0027 mas, consistent
with the geometric expectation that the two stars overlap near
eclipse), and a **sin(phi) photocentre vector
(Delta alpha*, Delta delta)=(-0.094,-0.034) mas**, i.e. amplitude
**0.100 mas** at sky position angle **-109.8 deg** (axis
70.2 deg mod 180). The formal amplitude error from the scaled
covariance is 0.013 mas and the angle error 8.3 deg. This is the
expected inner-photocentre signature: the sky displacement is
essentially along a line node and vanishes at conjunction.

The inner terms reduce chi-square from 262.9 to 122.8 (dof 59 after
masking; Delta chi-square=140.1 for 4 parameters). The same actual
signal beats all 300 random trial periods in 3--30 d outside 2% of
Pin: fake Delta-chi-square maximum 110.5, 95th percentile 76.7,
empirical **p = (1+0)/(1+300) = 0.0033**. The result is stable for
smooth baseline polynomial degrees 5,6,8,10,12 (Delta-chi-square
185,151,140,86,82; p=0.0033 in each case against independently drawn
trials). It survives the eclipse mask (the unmasked fit had similar
support). No matching twin/equal-depth null sample was run in this
pilot; the off-period trials and the second star below are the current
false-alarm controls.

Taking the node axis as 70.2 or 250.2 deg and the Gaia outer node
119.65 deg, with i_in~90 deg:

    cos i_mut = sin(i_out) cos(Omega_in-Omega_out)
              = 0.7467 * cos(-49.47 or 130.53 deg),

giving **i_mut = 61.0 deg or 119.0 deg** (approximately +/-5 deg from
the node error). Both signs are reported because the inner ascending
node (which branch is which) is not fixed until the inner RVS
quadrature sign is measured. This nodal orientation is definitely not
coplanar with the outer orbit; it is a high mutual-inclination
candidate if real.

**Caveats that keep it tentative.** I did not subtract the full Gaia
NSS outer-orbit Thiele-Innes model; the degree-8 sky polynomial is a
flexible surrogate, and residual outer-orbit structure is the most
obvious systematic. The amplitude is of the expected order for the
observed 12%/2.4% eclipses, but I have not made a full mass/light-ratio
prediction. I also did not yet retrieve the candidate's inner RVS
epochs to fix the ascending node sign. A full 35-star run, full NSS
orbit subtraction, the RV sign and a twin null sample are required
before calling this a confirmed new node measurement. Nearest-neighbour
and Gaia JerkColour/window-blend vetting also still need to be run for
this candidate.

## Second star and false-alarm count

For TIC 418292424 / Gaia 554378989702522368 (inner P=5.0453 d), using
the same 82-to-102-transit flattened astrometry and a degree-10 smooth
baseline, the inner terms gave Delta-chi-square 177.8, but 300 random
trial periods gave a maximum 407.8 and 95th percentile 210.2;
**p=0.136**, so it does not pass. Lower-degree baselines also fail.
This is consistent with an outer-orbit/systematic residual, not an
inner node.

Of **2 stars measured, 1 nominally passes p<0.005**. At a per-star
threshold 0.005 the expected false-alarm count in two trials is 0.010;
the observed one pass is not by itself overwhelming, and with only two
stars the global look-elsewhere calibration is weak. The 35-star
shortlist and the full matched null sample remain for follow-up.

## Planted-signal control

I injected synthetic inner photocentre signals into the actual
along-scan data of the candidate, using the same TESS phase and 100
random sky node angles at each amplitude 0.03, 0.05, 0.07, 0.09, 0.12
and 0.15 mas. The linear fit recovers the added vector in the two
quadrature modes at the injected amplitude with no suppression; the
total recovered signal (existing + injected) has mean amplitude
0.099--0.174 mas and the injected vectors are returned at 100/100 in
this linear basis. The injected-signal check therefore validates the
projection/amplitude normalization; the empirical-period trials, not
this linear check, are the meaningful false-alarm control.

## Files and reproducibility

`rule_fresh_idea.md` is the fixed rule. The candidate numbers and
flattened epoch astrometry are under `cache/fresh_idea_epoch_flat_*.csv`
and `cache/fresh_idea_outer_orbits.csv`; TESS SPOC light curves and
measured times are under `cache/fresh_idea_tic291/` and
`cache/fresh_idea_tic291_events.csv`. Gaia epoch files are
`cache/fresh_idea_*_EPOCH_ASTROMETRY.csv`. The main fits are the
degree-8/degree-10 projected-scan regressions described above.
