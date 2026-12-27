"""48-ds2-0 shared loaders (own code).

TESS light curves: QLP (SAP_FLUX, times rebuilt from CADENCENO), TESS-SPOC
(PDCSAP_FLUX / SAP_FLUX), TGLC (cal_psf_flux / cal_aper_flux), T16 skipped.
ASAS-SN: clean CSV from kt_look_raw.py.
ASAS-3: per-desig blocks filtered to the requested ASAS id.
"""
from __future__ import annotations

import pathlib
import re
import sys
import warnings

import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "kill_two_tippers"
TESS = ROOT / "tess"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

warnings.filterwarnings("ignore")
INFO = None


def info():
    global INFO
    if INFO is None:
        import json
        INFO = json.loads((ROOT / "info.json").read_text())
    return INFO


def _meta(tic):
    r = info()[str(tic)]
    return float(r["TIC_ra"]), float(r["TIC_dec"])


def load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=False):
    """Return list of dicts, one per file that loads."""
    ra, dec = _meta(tic)
    out = []
    for f in sorted((TESS / str(tic)).glob("*.fits")):
        name = f.name.lower()
        try:
            with fits.open(f) as h:
                hdr = h[0].header
                d = h[1].data
                sec = int(hdr["SECTOR"])
                cols = list(d.columns.names)
                rec = dict(tic=str(tic), sector=sec, file=f.name, cadence=float(hdr.get("TIMEDEL", np.nan)))
                if "qlp" in name:
                    if not include_qlp:
                        continue
                    t = np.asarray(d["TIME"], float)
                    cad = np.asarray(d["CADENCENO"], float)
                    q = np.asarray(d["QUALITY"], int)
                    y = np.asarray(d["SAP_FLUX"], float)
                    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
                    t = np.asarray(true_time(sec, cad[m], ra, dec), float)
                    y = y[m]
                    rec.update(prov="QLP", t=t, y=y / np.median(y), bkg=np.asarray(d["SAP_BKG"], float)[m],
                               raw_median=float(np.median(np.asarray(d["SAP_FLUX"], float)[m])),
                               q0=int((q == 0).sum()), n=len(t),
                               flux_kind="SAP_FLUX")
                    # alternative QLP aperture
                    alt = "DET_FLUX" if "DET_FLUX" in cols else ("KSPSAP_FLUX" if "KSPSAP_FLUX" in cols else None)
                    if alt is not None:
                        a = np.asarray(d[alt], float)[m]
                        rec["y_alt"] = a / np.median(a)
                        rec["alt_kind"] = alt
                elif "tess-spoc" in name:
                    if not include_spoc:
                        continue
                    t = np.asarray(d["TIME"], float)
                    q = np.asarray(d["QUALITY"], int)
                    y = np.asarray(d["PDCSAP_FLUX"], float)
                    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
                    t, y = t[m], y[m]
                    med = float(np.median(y))
                    rec.update(prov="TESS-SPOC", t=t, y=y / med, raw_median=med,
                               bkg=np.asarray(d["SAP_BKG"], float)[m], q0=int((q == 0).sum()), n=len(t),
                               flux_kind="PDCSAP_FLUX")
                    s = np.asarray(d["SAP_FLUX"], float)[m]
                    rec["y_sap"] = s / np.median(s)
                    rec["pdc_err"] = np.asarray(d["PDCSAP_FLUX_ERR"], float)[m] / med
                    rec["sap_median"] = float(np.median(s))
                    rec["lchdr"] = {k: h[1].header.get(k) for k in ("CROWDSAP", "FLFRCSAP", "NRBKG", "MED_BKG") if k in h[1].header}
                elif "tglc" in name:
                    if not include_tglc:
                        continue
                    t = np.asarray(d["time"], float)
                    q = np.asarray(d["TESS_flags"], int)
                    y = np.asarray(d["cal_psf_flux"], float)
                    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
                    t, y = t[m], y[m]
                    rec.update(prov="TGLC", t=t, y=y / np.median(y), bkg=np.asarray(d["background"], float)[m],
                               raw_median=float(np.median(y)), q0=int((q == 0).sum()), n=len(t), flux_kind="cal_psf_flux")
                    a = np.asarray(d["cal_aper_flux"], float)[m]
                    rec["y_alt"] = a / np.median(a)
                    rec["alt_kind"] = "cal_aper_flux"
                elif "t16" in name:
                    continue
                else:
                    continue
                if rec["n"] < 50:
                    continue
                rec["t"] = np.asarray(rec["t"], float)
                rec["texp"] = float(np.median(np.diff(rec["t"])))
                out.append(rec)
        except Exception as e:
            print("load error", f.name, repr(e)[:100])
    out.sort(key=lambda z: (z["prov"], z["sector"]))
    return out


def primary_tess(tic):
    """Preferred series per sector: TESS-SPOC PDCSAP where available, else QLP."""
    allr = load_tess(tic, include_qlp=True, include_spoc=True, include_tglc=False)
    by_sec = {}
    for r in allr:
        if r["prov"] == "TESS-SPOC":
            by_sec.setdefault(r["sector"], r)
    for r in allr:
        if r["prov"] == "QLP" and r["sector"] not in by_sec:
            by_sec[r["sector"]] = r
    return [by_sec[s] for s in sorted(by_sec)]


def load_asassn(tic, quality0=True):
    d = pd.read_csv(ROOT / f"asassn_{tic}_clean.csv", low_memory=False)
    m = np.isfinite(d.bjd) & np.isfinite(d.mag) & (d.mag > 5) & (d.mag < 30) & (d.mag_err > 0) & (d.detected == 1)
    if quality0 and "quality" in d.columns:
        m &= d.quality == 0
    d = d[m].copy()
    d["btjd"] = d.bjd - 2457000.0
    return d


def parse_asas3_blocks(text):
    blocks = []
    cur = None
    for ln in text.splitlines():
        if ln.startswith("#dataset="):
            if cur is not None:
                blocks.append(cur)
            cur = {"meta": {}, "cols": None, "rows": []}
            rest = ln[len("#dataset="):].strip()
            cur["meta"]["dataset"] = rest
            continue
        if cur is None:
            continue
        if ln.startswith("#") and "=" in ln and not ln.startswith("#dataset="):
            k, v = ln[1:].split("=", 1)
            cur["meta"][k.strip()] = v.strip()
        elif ln.startswith("#") and "HJD" in ln:
            cur["cols"] = ln[1:].split()
        elif ln.strip() and not ln.startswith("#"):
            cur["rows"].append(ln)
    if cur is not None:
        blocks.append(cur)
    return blocks


def load_asas3(tic, asas_id=None):
    """Return DataFrame of good GRADE A/B MAG_0 rows for the requested ASAS-3 id."""
    fs = sorted((ROOT / "asas3").glob(f"asas3_{tic}_*.txt"))
    if asas_id is not None:
        fs = [f for f in fs if f.name == f"asas3_{tic}_{asas_id}.txt"]
    recs = []
    for f in fs:
        txt = f.read_text(encoding="utf-8", errors="replace")
        if "LIGHT CURVE BEGINS" not in txt:
            continue
        for b in parse_asas3_blocks(txt):
            if b["meta"].get("desig", "").strip() != f.stem.split(str(tic) + "_")[-1]:
                continue
            cols = b["cols"] or []
            if not cols or not b["rows"]:
                continue
            for row in b["rows"]:
                parts = row.split()
                if len(parts) < len(cols):
                    continue
                r = dict(zip(cols, parts[:len(cols)]))
                r["desig"] = b["meta"].get("desig")
                r["dataset"] = b["meta"].get("dataset")
                recs.append(r)
    if not recs:
        return pd.DataFrame()
    d = pd.DataFrame(recs)
    for c in ["HJD", "MAG_0", "MER_0"]:
        if c not in d.columns:
            return pd.DataFrame()
        d[c] = pd.to_numeric(d[c], errors="coerce")
    d["GRADE"] = d.get("GRADE", "").astype(str).str.strip()
    good = d.GRADE.isin(["A", "B"]) & d.HJD.notna() & d.MAG_0.notna() & d.MER_0.notna() & (d.MER_0 > 0) & (d.MAG_0 != 29.999)
    d = d[good].copy()
    d["btjd"] = d.HJD - 7000.0
    d = d.drop_duplicates(subset=["HJD", "MAG_0", "MER_0"])
    return d.sort_values("HJD").reset_index(drop=True)
