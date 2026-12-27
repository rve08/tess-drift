# More TESS-pinned inner nodes: the other 106 bright stars

## Best new candidate

**TIC 156942196 = Gaia DR4 5564191915075707904** (G=10.02, parallax
1.618 mas, Pin=4.13274 d, outer P=2140.53 d, e=0.5919, i_out=128.59 deg,
Omega_out=89.17 deg). It is the **only one of the other 106 bright
stars that passes** the TESS-pinned inner-node test.

- Inner vector: **A_sin = 0.0620 +/- 0.0104 mas**, PA **97.6 deg**;
  **A_cos=0.0162 +/- 0.0187 mas** (0.87 sigma, consistent with zero).
  A_sin is ~5.9 sigma before error inflation.
- The null fit (Gaia 5-parameter astrometry + full outer orbit, no inner
  pair) had chi-square 169.5 for 58 dof (N=67 usable transits after
  masking eclipses). I inflated the Gaia errors by **1.709x** until the
  null fit had chi-square/dof=1; after inflation chi-square 58.0/58 and
  the inner fit 33.6/54, a Delta-chi-square of **24.4 for 4 parameters**.
- **20,000 fake clocks** (random trial periods 3--30 d, excluding
  +/-2% around Pin, with the same inflated errors and eclipse mask):
  none matched or exceeded the actual Delta-chi-square; **p =
  (0+1)/(Nfake+1) = 5.0e-5**, and **0 of 19,878** fake clocks passed
  both the chi-square and zero-cos shape tests.
- Mirror: the secondary depth is 0.057 mag against primary 0.116 mag,
  not shallow enough to identify which star is behind unambiguously.
  I therefore leave **both** mutual-inclination branches:
  **about 39 or 141 deg**. The outer orbit is i_out=128.59 deg and
  Omega_out=89.17 deg; with inner PA 97.6 deg the formula
  `cos i_mut = sin i_out cos(Omega_in-Omega_out)` gives 39.4 or 140.6
  deg. The mirror (and thus the >40-deg classification) is unsettled.

Rule fixed and hashed before opening the remaining epoch data:
`teams/deepseek/rule_more_tilts.md`,
SHA256 `bc9fe073b19be2a9cc7ef430c57195328f53d91024ff8a8b7d9dc435cb353355`.
I reused my own `pair_on_sky_all.py` model: joint Gaia 5-parameter
position/proper-motion/parallax + Gaia full outer Keplerian orbit
(P/e/Tperi from `nss_two_body_orbit`, Thiele-Innes orientation fitted)
+ TESS-pinned four-parameter inner model, with visits within 0.06
phase of either eclipse excluded. My earlier 35-star bright sample was
not re-measured; the 106 remaining stars of my 141-star sample were
newly downloaded from Gaia DR4 DataLink `EPOCH_ASTROMETRY`.

## The other 106 stars

Of the remaining **106**, all 106 had Gaia astrometry files and all106
were fitted with the same model:

- **1 PASS** (`5564191915075707904`, above), after stage-2 error
  inflation and 20,000 fake clocks;
- **105 failures**, with reasons recorded in
  `pair_on_sky_results/more_tilts_table.csv`: 93 no period-trial pass
  and A_sin<5 sigma; 10 no period-trial pass; 1 A_sin/Acos shape; 1
  A_cos too large plus A_sin weak. No star was silently dropped.

I did not proceed to the additional fainter stars beyond the106 in the
time available. Thus this is **106 new bright stars**, not the full
fainter extension allowed by the job. Their outer inclinations/distances
were not used to select them here; all came from my original bright
141-star selection.

## Tilt >40 deg versus chance

Using the five bright passes from `pair_on_sky.md` and Claude's
independent mirror decisions in `teams/claude/kill_nodes.md`:

| star | outer i (deg) | adopted mutual i (deg) | >40? |
|---|---:|---:|---|
| TIC 291145873 | 48.29 | 65 (58--73) | yes |
| TIC 333127661 | 103.92 | 46 or 134 (both branches >40) | yes |
| TIC 25923921 | 107.68 | 22 or 158 (mirror unresolved) | unresolved |
| TIC 309434176 | 94.61 | 17 (8--30) | no |
| DV Gru, TIC 265613590 | 91.78 | 11 (5--19) | no |
| new TIC 156942196 | 128.59 | 39 or 141 (mirror unresolved) | unresolved |

The definite count is therefore **2 of 6** (TIC 291145873 and TIC
333127661), with two unresolved mirrors each of which has one branch
above 40 deg. Even counting both of those as >40 gives **at most 4 of
6**, still below the chance expectation.

For a uniform random inner-node orientation the chance probability is
`P(i_mut>40)=1` for i_out=48.3 deg (all orientations exceed40),
0.556 (DV Gru), 0.558 (TIC 309434176), 0.579 (TIC 333127661), 0.595
(TIC 25923921) and 0.873 (the new candidate), summing to
**4.16 expected by chance**. The observed definite+max count is
**2--4, not more than chance**. There is therefore **no statistical
excess of >40-deg tilts** in this sample. In particular, the
TIC 291145873 65-deg case is real but its outer inclination is only
48 deg, for which every random node has i_mut>40 deg; it is not evidence
for a preference for large misalignment. The new candidate alone has
chance probability 0.873 of one of its two branches exceeding 40 deg
and its mirror is unresolved, so it does not change that conclusion.

## Files

- `pair_on_sky_results/more_tilts_table.csv` — all106 rows (status,
  p, vectors, chi-square, reason).
- `cache/more_tilts/remaining106.csv`, `remaining106_orbits.csv`.
- `cache/more_tilts_556_second.log` — inflated-error/20,000-clock run
  for the one pass.
- `cache/more_tilts_fit.log`, `cache/more_tilts_dl.log`.
