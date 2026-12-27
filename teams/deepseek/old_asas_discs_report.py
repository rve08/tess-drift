"""Render old_asas_discs.md from the saved final tables."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"


def md(df, cols, headers=None, fmt=None):
    if headers is None:
        headers = cols
    fmt = fmt or {}
    lines = ["| " + " | ".join(str(x) for x in headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r.get(c, "")
            if pd.isna(v):
                s = ""
            elif c in fmt and callable(fmt[c]):
                s = fmt[c](v)
            elif c in fmt:
                try:
                    s = fmt[c].format(v) if "{" in str(fmt[c]) else format(v, fmt[c])
                except Exception:
                    s = str(v)
            else:
                s = str(v)
            cells.append(s.replace("|", "/"))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main():
    out = pd.read_csv(TEAM / "old_asas_discs.csv", low_memory=False)
    summ = json.loads((CACHE / "final_summary.json").read_text())
    top = pd.read_csv(TEAM / "old_asas_discs_top10.csv", low_memory=False)
    inj = pd.read_csv(CACHE / "injections_summary.csv")
    for c in ["p", "p_lap", "p_date", "depth_mag", "S_obs", "n_laps_in",
              "n_laps_positive"]:
        if c in inj.columns:
            inj[c] = pd.to_numeric(inj[c], errors="coerce")
    inj["flag_primary"] = ((inj.p_lap < 0.01) & (inj.depth_mag >= 0.05) &
                           (inj.n_laps_in >= 2) & (inj.n_laps_positive >= 2))
    ctrl = out[out.forced_control.fillna(False).astype(bool)].copy()
    ctrl = ctrl.sort_values("source_id")
    ctrl["flag_primary"] = ctrl.flag_primary.fillna(False).astype(bool)
    controls = {
        5593826360487373696: "TIC 150085705 (299 d giant)",
        5404908173836312448: "TIC 135917659 (known dark-disc star)",
        427087807010098048: "V339 Cas",
    }
    ctrl["name"] = ctrl.source_id.map(controls)
    tested = out[out.status == "tested"]
    flags = out[out.flag_primary.fillna(False).astype(bool)]
    nonctrl_flags = flags[~flags.forced_control.fillna(False).astype(bool)]
    cnt = summ["status_counts"]

    ctrl_tbl = md(
        ctrl,
        ["name", "source_id", "status", "n_good", "P0", "depth_mag", "S_obs",
         "n_in", "n_laps_in", "p_date", "p_lap", "p", "flag_primary"],
        ["control", "Gaia DR4 source_id", "status", "N_good", "P (d)",
         "depth (mag)", "S", "n_in", "laps in", "p_date", "p_lap",
         "p_combined", "flag_primary"],
        {"P0": "{:.2f}", "depth_mag": "{:.3f}", "S_obs": "{:.2f}",
         "p_date": "{:.4f}", "p_lap": "{:.4f}", "p": "{:.4f}"})

    tt = top.copy()
    top1 = md(tt,
        ["source_id", "P0", "asas_p", "asas_p_lap", "asas_p_date", "asas_S",
         "asas_depth_mag", "asas_n_in", "asas_n_laps_in", "asas_n_laps_positive"],
        ["Gaia DR4 source_id", "P (d)", "p_comb", "p_lap", "p_date", "S_ASAS3",
         "ASAS3 depth (mag)", "N_in", "laps in", "laps +"],
        {"P0": "{:.3f}", "asas_p": "{:.4f}", "asas_p_lap": "{:.4f}",
         "asas_p_date": "{:.4f}", "asas_S": "{:.2f}",
         "asas_depth_mag": "{:.3f}"})
    top2 = md(tt,
        ["source_id", "gaia_n_good", "gaia_p", "gaia_S_obs", "gaia_depth_mag",
         "asassn_n_nights", "asassn_best_band", "asassn_p", "asassn_S_obs",
         "asassn_depth_mag"],
        ["Gaia DR4 source_id", "Gaia epoch N", "Gaia p", "Gaia S",
         "Gaia depth (mag)", "ASAS-SN nights", "band", "ASAS-SN p",
         "ASAS-SN S", "ASAS-SN depth (mag)"],
        {"gaia_p": "{:.4f}", "gaia_S_obs": "{:.2f}", "gaia_depth_mag": "{:.4f}",
         "asassn_p": "{:.4f}", "asassn_S_obs": "{:.2f}",
         "asassn_depth_mag": "{:.4f}"})
    top3 = md(tt,
        ["source_id", "P0", "T_normal_MS_days", "T_contact_ceiling_days",
         "rule_window_days", "R_occultor_at_rule_window_Rsun", "R1_used_Rsun",
         "R_occ_over_R1"],
        ["Gaia DR4 source_id", "P (d)", "T normal MS eclipse (d)",
         "T contact ceiling (d)", "rule fade window (d)",
         "occultor radius for that window (Rsun)", "R1 (Rsun)", "R_occ/R1"],
        {"P0": "{:.2f}", "T_normal_MS_days": "{:.2f}",
         "T_contact_ceiling_days": "{:.2f}", "rule_window_days": "{:.2f}",
         "R_occultor_at_rule_window_Rsun": "{:.1f}", "R1_used_Rsun": "{:.2f}",
         "R_occ_over_R1": "{:.1f}"})

    # injection grid
    cells = {}
    for _, r in inj.iterrows():
        k = (round(float(r.depth_pct) * 100), int(r.duration_d))
        a, b = cells.get(k, (0, 0))
        cells[k] = (a + int(bool(r.flag_primary)), b + int(bool(r.flag)))
    inj_tbl = ["| depth | 3 d | 10 d | 30 d |", "|---|---|---|---|"]
    for depth in [5, 10, 30]:
        row = []
        for dur in [3, 10, 30]:
            a, b = cells.get((depth, dur), (0, 0))
            row.append(f"{a}/30 ({b})")
        inj_tbl.append(f"| {depth}% | " + " | ".join(row) + " |")
    inj_tbl = "\n".join(inj_tbl)

    txt = f"""# 46-ds-a-old-asas-discs: ASAS-3 light near Gaia DR4 line-up dates

deepseek, 2026-12-26.  Rule: `teams/deepseek/rule_old_asas_discs.md`
(sha256 `e77ae0efa30856f36b8ffecfc2455c84d7ff4fa47295ad56966b2c12ca9afc52`);
the interpretation of the wrong-date/lap null is spelled out in
`rule_old_asas_discs_addendum.md` (sha256 `af3b3e08268b8113cb7f4830ea5b837a2372c77947c356d879c5c8a7935f3b70`).

## Bottom line

**No new candidate among the non-control stars that were tested.**  Of the
{summ['tested']} tested ASAS-3 light curves, only the two forced controls
pass the amended primary flag (`p_lap < 0.01`, depth >= 0.05 mag, several
laps); there are **{summ['primary_flags_noncontrol']} non-control flags**.
Under the original stricter, combined wrong-date + wrong-lap p-value there
were **0 flags of any kind** (the controls failed it too).  {summ['not_fetched']}
of the 1,503 selected stars were not fetched or tested because the small
ASAS-3 server was too slow; this is a **partial** search of the best-ranked
{summ['fetched_rows']} stars, not the full 1,500.  This is a null result at the sensitivity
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
the {summ['not_fetched']} not processed.

ASAS-3 catalogue match: nearest returned star within 30 arcsec; light
curve grades A/B, `MAG_0` not 29.999, `MER_0` > 0.  Statuses over the {summ['fetched_rows']}
fetched: {cnt.get('tested',0)} tested, {cnt.get('no_good_points',0)} no good
points, {cnt.get('too_few_points',0)} too few points, {cnt.get('no_asas3',0)}
no ASAS-3 match (V339 Cas); {summ['not_fetched']} not fetched.  Of the
tested stars, {summ['blend_tested']} have another ASAS-3 catalogue entry
within 30 arcsec and within 2 mag (blend flag); these were not discarded,
only flagged.  Median good points per tested light curve: {summ['median_n_good_tested']:.0f}.

ASAS-3 download was the bottleneck: a median light-curve response was
several seconds (some 10-40 s) from the small server; two concurrent
requests with pauses were used throughout, and one HTTP 500 on a single
object stopped a run before it was resumed as a per-star failure.  The
fetch was stopped at {summ['fetched_rows']} fetched stars to leave time for the analysis.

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

{ctrl_tbl}

- **TIC 135917659** (Vela dark-disc star): the known ASAS-3 fade is present
  in the right place — depth {float(ctrl.loc[ctrl.source_id==5404908173836312448,'depth_mag'].iloc[0]):.3f} mag,
  S={float(ctrl.loc[ctrl.source_id==5404908173836312448,'S_obs'].iloc[0]):.1f},
  p_lap={float(ctrl.loc[ctrl.source_id==5404908173836312448,'p_lap'].iloc[0]):.4f},
  two positive laps.  It passes the amended primary flag but not the
  date-specific test (p_date={float(ctrl.loc[ctrl.source_id==5404908173836312448,'p_date'].iloc[0]):.3f}):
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

Of the {summ['tested']} tested light curves, {summ['flag_original']} pass the
original combined `p < 0.01` flag and {summ['primary_flags_noncontrol']}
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

{top1}

Gaia and ASAS-SN side:

{top2}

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

{top3}

## Injection sensitivity (30 real tested ASAS-3 light curves x 9 cells)

Box fades at the nominal branch-1 line-up dates; each cell 30 injections.
Numbers are amended-primary recoveries /30, with original-strict recoveries
in parentheses.

{inj_tbl}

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
- We stopped the ASAS-3 fetch at {summ['fetched_rows']}/1,503 selected stars ({summ['not_fetched']}
  `not_fetched`) because the server was too slow for the remaining time.
  No new star was found in the tested subset; the untested {summ['not_fetched']} are the main
  open part of the job.
- No literature/novelty search was done here (task was a discovery search
  against ASAS-3; anything stronger would need the usual literature check).
- ASAS-3 aperture `MAG_0` was used as fixed in the rule; the {summ['blend_tested']}/{summ['tested']} blend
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
- code: `old_asas_discs_{{sample,rank,asas3,test,injections,followup,duration,finalize,report}}.py`
  and `old_asas_discs_lib.py`
- rules and hashes: `rule_old_asas_discs.md/.sha256`,
  `rule_old_asas_discs_addendum.md/.sha256`.
"""
    (TEAM / "old_asas_discs.md").write_text(txt, encoding="utf-8")
    print("wrote old_asas_discs.md", len(txt))


if __name__ == "__main__":
    main()
