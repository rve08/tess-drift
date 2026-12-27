import json, math, zipfile
import numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageFont

OUT = 'teams/gemini/cache/hidden'
zr = zipfile.ZipFile(f'{OUT}/EPOCH_PARAMETERS_RVS_SINGLE.zip')
summ = json.load(open('teams/gemini/hidden_stars_summary.json'))

W, H = 1560, 960
img = Image.new('RGB', (W, H), (252, 252, 254))
dr = ImageDraw.Draw(img)
def gf(sz, b=False):
    for p in ([r'C:\Windows\Fonts\arialbd.ttf'] if b else [r'C:\Windows\Fonts\arial.ttf']):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
ft, fs, fl, fm = gf(24, True), gf(18, True), gf(15, False), gf(13, False)
dr.text((38, 16), 'Independent Verification of Hidden Third Stars: TIC 155168028 (~626 d) & TIC 30745962 (~505 d)', fill=(20,24,38), font=ft)

def ax(box, xmin, xmax, ymin, ymax, title, xlab, ylab, xt, yt):
    x0, y0, x1, y1 = box
    dr.rectangle([x0, y0, x1, y1], fill=(255,255,255), outline=(180,185,198), width=2)
    dr.text((x0+6, y0-26), title, fill=(25,32,52), font=fs)
    px = lambda x: x0 + (x - xmin)/(xmax - xmin)*(x1 - x0)
    py = lambda y: y1 - (y - ymin)/(ymax - ymin)*(y1 - y0)
    if ymin < 0 < ymax: dr.line([(x0+2, py(0)), (x1-2, py(0))], fill=(200,205,216), width=2)
    for v in xt:
        xx = px(v); dr.line([(xx, y1), (xx, y1+5)], fill=(90,95,110), width=2); dr.text((xx-14, y1+7), f'{v:g}', fill=(70,75,90), font=fm)
    for v in yt:
        yy = py(v); dr.line([(x0-5, yy), (x0, yy)], fill=(90,95,110), width=2); dr.text((x0-44, yy-7), f'{v:g}', fill=(70,75,90), font=fm)
    dr.text(((x0+x1)//2 - len(xlab)*4, y1+25), xlab, fill=(45,50,65), font=fl)
    dr.text((x0+10, y0+7), ylab, fill=(45,50,65), font=fm)
    return px, py

for row_i, (tic, sid, Po, T0o) in enumerate([
    ('155168028', '1931502219567603456', 625.5, 2200.0),
    ('30745962',  '5331803947790932224', 505.5, 2000.0),
]):
    y_top, y_bot = (85, 445) if row_i == 0 else (535, 895)
    rv_nm = [n for n in zr.namelist() if sid in n][0]
    rv = pd.read_csv(zr.open(rv_nm))
    ok = rv['radial_velocity'].notna() & (rv['rv_validity_flag'].astype(str).str.lower()=='true')
    rv = rv[ok]
    tr = rv['obs_time_rv'].values - 1802.5
    vr = rv['radial_velocity'].values
    er = rv['radial_velocity_error'].values
    Pin, T0in = summ[tic]['P_in'], summ[tic]['T0_in']
    phin = 2*np.pi*(tr - T0in)/Pin
    Xin = np.c_[np.ones_like(tr), np.sin(phin), np.cos(phin), np.cos(2*np.pi*(tr-T0o)/Po), np.sin(2*np.pi*(tr-T0o)/Po)]
    kp = np.ones(len(tr), bool)
    for _ in range(3):
        b = np.linalg.lstsq(Xin[kp], vr[kp], rcond=None)[0]
        r = vr - Xin@b; kp = np.abs(r) < 3.5*max(1.4826*np.median(np.abs(r[kp])), 4.0)
    v_clean = vr - (b[0] + b[1]*np.sin(phin) + b[2]*np.cos(phin))
    ph_o = ((tr - T0o) / Po) % 1.0

    pxL, pyL = ax((75, y_top, 745, y_bot), 0.0, 1.0, -45, 45,
                  f'TIC {tic}: Gaia DR4 Third-Star RVs (P = {Po:.1f} d, N = {len(tr)})',
                  'Outer orbital phase', 'RV - gamma - inner (km/s)', [0, 0.25, 0.5, 0.75, 1.0], [-30, -15, 0, 15, 30])
    g_ph = np.linspace(0, 1, 200)
    dr.line([(pxL(p), pyL(b[3]*np.cos(2*np.pi*p) + b[4]*np.sin(2*np.pi*p))) for p in g_ph], fill=(22,92,208), width=3)
    for p, v, e, k_ok in zip(ph_o, v_clean, er, kp):
        if -44 < v < 44:
            col = (22,92,208) if k_ok else (180,180,190)
            X, Y = pxL(p), pyL(v)
            dr.line([(X, pyL(max(-44,v-e))), (X, pyL(min(44,v+e)))], fill=col, width=2)
            dr.ellipse([X-4, Y-4, X+4, Y+4], fill=col)

    AU_KMS, C_AU_S = 149597870.7/86400.0, 499.004784
    s_val = summ[tic]['s_comb']
    rps_val = summ[tic]['r_ps']
    fac_s = (Po / (2*np.pi * AU_KMS)) * C_AU_S * s_val
    if tic == '155168028':
        tess_pts = [(1750.2, 498.4, 7.6), (2839.2, -129.2, 22.2), (2868.2, -38.3, 28.0), (3571.9, 63.7, 18.1), (3597.5, 113.5, 10.0)]
    else:
        tess_pts = [(1528.9, 171.9, 57.1), (1556.3, 207.4, 7.1), (2267.5, -248.7, 24.4), (2293.9, -293.2, 12.5), (3001.6, 128.4, 26.0)]
    tp = np.array([x[0] for x in tess_pts]); yp = np.array([x[1] for x in tess_pts]); ep = np.array([x[2] for x in tess_pts])
    L_mod = fac_s * (b[3]*np.sin(2*np.pi*(tp-T0o)/Po) - b[4]*np.cos(2*np.pi*(tp-T0o)/Po))
    Xlin = np.c_[np.ones_like(tp), (tp-2500)/1000]
    blin = np.linalg.lstsq(Xlin/ep[:,None], (yp - L_mod)/ep, rcond=None)[0]
    yp_det = yp - Xlin@blin
    ph_t = ((tp - T0o) / Po) % 1.0

    pxR, pyR = ax((845, y_top, 1515, y_bot), 0.0, 1.0, -450, 450,
                  f'TIC {tic}: Opposite TESS ETVs (s = {s_val:+.2f}, r_ps = {rps_val:+.3f})',
                  'Outer orbital phase', 'Eclipse O-C (seconds)', [0, 0.25, 0.5, 0.75, 1.0], [-300, -150, 0, 150, 300])
    dr.line([(pxR(p), pyR(fac_s*(b[3]*np.sin(2*np.pi*p) - b[4]*np.cos(2*np.pi*p)))) for p in g_ph], fill=(212,72,38), width=3)
    for p, y, e in zip(ph_t, yp_det, ep):
        X, Y = pxR(p), pyR(np.clip(y, -430, 430))
        dr.line([(X, pyR(np.clip(y-e,-430,430))), (X, pyR(np.clip(y+e,-430,430)))], fill=(212,72,38), width=3)
        dr.ellipse([X-6, Y-6, X+6, Y+6], fill=(212,72,38))

img.save('teams/gemini/hidden_stars.png')
print('Saved hidden_stars.png')
