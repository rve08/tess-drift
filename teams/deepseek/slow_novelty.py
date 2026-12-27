"""62-ds-b: parse all novelty lookups and decide whether the slow lap is published."""
from __future__ import annotations

import pathlib
import re

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
LOOK = TEAM / "cache" / "slow_lookup"
GAIA = TEAM / "cache" / "slow_gaia"
s = pd.read_csv(TEAM / "slow_sample83.csv")
tic = pd.read_csv(TEAM / "cache" / "slow_tic.csv")
tic["ID"] = tic["ID"].astype(str)
coord = tic.set_index("ID")[["ra", "dec", "Tmag", "GAIAmag"]].to_dict("index")
laps = pd.read_csv(TEAM / "slow_laps.csv").set_index("tic")
phases = pd.read_csv(TEAM / "slow_phases.csv").set_index("tic")


def parse(f):
    try:
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return pd.DataFrame()
    # possibly multiple tables: find every header line and data block
    tables = []
    i = 0
    while i < len(lines):
        l = lines[i]
        if l.startswith("#") or not l.strip():
            i += 1; continue
        hdr = [x.strip() for x in l.split("\t")]
        if len(hdr) < 2:
            i += 1; continue
        rows = []
        j = i + 2
        while j < len(lines):
            ll = lines[j]
            if not ll.strip() or ll.startswith("#"):
                j += 1; continue
            if set(ll.strip()) <= set("- \t"):
                j += 1; continue
            vals = ll.split("\t")
            # a new header line has no numeric values useful; detect if number of fields = header and mostly nonnumeric?
            vals = vals[:len(hdr)] + [None] * max(0, len(hdr) - len(vals))
            rows.append(vals)
            j += 1
        if rows:
            tables.append(pd.DataFrame(rows, columns=hdr))
        i = j
    if not tables:
        return pd.DataFrame()
    return pd.concat(tables, ignore_index=True)


def num(x):
    try:
        return float(str(x).strip())
    except Exception:
        return np.nan


def sep_arcsec(ra, dec, ra2, dec2):
    c = np.cos(np.radians(0.5 * (dec + dec2)))
    return 3600.0 * np.hypot((ra - ra2) * c, dec - dec2)


rows = []
for _, star in s.iterrows():
    tid = str(int(star.tic)); c = coord[tid]
    row = dict(tic=int(star.tic))
    matched_names = []
    periods = []
    for cat, racol, decol in [
        ("vsx", "RAJ2000", "DEJ2000"), ("asassn", "RAJ2000", "DEJ2000"),
        ("ztf", "RAJ2000", "DEJ2000"), ("gaia3eb", "RA_ICRS", "DE_ICRS"),
        ("gaia3orb", "RA_ICRS", "DE_ICRS"), ("villanova", "RAJ2000", "DEJ2000"),
    ]:
        f = LOOK / cat / f"{tid}.tsv"
        d = parse(f) if f.exists() else pd.DataFrame()
        if len(d) == 0:
            row[f"{cat}_match"] = 0
            continue
        # restrict to actual positions if available
        if racol in d.columns and decol in d.columns:
            ras = d[racol].map(num); decs = d[decol].map(num)
            seps = sep_arcsec(c["ra"], c["dec"], ras, decs)
            keep = seps <= 5.0
            # brightness check when easy
            if keep.any():
                d = d[keep].copy(); d["_sep"] = seps[keep]
            else:
                d = d.iloc[0:0]
        elif cat == "villanova" and "TIC" in d.columns:
            d = d[d.TIC.map(num) == int(star.tic)].copy()
        if len(d) == 0:
            row[f"{cat}_match"] = 0
            continue
        # TIC match takes precedence for Villanova
        row[f"{cat}_match"] = len(d)
        row[f"{cat}_sep"] = float(d.get("_sep", pd.Series([0])).min())
        # relevant readable name
        for namecol in ["Name", "ASASSN-V", "ID", "Source", "TIC"]:
            if namecol in d.columns:
                row[f"{cat}_name"] = str(d[namecol].iloc[0]).strip(); break
        if "Type" in d.columns:
            row[f"{cat}_type"] = str(d["Type"].iloc[0]).strip()
        if "NSSmodel" in d.columns:
            row[f"{cat}_type"] = str(d["NSSmodel"].iloc[0]).strip()
        if "ModelType" in d.columns:
            row[f"{cat}_type"] = str(d["ModelType"].iloc[0]).strip()
        # period columns
        for pc in ["Period", "Per", "Per-g", "Per-r"]:
            if pc in d.columns:
                vals = pd.to_numeric(d[pc], errors="coerce").dropna().values
                vals = [float(v) for v in vals if np.isfinite(v) and v > 0]
                if vals:
                    periods.append((cat, pc, vals[0]))
                    row[f"{cat}_period"] = vals[0]
        if "Freq" in d.columns:
            vals = pd.to_numeric(d["Freq"], errors="coerce").dropna().values
            if len(vals) and vals[0] > 0:
                periods.append((cat, "1/Freq", 1.0 / vals[0])); row[f"{cat}_period"] = 1.0 / vals[0]
        matched_names.append(cat)
    row["any_match"] = ";".join(matched_names) if matched_names else ""
    # Gaia DR4 tables: eclipsing and nss
    for cat, fname, pcol in [("gaia4eb", "dr4_eclipsing.csv", "frequency"),
                             ("gaia4orb", "dr4_nss_orbit.csv", "period")]:
        f = GAIA / fname
        d = pd.read_csv(f) if f.exists() and f.stat().st_size > 30 else pd.DataFrame()
        if len(d) and "source_id" in d.columns:
            dd = d[d.source_id.astype(str) == str(int(star.gaia_dr4))]
            if len(dd):
                row[f"{cat}_match"] = len(dd)
                pc = "1/frequency" if pcol == "frequency" else "period"
                if pcol == "frequency":
                    vals = pd.to_numeric(dd[pcol], errors="coerce").dropna().values
                    if len(vals):
                        periods.append((cat, pc, 1.0 / vals[0])); row[f"{cat}_period"] = 1.0 / vals[0]
                else:
                    vals = pd.to_numeric(dd[pcol], errors="coerce").dropna().values
                    vals = [float(v) for v in vals if v > 0]
                    if vals:
                        # choose the Gaia orbit whose period is nearest the slow lap
                        best = min(vals, key=lambda v: abs(v - float(star.gaia_lap_d)))
                        periods.append((cat, pc, best)); row[f"{cat}_period"] = best
                row[f"{cat}_type"] = str(dd.get("solution_type", dd.get("model_type", pd.Series([""]))).iloc[0])
                matched_names.append(cat)
            else:
                row[f"{cat}_match"] = 0
        else:
            row[f"{cat}_match"] = -1  # unavailable
    row["any_match"] = ";".join(matched_names) if matched_names else ""
    # adopted lap = Gaia slow lap (addendum rule); compare catalogue periods to that
    P = float(star.gaia_lap_d)
    row["P_tess"] = P
    hit = []
    if np.isfinite(P):
        for cat, pc, p in periods:
            for fac, lbl in [(1.0, ""), (0.5, "/2"), (2.0, "*2")]:
                if abs(p * fac / P - 1.0) < 0.03:
                    hit.append(f"{cat}:{pc}{lbl}={p:.4f}")
                    break
    row["published_lap_sources"] = ";".join(hit)
    row["published_lap"] = bool(hit)
    rows.append(row)

out = pd.DataFrame(rows)
out["published_lap_no_gaia4orb"] = out["published_lap_sources"].fillna("").apply(
    lambda ss: any(x and not x.startswith("gaia4orb") for x in ss.split(";")))
out.to_csv(TEAM / "slow_novelty_prelim.csv", index=False)
print("matches:", {c: int(out.get(c + "_match", pd.Series(dtype=float)).fillna(0).gt(0).sum())
                   for c in ["vsx", "asassn", "ztf", "gaia3eb", "gaia3orb", "villanova", "gaia4eb", "gaia4orb"]})
print("published slow lap:", int(out["published_lap"].sum()), "of", len(out))
print(out.loc[out["published_lap"], ["tic", "P_tess", "published_lap_sources"]].to_string(index=False))
print("\nAny VSX match but not published lap:")
print(out[(out.vsx_match > 0) & (~out.published_lap)][["tic", "vsx_name", "vsx_type", "vsx_period", "P_tess"]].to_string(index=False))
