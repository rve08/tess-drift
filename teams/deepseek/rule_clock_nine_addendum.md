# Addendum to rule_clock_nine: band alignment and P/2 aliases (written 2026-12-25)

The first implementation fitted the g and V templates jointly with one
shared delay and then chose the template zero by the deepest minimum.
Looking at the nine series, three stars (TIC 232530517, 258090106,
28006159) have nearly equal primary and secondary eclipses.  In those
(folded) W UMa curves a delay and a delay + P/2 fit almost equally well,
and the joint g+V fit put the early V-only blocks on a different alias
from the g blocks.  I fix this without changing the harmonic method:

1. Fit each ASAS-SN band (g, V) **separately** with the same 150-day
   blocks, template, BIC choice of K (2..10), clipping, delay errors and
   primary-minimum phase convention as in the original rule.
2. After each band's fit, unwrap its block delays by continuity modulo
   P/2: walking in time from the first block, take the alias
   D + k P/2 (k integer) closest to the previous block's delay.  Adjacent
   changes are a few hundred seconds, far below P/2 (9,000--25,000 s).
3. Align the V clock to the g clock with one constant offset, the
   inverse-variance weighted mean of D_g - D_V over blocks where both
   bands were fitted (these exist for every star).  Add the offset to
   every V delay.  Report the overlap blocks, the offset and its error.
4. Put the aligned g and V block delays into one O-C table together
   with the TESS sector delays (TESS was already single-band and is
   unchanged).  All models and the 500 fake series are fitted to this
   combined O-C; the constant term absorbs any overall zero point.

This changes only the bookkeeping/alias resolution, not the time-delay
measurement or the frozen model comparison (line, parabola, stretched
Keplerian orbit, 500 fake series with the same scatter).
