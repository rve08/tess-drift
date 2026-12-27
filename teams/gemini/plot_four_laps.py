import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from solve_four_laps import kep_shapes

res = json.load(open('teams/gemini/four_laps_sap_results.json'))
targets = json.load(open('teams/gemini/cache/four_laps/targets.json'))

W, H = 1600, 1040
img = Image.new('RGB', (W, H), (252, 252, 254))
dr = ImageDraw.Draw(img)
def gf(sz, b=False):
    for p in ([r'C:\Windows\Fonts\arialbd.ttf'] if b else [r'C:\Windows\Fonts\arial.ttf']):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
ft, fs, fl, fm = gf(24, True), gf(18, True), gf(15, False), gf(13, False)
dr.text((38, 16), 'Clock-Repaired TESS Timing of Four 2+2 Quadruple Candidates Against Gaia DR4 Outer Orbits', fill=(20,24,38), font=ft)

boxes = [(75, 90, 755, 485), (855, 90, 1535, 485), (75, 585, 755, 980), (855, 585, 1535, 980)]
verdicts = {'470026602': 'PASS (p=0.6%)', '306768262': 'UNDECIDED (p=7-32%)', '11479549': 'PASS (p<0.2%, S14/15 fixed)', '195335089': 'PASS (p=0.6-2.0%)'}

for idx, tic in enumerate(['470026602', '306768262', '11479549', '195335089']):
    r = res[tic]; inf = targets[tic]
    Po, eo, Tp, wo = float(inf['P_out_d']), float(inf['e']), float(inf['t_peri_btjd_tcb']), math.radians(float(inf['omega_deg']))
    ocA, ocB = np.array(r['ocA']), np.array(r['ocB'])
    tA, yA, eA = ocA[:,1], ocA[:,2], ocA[:,3]*r['sc']
    tB, yB, eB = ocB[:,1], ocB[:,2], ocB[:,3]*r['sc']
    # Subtract linear ephemeris part from joint fit so pure outer wave is plotted!
    GA, _ = kep_shapes(tA, Po, eo, Tp, wo)
    XA = np.c_[np.ones_like(tA), (tA-2500)/1000.0, GA]
    bA = np.linalg.lstsq(XA/eA[:,None], yA/eA, rcond=None)[0]
    bB = np.linalg.lstsq(XA/eB[:,None], yB/eB, rcond=None)[0]
    yAd = yA - (bA[0] + bA[1]*(tA-2500)/1000.0)
    yBd = yB - (bB[0] + bB[1]*(tB-2500)/1000.0)

    tmin, tmax = min(tA.min(), 1450.0) - 80, max(tA.max(), 3700.0) + 80
    ym = max(400.0, np.max(np.abs(np.r_[yAd, yBd])) * 1.35)
    ym = min(ym, 1800.0)
    x0, y0, x1, y1 = boxes[idx]
    dr.rectangle([x0, y0, x1, y1], fill=(255,255,255), outline=(180,185,198), width=2)
    dr.text((x0+6, y0-26), f"TIC {tic} (P_Gaia={Po:.0f} d, r_AB={r['r_AB']:+.2f}) -> {verdicts[tic]}", fill=(25,32,52), font=fs)
    px = lambda x: x0 + (x - tmin)/(tmax - tmin)*(x1 - x0)
    py = lambda y: y1 - (y + ym)/(2*ym)*(y1 - y0)
    dr.line([(x0+2, py(0)), (x1-2, py(0))], fill=(200,205,216), width=2)
    for xt in range(1500, 3800, 500):
        if tmin < xt < tmax:
            xx = px(xt); dr.line([(xx, y1), (xx, y1+5)], fill=(90,95,110), width=2); dr.text((xx-18, y1+7), str(xt), fill=(70,75,90), font=fm)
    for yt in [-1000, -500, 0, 500, 1000]:
        if -ym < yt < ym:
            yy = py(yt); dr.line([(x0-5, yy), (x0, yy)], fill=(90,95,110), width=2); dr.text((x0-46, yy-7), str(yt), fill=(70,75,90), font=fm)
    dr.text(((x0+x1)//2 - 45, y1+24), 'Time (BTJD)', fill=(45,50,65), font=fl)
    dr.text((x0+10, y0+7), 'Detrended O-C (s)', fill=(45,50,65), font=fm)

    tg = np.linspace(tmin, tmax, 300)
    Gg, _ = kep_shapes(tg, Po, eo, Tp, wo)
    dr.line([(px(t_), py(np.clip(bA[2]*g_, -ym*0.98, ym*0.98))) for t_, g_ in zip(tg, Gg)], fill=(22,92,208), width=3)
    dr.line([(px(t_), py(np.clip(bB[2]*g_, -ym*0.98, ym*0.98))) for t_, g_ in zip(tg, Gg)], fill=(212,72,38), width=3)
    for t_, y_, e_ in zip(tA, yAd, eA):
        X, Y = px(t_), py(np.clip(y_, -ym*0.95, ym*0.95))
        dr.line([(X, py(np.clip(y_-e_,-ym*0.98,ym*0.98))), (X, py(np.clip(y_+e_,-ym*0.98,ym*0.98)))], fill=(22,92,208), width=2)
        dr.ellipse([X-5, Y-5, X+5, Y+5], fill=(22,92,208))
    for t_, y_, e_ in zip(tB, yBd, eB):
        X, Y = px(t_), py(np.clip(y_, -ym*0.95, ym*0.95))
        dr.line([(X, py(np.clip(y_-e_,-ym*0.98,ym*0.98))), (X, py(np.clip(y_+e_,-ym*0.98,ym*0.98)))], fill=(212,72,38), width=2)
        dr.ellipse([X-5, Y-5, X+5, Y+5], fill=(212,72,38))
    dr.text((x0+180, y0+7), f"Pair A ({r['PA']:.3f}d, blue)  vs  Pair B ({r['PB']:.3f}d, red)", fill=(50,55,70), font=fm)

img.save('teams/gemini/four_laps.png')
print('Saved four_laps.png')
