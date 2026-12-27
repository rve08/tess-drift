"""Job 66-ds4-a: free-lap score, nulls, Gaia line-up test.

The rule is RULE_full_check.md (hash in RULE_full_check.sha256).
"""
import os
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

TEAM = os.path.dirname(os.path.abspath(__file__))
FULL = ["130730352", "221722175"]
SHORT = ["134357753", "259983537", "363084592", "282622566"]
TICS = FULL + SHORT
CAND_Z = None
KGRID = 3010


def load_nights(tic):
    N = pd.read_csv(os.path.join(TEAM, "full_check_%s_nights.csv" % tic))
    return N


def candidates(tic):
    import glob
    C = pd.concat([pd.read_csv(f, dtype={"tic": str}) for f in glob.glob(os.path.join(TEAM, "next_400_candidates_*.csv"))])
    C = C[C.tic == tic].drop_duplicates(["tic", "t", "sector"])
    return C.sort_values("z", ascending=False)


def dip_table(tic):
    import glob
    D = pd.concat([pd.read_csv(f, dtype={"tic": str}) for f in glob.glob(os.path.join(TEAM, "next_400_dips_all_*.csv"))])
    D = D[D.tic == tic].drop_duplicates(["tic", "t"])
    return D.sort_values("t")


def make_datasets(N):
    ds = []
    for name, g in N.groupby("dataset"):
        g = g.sort_values("t").reset_index(drop=True)
        v = g.dm.values.astype(float)
        sig = 1.4826 * np.median(np.abs(v - np.median(v)))
        if not np.isfinite(sig) or sig <= 0:
            sig = np.std(v)
        # keep all (tiny scatter is real for Gaia); floor to avoid z=inf
        sig = max(sig, 0.0005)
        ds.append(dict(name=name, t=g.t.values.astype(float), v=v, sig=float(sig),
                       lo=g.t_lo.values.astype(float), hi=g.t_hi.values.astype(float)))
    return ds


def pgrid(P0, sP, k=KGRID):
    return np.linspace(P0 - 4 * sP, P0 + 4 * sP, k)


def build_design(ds, t0, L, Pg):
    """Sparse matrix (groups x all nights) for the observed t0; groups are (P,dataset,event)."""
    off = 0
    offs = []
    for d in ds:
        offs.append(off); off += len(d["t"])
    tot = off
    rows, cols, meta = [], [], []
    for pi, P in enumerate(Pg):
        for di, d in enumerate(ds):
            t = d["t"]
            n = np.round((t - t0) / P)
            r = t - t0 - n * P
            m = (np.abs(r) <= L / 2) & (n != 0)
            if not m.any():
                continue
            idx = np.where(m)[0]
            nn = n[idx].astype(int)
            for nv in np.unique(nn):
                gi = idx[nn == nv]
                gid = len(meta)
                # window must genuinely overlap the night's exposure span
                meta.append(dict(pi=pi, di=di, n=int(nv), tpred=float(t0 + nv * P),
                                 nnight=int(len(gi)), tlen=float(t[gi].max() - t[gi].min())))
                rows.extend([gid] * len(gi))
                cols.extend((gi + offs[di]).tolist())
    if not meta:
        return csr_matrix((0, tot)), pd.DataFrame(meta)
    W = csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(meta), tot))
    return W, pd.DataFrame(meta)


def score_for_W(W, meta, ds, vflat):
    if len(meta) == 0:
        return 0.0, np.zeros(0), np.zeros(0)
    gsum = W @ vflat
    ns = meta.nnight.values.astype(float)
    sig = np.array([ds[di]["sig"] for di in meta.di.values])
    z = gsum / (sig * np.sqrt(ns))
    s = np.clip(z, 0, 10)
    per_p = np.bincount(meta.pi.values, weights=s, minlength=KGRID)
    return float(per_p.max()), per_p, z


def flat_values(ds):
    return np.concatenate([d["v"] for d in ds])


def shuffle_null(ds, W, meta, Pg, nsim=500, seed=66):
    """Permute night values within each dataset, keep times/coverage."""
    rng = np.random.default_rng(seed)
    vfl = flat_values(ds)
    sizes = [len(d["t"]) for d in ds]
    bounds = np.cumsum([0] + sizes)
    bests = np.empty(nsim)
    for k in range(nsim):
        vp = vfl.copy()
        for i in range(len(ds)):
            a, b = bounds[i], bounds[i + 1]
            vp[a:b] = vfl[a:b][rng.permutation(b - a)]
        bests[k] = score_for_W(W, meta, ds, vp)[0]
    return bests


def random_start_null(ds, t0, L, Pg, nsim=1000, seed=67):
    """Shift the ephemeris start by a uniform random date; rebuild the score each time."""
    rng = np.random.default_rng(seed)
    t_all = np.concatenate([d["t"] for d in ds])
    v_all = np.concatenate([d["v"] for d in ds])
    dsid = np.concatenate([np.full(len(d["t"]), i) for i, d in enumerate(ds)])
    sig_all = np.array([ds[i]["sig"] for i in dsid])
    K = len(Pg)
    # label range for n
    span = t_all.max() - t_all.min()
    NOFF = int(np.ceil(span / Pg.min())) + 5
    NB = 2 * NOFF + 1
    G = K * len(ds) * NB
    bests = np.empty(nsim)
    for k in range(nsim):
        delta = rng.uniform(0, Pg[len(Pg) // 2])   # shift in days
        per_p = np.zeros(K)
        for di in range(len(ds)):
            m = dsid == di
            t = t_all[m]; v = v_all[m]; sig = ds[di]["sig"]
            x = (t[None, :] - t0 - delta) / Pg[:, None]
            n = np.rint(x).astype(int)
            r = (t[None, :] - t0 - delta) - n * Pg[:, None]
            msk = np.abs(r) <= L / 2
            # anchor-like exclusion: drop the event window that contains t0
            nanch = np.rint((t0 - t0 - delta) / Pg).astype(int)  # = 0 always
            msk &= (n != nanch[:, None])
            if not msk.any():
                continue
            pi = np.broadcast_to(np.arange(K)[:, None], msk.shape)[msk]
            nl = n[msk] + NOFF
            lab = pi * NB + nl
            sums = np.bincount(lab, weights=v[np.where(msk)[1]], minlength=K * NB)
            cnt = np.bincount(lab, minlength=K * NB)
            cnt_safe = np.maximum(cnt, 1)
            z = sums / (sig * np.sqrt(cnt_safe))
            zz = np.clip(z, 0, 10) * (cnt > 0)
            per_p += zz.reshape(K, NB).sum(axis=1)
        bests[k] = per_p.max()
    return bests


# ------------------------- Gaia line-ups -------------------------

def _g(x):
    try:
        if x is None or str(x) in ("", "nan", "NaN", "None", "null"):
            return np.nan
        return float(x)
    except Exception:
        return np.nan


def conj_times(P, e, w, T):
    o = []
    for f in (np.pi / 2 - w, 3 * np.pi / 2 - w):
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(f / 2), np.sqrt(1 + e) * np.cos(f / 2))
        o.append(T + ((E - e * np.sin(E) + np.pi) % (2 * np.pi) - np.pi) * P / 2 / np.pi)
    return o


def lineup_mc(orb, n=4000, seed=12345):
    P = _g(orb.period); e = _g(orb.eccentricity); w = np.radians(_g(orb.arg_periastron)); T = _g(orb.t_periastron)
    s = np.array([_g(orb.arg_periastron_error) * np.pi / 180, _g(orb.eccentricity_error),
                  _g(orb.period_error), _g(orb.t_periastron_error)])
    s = np.where(np.isfinite(s), s, 0)
    C = np.eye(4)
    co = orb.correlations
    if isinstance(co, str) and len(co) > 10:
        c = np.array([_g(x.strip()) for x in co.strip("()").split(",")])
        if len(c) == 66:
            M = np.eye(12); k = 0
            for j in range(1, 12):
                for i in range(j):
                    M[i, j] = M[j, i] = c[k]; k += 1
            ix = [6, 9, 10, 11]
            C = np.nan_to_num(M[np.ix_(ix, ix)]); np.fill_diagonal(C, 1)
    S = C * np.outer(s, s)
    val, U = np.linalg.eigh(S)
    z = np.random.default_rng(seed).normal(size=(n, 4)) * np.sqrt(np.maximum(val, 0)) @ U.T
    return P, e, w, T, w + z[:, 0], np.clip(e + z[:, 1], 0, 0.98), P + z[:, 2], T + z[:, 3]


def lineups_at(orb, t_dip, n=4000, seed=12345):
    """Return list of (u, ncycle, nominal_time, sigma, z) nearest t_dip for both branches."""
    Z0 = 936.875
    P, e, w, T, wd, ed, Pd, Td = lineup_mc(orb, n=n, seed=seed)
    a = conj_times(P, e, w, T)
    b = conj_times(Pd, ed, wd, Td)
    out = []
    for k in (0, 1):
        # pick integer cycle n so that a[k]+n*P+Z0 is nearest to t_dip
        ncy = int(round((t_dip - Z0 - a[k]) / P))
        tt = a[k] + ncy * P + Z0
        d = (b[k] - a[k]) - np.round((b[k] - a[k]) / Pd) * Pd
        ts = b[k] + ncy * Pd + Z0
        # fix wrap so the drawn branch stays near the nominal one
        ts = ts + np.round((tt - ts) / Pd) * Pd
        sig = 1.4826 * np.median(np.abs(ts - np.median(ts)))
        out.append(dict(u=int(90 if k == 0 else 270), ncycle=ncy, lineup_btjd=float(tt),
                        sigma=float(sig), dt=float(t_dip - tt), z=float((t_dip - tt) / sig)))
    return out


def lineup_at_P(orb, t_dip, P_new, n=4000, seed=999):
    """Line-up near t_dip if the orbital period alone is replaced by P_new."""
    Z0 = 936.875
    P = _g(orb.period); e = _g(orb.eccentricity); w = np.radians(_g(orb.arg_periastron)); T = _g(orb.t_periastron)
    a = conj_times(P_new, e, w, T)
    out = []
    for k, u in enumerate((90, 270)):
        ncy = int(round((t_dip - Z0 - a[k]) / P_new))
        tt = a[k] + ncy * P_new + Z0
        out.append(dict(u=u, ncycle=ncy, lineup_btjd=float(tt), dt=float(t_dip - tt)))
    return out
