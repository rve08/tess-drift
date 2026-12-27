"""58-ds2-a: shared loaders for the three triple-eclipse candidates (own code)."""
from __future__ import annotations

import pathlib
import sys
import warnings

import numpy as np
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
OUT = TEAM / "cache" / "triple_eclipses"
TESS = OUT / "tess"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time  # noqa: E402

warnings.filterwarnings("ignore")

RA = {"421256472": 216.841771096548, "270848701": 132.101210988533,
      "353151196": 288.77454178989}
DEC = {"421256472": -82.4987440717296, "270848701": -47.3856515904603,
       "353151196": 18.4311502053359}
BAD_QLP = {14, 15, 80, 85, 99, 100, 101, 102, 103, 104, 105}


def load(tic, prov=None):
    """Return list of dicts with t, y (normalised), plus alternates."""
    out = []
    for f in sorted((TESS / tic).glob("*.fits")):
        name = f.name.lower()
        try:
            with fits.open(f) as h:
                hdr = h[0].header
                d = h[1].data
                sec = int(hdr["SECTOR"])
                cols = list(d.columns.names)
                rec = dict(tic=tic, sector=sec, file=f.name,
                           cadence=float(hdr.get("TIMEDEL", np.nan)))
                if "qlp" in name:
                    rec["prov"] = "QLP"
                    t = np.asarray(d["TIME"], float)
                    cad = np.asarray(d["CADENCENO"], float)
                    q = np.asarray(d["QUALITY"], int)
                    y = np.asarray(d["SAP_FLUX"], float)
                    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
                    if sec in BAD_QLP:
                        t = np.asarray(true_time(sec, cad[m], RA[tic], DEC[tic]), float)
                    else:
                        t = t[m]
                    y = y[m]
                    rec.update(t=t, y=y / np.median(y), raw_median=float(np.median(y)))
                    alt = "DET_FLUX" if "DET_FLUX" in cols else (
                        "KSPSAP_FLUX" if "KSPSAP_FLUX" in cols else None)
                    if alt is not None:
                        a = np.asarray(d[alt], float)[m]
                        rec["y_alt"] = a / np.median(a)
                        rec["alt_kind"] = alt
                elif "tess-spoc" in name:
                    rec["prov"] = "TESS-SPOC"
                    t = np.asarray(d["TIME"], float)
                    q = np.asarray(d["QUALITY"], int)
                    y = np.asarray(d["PDCSAP_FLUX"], float)
                    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
                    t, y = t[m], y[m]
                    med = float(np.median(y))
                    rec.update(t=t, y=y / med, raw_median=med)
                    s = np.asarray(d["SAP_FLUX"], float)[m]
                    rec["y_alt"] = s / np.median(s)
                    rec["alt_kind"] = "SAP_FLUX"
                    rec["pdc_err"] = np.asarray(d["PDCSAP_FLUX_ERR"], float)[m] / med
                    rec["lchdr"] = {k: h[1].header.get(k) for k in
                                    ("CROWDSAP", "FLFRCSAP", "NRBKG", "MED_BKG")
                                    if k in h[1].header}
                elif "tglc" in name:
                    rec["prov"] = "TGLC"
                    t = np.asarray(d["time"], float)
                    q = np.asarray(d["TESS_flags"], int)
                    y = np.asarray(d["cal_psf_flux"], float)
                    m = np.isfinite(t) & np.isfinite(y) & (q == 0)
                    t, y = t[m], y[m]
                    rec.update(t=t, y=y / np.median(y), raw_median=float(np.median(y)))
                    a = np.asarray(d["cal_aper_flux"], float)[m]
                    rec["y_alt"] = a / np.median(a)
                    rec["alt_kind"] = "cal_aper_flux"
                elif "cdips" in name:
                    rec["prov"] = "CDIPS"
                    t = np.asarray(d["TMID_BJD"], float)
                    y = np.asarray(d["IFL1"], float)
                    m = np.isfinite(t) & np.isfinite(y)
                    t, y = t[m], y[m]
                    rec.update(t=t, y=y / np.median(y), raw_median=float(np.median(y)))
                    if "IFL2" in cols:
                        a = np.asarray(d["IFL2"], float)[m]
                        rec["y_alt"] = a / np.median(a)
                        rec["alt_kind"] = "IFL2"
                elif "t16" in name:
                    rec["prov"] = "T16"
                    t = np.asarray(d["TMID_BJD"], float)
                    y = np.asarray(d["IFL1"], float)
                    m = np.isfinite(t) & np.isfinite(y)
                    t, y = t[m], y[m]
                    rec.update(t=t, y=y / np.median(y), raw_median=float(np.median(y)))
                    if "IFL2" in cols:
                        a = np.asarray(d["IFL2"], float)[m]
                        rec["y_alt"] = a / np.median(a)
                        rec["alt_kind"] = "IFL2"
                else:
                    continue
                if len(rec["t"]) < 50:
                    continue
                rec["t"] = np.asarray(rec["t"], float)
                rec["texp"] = float(np.median(np.diff(rec["t"])))
                out.append(rec)
        except Exception as e:  # noqa: BLE001
            print("load error", f.name, repr(e)[:120])
    out.sort(key=lambda z: (z["prov"], z["sector"]))
    return out


def primary(tic):
    """Preferred series per sector: TESS-SPOC PDCSAP, else QLP SAP_FLUX."""
    allr = load(tic)
    by = {}
    for r in allr:
        if r["prov"] == "TESS-SPOC":
            by.setdefault(r["sector"], r)
    for r in allr:
        if r["prov"] == "QLP" and r["sector"] not in by:
            by[r["sector"]] = r
    return [by[s] for s in sorted(by)]
