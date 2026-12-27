"""Round 1d: run the unchanged Round-1 PDCSAP pipeline on data/extended.csv.

Each star is checkpointed as JSON immediately after it is processed; only
then are that star's raw FITS files deleted from our own cache.  A rerun
skips stars that already have a checkpoint.  The measurement engine is the
same run_measure.process_star / timing_core code used for the pilot; only the
input catalogue path and infrastructure paths are switched.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import sys
import time
import traceback

import numpy as np
import pandas as pd

import run_measure as rm


TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM.parents[1]
CACHE = TEAM / "cache"
CATALOG = ROOT / "data" / "extended.csv"
LCDIR = CACHE / "lc"
CKPT = CACHE / "round1d_checkpoints"


def to_builtin(obj):
    if isinstance(obj, dict):
        return {str(k): to_builtin(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_builtin(v) for v in obj]
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, (np.ndarray,)):
        return obj.tolist()
    if isinstance(obj, float) and not np.isfinite(obj):
        return None
    return obj


def save_checkpoint(tic, res):
    CKPT.mkdir(parents=True, exist_ok=True)
    target = CKPT / f"{tic}.json"
    tmp = CKPT / f"{tic}.json.tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(to_builtin(res), handle, allow_nan=False)
    os.replace(tmp, target)


def remove_own_raw(tic):
    d = LCDIR / str(int(tic))
    # Safety: never remove anything outside our own cache/lc tree.
    if d.exists() and d.resolve().parent == LCDIR.resolve():
        shutil.rmtree(d)
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--keep-raw", action="store_true")
    ap.add_argument("--ready-only", action="store_true",
                    help="process only stars whose manifest files have all downloaded")
    args = ap.parse_args()
    cat = pd.read_csv(CATALOG, dtype={"tic": int})
    tics = [int(x) for x in cat["tic"]]
    manifest = pd.read_csv(CACHE / "round1d_manifest.csv", dtype={"tic": int})
    need = manifest.groupby("tic").size().to_dict()
    # The Round-1 engine obtains its star row from rm.PILOT and the FITS
    # files from rm.LCDIR.  Nothing in timing_core or process_star is changed.
    rm.PILOT = CATALOG
    rm.LCDIR = LCDIR
    CKPT.mkdir(parents=True, exist_ok=True)
    t_start = time.monotonic()
    processed = skipped = 0
    for i, tic in enumerate(tics):
        ck = CKPT / f"{tic}.json"
        if ck.exists():
            # Already checkpointed.  If a previous run stopped before cleanup,
            # finish deleting only this star's own raw FITS directory.
            if not args.keep_raw:
                remove_own_raw(tic)
            skipped += 1
            continue
        if args.ready_only:
            need_n = int(need.get(tic, 0))
            d = LCDIR / str(int(tic))
            have_n = len(list(d.glob("*.fits"))) if d.exists() else 0
            if have_n < need_n:
                continue
        if args.limit is not None and processed >= args.limit:
            break
        try:
            res = rm.process_star(tic)
        except Exception:
            res = dict(status=dict(
                tic=tic, status="crashed",
                reason=traceback.format_exc(),
            ), measurements=[], diagnostics=[])
        save_checkpoint(tic, res)
        if not args.keep_raw:
            remove_own_raw(tic)
        processed += 1
        st = res["status"]
        print(f"[{i+1}/{len(tics)}] {tic} {st.get('status')} "
              f"p={st.get('n_primary', 0)} s={st.get('n_secondary', 0)} "
              f"ckpt_saved=True raw_deleted={not args.keep_raw} "
              f"({time.monotonic()-t_start:.0f}s processed={processed})",
              flush=True)
    print(f"DONE processed={processed} skipped_existing={skipped} "
          f"elapsed={time.monotonic()-t_start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
