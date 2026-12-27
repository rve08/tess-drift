"""Audit every saved ASAS-3 catalogue/light-curve file against its requested star.

Claude1 message 04:00 UTC: the ASAS-3 server can mix up simultaneous answers.
Compare the #ra/#dec headers of the matched ASAS-3 block (and the query
coordinate echoed by asas_cat_input) with the Gaia star position.
"""
from __future__ import annotations

import glob
import json
import pathlib
import re

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
ROOT = CACHE / "asas3"


def sep_arcsec(ra1, dec1, ra2, dec2):
    c = np.radians(0.5 * (dec1 + dec2))
    return 3600.0 * np.hypot((ra1 - ra2) * np.cos(c), dec1 - dec2)


def parse_lc_blocks(path):
    blocks = []
    cur = None
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("#dataset="):
            if cur is not None:
                blocks.append(cur)
            cur = {}
            continue
        if cur is None:
            continue
        if ln.startswith("#ra="):
            parts = ln.split("=", 1)[1].split()
            cur["ra_h"] = float(parts[0])
        elif ln.startswith("#dec="):
            parts = ln.split("=", 1)[1].split()
            cur["dec"] = float(parts[0])
        elif ln.startswith("#cra="):
            parts = ln.split("=", 1)[1].split()
            cur["ra_h"] = float(parts[0])
        elif ln.startswith("#cdec="):
            parts = ln.split("=", 1)[1].split()
            cur["dec"] = float(parts[0])
        elif ln.startswith("#desig="):
            cur["desig"] = ln.split("=", 1)[1].strip()
    if cur is not None:
        blocks.append(cur)
    return blocks


def main():
    sel = pd.read_csv(CACHE / "sample_selected.csv", low_memory=False)
    coords = {str(int(r.source_id)): (float(r.gs_ra), float(r.gs_dec))
              for _, r in sel.iterrows()}
    raw = pd.read_csv(CACHE / "sample_raw.csv", usecols=["source_id", "gs_ra", "gs_dec"],
                     low_memory=False)
    for _, r in raw.drop_duplicates("source_id").iterrows():
        coords.setdefault(str(int(r.source_id)), (float(r.gs_ra), float(r.gs_dec)))

    rows = []
    lc_mismatch = []
    cat_mismatch = []
    for sdir in sorted(ROOT.iterdir()):
        if not sdir.is_dir():
            continue
        sp = sdir / "state.json"
        if not sp.exists():
            continue
        try:
            st = json.loads(sp.read_text(encoding="utf-8"))
        except Exception:
            continue
        sid = str(st.get("source_id"))
        if sid not in coords:
            continue
        ra0, dec0 = coords[sid]
        row = {"source_id": sid, "forced_control": st.get("source_id") in
               [5404908173836312448, 5593826360487373696, 427087807010098048],
               "status": st.get("status"), "asas_id": st.get("asas_id"),
               "state_sep": st.get("sep_arcsec")}
        cp = sdir / "catalog.html"
        if cp.exists() and cp.stat().st_size > 50:
            txt = cp.read_text(encoding="utf-8", errors="replace")
            m = re.search(r'TARGET="data_plot">\s*([-+0-9.]+)\s+([-+0-9.]+)\s*</a>', txt)
            if m:
                ra_q = float(m.group(1)) * 15.0
                dec_q = float(m.group(2))
                sepq = sep_arcsec(ra0, dec0, ra_q, dec_q)
                row["cat_query_sep"] = sepq
                if sepq > 5.0:
                    cat_mismatch.append((sid, sepq, st.get("status")))
            else:
                row["cat_query_sep"] = None
        lp = sdir / "lc.txt"
        if lp.exists() and lp.stat().st_size > 100:
            blocks = parse_lc_blocks(lp)
            wanted = st.get("asas_id")
            bm = [b for b in blocks if b.get("desig") == wanted and "ra_h" in b]
            if bm:
                b = bm[0]
                seplc = sep_arcsec(ra0, dec0, b["ra_h"] * 15.0, b["dec"])
                row["lc_header_sep"] = seplc
                row["lc_header_ra_deg"] = b["ra_h"] * 15.0
                row["lc_header_dec"] = b["dec"]
                if seplc > 30.0:
                    lc_mismatch.append((sid, wanted, seplc, st.get("status")))
            else:
                row["lc_header_sep"] = None
            # closest block of any designation in this file to the star
            seps = [sep_arcsec(ra0, dec0, b["ra_h"] * 15.0, b["dec"])
                    for b in blocks if "ra_h" in b and "dec" in b]
            row["lc_any_block_min_sep"] = float(min(seps)) if seps else None
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(CACHE / "asas3_audit.csv", index=False)
    summ = {
        "states_audited": len(df),
        "with_catalog_query_coord": int(df.cat_query_sep.notna().sum()),
        "cat_query_mismatch_gt5arcsec": len(cat_mismatch),
        "with_lc_txt": int(df.lc_header_sep.notna().sum()),
        "lc_with_matching_header_block": int((df.lc_header_sep <= 30.0).sum()),
        "lc_header_mismatch_gt30arcsec": len(lc_mismatch),
        "lc_matched_no_header_block": int((df.lc_header_sep.isna() &
                                           df.asas_id.notna()).sum()),
        "lc_files_any_block_near_star_le30": int(
            (pd.to_numeric(df.lc_any_block_min_sep, errors="coerce") <= 30.0).sum()),
        "lc_files_no_block_near_star_gt30": int(
            (pd.to_numeric(df.lc_any_block_min_sep, errors="coerce") > 30.0).sum()),
        "lc_no_block_wrong_star_examples": df.loc[
            pd.to_numeric(df.lc_any_block_min_sep, errors="coerce") > 30.0,
            ["source_id", "asas_id", "status", "lc_any_block_min_sep"]].head(20).to_dict("records"),
        "max_cat_query_sep": float(df.cat_query_sep.max()) if len(df) else None,
        "max_lc_header_sep": float(df.lc_header_sep.max()) if len(df) else None,
        "cat_mismatch_examples": cat_mismatch[:20],
        "lc_mismatch_examples": lc_mismatch[:20],
    }
    (CACHE / "asas3_audit_summary.json").write_text(json.dumps(summ, indent=2), encoding="utf-8")
    print(json.dumps(summ, indent=2)[:4000])


if __name__ == "__main__":
    main()
