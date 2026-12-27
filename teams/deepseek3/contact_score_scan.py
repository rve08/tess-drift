from pathlib import Path
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
P = 0.25804628
# Read target and mask the separate third-body dip exactly as in the permitted prior analysis.
s19 = np.genfromtxt(ROOT.parent / "gpt" / "contact_19.csv", delimiter=",", names=True)
s59 = np.genfromtxt(ROOT.parent / "gpt" / "contact_59.csv", delimiter=",", names=True)
t19, f19 = np.asarray(s19["btjd"], float), np.asarray(s19["r15"], float)
keep19 = ~((t19 >= 1818.55) & (t19 <= 1819.80))
t19, f19 = t19[keep19], f19[keep19]
t59, f59 = np.asarray(s59["btjd"], float), np.asarray(s59["r15"], float)
ph0 = 0.03394  # deepest minimum of the s59 Fourier fit, BTJD 0 epoch, P fixed by job
exptime = {0: 0.020833333, 1: 0.000555556}  # days; s19=30min, s59=2min
Ds = []
for i, (t, f) in enumerate([(t19, f19), (t59, f59)]):
    y = f / np.mean(f)
    ph = (t / P - ph0) % 1.0
    tc = (t - np.mean(t)) / (0.5 * (t.max() - t.min()))
    cols = [np.ones_like(tc), tc, tc**2, tc**3]
    Ds.append(dict(y=y, ph=ph, poly=np.column_stack(cols), i=i, exptime=exptime[i]))
Y = np.concatenate([d['y'] for d in Ds])
# Design baseline blocks (4 cubic terms per sector)

def model_on_phase(grid_flux, ph):
    # grid_flux has phase 0..1 excluding 1; interpolate periodically
    x = np.arange(len(grid_flux)) / len(grid_flux)
    xx = np.concatenate([x - 1, x, x + 1])
    ff = np.concatenate([grid_flux, grid_flux, grid_flux])
    return np.interp(ph, xx, ff)

def boxcar(ph, val, width):
    # sample a periodic boxcar integral around ph, symmetric in phase
    n = 31
    offsets = (np.arange(n) + 0.5) / n - 0.5
    acc = np.zeros_like(ph, dtype=float)
    for off in offsets:
        acc += model_on_phase(val, (ph + off * width) % 1.0)
    return acc / n

def score(grid_flux, smooth19=True):
    # align deepest minimum to phase zero
    c = grid_flux - grid_flux.mean()
    k = int(np.argmin(c))
    c = np.roll(c, -k)  # new phase0 corresponds old min: c_new[i]=c_old[i+k]
    Ws = []
    for d in Ds:
        w = model_on_phase(c, d['ph'])
        if d['i'] == 0 and smooth19:
            w = boxcar(d['ph'], c, d['exptime'] / P)
        Ws.append(w)
    W = np.concatenate(Ws)
    # block baseline columns
    B = np.zeros((len(Y), 8))
    off = 0
    for j, d in enumerate(Ds):
        B[off:off+len(d['y']), 4*j:4*j+4] = d['poly']
        off += len(d['y'])
    # free beta and cubic baseline
    X = np.column_stack([B, W])
    coef,*_ = np.linalg.lstsq(X, Y, rcond=None)
    res = Y - X@coef
    beta = coef[-1]
    rss = float(res@res)
    out = dict(beta=beta, rss=rss, rms=float(np.sqrt(np.mean(res**2))))
    # fixed beta: solve just baseline
    for bfix in (0.1175, 0.13, 0.15):
        yb = Y - bfix*W
        cb,*_ = np.linalg.lstsq(B, yb, rcond=None)
        rb = yb - B@cb
        out[f'rss_{bfix}'] = float(rb@rb)
    return out

rows=[]
for fn in sorted((ROOT/'contact_scan').glob('*.csv')):
    arr=np.loadtxt(fn,delimiter=',',skiprows=1)
    flux=arr[:,1]
    # normalize model already unit mean; remove tiny mean
    flux=flux/flux.mean()
    sc=score(flux)
    meta=json.loads((ROOT/'contact_scan'/(fn.stem+'.json')).read_text())
    meta.update(sc); meta['file']=fn.name
    rows.append(meta)
rows.sort(key=lambda r:r['rss'])
for r in rows[:12]:
    print(f"{r['q']:.3f} i{r['incl']:.0f} f{r['fillout']:.2f} t{r['teff1']:.0f}/{r['teff2']:.0f} beta_free {r['beta']:.4f} rms {r['rms']:.5f} rss {r['rss']:.4f} | fixed .1175 {r['rss_0.1175']:.4f}, .13 {r['rss_0.13']:.4f}, .15 {r['rss_0.15']:.4f}")
(ROOT/'contact_score_scan.json').write_text(json.dumps(rows,indent=2))
print('N',len(Y),'rows',len(rows))
