"""Simple occultor-geometry models for the two dark-disc stars.

Geometry and data are taken from the reports already in the project:
TIC 135917659 (A) and Gaia DR4 427087807010098048 = V339 Cas (B).
"""
from __future__ import annotations
import numpy as np
import pandas as pd

RSUN_AU = 0.00465047
AU_KM = 149597870.7

# Gaia DR4 nss_two_body_orbit values
A_ORB = dict(P=581.514127194115, e=0.3314379913552277, w=np.radians(130.35562086284676),
             inc=np.radians(91.3056528825789), node=np.radians(147.77823926047887),
             tp=-2.437032308684593 - 1802.5, a_phot_mas=0.3709116912966048,
             plx=0.4837921947825169, T0=533.39, Pfade=583.64)
B_ORB = dict(P=241.20175458484377, e=0.4567502844274822, w=np.radians(108.69608750985101),
             inc=np.radians(92.30156872768083), node=np.radians(130.32396004583134),
             tp=-75.37711485833071 - 1802.5, a_phot_mas=0.1506103270163298,
             plx=0.4770091370942093, T0=619.90, Pfade=240.452)


def kepler(M, e):
    M = np.asarray(M, float)
    E = M.copy()
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def anom(M, e):
    E = kepler(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    r = 1 - e * np.cos(E)
    return E, nu, r


class Geo:
    """Orbit geometry with a_rel in AU, all angles in radians."""

    def __init__(self, o, a_rel):
        self.__dict__.update(o)
        self.a_rel = float(a_rel)

    def xy(self, phi):
        """Sky path of the companion relative to the star, in AU, at fade phase phi."""
        t = self.T0 + np.asarray(phi, float) * self.Pfade
        M = 2 * np.pi * (t - self.tp) / self.P
        E, nu, r = anom(M, self.e)
        x = r * (np.cos(self.node) * np.cos(nu + self.w) - np.sin(self.node) * np.sin(nu + self.w) * np.cos(self.inc))
        y = r * (np.sin(self.node) * np.cos(nu + self.w) + np.cos(self.node) * np.sin(nu + self.w) * np.cos(self.inc))
        return self.a_rel * x, self.a_rel * y

    def rho(self, phi):
        x, y = self.xy(phi)
        return np.hypot(x, y)

    def z(self, phi):
        """Line-of-sight coordinate of the companion relative to the star, in AU."""
        t = self.T0 + np.asarray(phi, float) * self.Pfade
        M = 2 * np.pi * (t - self.tp) / self.P
        E, nu, r = anom(M, self.e)
        return self.a_rel * r * np.sin(self.inc) * np.sin(nu + self.w)

    def r_a(self, phi):
        t = self.T0 + np.asarray(phi, float) * self.Pfade
        M = 2 * np.pi * (t - self.tp) / self.P
        E, nu, r = anom(M, self.e)
        return r

    def v_kms(self, phi, mtot):
        r_a = self.r_a(phi)
        a_au = self.a_rel
        # GM in AU^3/day^2 using G*Msun
        GM = 0.0002959122082855911 * mtot  # AU^3/day^2
        # v = sqrt(GM(2/r - 1/a)) in AU/day
        v = np.sqrt(np.maximum(GM * (2 / (r_a * a_au) - 1 / a_au), 0))
        return v * AU_KM / 86400.0


def star_disc(n=1201):
    """Regular-ish sample of the unit disc. Returns (u,v) with mean radius weighted."""
    m = int(np.sqrt(n)) + 1
    g = np.linspace(-1 + 1 / m, 1 - 1 / m, m)
    X, Y = np.meshgrid(g, g)
    X = X.ravel(); Y = Y.ravel()
    k = X * X + Y * Y < 1.0
    return X[k], Y[k]


_GD = star_disc(2200)
_GD2 = star_disc(1089)   # 33 x 33 grid, fast vectorised coverage


def cover_many(x, y, Rs, a, b, theta=0.0, eps=0.03):
    """Vectorised coverage for arrays of centres x,y (same units as a,b,Rs)."""
    x = np.atleast_1d(np.asarray(x, float))
    y = np.atleast_1d(np.asarray(y, float))
    u = _GD2[0][None, :] * Rs - x[:, None]
    v = _GD2[1][None, :] * Rs - y[:, None]
    c, s = np.cos(theta), np.sin(theta)
    p = c * u + s * v
    q = -s * u + c * v
    rad = np.sqrt((p / a) ** 2 + (q / b) ** 2)
    z = np.clip((1.0 - rad) / eps, -50, 50)
    return np.mean(1.0 / (1.0 + np.exp(-z)), axis=1)


def cover_fraction(dx, dy, Rs, a, b, theta=0.0, eps=0.025):
    """Fraction of a uniform round star (radius Rs) covered by an ellipse (a,b,theta)
    centred at (dx,dy).  All lengths same units (AU).  Soft edge width eps in the
    ellipse-normalised coordinate."""
    u = _GD[0] * Rs - dx
    v = _GD[1] * Rs - dy
    c, s = np.cos(theta), np.sin(theta)
    p = c * u + s * v
    q = -s * u + c * v
    rad = np.sqrt((p / a) ** 2 + (q / b) ** 2)
    # logistic of (1-rad)/eps ; vectorised
    z = (1.0 - rad) / eps
    z = np.clip(z, -50, 50)
    return np.mean(1.0 / (1.0 + np.exp(-z)))


def dmag_from_cover(f, tau):
    """Magnitude dimming when a fraction f of the star is covered with opacity tau."""
    f = np.clip(np.asarray(f) * tau, 0, 0.999999)
    return -2.5 * np.log10(1 - f)


def binned_asassn(path, T0, Pfade, band_cams=None, binw=0.01, nmin=4):
    """Quality-0 ASAS-SN data folded on the fade ephemeris and binned by camera.

    Returns a DataFrame with one row per (camera, phase bin): phi, dmag, err, n, band.
    Each camera's baseline is its own median magnitude."""
    d = pd.read_csv(path, comment="#")
    d = d[(d["quality"] == 0) & (d["detected"] == 1) & np.isfinite(d["mag"]) &
          np.isfinite(d["mag_err"]) & (d["mag_err"] > 0)].copy()
    d["t"] = d["bjd"] - 2457000.0
    out = []
    for (band, cam), q in d.groupby(["band", "camera"], observed=True):
        if band_cams is not None and band not in band_cams:
            continue
        q = q.copy()
        q["dm"] = q["mag"] - q["mag"].median()
        q["phi"] = ((q["t"] - T0) / Pfade) % 1.0
        b = np.floor(q["phi"] / binw).astype(int)
        for k, g in q.groupby(b):
            if len(g) < nmin:
                continue
            med = g["dm"].median()
            mad = 1.4826 * np.median(np.abs(g["dm"] - med))
            err = max(0.012, mad / np.sqrt(len(g)))
            out.append(dict(phi=(k + 0.5) * binw, dmag=med, err=err, n=len(g),
                            band=band, camera=cam, scatter=mad))
    return pd.DataFrame(out)


if __name__ == "__main__":
    A = Geo(A_ORB, 2.39034)
    B = Geo(B_ORB, 1.073)
    for ph in [0, 0.0211, 0.3045]:
        print("A", ph, round(float(A.rho(ph)), 3), round(float(A.v_kms(ph, 5.39)), 1))
    for ph in [0.3556, 0.3795, 0.537, 0.70]:
        print("B", ph, round(float(B.rho(ph)), 3), round(float(B.v_kms(ph, 2.83)), 1))
