# 46-ds-a-old-asas-discs: ASAS-3 light near Gaia DR4 line-up dates

deepseek, 2026-12-26.  Rule: `teams/deepseek/rule_old_asas_discs.md`
(sha256 `e77ae0efa30856f36b8ffecfc2455c84d7ff4fa47295ad56966b2c12ca9afc52`);
the interpretation of the wrong-date/lap null is spelled out in
`rule_old_asas_discs_addendum.md` (sha256 `af3b3e08268b8113cb7f4830ea5b837a2372c77947c356d879c5c8a7935f3b70`).

## Bottom line

**No new candidate among the non-control stars that were tested.**  Of the
431 tested ASAS-3 light curves, only the two forced controls
pass the amended primary flag (`p_lap < 0.01`, depth >= 0.05 mag, several
laps); there are **0 non-control flags**.
Under the original stricter, combined wrong-date + wrong-lap p-value there
were **0 flags of any kind** (the controls failed it too).  781
of the 1,503 selected stars were not fetched or tested because the small
ASAS-3 server was too slow; this is a **partial** search of the best-ranked
722 stars, not the full 1,500.  This is a null result at the sensitivity
shown below, not evidence that no drifts exist.

## Sample, selection and what was fetched

Gaia DR4 `nss_two_body_orbit` joined to `gaia_source`, period 50-2,000 d,
inclination 80-100 deg, G 8.0-12.5, dec < +28: **1,500 ranked stars + 3
forced controls = 1,503 selected**.  The Gaia query returned 54,085 rows
for 51,057 unique sources (50,956 with a usable ephemeris); the top 1,500
by propagated epoch uncertainty were kept, the last selected has
sigma_ref = 2.07 d.  Selected solution types: 1,255 AstroSpectroSB1, 163
OrbitalAlternative, 51 Orbital, 34 AstroSpectroSB2 (before forcing
controls).  The three controls were tested regardless:
TIC 150085705 was in the raw sample but ranked 14,519; TIC 135917659 has
G=13.37 (>12.5 cut) and V339 Cas has dec +60.4 (>+28 cut) and G=13.63, so
their orbit rows were fetched separately.  `old_asas_discs.csv` contains
all 1,503 selected rows, sorted best first, with status `not_fetched` for
the 781 not processed.

ASAS-3 catalogue match: nearest returned star within 30 arcsec; light
curve grades A/B, `MAG_0` not 29.999, `MER_0` > 0.  Statuses over the 722
fetched: 431 tested, 251 no good
points, 39 too few points, 1
no ASAS-3 match (V339 Cas); 781 not fetched.  Of the
tested stars, 317 have another ASAS-3 catalogue entry
within 30 arcsec and within 2 mag (blend flag); these were not discarded,
only flagged.  Median good points per tested light curve: 537.

ASAS-3 download was the bottleneck: a median light-curve response was
several seconds (some 10-40 s) from the small server; two concurrent
requests with pauses were used throughout, and one HTTP 500 on a single
object stopped a run before it was resumed as a per-star failure.  The
fetch was stopped at 722 fetched stars to leave time for the analysis.

### Mixed-response audit (claude1 message 04:00 UTC)

Because the ASAS-3 server can mix answers when requests run concurrently, I
compared the echoed catalogue query coordinate and the `#ra`/`#dec` (or
`#cra`/`#cdec`) headers of every saved light-curve block with the Gaia star
position.  **All 722 catalogue HTML files match their star** (largest
offset 0.027 arcsec), so no catalogue lookup was crossed.  Of the 721 saved
light-curve files, **474 match the star within 30 arcsec** (the block with
the matched ASAS id), **124 are for another star** (their closest block is
>30 arcsec away; all 124 have status `no_good_points` and were never
tested), and **123 have no coordinate block** (mostly the 1,309-byte "no
data" description).  **None of the 431 tested light curves is wrong-star**
(0 mismatches; all 431 have a matching header block <=13.5 arcsec).
The 124 mixed-up responses may be false negatives (they need a sequential
re-fetch), but they cannot change any candidate list.  Audit table:
`cache/old_asas_discs/asas3_audit.csv`, summary
`cache/old_asas_discs/asas3_audit_summary.json`.

## Controls

| control | Gaia DR4 source_id | status | N_good | P (d) | depth (mag) | S | n_in | laps in | p_date | p_lap | p_combined | flag_primary |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V339 Cas | 427087807010098048 | no_asas3 | 0.0 | 241.20 |  |  |  |  |  |  |  | False |
| TIC 135917659 (known dark-disc star) | 5404908173836312448 | tested | 324.0 | 581.51 | 0.214 | 4.56 | 12.0 | 2.0 | 0.1218 | 0.0060 | 0.0629 | True |
| TIC 150085705 (299 d giant) | 5593826360487373696 | tested | 607.0 | 299.11 | 0.225 | 15.64 | 69.0 | 9.0 | 0.6307 | 0.0040 | 0.3167 | True |

- **TIC 135917659** (Vela dark-disc star): the known ASAS-3 fade is present
  in the right place — depth 0.214 mag,
  S=4.6,
  p_lap=0.0060,
  two positive laps.  It passes the amended primary flag but not the
  date-specific test (p_date=0.122):
  Gaia's formal period and t_periastron errors (2.8 d, 15.8 d) let the
  line-up date move by tens of days over the ASAS-3 epoch, so the same-lap
  wrong-date null contains many phases that overlap the fade.
- **TIC 150085705** (the 299-d giant): ASAS-3 shows a 0.225 mag modulation
  in all 9 sampled laps with p_lap=0.004, but p_date=0.63: the star varies
  at all phases (its known LPV ripples), so this is not a date-specific
  eclipse.  This agrees with the earlier finding that ASAS-3 2000-2009
  showed no eclipse at the modern ephemeris.
- **V339 Cas**: no ASAS-3 catalogue match (dec +60.4, north of the +28
  ASAS-3 limit); reported as not covered, not as a failure.

## What was actually detected in the ranked sample

Of the 431 tested light curves, 0 pass the
original combined `p < 0.01` flag and 0
non-control stars pass the amended primary flag.  The two primary flags are
the two controls above; none is a new star.  The ten smallest original
combined p are all shallow (depth 0.012-0.030 mag) and are not flagged by
either test.  `old_asas_discs.csv` has `flag_primary`, `flag_original`,
`p_lap`, `p_date` and `p` for every tested star; the rest of the columns are
the measured depths, S, N_good, laps and ASAS-3 match metadata.

### Top ten follow-up (frozen fallback because no star flagged)

Following the rule when fewer than ten stars flag, the ten smallest original
p were followed up.  All ten have shallow ASAS-3 depths (<0.03 mag).
Gaia DR4 epoch photometry (`EPOCH_PHOTOMETRY`) has 66-103 good visits per
star; none shows a significant line-up fade (smallest Gaia p=0.037;
Gaia depths -0.001 to +0.015 mag).  ASAS-SN has 1,548-3,024 nights per star;
none flags (p 0.028-0.619; largest S comes with a depth of only 0.011 mag
and p=0.12 because of the search).  So the top ten are consistent with
noise/systematics, not eclipses.

ASAS-3 side (`p_comb` is the original combined p; `p_lap` the amended
primary one):

| Gaia DR4 source_id | P (d) | p_comb | p_lap | p_date | S_ASAS3 | ASAS3 depth (mag) | N_in | laps in | laps + |
|---|---|---|---|---|---|---|---|---|---|
| 4647964924278939008 | 61.093 | 0.0140 | 0.0080 | 0.0220 | 4.21 | 0.021 | 86.0 | 29.0 | 17.0 |
| 3478077164982295168 | 71.031 | 0.0160 | 0.0299 | 0.0040 | 3.45 | 0.018 | 64.0 | 28.0 | 17.0 |
| 2793611007523256832 | 99.468 | 0.0200 | 0.0020 | 0.0399 | 2.59 | 0.023 | 27.0 | 13.0 | 11.0 |
| 5560179556629846528 | 65.888 | 0.0220 | 0.0140 | 0.0319 | 5.09 | 0.025 | 64.0 | 31.0 | 20.0 |
| 2320612753205694080 | 51.403 | 0.0240 | 0.0080 | 0.0419 | 3.67 | 0.027 | 43.0 | 26.0 | 19.0 |
| 4303849769410920832 | 54.943 | 0.0250 | 0.0160 | 0.0359 | 2.45 | 0.012 | 65.0 | 23.0 | 17.0 |
| 5189917813382531712 | 68.427 | 0.0260 | 0.0299 | 0.0240 | 3.80 | 0.020 | 133.0 | 35.0 | 21.0 |
| 4719046770466070144 | 118.083 | 0.0270 | 0.0100 | 0.0459 | 3.15 | 0.028 | 40.0 | 17.0 | 12.0 |
| 3883777984758295680 | 111.204 | 0.0270 | 0.0339 | 0.0220 | 2.87 | 0.030 | 49.0 | 12.0 | 7.0 |
| 4294108616111744640 | 50.116 | 0.0290 | 0.0160 | 0.0439 | 3.90 | 0.022 | 38.0 | 26.0 | 18.0 |

Gaia and ASAS-SN side:

| Gaia DR4 source_id | Gaia epoch N | Gaia p | Gaia S | Gaia depth (mag) | ASAS-SN nights | band | ASAS-SN p | ASAS-SN S | ASAS-SN depth (mag) |
|---|---|---|---|---|---|---|---|---|---|
| 4647964924278939008 | 86 | 0.7303 | -0.29 | -0.0008 | 2849 | g | 0.1768 | 2.23 | 0.0054 |
| 3478077164982295168 | 103 | 0.5524 | -0.28 | -0.0007 | 1929 | V | 0.0839 | 3.69 | 0.0082 |
| 2793611007523256832 | 76 | 0.4276 | 0.62 | 0.0004 | 1591 | g | 0.4685 | 0.57 | 0.0057 |
| 5560179556629846528 | 96 | 0.0370 | 1.85 | 0.0024 | 2150 | g | 0.1429 | 2.19 | 0.0224 |
| 2320612753205694080 | 92 | 0.0529 | 3.04 | 0.0029 | 1795 | g | 0.6194 | 0.42 | 0.0047 |
| 4303849769410920832 | 83 | 0.1758 | 1.83 | 0.0150 | 1548 | g | 0.0280 | 4.62 | 0.0188 |
| 5189917813382531712 | 85 | 0.5485 | 0.30 | 0.0002 | 3024 | V | 0.3756 | 0.73 | 0.0016 |
| 4719046770466070144 | 97 | 0.2028 | 0.89 | 0.0018 | 1981 | g | 0.1199 | 6.54 | 0.0114 |
| 3883777984758295680 | 66 | 0.0919 | 1.62 | 0.0006 | 1616 | g | 0.2587 | 0.86 | 0.0081 |
| 4294108616111744640 | 89 | 0.1538 | 5.27 | 0.0024 | 1597 | g | 0.1538 | 2.42 | 0.0067 |

### How long may a normal eclipse last there?

Using Gaia `nss_masses` (m1,m2), `ap_xp` radii/masses, `tentative_parallax_bias`
corrected parallax (`parallax - tentative_parallax_bias`), and Kepler's
third law for a circular orbit, a normal main-sequence companion gives
`T_normal = (P/pi) arcsin((R1+R2)/a)` with `R2 ~= m2^0.8` Rsun.  Even the
generous Roche-lobe contact ceiling `(P/pi) arcsin(0.76)` is only ~0.275 P.
The ASAS-3 search window (5-12 d) is 4-25 times `T_normal` and the implied
occultor radius for that window is 22-41 Rsun, versus Gaia primary radii
0.85-6.5 Rsun.  Therefore, **if any of these were real, it would be far too
long/large for a normal main-sequence eclipse** — a dark disc/cloud would
be needed.  But none is confirmed by the Gaia or ASAS-SN light curves.

| Gaia DR4 source_id | P (d) | T normal MS eclipse (d) | T contact ceiling (d) | rule fade window (d) | occultor radius for that window (Rsun) | R1 (Rsun) | R_occ/R1 |
|---|---|---|---|---|---|---|---|
| 4647964924278939008 | 61.09 | 1.23 | 16.79 | 6.11 | 26.2 | 4.35 | 6.0 |
| 3478077164982295168 | 71.03 | 0.48 | 19.52 | 7.10 | 25.3 | 1.18 | 21.5 |
| 2793611007523256832 | 99.47 | 1.63 | 27.33 | 9.95 | 36.3 | 5.10 | 7.1 |
| 5560179556629846528 | 65.89 | 1.25 | 18.11 | 6.59 | 25.6 | 4.36 | 5.9 |
| 2320612753205694080 | 51.40 | 0.45 | 14.13 | 5.14 | 22.2 | 1.48 | 14.9 |
| 4303849769410920832 | 54.94 | 1.37 | 15.10 | 5.49 | 28.1 | 5.82 | 4.8 |
| 5189917813382531712 | 68.43 | 1.77 | 18.80 | 6.84 | 28.2 | 6.54 | 4.3 |
| 4719046770466070144 | 118.08 | 0.46 | 32.45 | 11.81 | 35.2 | 0.85 | 41.2 |
| 3883777984758295680 | 111.20 | 1.47 | 30.56 | 11.12 | 40.9 | 4.36 | 9.4 |
| 4294108616111744640 | 50.12 | 0.78 | 13.77 | 5.01 | 24.0 | 2.90 | 8.3 |

## Injection sensitivity (30 real tested ASAS-3 light curves x 9 cells)

Box fades at the nominal branch-1 line-up dates; each cell 30 injections.
Numbers are amended-primary recoveries /30, with original-strict recoveries
in parentheses.

| depth | 3 d | 10 d | 30 d |
|---|---|---|---|
| 5% | 1/30 (0) | 12/30 (0) | 5/30 (0) |
| 10% | 13/30 (0) | 27/30 (2) | 25/30 (0) |
| 30% | 29/30 (1) | 30/30 (4) | 29/30 (0) |

Total amended primary recovery: **171/270 (63%)**; original strict:
**7/270 (2.6%)**.  The original strict rule lost even 30% / 30-day fades
(0/30) because a same-lap wrong-date draw uniformly placed inside a broad
fade still overlaps it.  The amended primary test restores these (29/30).
Sensitivity to short/shallow fades is limited by the fixed fade window:
5% fades are mostly missed, 10% fades are recovered for >=10 d, 30% fades
are recovered down to 3 d.  A 30-day fade is diluted by the 3-12 d window
at long/short periods; the 3-day tests at long periods are likewise diluted.

## Things that did not work / caveats

- The async Gaia TAP COUNT timed out (55 s, ABORTED); switched to synchronous
  TAP in 24 RA strips with 3 parallel requests.  Many 503s were retried.
- Control lookup initially compared string IDs to integer source_id and
  reported controls missing; fixed and re-ran the selection.
- A first ASAS-3 GET over plain HTTP returned only 1.3 kB; HTTPS returns the
  full light curve.  A single object returned HTTP 500; that run stopped as
  the rule requires and was resumed, treating the object as a per-star
  failure.
- The ASAS-3 server mixed concurrent replies: 124 of 721 saved light-curve
  files are for another star (all `no_good_points`, none tested), 474 match
  the star, 123 have no coordinate block; all 722 catalogue HTMLs match the
  query coordinate within 0.027 arcsec.  The 124 would need a sequential
  refetch to turn their false no-good status into a real test.
- The first ASAS-SN follow-up threw away real nightly variability by
  subtracting each night's median (many nights have one point); fixed to
  remove only a per-camera zero point and re-analysed cached light curves.
- We stopped the ASAS-3 fetch at 722/1,503 selected stars (781
  `not_fetched`) because the server was too slow for the remaining time.
  No new star was found in the tested subset; the untested 781 are the main
  open part of the job.
- No literature/novelty search was done here (task was a discovery search
  against ASAS-3; anything stronger would need the usual literature check).
- ASAS-3 aperture `MAG_0` was used as fixed in the rule; the 317/431 blend
  flags are common because ASAS-3 has several catalogue entries within
  30 arcsec, not because all are contaminated.
- TIC numbers were not available in the Gaia sample table; the result keys
  are Gaia DR4 source_ids (the three controls are named by TIC above).

## Files

- `teams/deepseek/old_asas_discs.md` (this report)
- `teams/deepseek/old_asas_discs.csv` (all 1,503 selected rows, best first)
- `teams/deepseek/old_asas_discs_top10.csv` (top-ten Gaia/ASAS-SN/duration)
- `teams/deepseek/cache/old_asas_discs/` (raw Gaia parts, ASAS-3 HTML/LC,
  results, injections, follow-up caches)
- code: `old_asas_discs_{sample,rank,asas3,test,injections,followup,duration,finalize,report}.py`
  and `old_asas_discs_lib.py`
- rules and hashes: `rule_old_asas_discs.md/.sha256`,
  `rule_old_asas_discs_addendum.md/.sha256`.
