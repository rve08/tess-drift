"""48-ds3-a: joint g+V ASAS-SN timing test for TIC 108039145 with correct
chi-square normalisation and 500 fakes.

Separate inner-pair Fourier templates, camera offsets and linear phase
drift per band; one shared pair of outer-orbit timing coefficients
(tau_c, tau_s in seconds) so the time-delay curve is common to g and V.
Each band is scaled by the rms of its own base fit.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import repeat_slow_fakes as R

TEAM = Path(__file__).resolve().parent
NFAKE = 500
PGRID = R.PGRID


def band_setup(band):
    t, y, cam = R.load_band(band)
    X, der, q, r, s2, dof = R.fit_base(t, y, cam)
    return dict(t=t, y=y, cam=cam, X=X, der=der, q=q, r=r, s2=s2, dof=dof)


def main(seed=20261227):
    B = [band_setup("g"), band_setup("V")]
    N = sum(len(b["t"]) for b in B)
    # scaled design: y/s, X/s, timing columns/s
    Y0 = np.concatenate([b["y"] / np.sqrt(b["s2"]) for b in B])
    # orthonormal bases per band, stacked block diagonal
    Qs = []
    for b in B:
        Q, _ = np.linalg.qr(b["X"] / np.sqrt(b["s2"]))
        Qs.append(Q)
    n1 = len(B[0]["t"])
    n2 = len(B[1]["t"])
    Q = np.zeros((N, Qs[0].shape[1] + Qs[1].shape[1]))
    Q[:n1, :Qs[0].shape[1]] = Qs[0]
    Q[n1:, Qs[0].shape[1]:] = Qs[1]
    Psec = R.PIN * 86400.0
    # one common reference epoch for both bands: the two shared timing
    # coefficients then mean the same time-delay curve in g and in V.
    tall = np.concatenate([b["t"] for b in B])
    p0 = tall - tall.min()
    der_scaled = np.concatenate([b["der"] / np.sqrt(b["s2"]) for b in B])
    V = np.empty((len(PGRID), N, 2))
    Ginv = np.empty((len(PGRID), 2, 2))
    for i, P in enumerate(PGRID):
        cc = np.cos(2 * np.pi * p0 / P)
        ss = np.sin(2 * np.pi * p0 / P)
        U = np.column_stack([der_scaled * cc / Psec, der_scaled * ss / Psec])
        VV = U - Q @ (Q.T @ U)
        V[i] = VV
        Ginv[i] = np.linalg.inv(VV.T @ VV)

    def delta_many(Y):
        Rm = Y - Q @ (Q.T @ Y)
        out = np.empty((Y.shape[1], len(PGRID)))
        for i in range(len(PGRID)):
            c = V[i].T @ Rm
            out[:, i] = np.einsum("if,ij,jf->f", c, Ginv[i], c)
        return out

    d_obs = delta_many(Y0[:, None])[0]
    imax = int(np.argmax(d_obs))
    Pbest = float(PGRID[imax])
    # alternative fit at the joint best period: full stacked design
    U = np.column_stack([
        der_scaled * np.cos(2 * np.pi * p0 / Pbest) / Psec,
        der_scaled * np.sin(2 * np.pi * p0 / Pbest) / Psec,
    ])
    Xfull = np.column_stack([Q, U])  # Q is orthonormal; spans base model
    qA = np.linalg.lstsq(Xfull, Y0, rcond=None)[0]
    rA_scaled = Y0 - Xfull @ qA
    mu_scaled = Q @ (Q.T @ Y0)
    mu_alt_scaled = Xfull @ qA
    Ybase = mu_scaled  # scaled fitted base
    res_base_scaled = Y0 - mu_scaled
    res_alt_scaled = rA_scaled
    # per-band split of scaled pieces for block permutation in time
    pieces = {}
    for j, b in enumerate(B):
        sl = slice(0, n1) if j == 0 else slice(n1, N)
        pieces[j] = dict(t=b["t"], base=res_base_scaled[sl] * np.sqrt(b["s2"]),
                         alt=res_alt_scaled[sl] * np.sqrt(b["s2"]))

    rng = np.random.default_rng(seed)
    families = ["white", "blocks30_base", "blocks30_alt", "blocks90_alt",
                "blocks200_alt"]
    Y = {f: np.empty((N, NFAKE)) for f in families}
    for fi in range(NFAKE):
        # white Gaussian in scaled units (variance 1 after band scaling)
        Y["white"][:, fi] = mu_scaled + rng.normal(0.0, 1.0, N)
        for j, b in enumerate(B):
            sl = slice(0, n1) if j == 0 else slice(n1, N)
            for fam, src in [("blocks30_base", "base"), ("blocks30_alt", "alt"),
                             ("blocks90_alt", "alt"), ("blocks200_alt", "alt")]:
                L = float(fam.split("_")[0][6:])
                rr = pieces[j][src]
                perm = R.block_permute(rr, pieces[j]["t"], L, rng)
                Y[fam][sl, fi] = mu_scaled[sl] + perm / np.sqrt(b["s2"])
                del L

    out = dict(combined=True, N=N, n_g=n1, n_V=n2,
               rms_g=float(np.sqrt(B[0]["s2"])), rms_V=float(np.sqrt(B[1]["s2"])),
               dchi2_at_best=float(d_obs[imax]),
               dchi2_at_1750=float(d_obs[R.IDX_1750]),
               dchi2_at_1702=float(d_obs[R.IDX_1702]),
               Pbest=Pbest, families={})
    for f in families:
        YY = Y[f]
        D = delta_many(YY)
        Tmax = D.max(axis=1)
        T1750 = D[:, R.IDX_1750]
        T1702 = D[:, R.IDX_1702]
        out["families"][f] = dict(
            p_max=float((np.sum(Tmax >= out["dchi2_at_best"]) + 1) / (NFAKE + 1)),
            n_ge=int(np.sum(Tmax >= out["dchi2_at_best"])),
            median=float(np.median(Tmax)), p95=float(np.percentile(Tmax, 95)),
            max=float(Tmax.max()),
            p_fixed_1750=float((np.sum(T1750 >= out["dchi2_at_1750"]) + 1) / (NFAKE + 1)),
            p_fixed_1702=float((np.sum(T1702 >= out["dchi2_at_1702"]) + 1) / (NFAKE + 1)),
        )
        np.save(TEAM / f"repeat_slow_joint_T_{f}.npy", Tmax)
        print(f, json.dumps(out["families"][f]), flush=True)
    np.savez(TEAM / "repeat_slow_joint_scan.npz", dchi2=d_obs, P=PGRID)
    (TEAM / "repeat_slow_joint_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
