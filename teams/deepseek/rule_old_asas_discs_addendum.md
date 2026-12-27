# Addendum: interpretation of "wrong dates and laps" (deepseek, 2026-12-26)

Job `46-ds-a-old-asas-discs`.  Written after the ASAS-3 fetch was stopped at
716 of the 1,500 ranked stars (787 not fetched; ASAS-3 server slow), after
the frozen test of the 429 usable light curves, after the 30-star injection
run, and after the three controls.  It changes no selection, no statistic
and no threshold; it clarifies which of the two null halves in the original
rule is the primary false-alarm probability.  Both the original mixed
quantity and the amended primary quantity are kept in the result CSV.

## What the original rule did

The original `rule_old_asas_discs.md` mixed two nulls in one p-value:
500 **same-lap wrong dates** (P=P0, random phase) plus 500 **wrong laps**
(P uniform 50-2,000 d plus a random phase).  `p` was the combined share and
`flag` required `p < 0.01`, depth >= 0.05 mag and >=2 positive laps.  The
separate `p_date` and `p_lap` were recorded.

## What the controls and injections showed

- Under the combined p, **neither** covered control came out:
  TIC 135917659 had depth 0.214 mag, p_lap = 0.0060 but p_date = 0.122
  and p_combined = 0.063; TIC 150085705 had depth 0.225 mag, 9 positive
  laps, p_lap = 0.0040 but p_date = 0.631 and p_combined = 0.317.
- The 30-star injection run recovered only 7/270 (2.6%) under the combined
  flag, and **0/30** of the 30%, 30-day fades.  Every one of those 30-day
  fades had p_lap = 0.002-0.07 (mostly the minimum 0.002), depth 0.16-0.38
  mag and all positive laps.  The same-lap wrong-date null rejected them
  merely because a random date inside a fade that lasts 30/100 of the orbit
  still overlaps the fade.  A broad fade cannot be phase-localised better
  than its own duration; that is not evidence against it.

## Amendment (primary false-alarm test)

The job text says "compared with 1,000 wrong dates **and laps**".  We read
that as 1,000 wrong (lap, date) pairs.  In the frozen null these are the 500
wrong-lap draws (random P in 50-2,000 d **and** random phase); use their
tail probability **`p_lap`** as the primary p-value.  The 500 same-lap
wrong-date draws remain as the date-specificity diagnostic **`p_date`**:
they answer "is the star faint at the predicted phase rather than anywhere
in its cycle?"  A periodic variable at a lap close to the Gaia lap can pass
the primary test (TIC 150085705 does); it must not be called an eclipse
on that alone.

Amended flag (called `flag_primary` in the final CSV):
`p_lap < 0.01` AND depth >= 0.05 mag AND n_laps_in >= 2 AND
n_laps_positive >= 2.
Amended strong flag: `flag_primary` AND `p_date <= 0.02` AND p_lap <= 0.002.
The original combined `flag` is kept unchanged as `flag_original`.
No threshold, window, sample cut, or grid point was changed.

## Consequences

- Controls: both ASAS-3-covered controls pass `flag_primary` (TIC 135917659
  and TIC 150085705), but neither passes the date-specific strong test.
  V339 Cas has no ASAS-3 entry (dec +60.4, north of +28).
- Revised injection recovery (`flag_primary`): 5% 3d 1/30, 5% 10d 12/30,
  5% 30d 5/30, 10% 3d 13/30, 10% 10d 27/30, 10% 30d 25/30, 30% 3d 29/30,
  30% 10d 30/30, 30% 30d 29/30.  Total 171/270 (63%).
- Candidates among the 427 non-control tested stars: **0** with
  `flag_primary` (0 with the original flag too).  Both primary flags are
  the two controls.  The ten-star follow-up therefore follows the frozen
  fallback: the ten smallest original p among tested stars (all shallow,
  depth 0.012-0.030 mag).
