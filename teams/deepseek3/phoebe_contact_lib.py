"""PHOEBE 2.5.4 curve builders used for the TIC 322159738 touch test.

All masses are in solar units, lengths in solar radii, temperatures in K,
periods in days.  The absolute scale is set by total mass through Kepler's
third law; q=M2/M1 then sets both masses.  The returned flux is normalized to
unit phase-average so it can be diluted with a pair light share beta.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
from astropy import units as u
import phoebe_env
import phoebe
from phoebe.constraints.builtin import (
    requiv_contact_L1,
    fillout_factor_to_pot,
    pot_to_requiv_contact,
)

P_DEFAULT = 0.25804628


def kepler_sma(mtotal, period):
    """Semi-major axis in Rsun from total mass in Msun and period in days."""
    return 4.2083 * np.asarray(mtotal, float) ** (1.0 / 3.0) * np.asarray(period, float) ** (2.0 / 3.0)


def _finish(b, name, passband, phases, ntriangles=None, distance_pc=None):
    if ntriangles is not None:
        for tw in b.twigs:
            if tw.startswith("ntriangles@") and tw.endswith("@phoebe@compute"):
                if tw.split("@")[1] != "_default" and hasattr(b[tw], "value"):
                    b[tw].set_value(ntriangles)
    times = np.asarray(phases, float) * float(b.get_value("period@binary@component"))
    b.add_dataset("lc", times=times, passband=passband, dataset="obs")
    if distance_pc is not None:
        b["distance@system"].set_value(float(distance_pc), unit=u.pc)
        b["pblum_mode@obs@lc@dataset"].set_value("absolute")
    b.run_compute(model="mod1", irrad_method="none")
    flux = np.asarray(b.get_value("fluxes", dataset="obs", model="mod1"), float)
    norm = float(np.mean(flux))
    return flux if distance_pc is not None else flux / norm


def contact_curve(period=P_DEFAULT, q=0.84, incl=68.0, fillout=0.10,
                  teff1=4500.0, teff2=4300.0, mtotal=1.4, nphase=256,
                  ntriangles=3000, passband="TESS:T", phases=None, distance_pc=None):
    if phases is None:
        phases = np.arange(nphase) / nphase
    b = phoebe.default_binary(contact_binary=True)
    b["period@binary@orbit@component"].set_value(period)
    b["sma@binary@orbit@component"].set_value(kepler_sma(mtotal, period))
    b["q@binary@orbit@component"].set_value(q)
    b["incl@binary@orbit@component"].set_value(incl)
    b["teff@primary@star@component"].set_value(teff1)
    b["teff@secondary@star@component"].set_value(teff2)
    sma = float(b.get_value("sma@binary@component"))
    pot = float(fillout_factor_to_pot(q, fillout))
    requiv = float(pot_to_requiv_contact(pot, q, sma, compno=1))
    b["requiv@primary@star@component"].set_value(requiv)
    flux = _finish(b, "contact", passband, phases, ntriangles=ntriangles, distance_pc=distance_pc)
    actual = float(b.get_value("fillout_factor@contact_envelope@envelope@component"))
    meta = dict(family="contact", q=q, incl=incl, fillout=fillout, actual_fillout=actual,
                teff1=teff1, teff2=teff2, mtotal=mtotal, period=period,
                sma=float(b.get_value("sma@binary@component")),
                mass1=float(b.get_value("mass@primary@star@component")),
                mass2=float(b.get_value("mass@secondary@star@component")),
                ntriangles=ntriangles, passband=passband)
    return flux, meta


def detached_curve(period=P_DEFAULT, q=0.84, incl=68.0, fill1=0.98, fill2=0.98,
                   teff1=4500.0, teff2=4300.0, mtotal=1.4, nphase=256,
                   ntriangles=3000, passband="TESS:T", phases=None, distance_pc=None):
    if phases is None:
        phases = np.arange(nphase) / nphase
    b = phoebe.default_binary(contact_binary=False)
    b["period@binary@orbit@component"].set_value(period)
    b["sma@binary@orbit@component"].set_value(kepler_sma(mtotal, period))
    b["q@binary@orbit@component"].set_value(q)
    b["incl@binary@orbit@component"].set_value(incl)
    b["teff@primary@star@component"].set_value(teff1)
    b["teff@secondary@star@component"].set_value(teff2)
    sma = float(b.get_value("sma@binary@component"))
    b["requiv@primary@star@component"].set_value(fill1 * float(requiv_contact_L1(q, sma, 1)))
    b["requiv@secondary@star@component"].set_value(fill2 * float(requiv_contact_L1(q, sma, 2)))
    flux = _finish(b, "detached", passband, phases, ntriangles=ntriangles, distance_pc=distance_pc)
    meta = dict(family="detached", q=q, incl=incl, fill1=fill1, fill2=fill2,
                teff1=teff1, teff2=teff2, mtotal=mtotal, period=period,
                sma=float(b.get_value("sma@binary@component")),
                mass1=float(b.get_value("mass@primary@star@component")),
                mass2=float(b.get_value("mass@secondary@star@component")),
                requiv1=float(b.get_value("requiv@primary@star@component")),
                requiv2=float(b.get_value("requiv@secondary@star@component")),
                ntriangles=ntriangles, passband=passband)
    return flux, meta


def cache_key(meta):
    return hashlib.sha1(json.dumps(meta, sort_keys=True, default=float).encode()).hexdigest()[:16]
