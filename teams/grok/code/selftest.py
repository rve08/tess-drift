"""Sanity checks for the bisector timer on synthetic eclipses."""
from __future__ import annotations

import numpy as np

from timing import DAY, LightCurve, bisector_time, time_star


def synthetic_eb(period=2.0, t0=1400.0, duration=0.12, depth_p=0.08, depth_s=0.03,
                 n_sector=8, noise=0.0015, seed=1):
    rng = np.random.default_rng(seed)
    times, fluxes, errs, sectors = [], [], [], []
    for s in range(n_sector):
        t_start = t0 - 1.0 + s * 27.0
        t = np.arange(t_start, t_start + 25.0, 120.0 / DAY)
        f = np.ones_like(t)
        e_min = int(np.floor((t.min() - t0) / period)) - 1
        e_max = int(np.ceil((t.max() - t0) / period)) + 1
        for e in range(e_min, e_max + 1):
            tc = t0 + e * period
            x = (t - tc) / duration
            f -= depth_p * np.clip(1.0 - x**2, 0.0, 1.0) ** 1.5
            ts = tc + 0.5 * period
            xs = (t - ts) / duration
            f -= depth_s * np.clip(1.0 - xs**2, 0.0, 1.0) ** 1.5
        f += rng.normal(0.0, noise, size=len(t))
        times.append(t)
        fluxes.append(f)
        errs.append(np.full_like(t, noise))
        sectors.append(np.full(len(t), s + 1, dtype=int))
    return LightCurve(
        np.concatenate(times),
        np.concatenate(fluxes),
        np.concatenate(errs),
        np.concatenate(sectors),
    )


def main():
    lc = synthetic_eb()
    # one clean eclipse window
    t0 = 1400.0
    sel = np.abs(lc.time - t0) < 0.16
    got = bisector_time(lc.time[sel], lc.flux[sel], lc.flux_err[sel], 0.12)
    assert got is not None, "bisector failed on synthetic eclipse"
    t_ecl, err, nlev, depth = got
    dt = abs(t_ecl - t0) * DAY
    print(f"single eclipse: dt={dt:.2f}s err={err*DAY:.2f}s levels={nlev} depth={depth:.3f}")
    assert dt < 30.0, dt

    eclipses, meta = time_star(123, lc, t0 + 0.01, 2.0)
    prim = [e for e in eclipses if e.kind == "p"]
    sec = [e for e in eclipses if e.kind == "s"]
    print(f"star: {len(prim)} primaries, {len(sec)} secondaries, meta={meta}")
    assert len(prim) >= 20
    assert len(sec) >= 10
    dts = [abs((e.time_btjd - (t0 + e.cycle * 2.0)) * DAY) for e in prim]
    print(f"primary median |O-C| vs truth: {np.median(dts):.2f}s")
    # 120 s cadence; 40 s is well below one sample
    assert np.median(dts) < 40.0
    print("SELFTEST PASS")


if __name__ == "__main__":
    main()
