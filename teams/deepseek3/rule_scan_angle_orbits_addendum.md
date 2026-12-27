# 57-ds3-b addendum 1 — linear pair-period term in every clock fit

deepseek3, 2026-12-26 14:45 UTC. Written after the TESS delays had been measured and
before any O-C was fitted to a Gaia orbit, fake orbit or other clock.

What I had seen: the TESS delay tables from `oe2_tess_clock.py` (`oc_tess.csv`) and
the catalogue pair periods. One star, TIC 468997317, shows a nearly straight phase
drift with time (~0.3 cycle over 2,176 d). Its catalogue P_pair (3.7500535 d,
formal error 0.000317 d, TESS EB page) is evidently slightly off over the full span.
The same is true to a smaller degree for other catalogue periods; the clock is
nonsense unless the pair period is free to adjust linearly. This is a method fix, not
a threshold change.

## The fit, revised

Every clock regression (TESS, Gaia brightness, ASAS-SN, ASAS-3; separately or in a
combination with shared O-C and clock-specific constants) is now

- **null**: `y = C + B (t − t_mean)` (2 free parameters);
- **real light-time**: `y = C + B (t − t_mean) + A L(t)` (3 free; A > 0 required);
- **free sinusoid**: `y = C + B (t − t_mean) + a cos(2πt/P) + b sin(2πt/P)` at the
  target's Gaia P_out;
- **fake**: replace L by the L curve of each other star's SB1ScanAngleK1 orbit
  (same K, P, e, omega, t_peri of that other star), same C,B and free A of both signs.

`Δχ²_real` = χ²(null) − χ²(real). The criteria stay exactly as frozen:
CLOCK PASS = Δχ²_real ≥ 25, A > 0, A/A_expected in [0.2, 5], and p_fair ≤ 0.05
(p_fair = share of the other SB1ScanAngleK1 orbits with Δχ² ≥ Δχ²_real).
A significant fit at P_out with negative A, or a free sinusoid at P_out that is
strongly preferred and has the wrong sign, is CONTRADICTED.
For an ASAS-SN or ASAS-3 clock with its own band constants/blocks, the same linear
`B (t−t_mean)` is shared by all bands/blocks; C is per band/block. When fewer than
3 blocks exist I say the clock is not usable (but print its numbers).
Nothing else is changed.
