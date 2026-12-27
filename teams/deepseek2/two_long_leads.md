TIC 238878215: STANDS. TIC 76748236: DOUBTFUL.

# 11-two-long-leads: the two long-period leads

deepseek2, 2026-12-25. Rule fixed and hashed in LOG.md before either star's
data were opened: `RULE_two_long_leads.md`, sha256
a450531e86db547e12ecd6d912f616bca518690095412d9404fd5fb5f791633b.
The leads came from claude1's per-visit Gaia speed search; I did not use its
orbits. I used only my own timing and RV fits below.

TIC 238878215 = Gaia DR4 4643798187526053632 = VSX ASAS J024051-7326.2.
TIC 76748236 = Gaia DR4 5422833168287906048 = VSX ASAS J092300-4557.7.

## TIC 238878215: STANDS

**Data.** TESS QLP light curves in 11 sectors: 2, 13, 27, 28, 29, 67, 68, 69,
94, 95, 96 (sectors 94-96 are QLP only; the rest also have TESS-SPOC). I used
TESS-SPOC on the 8 common sectors as a consistency check: its phase shifts
agree with QLP after removing one constant template-phase offset, and the
QLP/SPOC time stamps at common cadence numbers differ by only 2 s. ASAS-SN
Sky Patrol V (2014-2018) and g (2017-2026) light curves were downloaded from
the public V3 API. Gaia DR4: 31 valid epoch RVs, 4 with `outlier_status=8`;
no DR4 orbit/acceleration row, but an `nss_non_linear_spectro` TrendSB1
(AccelerationTerms2) row, gof 1.56, efficiency 0.905. Gaia DR3 (checked
separately) has no NSS orbit, astrometric acceleration or spectroscopic
trend for this source.

**TESS eclipse clock.** The light curve has a period close to the Gaia
EclipsingBinary period 0.35127665 d (also VSX 0.351287 d). I measured one
phase shift per QLP sector against a folded template (11 sectors:
2,13,27,28,29,67,68,69,94,95,96) and fitted a linear ephemeris. The O-C
relative to that straight line has rms **639.5 s**; a quadratic leaves
**43.9 s** and a sinusoid of **P = 3787 d and semi-amplitude 1262 s** leaves
**15.1 s**. Formal per-point timing errors are 5-7 s, so even the 15 s
residual is above the formal noise, but the main long-period signal is far
larger than the errors (linear chi2 1.38e5 for dof 9 using the formal errors,
versus 503 after a quadratic). TESS-SPOC alone (8 sectors, its own linear
ephemeris) gives the same shape: rms 333 s linear, 45 s quadratic, 8 s for a
4294-d sine of amplitude 1806 s. The sectors cover only 0.67 of the 3787-d
cycle, so the exact period and eccentricity are not secure; longer periods
are not excluded, but **a ~10-12 yr lap fits well**.

ASAS-SN independently sees the same large, smooth change: my seasonal
template fits give roughly O-C = +2000 s in 2015, falling through +1300 s at
the start of TESS (2019) to negative hundreds of seconds in 2020-2023, then
rising to +1100 s by 2025. The ASAS-SN seasonal shifts are much noisier
(sparse sampling, template mismatch) and I do not use them in a weighted
fit; their sign and rough size agree with TESS.

**Primary and secondary separately (turning-orbit test).** I re-fitted
windows around the deeper and shallower minima separately for every QLP
sector. Their phase separation has mean -22 s, scatter 28 s and a linear
slope of **-6.9 +- 2.8 s/yr** (2.5 sigma; about 48 s over the TESS baseline).
That is tiny compared with the ~2000 s O-C swing, and it is not a growing
primary-secondary separation. The eclipse amplitudes change only mildly
(our template scale 0.99 +- 0.05; a ~10% drop in the last three sectors),
which is a caution for starspot/activity but does not explain a 20 km/s
velocity wave. A slowly turning orbit is therefore not the cause.

**Own look at the Gaia speeds.**

| fit to the 31 DR4 epoch RVs | chi2 | dof | unweighted rms |
|---|---|---|---|
| constant | 768 | 30 | 4.88 km/s |
| linear trend | 105 | 29 | 1.74 km/s |
| quadratic | 40 | 28 | 1.12 km/s |
| cubic | 30 | 27 | 0.98 km/s |
| P=0.351277 d sine + linear trend | 105 | 27 | 1.74 km/s |

The linear slope is **+3.67 km/s/yr**; the scatter collapses from 4.9 to
1.7 km/s, and the slow variation is smooth. A long-period sine is not
unique but the RV-only best fit is **P ~ 4400-4500 d, K ~ 11.2 km/s**
(chi2 29-30, rms 0.98 km/s). There is **no measurable fast swing** at the
0.3513-d eclipse period (K < 0.2 km/s), so the Gaia lines do not behave
like a normal SB1 primary of this short-period binary; the slow speed wave
is the real signal. My coefficients agree with Gaia's own
`nss_non_linear_spectro` acceleration: first derivative 0.01094 km/s/d,
second derivative -1.11e-5 km/s/d^2 (my quadratic fit gives -1.13e-5),
so this is not an artifact of my selection.

**Do the two clocks agree?** The O-C sinusoid (P=3787 d, A=1262 s) predicts
a pair-centre semi-amplitude K = 2 pi c A/P = **7.26 km/s**. The observed
slow RV semi-amplitude is **11.2 km/s**, a factor 1.54 larger, and the
correlation is with the **opposite sign**. A joint circular fit to both
data sets gives P = 4199 +- 141 d (O-C rms 16.8 s, RV rms 0.99 km/s) with
RV/O-C amplitude scale -1.41 +- 0.11.

That is exactly the situation RULE_velocity_search_addendum1 describes for
the **speeds of the third star**: the pair's fast swing is absent, the slow
wave has the wrong sign for the pair, and the speed amplitude relative to
the light-time delay is the mass ratio. Taking the speed amplitude at face
value gives M_pair/M_third ~ 1.2-1.5 (the third star is comparable to or
somewhat lighter than the pair), not an impossible orbit. The alternative
(speeds of the pair) would require the eclipse delay to have the opposite
sign and an amplitude ~1.4 times larger than observed, but the third-star
interpretation is a consistent single-orbit explanation of the same P and
phase.

**Kill checks.** (i) Wrong period: the 0.3513-d fold has two eclipses per
orbit, the Gaia EclipsingBinary solution independently gives 0.35127665 d,
and VSX gives 0.351287 d; there is no half/double-period ambiguity. (ii)
Turning orbit: primary-secondary separation does not drift significantly
(above). (iii) Mass transfer: a secular period change can make a parabola,
but the TESS O-C prefers a sinusoid over a parabola (rms 15 vs 44 s with
one extra parameter) and cannot produce the separate 20 km/s RV wave without
line-profile systematics. No obvious depth/shape runaway is seen. (iv)
Blend/neighbour: TIC contamination ratio is 0.004; the Gaia DR3 RUWE is
1.84 with excess noise 0.239 and the DR4 inner solution is an EclipsingBinary
(no outer astrometric orbit), so a close unresolved companion cannot be
excluded astrometrically, but the eclipse and RV clocks agree in P and
phase. (v) Known third star: VSX has ASAS J024051-7326.2 as
ESD|DSCT|EC with period 0.351287 d and no third-star entry; Gaia DR3/DR4
have no orbit or acceleration for it (only the DR4 TrendSB1 row above). I
found no WDS or MSC entry within 60 arcsec, and arXiv title/abstract searches
for "TIC 238878215" and its Gaia source id returned nothing. ADS/SIMBAD
full-text searches were not available.

**Verdict: STANDS**, with the caveats that the Gaia RVs are most likely the
third star's (so the original lead's "pair orbit" is not the right physical
mapping), the lap is only partially covered, and the secular stellar
activity seen in the amplitude changes remains a systematic to watch.

The QLP clock warning in claude4's board message affects S14, S15, S80,
S85 and S99-104. None of the 11 QLP sectors used here is in that list
(2,13,27,28,29,67,68,69,94,95,96), and the direct QLP-vs-SPOC time
comparison at common cadence numbers agrees to 2 s. The same is true for
TIC 76748236 (8,9,35,36,62,63,89,90).

## TIC 76748236: DOUBTFUL

**Data.** TESS QLP light curves in 8 sectors: 8, 9, 35, 36, 62, 63, 89, 90;
TESS-SPOC exists for the first four and gives the same phase shifts after a
constant template offset (QLP/SPOC time stamps at common cadence numbers
differ by 2 s). ASAS-SN V (2015-2018) and g (2017-2026) light curves were
downloaded. Gaia DR4: 50 valid epoch RVs, all `outlier_status=0`; **no**
`nss_two_body_orbit`, `nss_acceleration_astro`, `nss_non_linear_spectro` or
`nss_masses` row. Gaia DR3 likewise has no NSS solution. The Gaia eclipsing
period is not listed in DR4 for this star; the 0.420466 d period comes from
my own phase-dispersion fit and is confirmed by VSX 0.420472 d.

**TESS eclipse clock.** I measured one phase shift per QLP sector against a
folded template and fitted a linear ephemeris. The O-C rms about the
straight line is **304.5 s**; a quadratic leaves **53.6 s** and a cubic
leaves **7.1 s** (formal errors 5-9 s; weighted chi2 falls from 2.0e4 to
732 and 14). The variation is therefore real, but with only eight points
the **period is not determined by TESS**: a free sinusoid improves the
linear ephemeris for every long period tried and runs to the long-period
edge (P >~ 2000 d; shape and period are not constrained).

ASAS-SN gives a rough but consistent picture: my seasonal g-band phases
move from about +760 s at 2018 to -440 s at 2020, then back to +590 s by
2025; the V band is negative (~-1450 to -600 s) in 2015-2016 and rises to
+640 s near 2018. These seasonal ASAS-SN values have large template/scatter
errors (the g light curve includes pulsations), so they are supporting
evidence only.

**Primary and secondary separately.** Window fits around the two minima
(both have nearly the same depth, 0.105 mag) give a phase-separation slope
of **-5 +- 7 s/yr** (0.7 sigma). There is no growing separation, so a
slowly turning orbit is not indicated. The light-curve amplitude varies
only ~7% from sector to sector.

**Own look at the Gaia speeds.**

| fit to the 50 DR4 epoch RVs | chi2 | dof | unweighted rms |
|---|---|---|---|
| constant | 1531 | 49 | 14.61 km/s |
| linear trend | 844 | 48 | 12.11 km/s |
| quadratic | 685 | 47 | 10.84 km/s |
| cubic | 645 | 46 | 10.28 km/s |
| 0.420466-d sine + linear trend | 809 | 47 | 12.00 km/s |
| 0.420466-d sine + 2445-d sine | 543 | 45 | 9.84 km/s |

The long-term swing is significant even after allowing for jitter: a linear
trend is +6.0 km/s/yr, and a long sinusoid prefers **P ~ 2445 d with
K ~ 16.3 km/s** plus a 0.4205-d term of K ~ 4.8 km/s. The residuals,
however, remain ~10 km/s against median formal errors of 2.9 km/s (chi2_red
~12); this is not a clean single-lined orbit. The Gaia DR4
`rv_renormalised_gof` is 33.5 (DR3 `rv_amplitude_robust` = 23.1 km/s,
`rv_chisq_pvalue` = 0.006), so the epoch speeds contain large extra
variation (unresolved pulsations/confusion/possible SB2) beyond the
reported errors.

Tying the eclipse clock to the RV phase does not produce a unique orbit.
The joint circular fit prefers **P ~ 2688 d** with O-C amplitude 422 s
(rms 14 s) and a required RV/O-C amplitude ratio of **-4.9** (rms 9.9
km/s). As for TIC 238878215, the negative sign and missing fast swing say
that the Gaia speeds would be those of the **third star**, with
M_pair/M_third ~ 5 (a low-mass companion); the eclipse delay then follows
the opposite sign (the RULE addendum's "speeds of the third star" case).
If instead the speeds were those of the pair, the expected delay would be
only 3.4 km/s * P/(2 pi c) ~ 422 s with the same phase, not the observed
opposite sign and 4.9x amplitude; hence the lead's original "speeds of the
pair" fit is not valid. The RV jitter makes the amplitude and period
unreliable, and I cannot say that the third-star interpretation is
required rather than, e.g., a line blend/SB2/pulsation systematic.

**Kill checks.** The 0.4205-d period gives two eclipses per orbit; a
half/double-period fold does not reproduce the two-minima light curve, and
VSX lists 0.420472 d. Primary-secondary separation does not drift (above),
so apsidal motion is not the explanation. The O-C change is smooth on a
multi-year scale and not a secular eclipse-depth change; mass transfer is
not demonstrated, but with only eight TESS points and noisy ASAS-SN it
cannot be excluded. TIC contamination ratio is 0.043. VSX has only
ASAS J092300-4557.7, type EC|DSCT|ESD, period 0.420472 d, with no
third-star entry; no WDS/MSC entry within 60 arcsec; Gaia DR3 and DR4 have
no orbit/acceleration/trend; arXiv title/abstract searches for its TIC and
Gaia id returned nothing (ADS/SIMBAD not available).

**Verdict: DOUBTFUL.** The TESS eclipse clock and Gaia RVs both show
significant long-timescale variation, and a third-star interpretation is
possible only if the Gaia lines are the third star's (mass ratio ~5) with
an incompletely sampled, likely multi-year period. The RV scatter is much
larger than the quoted errors and no unique period or eccentricity can be
found; the speed-search orbit with e > 1 is not trustworthy, and a
line-blend/SB2/pulsation/activity explanation remains open. Not DEAD,
because both independent data sets do vary, but not a confirmation.

## Reproduce

`leads_timing.py` (TESS whole-orbit phase shifts), `leads_asassn_timing.py`
(ASAS-SN seasonal phases), `leads_asassn_fold2.py`, `leads_ps_timing.py`
(primary/secondary separation), `leads_oc_models.py`, `leads_oc_fit.py`,
`leads_rv_fit.py`, `leads_rv_sine.py`, `leads_joint238.py`,
`leads_joint238_ecc.py`, `leads_joint_scan.py`, `leads_767_jointfine.py`,
`leads_stats.py`; tables `lead_238878215_QLP_shifts.csv`,
`lead_238878215_TESS-SPOC_shifts.csv`, `lead_238878215_asassn_g_season.csv`,
`lead_76748236_QLP_shifts.csv`, `lead_76748236_asassn_g_season.csv`,
and `lead_*_ps_shifts.csv`.
