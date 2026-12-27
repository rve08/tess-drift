"""Best-ten follow-up: Gaia DR4 epoch photometry and ASAS-SN light curves.

Uses the frozen per-star test for descriptive statistics on both.  ASAS-SN
quota is guarded: at most 30 requests in this script, stop at 429.
"""
from __future__ import annotations

import io
import json
import pathlib
import time
import zipfile

import numpy as np
import pandas as pd
import requests

from old_asas_discs_test import star_test

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "old_asas_discs"
FOLLOW = CACHE / "followup"
FOLLOW.mkdir(parents=True, exist_ok=True)
GAIA_DIR = FOLLOW / "gaia_epoch"
GAIA_DIR.mkdir(exist_ok=True)
ASASSN_DIR = FOLLOW / "asassn"
ASASSN_DIR.mkdir(exist_ok=True)
DL_URL = "https://gea.esac.esa.int/data-server/data"
ASASSN_BASE = "https://asassn-v3.ifa.hawaii.edu/v3"
ASASSN_LIMIT = 30
REQ = {"esac": 0, "asassn": 0}
STOP_ASASSN = {"flag": False}


def dl_epoch(sid):
    dest = GAIA_DIR / f"{sid}.csv"
    if dest.exists() and dest.stat().st_size > 100:
        return True, "cached"
    params = {"ID": str(sid), "RELEASE": "Gaia DR4",
              "RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "FORMAT": "csv",
              "DATA_STRUCTURE": "DATAMODEL_STANDARD"}
    last = ""
    for attempt in range(6):
        try:
            REQ["esac"] += 1
            r = requests.get(DL_URL, params=params, timeout=(30, 300))
            body = r.content
            if r.ok and body[:2] == b"PK":
                z = zipfile.ZipFile(io.BytesIO(body))
                names = [n for n in z.namelist() if n.lower().endswith(".csv")]
                if names:
                    raw = z.read(names[0])
                    if b"source_id" in raw[:2000]:
                        dest.write_bytes(raw)
                        return True, "saved_zip"
            if r.ok and body[:200] and b"source_id" in body[:2000]:
                dest.write_bytes(body)
                return True, "saved"
            last = f"HTTP {r.status_code} bytes={len(body)} {body[:120]!r}"
        except Exception as exc:
            last = repr(exc)[:250]
        print("  gaia dl retry", sid, attempt + 1, last, flush=True)
        time.sleep(5 + 4 * attempt)
    (GAIA_DIR / f"{sid}_ERROR.txt").write_text(last, encoding="utf-8")
    return False, last


def analyze_gaia(sid, row, raw_path):
    d = pd.read_csv(raw_path, low_memory=False)
    if "g_obs_time" not in d.columns:
        return {"gaia_error": "no g_obs_time columns"}
    for c in ["g_obs_time", "g_flux", "g_flux_error", "g_mag"]:
        if c in d.columns:
            d[c] = pd.to_numeric(d[c], errors="coerce")
    good = d[np.isfinite(d.g_obs_time) & np.isfinite(d.g_mag)]
    out = {"gaia_n_rows": int(len(d)), "gaia_n_good": int(len(good))}
    if len(good) < 30:
        out["gaia_test"] = "too_few_points"
        return out
    # choose g_mag magnitudes; finite errors not needed by S
    res = star_test(good.g_obs_time.to_numpy(float), good.g_mag.to_numpy(float),
                    float(row.P0), float(row.sigma_P),
                    float(row.t_conj_J2016_1), float(row.t_conj_J2016_2),
                    float(row.sigma_T0_1), float(row.sigma_T0_2),
                    n_null=1000, seed=(int(sid) % (2**31 - 1)) + 777)
    for k, v in res.items():
        out["gaia_" + k] = v
    return out


def asassn_resolve(sid):
    rp = ASASSN_DIR / f"resolve_{sid}.json"
    if rp.exists():
        try:
            return json.loads(rp.read_text(encoding="utf-8"))
        except Exception:
            pass
    if REQ["asassn"] >= ASASSN_LIMIT or STOP_ASASSN["flag"]:
        return None
    for attempt in range(3):
        try:
            REQ["asassn"] += 1
            r = requests.get(f"{ASASSN_BASE}/resolve", params={"q": f"DR4 {sid}"},
                             timeout=120,
                             headers={"User-Agent": "tess-drift-deepseek/1.0 (research)"})
            if r.status_code == 200:
                rp.write_text(r.text, encoding="utf-8")
                return r.json()
            print("  asassn resolve HTTP", r.status_code, r.text[:100], flush=True)
            if r.status_code in (401, 403, 429):
                STOP_ASASSN["flag"] = True
                return None
        except Exception as exc:
            print("  asassn resolve err", repr(exc)[:120], flush=True)
        time.sleep(4 + 4 * attempt)
    return None


def asassn_lc(sid, star_id):
    lp = ASASSN_DIR / f"lc_{sid}.csv"
    if lp.exists() and lp.stat().st_size > 500:
        return lp
    if REQ["asassn"] >= ASASSN_LIMIT or STOP_ASASSN["flag"]:
        return None
    for attempt in range(3):
        try:
            REQ["asassn"] += 1
            r = requests.get(f"{ASASSN_BASE}/stars/{star_id}/lc",
                             params={"format": "csv", "cols": "full"},
                             timeout=180,
                             headers={"User-Agent": "tess-drift-deepseek/1.0 (research)"})
            if r.status_code == 200 and len(r.content) > 2000:
                lp.write_bytes(r.content)
                return lp
            print("  asassn lc HTTP", r.status_code, r.text[:100], flush=True)
            if r.status_code in (401, 403, 429):
                STOP_ASASSN["flag"] = True
                return None
        except Exception as exc:
            print("  asassn lc err", repr(exc)[:120], flush=True)
        time.sleep(4 + 4 * attempt)
    return None


def analyze_asassn(sid, row, lc_path):
    try:
        d = pd.read_csv(lc_path, comment="#", low_memory=False)
    except Exception as exc:
        return {"asassn_error": repr(exc)[:200]}
    if "mag" not in d.columns:
        return {"asassn_error": "no mag column"}
    for c in ["bjd", "mag", "mag_err", "detected", "band", "camera"]:
        if c in d.columns:
            if c in ("band", "camera"):
                d[c] = d[c].astype(str)
            else:
                d[c] = pd.to_numeric(d[c], errors="coerce")
    if "bjd" in d.columns and d.bjd.max() > 2.4e6:
        d["btjd"] = d.bjd - 2457000.0
    else:
        d["btjd"] = d.bjd
    good = d[np.isfinite(d.btjd) & np.isfinite(d.mag) & (d.mag > 2) &
             (d.mag_err > 0) & (d.detected == 1)]
    out = {"asassn_n_raw": int(len(d)), "asassn_n_detected": int(len(good)),
           "asassn_bands": ",".join(sorted(good.band.unique().tolist())) if len(good) else ""}
    if len(good) < 30:
        out["asassn_test"] = "too_few_points"
        return out
    # nightly median per band; combine bands after subtracting band medians
    good = good.copy()
    good["night"] = np.floor(good.btjd).astype(int)
    band_results = {}
    all_night = []
    for band, g in good.groupby("band"):
        if len(g) < 20:
            continue
        g = g.copy()
        # remove a per-camera zero point only; do NOT remove nightly signal
        if "camera" in g.columns:
            g["mag_c"] = g.mag - g.groupby("camera")["mag"].transform("median")
        else:
            g["mag_c"] = g.mag
        # median per night
        nb = g.groupby("night").agg(btjd=("btjd", "median"), mag=("mag_c", "median"),
                                    mag_err=("mag_err", "median")).reset_index()
        if len(nb) < 30:
            continue
        res = star_test(nb.btjd.to_numpy(float), nb.mag.to_numpy(float),
                        float(row.P0), float(row.sigma_P),
                        float(row.t_conj_J2016_1), float(row.t_conj_J2016_2),
                        float(row.sigma_T0_1), float(row.sigma_T0_2),
                        n_null=1000,
                        seed=(int(sid) % (2**31 - 1)) + 333 + sum(ord(ch) for ch in str(band)) % 1000)
        band_results[band] = {"n_nights": int(len(nb)),
                              **{k: res.get(k) for k in
                                 ["S_obs", "p", "p_date", "p_lap", "depth_mag",
                                  "depth_err", "n_in", "n_out", "n_laps_in",
                                  "n_laps_positive", "best_branch", "best_P",
                                  "best_k", "best_l", "window_days", "flag", "strong"]}}
        all_night.append(nb)
    out["asassn_bands_results"] = json.dumps(band_results)
    if band_results:
        best = max(band_results.items(), key=lambda kv: float(kv[1].get("S_obs") or -1e9))
        b, br = best
        out["asassn_best_band"] = b
        out["asassn_S_obs"] = br.get("S_obs")
        out["asassn_p"] = br.get("p")
        out["asassn_depth_mag"] = br.get("depth_mag")
        out["asassn_depth_err"] = br.get("depth_err")
        out["asassn_n_in"] = br.get("n_in")
        out["asassn_n_out"] = br.get("n_out")
        out["asassn_n_laps_in"] = br.get("n_laps_in")
        out["asassn_n_laps_positive"] = br.get("n_laps_positive")
        out["asassn_best_branch"] = br.get("best_branch")
        out["asassn_best_P"] = br.get("best_P")
        out["asassn_best_k"] = br.get("best_k")
        out["asassn_best_l"] = br.get("best_l")
        out["asassn_n_nights"] = int(sum(v["n_nights"] for v in band_results.values()))
        out["asassn_flag"] = any(bool(v.get("flag")) for v in band_results.values())
    else:
        out["asassn_test"] = "too_few_nights"
    return out


def main():
    res = pd.read_csv(CACHE / "results.csv", low_memory=False)
    df = res[res.status == "tested"].copy()
    df["flag"] = df.flag.fillna(False).astype(bool)
    df["strong"] = df.strong.fillna(False).astype(bool)
    for c in ["p", "S_obs", "depth_mag"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    flagged = df[df.flag].sort_values(["strong", "p", "S_obs", "depth_mag"],
                                      ascending=[False, True, False, False])
    if len(flagged) >= 10:
        top = flagged.head(10).copy()
        top["top_reason"] = "flagged"
    else:
        top = df.sort_values(["flag", "strong", "p", "S_obs", "depth_mag"],
                             ascending=[False, False, True, False, False]).head(10).copy()
        top["top_reason"] = "fallback_smallest_p"
    top.to_csv(FOLLOW / "top10_selected.csv", index=False)
    print("flagged", len(flagged), "top", len(top), top[["source_id", "p", "S_obs", "depth_mag"]].to_string(), flush=True)

    out_rows = []
    # merge input columns needed
    for _, row in top.iterrows():
        sid = str(int(row.source_id))
        print("follow", sid, flush=True)
        out = {"source_id": sid, "tic": row.get("tic"),
               "selection_rank": row.get("selection_rank"),
               "forced_control": row.get("forced_control"),
               "P0": row.P0, "sigma_P": row.sigma_P,
               "asas_S": row.get("S_obs"), "asas_p": row.get("p"),
               "asas_p_date": row.get("p_date"), "asas_p_lap": row.get("p_lap"),
               "asas_depth_mag": row.get("depth_mag"),
               "asas_depth_flux_pct": row.get("depth_flux_pct"),
               "asas_n_in": row.get("n_in"), "asas_n_out": row.get("n_out"),
               "asas_n_laps_in": row.get("n_laps_in"),
               "asas_n_laps_positive": row.get("n_laps_positive"),
               "asas_best_branch": row.get("best_branch"),
               "asas_flag": bool(row.get("flag")), "asas_strong": bool(row.get("strong")),
               "top_reason": row.get("top_reason")}
        ok, msg = dl_epoch(sid)
        out["gaia_epoch_status"] = msg
        if ok:
            try:
                out.update(analyze_gaia(sid, row, GAIA_DIR / f"{sid}.csv"))
            except Exception as exc:
                out["gaia_error"] = repr(exc)[:300]
        # ASAS-SN only if we still have quota (30 requests; 2 per star)
        if not STOP_ASASSN["flag"] and REQ["asassn"] < ASASSN_LIMIT:
            j = asassn_resolve(sid)
            if j:
                cands = j.get("candidates") or []
                if cands:
                    star_id = cands[0].get("star_id")
                    out["asassn_star_id"] = star_id
                    lp = asassn_lc(sid, star_id)
                    if lp:
                        try:
                            out.update(analyze_asassn(sid, row, lp))
                        except Exception as exc:
                            out["asassn_error"] = repr(exc)[:300]
                    else:
                        out["asassn_lc_status"] = "fetch_failed_or_quota"
                else:
                    out["asassn_resolve_status"] = "no_candidate"
        out_rows.append(out)
        # save checkpoint after each star
        pd.DataFrame(out_rows).to_csv(FOLLOW / "top10_followup_partial.csv", index=False)
        print("  done", sid, "asassn_req", REQ["asassn"], "esac", REQ["esac"],
              "gaia", out.get("gaia_n_good"), "gaia_p", out.get("gaia_p"),
              "asassn", out.get("asassn_n_detected"), "S", out.get("asassn_S_obs"),
              flush=True)
    od = pd.DataFrame(out_rows)
    od.to_csv(FOLLOW / "top10_followup.csv", index=False)
    print("wrote followup; asassn requests", REQ["asassn"], "esac", REQ["esac"],
          "stopped", STOP_ASASSN["flag"], flush=True)


if __name__ == "__main__":
    main()
