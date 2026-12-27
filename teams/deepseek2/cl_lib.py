"""48-ds2-a shared loaders for the changing-leads job."""
from __future__ import annotations
import io, json, pathlib, re, sys, warnings
import numpy as np, pandas as pd
from astropy.io import fits
TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "changing_leads"
TESS = ROOT / "tess"
sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
from qlp_time import true_time  # noqa: E402
warnings.filterwarnings("ignore")
INFO = None

def info():
    global INFO
    if INFO is None: INFO = json.loads((ROOT / "info.json").read_text())
    return INFO

def load_tess(tic, prov_filter=None):
    tic = str(tic); rec = info()[tic]; ra, dec = float(rec["TIC_ra"]), float(rec["TIC_dec"])
    out = []
    for f in sorted((TESS / tic).glob("*.fits")):
        name = f.name.lower()
        try:
            with fits.open(f) as h:
                hdr = h[0].header; d = h[1].data; sec = int(hdr["SECTOR"]); cols = list(d.columns.names)
                if "qlp" in name:
                    prov = "QLP"; t = np.asarray(d["TIME"], float); cad = np.asarray(d["CADENCENO"], float); q = np.asarray(d["QUALITY"], int)
                    y = np.asarray(d["SAP_FLUX"], float); m = np.isfinite(t) & np.isfinite(y) & (q == 0)
                    t = np.asarray(true_time(sec, cad[m], ra, dec), float); y = y[m]
                    r = dict(tic=tic, prov=prov, sector=sec, file=f.name, t=t, y=y / np.median(y), texp=float(np.median(np.diff(t))),
                             bkg=np.asarray(d["SAP_BKG"], float)[m], n=len(t), flux_kind="SAP_FLUX")
                    alt = "DET_FLUX" if "DET_FLUX" in cols else ("KSPSAP_FLUX" if "KSPSAP_FLUX" in cols else None)
                    if alt:
                        a = np.asarray(d[alt], float)[m]; r["y_alt"] = a / np.median(a); r["alt_kind"] = alt
                elif "tglc" in name:
                    prov = "TGLC"; t = np.asarray(d["time"], float); q = np.asarray(d["TESS_flags"], int); y = np.asarray(d["cal_psf_flux"], float)
                    m = np.isfinite(t) & np.isfinite(y) & (q == 0); t, y = t[m], y[m]
                    r = dict(tic=tic, prov=prov, sector=sec, file=f.name, t=t, y=y / np.median(y), texp=float(np.median(np.diff(t))),
                             bkg=np.asarray(d["background"], float)[m], n=len(t), flux_kind="cal_psf_flux")
                    if "cal_aper_flux" in cols:
                        a = np.asarray(d["cal_aper_flux"], float)[m]; r["y_alt"] = a / np.median(a); r["alt_kind"] = "cal_aper_flux"
                elif "PDCSAP_FLUX" in cols:
                    prov = "SPOC" if "spoc" not in name else "TESS-SPOC"
                    t = np.asarray(d["TIME"], float); q = np.asarray(d["QUALITY"], int); y = np.asarray(d["PDCSAP_FLUX"], float)
                    m = np.isfinite(t) & np.isfinite(y) & (q == 0); t, y = t[m], y[m]
                    med = float(np.median(y))
                    r = dict(tic=tic, prov=prov, sector=sec, file=f.name, t=t, y=y / med, texp=float(np.median(np.diff(t))),
                             bkg=np.asarray(d["SAP_BKG"], float)[m], n=len(t), flux_kind="PDCSAP_FLUX")
                    s = np.asarray(d["SAP_FLUX"], float)[m]; r["y_sap"] = s / np.median(s); r["sap_median"] = float(np.median(s))
                    r["pdc_median"] = med
                    r["lchdr"] = {k: h[1].header.get(k) for k in ("CROWDSAP", "FLFRCSAP") if k in h[1].header}
                else:
                    continue
                if r["n"] < 30: continue
                if prov_filter and r["prov"] not in prov_filter: continue
                out.append(r)
        except Exception as e:
            print("load error", f.name, repr(e)[:100])
    out.sort(key=lambda z: (z["prov"], z["sector"]))
    return out

def primary_tess(tic):
    allr = load_tess(tic, prov_filter=["SPOC", "TESS-SPOC", "QLP", "TGLC"])
    # prefer SPOC > TESS-SPOC per sector, else QLP; TGLC only for sector absent others
    by = {}
    for pref in ["SPOC", "TESS-SPOC", "QLP", "TGLC"]:
        for r in allr:
            if r["prov"] == pref and r["sector"] not in by:
                by[r["sector"]] = r
    return [by[s] for s in sorted(by)]

def load_asassn(tic, quality0=True):
    f = ROOT / "asassn" / f"lc_{tic}.csv"
    if not f.exists(): return pd.DataFrame()
    lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
    body = [l for l in lines if not l.startswith("#")]
    d = pd.read_csv(io.StringIO("\n".join(body)), low_memory=False)
    m = np.isfinite(d.bjd) & np.isfinite(d.mag) & (d.mag > 0) & (d.mag < 30) & (d.mag_err > 0) & (d.detected == 1)
    if quality0: m &= d.quality == 0
    d = d[m].copy(); d["btjd"] = d.bjd - 2457000.0
    return d
