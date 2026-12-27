"""Injection-recovery test for the standing-still speed search."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

from standing_still_analyze import ALIASES, batched_orthonormal, load_rv

TEAM = pathlib.Path(__file__).resolve().parent
ROOT = TEAM / "cache" / "standing_still"
NULL = ROOT / "null"


def scan_real(t, y, sig, freq_in, freqs, keep):
    w = 1.0 / sig
    n = len(t)
    cols = [np.ones(n)]
    for k in (1, 2):
        cols += [np.sin(2 * np.pi * k * freq_in * t),
                 np.cos(2 * np.pi * k * freq_in * t)]
    B = np.column_stack(cols)
    Bw = B * w[:, None]
    Q, _ = np.linalg.qr(Bw, mode="reduced")
    coef = np.linalg.lstsq(Bw, y * w, rcond=None)[0]
    rw = (y - B @ coef) * w
    phase = 2 * np.pi * freqs[:, None] * t[None, :]
    G = np.stack([np.cos(phase), np.sin(phase), np.cos(2 * phase), np.sin(2 * phase)], axis=2)
    G *= w[None, :, None]
    proj = np.einsum("fnm,np->fmp", G, Q)
    G -= np.einsum("fmp,np->fnm", proj, Q)
    U = batched_orthonormal(G)
    c = np.einsum("fnm,n->fm", U, rw)
    gain = np.sum(c * c, axis=1)
    gain[~keep] = -np.inf
    return float(np.max(gain)), float(freqs[int(np.argmax(gain))])


def main():
    rng = np.random.default_rng(2026122602)
    res = pd.read_csv(TEAM / "standing_still_speed_results.csv", dtype={"source_id": str})
    res = res[~res.is_control].copy()
    targets = pd.read_csv(ROOT / "standing_still_targets.csv", dtype={"source_id": str})
    freq = targets.set_index("source_id").frequency.to_dict()
    rows = []
    for K in (1.0, 2.0, 5.0, 10.0, 20.0):
        for j in range(100):
            sid = str(res.source_id.iloc[int(rng.integers(len(res)))])
            q = load_rv(sid)
            t = q.t.to_numpy(float); sig = q.s.to_numpy(float)
            T = float(t.max() - t.min())
            Pinj = float(np.exp(rng.uniform(np.log(50.0), np.log(1500.0))))
            ph = float(rng.uniform(0, 2 * np.pi))
            signal = K * np.cos(2 * np.pi * t / Pinj + ph)
            y_inj = q.v.to_numpy(float) + signal
            df = 1 / (8 * T)
            freqs = np.linspace(1 / 1500.0, 1 / 50.0, int(np.ceil((1 / 50 - 1 / 1500) / df)) + 1)
            Pv = 1 / freqs
            keep = np.ones(len(freqs), bool)
            for p0 in ALIASES:
                keep &= np.abs(Pv - p0) / p0 > 0.05
            gain, bestf = scan_real(t, y_inj, sig, float(freq[sid]), freqs, keep)
            null = np.load(NULL / f"{sid}.npy")
            recovered = bool(gain >= np.quantile(null, 0.99))
            rows.append(dict(
                K_kms=K, trial=j, source_id=sid, n_visits=len(q),
                P_inj_d=Pinj, phase=ph, best_P_d=1.0 / bestf,
                gain_inj=gain, null_threshold_p99=float(np.quantile(null, 0.99)),
                recovered=recovered,
                injected_period_in_masked_window=bool(not keep[np.argmin(np.abs(freqs - 1 / Pinj))]),
            ))
            if len(rows) % 25 == 0:
                pd.DataFrame(rows).to_csv(TEAM / "standing_still_injection_results.csv", index=False)
                print("done", len(rows), flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(TEAM / "standing_still_injection_results.csv", index=False)
    summary = d.groupby("K_kms").agg(
        n=("recovered", "size"), recovered=("recovered", "sum"),
        recovery_fraction=("recovered", "mean"),
    ).reset_index()
    summary.to_csv(TEAM / "standing_still_injection_summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
