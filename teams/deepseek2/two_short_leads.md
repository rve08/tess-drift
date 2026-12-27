TIC 249892331: STANDS. TIC 143603179: DEAD.

# 13-ds2-two-short-leads: TIC 249892331 and TIC 143603179

deepseek2, 2026-12-25. Rule fixed and hashed in LOG.md before either star's
data were opened: `RULE_two_short_leads.md`, sha256
0e06dc6891b1dd5d7e5982bc306f7c471147b1cdd9542d7a6a266de5f625130c.

## Clock first (QLP repair)

The TESS light curves available for these faint stars are QLP (plus SPOC
sector 67 for TIC 143603179); there is no SPOC for TIC 249892331.
TIC 249892331 uses QLP sectors **18, 58, 85**; sector 85 is one of the bad
QLP clock sectors. I replaced TIME with `qlp_time.true_time` from CADENCENO;
the change ranges from -2 to +120 s across that sector. TIC 143603179 uses
QLP sectors **67, 94, 104**; sector 104 is bad, repaired with `true_time`
(+343 to +451 s correction). Sectors 18, 58, 67, 94 are on the good list.
As a separate check, the QLP/SPOC timestamps at common cadence numbers agree
to ~2 s where both exist (sector 67, TIC 143603179; sector 67 SPOC/TESS-SPOC
was also downloaded). No uncorrected bad-QP time is used below.

## TIC 249892331 — STANDS

**Identifiers and data.** TIC 249892331 = Gaia DR4 452517621170612352
(G = 11.618, parallax 0.92506 +- 0.00969 mas, BP-RP 0.992, RUWE 1.12,
astrometric excess noise 0.078, 50 valid epoch RVs, rv_renormalised_gof
43.4, vbroad 62.8 km/s). VSX has it as BEST F2_27629 (EA) at RA
38.44958, Dec 53.53536 (1.5 arcsec from the TIC position). QLP sectors 18
(1800 s), 58 (200 s) and 85 (200 s, repaired) were used.

**The period.** Our TESS fold gives P = **3.0162017 d**. Gaia DR4
`vari_eclipsing_binary` lists frequency 0.331542 (P = 3.01621 d) with
primary/secondary phases 0.72096/0.22073 (separation 0.50022) and depths
0.224/0.199 mag. That independently confirms that 3.0162 d is the orbital
period, with two eclipses per orbit. VSX's BEST entry lists 1.5081 d, half
of this; that is a half-period alias of the two nearly equal eclipses (a
fold at 3.0162 shows the two minima; it does not show four minima per
3.0162 d). The TESS light curve has nearly equal minima at phases 0.014 and
0.514 (flux depths 0.178 and 0.178); no ellipsoidal hump is visible outside
eclipse.

**Own TESS eclipse times, primary and secondary apart.** I built a folded
QLP template, measured a window shift for primary and secondary separately
in each sector, and fitted one period and separate zero points:

| sector | time of primary | O-C primary (s) | O-C secondary (s) |
|---|---|---|---|
| 18 | 1803.710 | -345.5 +- 27 | -368.2 +- 17 |
| 58 | 2895.581 | +182.3 +- 11 | +233.4 +- 9 |
| 85 | 3622.479 | -334.2 +- 18 | -337.7 +- 14 |

(Weighted shared-period fit, P = 3.01619989 d; the timing errors include
the template-fit statistical error scaled to the observed residual rms,
plus a 5 s floor. Chi-square about the linear ephemeris is 2555 for 3 dof;
the O-C rms is 262 s. The primary and secondary residuals agree in sign
and size in every sector: this is a common shift of both eclipses, not an
apsis turning.)

The primary-secondary separation is -47 +- 32, +27 +- 14, -28 +- 23 s in
the three sectors; its fitted slope is **+1.7 +- 7.8 s/yr**, i.e. no
detectable turning. The template amplitude is stable (0.994-1.010 per
sector), so spots/shape changes do not dominate the 200-350 s common O-C
swing.

**Own Gaia speeds.** 50 valid DR4 epoch RVs span days-since-J2010
1703-3654 (BTJD -99 to +1852). A fit with only the 3.016-d inner wave gives
chi2 = 2713 for dof 47 (K_inner = 5.6 km/s) and huge residuals. Adding a
long sinusoid gives chi2 = 594 (dof 44) and leaves only a tiny,
insignificant inner amplitude (K_inner = 1.7 km/s); the strong signal is:

    P_out = 189.95 +- 1.31 d,  K = 29.2 +- ~4 km/s,
    chi2 falls 2713 -> 594 (dof 44; residual rms 11.2 km/s vs
    median formal error 3.6 km/s).

The inner-period term is absent (K_inner < 2 km/s), which is the
"speeds of the third star", not the primary-star SB1 case. The residual
11 km/s is larger than the formal errors; I therefore do not use formal
chi-square alone for the significance. Even inflating the errors by the
observed residual scale (sqrt(594/44) = 3.7), the 190-d term is far
stronger than a straight line.

**Independent ASAS-SN confirmation and the lap.** The public ASAS-SN g light
curve (2848 good points, 2018-2026) was folded with the TESS template and
fitted with a sinusoidal phase modulation (constant + amplitude + phase
fitted; the template is from TESS, not from ASAS-SN):

    P_out = 189.58 +- 0.55 d,
    phase-modulation semi-amplitude = 0.00303 +- 0.00028 cycles
                                   = 790 +- 73 s in eclipse delay.

The chi2 falls from 26493 (no modulation) to 25230 (4 modulation
parameters; residual rms 0.034 mag against median mag error 0.008 mag).
Formally the improvement is enormous; after scaling by the empirical
residual variance it is still ~140 for the modulation parameters. The
ASAS-SN period is consistent with the Gaia-RV 189.95 +- 1.31 d. With the
ASAS-SN modulation (sign fixed: phase shift = minus its fitted phase
increment), the three TESS O-C points are reproduced to ~2-18 s rms,
against 260 s with no modulation. This is a direct, independent
confirmation across 2017-2026.

**What kind of third body?** The eclipse delay has amplitude 790 s. If the
Gaia 29.2 km/s signal were the pair's centre, light travel would predict
K P/(2 pi c) = 254 s at P = 189.9 d, and the delay should be in phase with
the integral of the RV curve. The observed delay is **3.1 times larger**
and is **anti-phased** to that prediction. That is exactly the
third-star-speed case of the velocity-search rule: with the third star's
own speed curve, |s| = 3.1 (size negative), i.e. the third body is about
3 times the pair's mass. The observed period, phase and amplitude then
form one consistent Keplerian orbit. I did not try to turn this into an
absolute mass (the pair mass and inclination are not measured here); the
result is that the speed curve is the third star's and the eclipses trace
the pair's light-time orbit.

**Kill checks.** (i) Wrong period: Gaia's DR4 vari_eclipsing_binary
frequency and our independent fold both give 3.0162 d; the 1.5081-d VSX
entry is the half-period alias. (ii) Turning orbit: primary-secondary
separation slope +1.7 +- 7.8 s/yr; not the cause. (iii) Spots/mass
transfer: the TESS template amplitude varies only a few percent and the
200-350 s O-C change is coherent with the 190-d ASAS-SN phase and with
the 190-d Gaia speed period; a spot origin would not produce the same
190-d anti-phased 29 km/s speed curve. (iv) Blends/neighbours: the
target has clean Gaia astrometry (RUWE 1.12, excess noise 0.078,
ipd_frac_multi_peak=0); the VSX DSCT star 1.9 arcsec away is much fainter
(14.43-14.46 mag vs 11.6), and the eclipsing object is the target.
(v) Already known third star: Gaia DR3 and DR4 have **no** NSS orbit,
acceleration or spectroscopic-trend row for this source (only the DR4
vari_eclipsing_binary inner-binary parameters); the VSX row contains no
third-star claim; no WDS/MSC entry within 60 arcsec; arXiv metadata
searches for the TIC and Gaia id returned nothing. ADS/SIMBAD full text
was not available.

**Verdict: STANDS.** A close, unseen third body is pulling the pair; its
light-time signal is independently seen in TESS and ASAS-SN, and its Gaia
speed signal has the same ~190 d period. The Gaia lines belong to the
third star (negative size, ~3 times the pair mass in the kinematic
solution), not to the eclipsing pair itself.

## TIC 143603179 — DEAD

**Data.** Gaia DR4 6662483011927900928 (G = 11.138, parallax 1.49545 +-
0.00970 mas, BP-RP 0.565, RUWE 1.00, excess noise 0.011, 497 good AL
observations). There is **no Gaia radial velocity**: `rv_nb_transits` and
`radial_velocity` are NaN in DR4 and DR3, and of the 20 DR4 epoch-RV rows
only **one** has `rv_validity_flag=True`. I therefore cannot use Gaia
speeds for this star. TESS light curves: SPOC sector 67 (120 s),
TESS-SPOC sector 67 (200 s), and QLP sectors 67, 94, 104; the main
primary/secondary analysis uses the QLP sectors with sector 104 clock
repaired.

**Period and eccentricity.** The TESS fold gives P = **2.8776874 d**
(Gaia DR4 vari_eclipsing_binary: frequency 0.347502, P = 2.877683 d).
The two minima are separated by ~0.40 in phase (template phases 0.606
and 0.214), not 0.5: the orbit is eccentric, as also shown by the Gaia
phases 0.7496 and 0.3545 (difference 0.3951).

**Primary and secondary move apart.** With a shared period and separate
zero points, the weighted residuals in the three TESS sectors are:

| sector | time (mid) | primary O-C (s) | secondary O-C (s) | secondary - primary (s) |
|---|---|---|---|---|
| 67 | 3141.3 | +42.9 +- 2.8 | -64.2 +- 3.5 | -189.6 +- 4.5 |
| 94 | 3866.5 | -19.9 +- 3.5 | +39.6 +- 5.0 | -23.1 +- 6.1 |
| 104 | 4188.8 | -46.1 +- 3.5 | +88.6 +- 4.8 | +52.2 +- 6.0 |

The primary residuals decrease with time while the secondary residuals
increase — they are anti-phased, as for an orbiting line of apsides. The
primary-secondary separation changes by **242 s over 1048 d**, with a
weighted slope **+84.2 +- 2.4 s/yr**. A common light-time delay cannot do
this: it shifts primary and secondary in the same direction. The common
component is only a few to ~20 s, versus the ~60 s opposite residuals.

The earlier "eclipses move by about 2 minutes" is therefore the apsidal
(turning-orbit) change of the primary-secondary separation, not a
third-body light-time clock. The separation increase is detected at
>20 sigma; the opposite-sign p/s O-C pattern is also what a slowly
turning eccentric orbit predicts. The eclipse-amplitude/template rms is
stable enough (amp 0.977-1.178, rms ~0.003) that the signal is not a
pipeline-depth change.

**ASAS-SN.** The public ASAS-SN V (2014-2018) and g (2018-2026) light
curves were downloaded. A whole-orbit phase fit gives only small net
shifts because primary and secondary move in opposite directions and
cancel. Separate p/s seasonal fits are much noisier than TESS, but the
V-band seasons show the same direction of separation change; I do not
use them for a formal rate.

**Kill checks and prior knowledge.** No third-body light-time signal
remains after the apsidal motion is accounted for. Gaia DR3 and DR4 have
no NSS orbit, acceleration or spectroscopic-trend entry; DR4 has a
vari_eclipsing_binary inner-binary row; VSX has ASAS J185951-4711.8,
type EA, period 2.877691 d, with no third-star entry. No WDS/MSC object
within 60 arcsec; arXiv metadata searches for the TIC and Gaia id return
nothing (ADS/SIMBAD not available). A third body could in principle
cause apsidal motion too, but there is no independent light-time or
speed evidence for one here — the claimed ~2-minute eclipse motion is
explained by the turning eccentric orbit itself.

**Verdict: DEAD** (as a third-body light-time candidate). The observed
eclipse motion is the primary and secondary drifting apart: apsidal /
turning-orbit motion in an eccentric binary, not a third star pulling
the pair.

## Reproduce

`short_data.py` (QLP clock repair + loading), `short_period.py`,
`short_ps.py` (primary/secondary O-C), `short_shared_oc.py`,
`short_asassn.py` / `short_asassn_whole.py` (ASAS-SN),
`short_249_asassn_global.py` / `short_249_asassn_refine.py` and
`short_249_final_sign.py` (190-d ASAS-SN fit), `short_249_rv.py` /
`short_249_joint.py` (Gaia RVs), `short_gaia.py`, `short_gaia_var_query.py`
(Gaia tables). Tables: `short_249892331_ps.csv`,
`short_143603179_ps.csv`, `short_*_asassn_*_season.csv`,
`cache/short/gaia_vari_eclipsing_binary.csv`, plus the QLP/TESS light
curves in `cache/short/`.
