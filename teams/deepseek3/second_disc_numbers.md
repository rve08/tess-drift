# 25-ds-a2-second-disc - own numbers (saved before opening the Claude spoiler)

Target: Gaia DR4 427087807010098048 = Gaia DR4 source at RA 9.4907176,
Dec +60.3732012 (J2000), G = 13.6267, BP-RP = 1.0403.  Rule:
`teams/deepseek3/rule_second_disc.md`, SHA256
bfed6561e18a83ea9c0d32f601870803944162857ba9de3a9b470bd2cfc58ff8.

## ASAS-SN

Cone search at the target (r=30 arcsec) gives star 7035080 (separation
0.0026 arcsec), name AV3_003757.77+602223.5; two other ASAS-SN rows
(7035079 at 15.1 arcsec, G~16.4; 7035081 at 19.3 arcsec, ~17.9) are
much fainter and outside the target's aperture.

Merged light curve: 3392 rows; quality==0 & detected==1 & positive
finite mag/mag_err leaves **2226** measurements in three cameras:
- V band, camera **bc**: 443 points, 2014.96-2018.91, median 13.7619
- g band, camera **bC**: 947 points, 2018.95-2026.97, median 14.0618
- g band, camera **bs**: 836 points, 2018.43-2026.96, median 14.0626
(another V camera ba has 6 points, all quality!=0; not used.)

Narrow fade events are seen in all three cameras (time clusters of
points >0.12 mag above the camera median in the eclipse phase window):
- V bc: 2420.94 (6 pts, max 0.41 mag), 3145.49 (2 pts, 0.35 mag)
- g bC: 3625.79 (6 pts, 0.54), 3864.03 (7, 0.46), 4345.91 (6, 0.45),
  5068.35 (4, 0.45), 6031.53 (6, 0.49)
- g bs: 4345.22 (2, 0.45), 5785.19 (3, 0.42), 6031.33 (3, 0.55)
(plus single noisy points in the window, not counted as events).
The two g cameras agree at the same events: 4345.9: bC 0.45 / bs
0.45; 6031.4: bC 0.49 / bs 0.55. Every camera with core coverage sees
the fade.

Event times (midpoints of the deep-point clusters; days since
JD-2455197.5, i.e. since 2010-01-01): 2420.94, 3145.49, 3625.79,
3864.03, 4345.91, 5068.35, 5785.19, 6031.53. A linear fit
(t = T0 + n P, integer n):
**P_fade = 240.452 +- 0.151 d**, T0 = 2422.40 +- 1.38, rms 1.82 d.
(residuals -1.46, +1.73, +1.13, -1.08, -0.11, +0.98, -3.54, +2.35 d).
Leave-one-out P: 240.31-240.62 d.  Bootstrap (resample the 8
residuals): 240.45 +- 0.13 d.  A Lomb-Scargle of the g data (80-600 d)
peaks at 238.7 d (power 0.276), with sidelobes 245.9 and 231.5 d:
the ~240 d family is preferred, no 1-year alias.

Period folded with T0=2422.40, P=240.452: the narrow eclipse is at
phase 0.00 (bin 0.985-0.995: med +0.44 mag; 0.995-0.005: +0.46; bins
around it return to 0 within 0.05-0.08 phase). The eclipse is 0.35-0.55
mag deep. FWHM from individual events is about 2-4 days; the total
excursion (above 0.08 mag) spans ~4-6 days (e.g. 3625 event: -1.5 to
+1.5 d around the midpoint; 4345 event: -2.5 to +2.5 d). The claim
"about 7 days" is an upper estimate of the full width.

### The second, wide fade

After folding on the fade ephemeris the ASAS-SN g data show a broad
positive (fainter) excursion roughly from phase 0.12 to 0.46, with
median depth relative to the 0.50-0.90 baseline:
- phase 0.10-0.20: median +0.083 mag (n=146)
- phase 0.20-0.28: +0.040 (n=156)
- phase 0.28-0.42: +0.107 (n=259), locally up to +0.20-0.30 mag
- phase 0.42-0.55: -0.022 (n=249), baseline
- phase 0.55-0.90: -0.030 (n=635), baseline
It is centred about 0.33-0.37 of a cycle after the narrow eclipse
("about a third of a lap later"), i.e. the same phase in all three
cameras.  Binned maxima: g bC +0.21 at 0.35, g bs +0.30 at 0.32-0.33,
V bc +0.30 at 0.33-0.36.  The Gaia EPOCH_PHOTOMETRY folded with the
same ephemeris shows the wide dip between phase ~0.16 and ~0.45 with
relative flux 0.74-0.90 (0.15-0.35 mag), matching the ASAS-SN feature.
There is no significant additional narrow dip at phase 0.5-0.95
(ASAS-SN folded medians there are at the baseline, scatter ~0.04 mag;
Gaia data likewise).

Change over the years (median depth phase 0.26-0.42 minus median
0.50-0.90, combined g cameras):
2018 +0.281, 2019 +0.194, 2020 +0.125, 2021 +0.108, 2022 +0.199,
2024 +0.156, 2025 +0.047, 2026 +0.095.  V band in 2014-2019:
2015 +0.13, 2016 +0.27, 2017 +0.21, 2018 +0.14.  The wide fade is
thus present throughout but changes in depth by a factor ~2-4 (roughly
0.05-0.3 mag), without a simple monotonic trend.  The narrow eclipse
depth also varies (0.35-0.55 mag) but no clear trend.

## Gaia DR4

Gaia DR4 `gaia_source`: parallax 0.477009 +- 0.010126 mas
(d = 2.096 kpc; GSP-Phot distance 1884.8 pc), G=13.6267, BP-RP=1.0403,
Teff=8302 K, logg=3.6727, AG=1.7655, E(BP-RP)=0.8995, l=121.266,
b=-2.455, phot_variable_flag=VARIABLE, phot_variable_score=0.99999.

Gaia DR4 `nss_two_body_orbit` (one row):
solution_type=Orbital, subtype=Elliptical, P=241.202 +- 1.171 d,
e=0.4568 +- 0.1872, i=92.30 +- 3.77 deg, omega=108.70 +- 21.18 deg,
t_periastron=-75.377 +- 13.086, semi_major_axis=0.15061 +- 0.02424 mas,
gof=2.066, significance=6.214, obj_func=111.74, BIC=-233.06.
a_phot = 0.15061/0.477009 = **0.3157 AU**; mass function
f(M)=a^3/P^2 = **0.07218 Msun**.  For M1=1.5-2.5 Msun this gives
M2=0.71-0.95 Msun and a_rel=0.99-1.15 AU.
The Gaia period minus the fade period = 0.75 +- 1.18 d (0.64 sigma);
they agree.  With the Gaia ephemeris the deep eclipse phases drift
from 0.345 to 0.319 over 2019-2026 (using P=241.2), while the
fade-only period folds them at phase 0.0; this is what a 0.75 d period
difference does.

Gaia DR4 EPOCH_PHOTOMETRY (109 rows, `ID=Gaia DR4 <source>`, no
DATA_STRUCTURE=INDIVIDUAL): target median G flux 65647; deepest G
relative fluxes 0.600 (t=1699.15; phase 0.357 on the Gaia ephemeris),
0.681/0.684 (t=2904.55/2904.63), and a broad set 0.74-0.90 at phases
0.68-0.83, plus 0.85 at 0.566 and 0.84 at 0.549; i.e. narrow eclipse
at phase 0.357 and a broad dip 0.68-0.83.  Target fractional std
0.1027, min 0.600, max 1.078.

Gaia EPOCH_PHOTOMETRY of 9 neighbours (same retrieval; all reached
200 OK, none failed):
- 427087772650361344 15.13", G=15.70: n=111, std 0.0098, min 0.968
- 427087807010092416 30.61", G=15.55: n=113, std 0.0064, min 0.976
- 427087807010100864 19.31", G=16.85: n=110, std 0.0070, min 0.969
- 427087807010095232 16.97", G=17.85: n=112, std 0.0091, min 0.974
- 427087807010099200 26.48", G=17.55: n=109, std 0.0091, min 0.949
- 427087978808787712 46.43", G=14.95: n=112, std 0.0049, min 0.974
- 427087841369837952 65.56", G=15.07: n=110, std 0.0042, min 0.966
- 427087807013837952 7.38", G=18.67: n=72, std 0.294, min 0.910
- 427087807013837824 7.48", G=18.71: n=52, std 0.569, min 0.363
The last two are ~1% of the target light and are very noisy (they
also scatter to >2x their median); they show no coherent dip at the
target's phase and cannot produce a 33% drop.  The first seven stay
constant to <=3.1% (mostly <1%) while the target drops to 60%.
The bright neighbour at 15.1" carries only 15% of the target G flux,
so even a complete eclipse of it could not explain a 33% fade.

Colour during the fades (Gaia BP/RP, relative to each band's median):
- narrow dip (3 points): median dmag G=0.417, BP=0.428, RP=0.426;
  (BP-G) shift +0.002, (RP-G) shift -0.006 mag.
- wide dip (22 points with G<0.95): G=0.209, BP=0.240, RP=0.197;
  (BP-G) +0.014, (RP-G) -0.014 mag.
So the dip is nearly grey; any colour change is <0.03 mag against
0.3 mag depth.

## Physical size

With Gaia values: R1 from L (using M_G=13.6267-11.607-1.7655=0.254,
Teff=8300 K, BC_G~0.2) is about **3.5-4.0 Rsun**; the Gaia logg=3.67
for M1~2.5 Msun gives R~3.9 Rsun.  Take M1=2.5, M2=0.95, a_rel=1.15 AU.
The orbit conjunction nearest the observed eclipse has r/a=0.552
(v~84 km/s); the other has r/a=1.395 (v~34 km/s).  A normal-star eclipse
maximum duration 2(R1+R2)/v = 0.94 d (fast conjunction) to 2.3 d (slow
conjunction).  Even with M1=1.5, R1=4.0 it is only 1.1-2.6 d.  The
observed narrow event has FWHM ~2-4 d and total width ~4-6 d: longer
than any normal-star eclipse (and "7 days" is the generous full width).
The wide fade lasts ~0.25-0.34 of a cycle (60-80 d) -- far longer.
Maximum depth for a normal companion: (R2/R1)^2 ~ (0.9/3.9)^2 = 5%
(0.06 mag) against the observed 0.35-0.55 mag (30-40% of the light).
A normal star of mass 0.95 Msun cannot make the observed depth.
A large dark/dusty object is needed.  For a 7 d chord at 34-84 km/s
the occulting scale is ~15-35 Rsun in radius; for the wide dip much
larger.  (These are the same order as the TIC 135917659 dark-disc
conclusion.)

## Infrared (2MASS, WISE)

2MASS PSC (Gator, fp_psc, 40" cone, 12 rows; target matched at 0.8"):
J=12.081+-0.025, H=11.799+-0.028, Ks=11.684+-0.020 (ph_qual AAA).
AllWISE (IRSA allwise_p3as_psd; 1 source in 10"; J003757.78+602223.5):
W1=11.589+-0.023, W2=11.548+-0.021, W3=10.780+-0.058, W4=9.704+-0.537
(W4 SNR only 2.0; w4nm=1; W1/W2/W3 SNR 47.6/50.9/18.6; ph_qual AAAC,
cc_flags hh00, no saturation).  J-H=0.282, H-K=0.115, W1-W2=0.041,
W2-W3=0.768, W3-W4=1.076.
A 8300 K blackbody at R=3.8 Rsun, d=2.10 kpc, reddened with the
Gaia A_G=1.7655 (A_V=5.47) gives: JHK photospheric magnitudes within
0.1-0.3 mag, W1/W2 within 0.05 mag, but W3 is 0.71 mag brighter than
the model and W4 1.68 mag brighter (2 sigma).  So there is a weak
mid-IR excess in W3 (and possibly W4) relative to the stellar
photosphere; the W4 point is only 2 sigma.  This could be warm dust
in the system, but also warm ISM/cirrus or a cool companion; not a
clean detection.  The star is reddened by A_G~1.77 (E(BP-RP)~0.90);
its observed colour is consistent with an A-type star at 2.1 kpc
with dust on the line of sight.

## Provisional verdict (before reading the Claude report)

**STANDS.**  The fade is on the target, seen in all three ASAS-SN
cameras and in Gaia epoch photometry while all bright neighbours stay
flat; the fade-only period (240.45 +- 0.15 d) agrees with Gaia's
position orbit (241.20 +- 1.17 d); the narrow eclipse lasts longer
than any normal-star eclipse and is far too deep for the 0.95 Msun
companion implied by the Gaia mass function, so a large dark/dusty
occulting object is needed; the colour is grey; a second, wider fade
is present about a third of a lap after the narrow one (and changes in
depth between years).  The main caveat is that the Gaia `Orbital`
solution is only 6.2 sigma and the predicted second conjunction does
not sit at the observed wide dip's phase; the wide dip may still be a
disk/geometry effect rather than a secondary stellar eclipse.  Also
the W4 "excess" is only 2 sigma and could be ISM/cirrus.
