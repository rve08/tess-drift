"""54-ds3-a: OpenOrbit (gaiamock 1.1.0) lookup as in teams/claude/openorbit_check.md.

pip install of gaiamock failed (pip could not write its temporary directory),
so the sdist extracted under cache/gaiamock_pkg is imported directly and
astroquery is taken from teams/deepseek's venv via sys.path; healpy (not used
by dr4.fit_source) is stubbed.  Runs fit_source for each staying star.
"""
from __future__ import annotations

import pathlib
import sys
import types
import json

import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
sys.path.append(str(TEAM.parent / "deepseek" / ".venv" / "Lib" / "site-packages"))
sys.path.insert(0, str(TEAM / "cache" / "gaiamock_pkg" / "gaiamock-1.1.0" / "src"))
hp = types.ModuleType("healpy")
hp.ang2pix = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("healpy stub"))
sys.modules["healpy"] = hp

import gaiamock.dr4 as D4  # noqa: E402


def main():
    v = pd.read_csv(TEAM / "the35_vet.csv", dtype={"source_id": str})
    stay = v[v.stay == True].sort_values("rank_right")
    rows = []
    out = TEAM / "the35_openorbit.csv"
    for _, q in stay.iterrows():
        sid = q.source_id
        try:
            r, ep, gs = D4.fit_source(sid, run_jackknife=False, verbose=False)
            row = dict(source_id=sid, rank_right=int(q.rank_right),
                       in_catalog=bool(r.get("in_catalog", False)),
                       status=str(r.get("status")),
                       period_days=float(r.get("period_days", float("nan"))),
                       a0_mas=float(r.get("a0_mas", float("nan"))),
                       a0_over_error=r.get("a0_over_error"),
                       n_epochs=len(ep.get("t_ast_yr", [])))
            print(json.dumps({k: (round(vv, 3) if isinstance(vv, float) else vv)
                              for k, vv in row.items()}), flush=True)
        except Exception as exc:
            row = dict(source_id=sid, rank_right=int(q.rank_right), status="ERROR",
                       error=repr(exc)[:200])
            print(sid, "ERROR", repr(exc)[:200], flush=True)
        rows.append(row)
        pd.DataFrame(rows).to_csv(out, index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
