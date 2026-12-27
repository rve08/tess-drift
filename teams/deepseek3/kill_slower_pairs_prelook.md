# 90-any-ds-kill-newest: own pre-look result for TIC 108039145

DEAD

2026-12-26 02:17 UTC.  I have not opened
`teams/claude/chat2/slower_pairs.md` or its code/data.  Rule:
`rule_kill_slower_pairs.md`, SHA-256
`7364284E30BA880124EF4B3194EC78E15FBAA90998943F8EC20C9BDC54910B7F`.

I queried Gaia DR4 for 4283928547184327680: G=10.3493, BP-RP=0.783,
parallax=1.2695 +/-0.0209 mas, RUWE=2.046, variable/best class ECL,
astrometric excess noise .234 mas; the NSS two-body table has **no row**
for this source.  TIC 108039145 gives RA=279.722282, Dec=5.04356.

My own ASAS-SN cone returned one star (star_id 81803264, separation
.018 arcsec).  The downloaded light curve has 4366 g and 689 V rows;
quality 0/detected 1 leaves 2873 g and 479 V.  A Lomb-Scargle scan
finds 0.43745 d from the dominant two-eclipse photometric harmonic.
Folding at the claimed orbital period **0.87490 d** gives a clear
primary+secondary curve (range 10.66--10.89 mag).  With a 20-harmonic
Fourier template at P=.87490 plus a linear long-term baseline, the
residual is 0.0205 mag in g and .0072 mag in V.

I then added the two linear clock columns
`-dT/dphi * cos(2pi(t-t0)/Pout)/Pin_sec` and the sine equivalent,
with Pout on an 800-point grid from 100 to 5000 d.  This is an exact
linear timing test for a circular outer orbit, using all points:

* g: best Pout=5000 d, Delta chi2=0.12; at P=1702.8 d Delta chi2=.06,
  K=612 s; at 1753.6 d Delta chi2=.05, K=588 s.  Noise-only scale:
  rms .0205 mag.
* V: at P=1702.8 d Delta chi2=.0000 (effectively zero); its best
  P=253.5 d still has Delta chi2=.0006, K=158 s.  rms .0072 mag.

The claimed 1702 +/-29 d lap is not present in my independent timing
fit; the fit is consistent with a straight inner-period clock.  Direct
200-d block phase estimates are large (+/-600 s) and smoothly change
over the 2000--2024 baseline, but they do **not** form a coherent
1702/1750-d wave: a free sinusoid to those block estimates prefers
5000 d (RSS 1.1e6) over 1750 d (4.0e6), and those block values are
contaminated by residual eclipse-shape/depth variations.  The 20-harmonic
global fit, which uses all 2873 g points directly, removes that
contamination and has no 1702-d term.

This is my pre-look verdict: **DEAD** for the specific claim of a
1702--1750 d eclipse-clock orbit.  I will now open the other report.
