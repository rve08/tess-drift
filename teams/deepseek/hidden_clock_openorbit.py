"""OpenOrbit (gaiamock dr4) lookup for the ten top average-clock leads.

The gaiamock 1.1.0 source is read from deepseek3's cache (installed source
directory); matplotlib/healpy/joblib are not needed by the dr4 lookup and are
stubbed so that the package can be imported in this venv.
"""
from __future__ import annotations
import argparse, json, pathlib, sys, time, types
from importlib.machinery import ModuleSpec

import astropy  # noqa: F401  (import before matplotlib stub)

def _stub(name):
    m = types.ModuleType(name)
    m.__spec__ = ModuleSpec(name, None)
    sys.modules[name] = m
    return m

_mm = _stub("matplotlib"); _pp = _stub("matplotlib.pyplot"); _mm.pyplot = _pp
_stub("healpy"); _stub("joblib")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "deepseek3" /
                       "cache" / "gaiamock_pkg" / "gaiamock-1.1.0" / "src"))
import gaiamock.dr4 as D4  # noqa: E402

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "hidden_clock" / "openorbit"
OUT.mkdir(parents=True, exist_ok=True)
top = __import__("pandas").read_csv(TEAM / "hidden_in_the_clock_top10.csv")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=10)
    args = ap.parse_args()
    for i, (_, row) in enumerate(top.head(args.limit).iterrows()):
        tic = int(row.tic); sid = int(row.source_id)
        f = OUT / f"{tic}.json"
        if f.exists():
            jj = json.loads(f.read_text(encoding="utf-8"))
            if "error" not in jj:
                print(tic, "cached", flush=True); continue
        t0 = time.time()
        try:
            r, ep, gs = D4.fit_source(sid)
            keys = ["status", "in_catalog", "first_pass", "rule_A", "period_days",
                    "sigma_period_days", "eccentricity", "a0_mas", "mass_function_msun",
                    "parallax_fitted_mas", "M_G_fit", "chi2_orbit", "ru_P", "chip2",
                    "n_epochs", "visibility_periods", "search_boundary"]
            out = {k: (r.get(k) if k in r else None) for k in keys}
            out["tic"] = tic; out["source_id"] = sid
            out["elapsed_s"] = round(time.time() - t0, 1)
            out["keys"] = sorted(r.keys())
            f.write_text(json.dumps(out, default=str, indent=1), encoding="utf-8")
            print(tic, out.get("status"), "in_catalog", out.get("in_catalog"),
                  "P", out.get("period_days"), round(time.time() - t0, 1), "s", flush=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            f.write_text(json.dumps(dict(tic=tic, source_id=sid, error=repr(e),
                                         elapsed_s=round(time.time() - t0, 1)),
                                    default=str, indent=1), encoding="utf-8")
        print(tic, "failed" if False else "", flush=True)


if __name__ == "__main__":
    main()
