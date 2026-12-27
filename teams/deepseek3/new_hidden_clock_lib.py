"""Shared loading helpers for 25-ds-a-clock-nine."""
from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd
from astropy.io import fits

TEAM = pathlib.Path(__file__).resolve().parent
CACHE = TEAM / "cache" / "new_hidden"
T0 = 0.0  # BTJD reference; only the phase origin, linear fits absorb any shift


def read_asassn(tic):
    p = CACHE / f"asassn_{tic}.csv"
    lines = open(p, encoding="utf8").read().splitlines()
    hi = next(i for i, l in enumerate(lines) if not l.startswith("#"))
    d = pd.read_csv(p, skiprows=hi, comment="#")
    d = d[
        (d.quality == 0)
        & (d.detected == 1)
        & np.isfinite(d.mag)
        & np.isfinite(d.mag_err)
        & (d.mag_err > 0)
        & (d.bjd > 2457000 - 365)
    ].copy()
    d["t"] = d.bjd.astype(float) - 2457000.0
    d["band"] = d.band.astype(str)
    return d


def add_relflux(d, band_col="band"):
    """Add y=relative flux and sig=flux error, normalised by band median."""
    out = d.copy()
    out["y"] = np.nan
    out["sig"] = np.nan
    for b, g in out.groupby(band_col):
        med = np.median(g.mag)
        fac = 10 ** (-0.4 * (g.mag - med))
        out.loc[g.index, "y"] = fac.values - 1.0
        out.loc[g.index, "sig"] = (0.921034 * g.mag_err * fac).values
    return out


def read_tess_row(row, ra, dec):
    """Load one TESS-SPOC or QLP light curve row from tess_lc_files."""
    prov = row.provenance
    sector = int(row.sector)
    with fits.open(row.dest) as h:
        d = h[1].data
        names = d.columns.names
        q = np.asarray(d["QUALITY"]).astype(np.int64)
        t = np.asarray(d["TIME"], float)
        if prov == "TESS-SPOC":
            fc = "PDCSAP_FLUX"
        else:
            # QLP: DET_FLUX (200 s), KSPSAP_FLUX (older), SAP_FLUX always present
            for cand in ("DET_FLUX", "KSPSAP_FLUX", "SAP_FLUX"):
                if cand in names:
                    fc = cand
                    break
        f = np.asarray(d[fc], float)
        good = (q == 0) & np.isfinite(t) & np.isfinite(f) & (f > 0)
        if prov == "QLP":
            # repaired time via CADENCENO; used for every QLP sector (harmless if good)
            import sys
            sys.path.insert(0, str(TEAM.parent / "claude" / "chat4" / "qlp_clock"))
            from qlp_time import true_time
            try:
                t = true_time(sector, np.asarray(d["CADENCENO"], float), float(ra), float(dec))
            except Exception:
                pass
        tt = t[good]
        ff = f[good]
        med = np.median(ff)
        y = ff / med - 1.0
        if prov == "TESS-SPOC":
            e = np.asarray(d["PDCSAP_FLUX_ERR"], float)[good]
        elif "DET_FLUX_ERR" in names and fc == "DET_FLUX":
            e = np.asarray(d["DET_FLUX_ERR"], float)[good]
        elif "KSPSAP_FLUX_ERR" in names and fc == "KSPSAP_FLUX":
            e = np.asarray(d["KSPSAP_FLUX_ERR"], float)[good]
        else:
            e = np.full(len(ff), np.nan)
        sig = e / med
        return tt, y, sig, fc
