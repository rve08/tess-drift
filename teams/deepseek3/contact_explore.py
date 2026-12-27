from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
P = 0.25804628
files = {"s19": ROOT.parent / "gpt" / "contact_19.csv", "s59": ROOT.parent / "gpt" / "contact_59.csv"}
data = {}
for key, fn in files.items():
    a = np.genfromtxt(fn, delimiter=",", names=True)
    t = np.asarray(a["btjd"], float)
    f = np.asarray(a["r15"], float)
    good = np.isfinite(t) & np.isfinite(f)
    data[key] = (t[good], f[good], 1.0 if not key.startswith("s") else 0.0)
    print(key, "N", good.sum(), "t", t[good].min(), t[good].max(), "span", t[good].max()-t[good].min())
    print(" flux mean std min max", np.mean(f[good]), np.std(f[good]), np.min(f[good]), np.max(f[good]))
    dt = np.diff(np.sort(t[good]))
    print(" dt quantiles min", np.min(dt), "median", np.median(dt), "max", np.max(dt), "gaps>0.01", np.sum(dt>0.01))

# Fourier fit without smoothing; phase zero is arbitrary until located from the 2nd harmonic maximum.
print("\nFourier amplitudes by sector (phase zero BTJD=0):")
fig, axes = plt.subplots(2, 2, figsize=(13, 9), sharex="col")
phase_all = []
flux_all = []
for ax, (key, (t, f, _)) in zip(axes[0], data.items()):
    ph = (t % P) / P
    X = np.column_stack([np.ones_like(ph)] + [q(2*np.pi*k*ph) for k in range(1, 9) for q in (np.cos, np.sin)])
    coef, *_ = np.linalg.lstsq(X, f, rcond=None)
    resid = f - X @ coef
    amp = [np.hypot(coef[1+2*(k-1)], coef[2+2*(k-1)]) for k in range(1, 9)]
    print(key, "rms resid", np.std(resid), "amps", np.round(amp, 3))
    # second harmonic has period P/2: 2 maxima (bright) and 2 minima. Find deepest minimum phase.
    grid = np.linspace(0, 1, 200000, endpoint=False)
    G = np.column_stack([np.ones_like(grid)] + [q(2*np.pi*k*grid) for k in range(1, 9) for q in (np.cos, np.sin)])
    model = G @ coef
    # report two minima separated by 0.5
    imin = np.argmin(model)
    phmin = grid[imin]
    ph2 = (phmin + 0.5) % 1.0
    imin2 = np.argmin(np.abs(grid-ph2))
    print(key, "deep minimum phase", phmin, model[imin], "opposite", model[imin2], "max", model.max())
    ax.plot(ph, f, "," , alpha=0.25)
    ax.plot(grid, model, color='C1', lw=1)
    ax.set_title(key)
    ax.set_xlabel('phase (BTJD 0 epoch)')
    # residual vs phase
    axes[1, 0 if key=='s19' else 1].plot(ph, resid, ',', alpha=0.25)
    axes[1, 0 if key=='s19' else 1].set_title(key+' residual')
    axes[1, 0 if key=='s19' else 1].set_xlabel('phase')
    phase_all.append(ph)
    flux_all.append(f)

# phase relative to deepest minimum across s59
# locate using the sector 59 fit as best sampled
t59, f59, _ = data['s59']
ph59 = (t59 % P)/P
X = np.column_stack([np.ones_like(ph59)] + [q(2*np.pi*k*ph59) for k in range(1, 9) for q in (np.cos, np.sin)])
coef59,*_ = np.linalg.lstsq(X,f59,rcond=None)
G = np.column_stack([np.ones_like(grid)] + [q(2*np.pi*k*grid) for k in range(1,9) for q in (np.cos,np.sin)])
phmin = grid[np.argmin(G@coef59)]
print("\nPhase zero shifted so primary minimum at phase 0:", phmin)

# Binned medians, each sector normalized by total mean and phase shifted.
fig2, ax = plt.subplots(figsize=(9,5))
for key,(t,f,_) in data.items():
    ph = ((t % P)/P - phmin) % 1.0
    fn = f/np.mean(f)
    edges = np.linspace(0,1,201)
    idx = np.clip(np.digitize(ph, edges)-1,0,199)
    med = np.array([np.median(fn[idx==i]) if np.any(idx==i) else np.nan for i in range(200)])
    ax.plot((edges[:-1]+edges[1:])/2, med, '.', ms=3, label=key)
    print(key, "normalized binned min/max", np.nanmin(med), np.nanmax(med), "ptp", np.nanmax(med)-np.nanmin(med))
ax.set_xlabel('phase, primary minimum at 0')
ax.set_ylabel('flux / mean')
ax.legend()
ax.grid(alpha=.2)
fig2.tight_layout(); fig2.savefig(ROOT/'contact_explore_fold.png', dpi=150)

# compare harmonic amplitudes at 2nd harmonic to DeepSeek2 second harmonic semiamplitudes (counts/s)
summary = {"P":P,"phase_primary_shift":float(phmin),"sectors":{}}
for key,(t,f,_) in data.items():
    ph=(t%P)/P
    X=np.column_stack([np.ones_like(ph)]+[q(2*np.pi*k*ph) for k in range(1,9) for q in (np.cos,np.sin)])
    c,*_=np.linalg.lstsq(X,f,rcond=None)
    resid=f-X@c
    summary["sectors"][key]={"n":len(t),"mean":float(np.mean(f)),"std":float(np.std(f)),"resid_std":float(np.std(resid)),
        "harmonic_amps_counts": [float(np.hypot(c[1+2*(k-1)],c[2+2*(k-1)])) for k in range(1,9)]}
(ROOT/'contact_explore.json').write_text(json.dumps(summary,indent=2))
print('wrote', ROOT/'contact_explore.json', ROOT/'contact_explore_fold.png')
