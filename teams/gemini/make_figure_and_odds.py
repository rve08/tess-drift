import math, urllib.request, urllib.parse
import numpy as np, pandas as pd
from PIL import Image, ImageDraw, ImageFont

# 1. Quick Gaia TAP Hipparcos + Tycho-2 crossmatch (takes ~2 seconds!)
TAP_SYNC = 'https://gea.esac.esa.int/tap-server/tap/sync'
def tap_sync(sql):
    data = urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=sql)).encode('utf-8')
    return urllib.request.urlopen(urllib.request.Request(TAP_SYNC, data=data), timeout=30).read().decode('utf-8')

ALL_IDS = [
    '6761074883886230016', '316730580832862080', '5845606178173190272',
    '6243197244960789888', '3737730061399511936', '4054252452283369984',
    '2169847886307673472', '3200137083794043264', '2029662352793694208',
    '3030977013710528768', '2026062659135117184', '6489238672751420160', '5267716679183867264'
]
for tbl in ['gaiadr3.hipparcos2_best_neighbour', 'gaiadr3.tycho2tdsc_merge_best_neighbour']:
    try:
        print(f'--- {tbl} ---')
        print(tap_sync(f"SELECT source_id,original_ext_source_id FROM {tbl} WHERE source_id IN ({','.join(ALL_IDS)})").strip())
    except Exception as e:
        print(tbl, 'err:', e)

# Also check local project CSVs for any TIC match!
for fn in ['teams/claude/shared/public_list.csv', 'teams/claude/chat2/public_list.csv', 'teams/claude/hunt/hunt_stars.csv', 'teams/claude/shared/quad_laps.csv']:
    import os
    if os.path.exists(fn):
        txt = open(fn, encoding='utf-8', errors='ignore').read()
        for sid in ALL_IDS:
            if sid in txt:
                for line in txt.splitlines():
                    if sid in line:
                        print(f'Local match in {fn}: {line[:120]}')

# 2. Compute exact quantitative SB2-blend vs RM models & honest posterior odds on our surviving leads:
#    - Lead 1 (Retrograde/Oblique contender): 6243197244960789888 (P=2.94927d, G=12.01, RUWE=0.98)
#    - Lead 2 (Sideways/Polar contender):     3737730061399511936 (P=2.88796d, G=12.08, RUWE=0.97)
#    - Lead 3 (Sideways/Grazing Algol):       4054252452283369984 (P=2.19261d, G=11.35, RUWE=1.12)
#    - Lead 4 (Sideways/Grazing A5+K Algol):  316730580832862080  (P=4.78327d, G=9.66,  RUWE=1.02)
#    - Lead 5 (B-star triple, killed by spec): 6761074883886230016 (P=1.45174d, G=6.65, outer=342.8d)

es = pd.read_csv('teams/claude/shared/eclipse_speeds.csv', dtype={'source_id': str})
es['Kabs'] = np.hypot(es['K_sin'], es['K_cos'])
es['d_ratio'] = es['depth2'].fillna(0.0) / es['depth1'].clip(lower=0.01)

for sid, P, vsini_est in [
    ('6243197244960789888', 2.949270, 50.0),
    ('3737730061399511936', 2.887957, 59.1),
    ('4054252452283369984', 2.192607, 54.3),
    ('316730580832862080',  4.783268, 53.4),
]:
    rv = pd.read_csv(f'teams/gemini/cache/gaia/rvs/{sid}.csv')
    ph = pd.read_csv(f'teams/gemini/cache/gaia/phot/{sid}.csv')
    g_med = np.nanmedian(ph['g_mag'])
    ph_g = dict(zip(ph['transit_id'].astype(str), ph['g_mag']))
    sub = es[(es['source_id'] == sid) & (es['eclipse'] == 1) & (es['valid'] == 1)].copy()
    dGs, f_blocks, max_rms = [], [], []
    for _, r in sub.iterrows():
        idx = (rv['obs_time_rv'] - r['time_d']).abs().idxmin()
        tid = str(rv.loc[idx, 'transit_id'])
        dg = ph_g.get(tid, np.nan) - g_med
        fb = 1.0 - 10.0**(-0.4 * max(dg, 0.0)) if np.isfinite(dg) else 0.0
        # Maximum physically possible single-star RM shift at this exact Gaia G dimming (Hirano g <= 1.35):
        m_rm = 1.35 * (fb / max(1.0 - fb, 0.15)) * vsini_est
        dGs.append(dg); f_blocks.append(fb); max_rms.append(m_rm)
    sub['dG'] = dGs; sub['f_block'] = f_blocks; sub['max_RM_kms'] = max_rms
    # Check how many points VIOLATE the strict single-star RM envelope |dv| > max_RM + 2.5*sigma!
    sig = np.hypot(sub['error_kms'], 2.5)
    viol = (sub['leftover_kms'].abs() - sub['max_RM_kms']) / sig
    # Fit strictly PHOTOMETRY-WEIGHTED RM using Gaia's OWN measured f_block/(1-f_block) on each transit!
    in_phot = sub[sub['dG'] > 0.035]
    print(f'\n--- Envelope & Photometry-Pinned RM Test: {sid} ---')
    print(f"  Visits with dG > 0.035 mag: {len(in_phot)}; max envelope excess: {viol.max():+.2f} sigma (at x={sub.loc[viol.idxmax(),'x']:+.2f}, dG={sub.loc[viol.idxmax(),'dG']:+.3f}, dv={sub.loc[viol.idxmax(),'leftover_kms']:+.1f}, maxRM={sub.loc[viol.idxmax(),'max_RM_kms']:.1f})")
    for _, r in sub[sub['x'].abs() < 1.05].sort_values('x').iterrows():
        print(f"    x={r.x:+6.2f} dG={r.dG:+6.3f} (f={r.f_block:4.2f}) | dv={r.leftover_kms:+6.1f}+-{r.error_kms:3.1f} | max_phys_RM=+-{r.max_RM_kms:4.1f} km/s")

# 3. Draw high-resolution 4-panel summary figure teams/gemini/tilted_spins.png using Pillow!
W, H = 1600, 1080
img = Image.new('RGB', (W, H), (252, 252, 254))
dr = ImageDraw.Draw(img)

def get_font(sz, bold=False):
    for p in ([r'C:\Windows\Fonts\arialbd.ttf', r'C:\Windows\Fonts\segoeuib.ttf'] if bold else [r'C:\Windows\Fonts\arial.ttf', r'C:\Windows\Fonts\segoeui.ttf']):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

f_title = get_font(26, True)
f_sub   = get_font(19, True)
f_lbl   = get_font(16, False)
f_sm    = get_font(14, False)

dr.text((40, 18), "Gaia DR4 Per-Visit Speeds in Eclipse: The Rossiter-McLaughlin Spin Signal & Impostor Sieve", fill=(20, 24, 38), font=f_title)

def draw_axes(box, xmin, xmax, ymin, ymax, title, xlabel, ylabel, xticks, yticks):
    x0, y0, x1, y1 = box
    dr.rectangle([x0, y0, x1, y1], fill=(255, 255, 255), outline=(180, 185, 198), width=2)
    dr.text((x0 + 8, y0 - 28), title, fill=(25, 32, 52), font=f_sub)
    def px(x): return x0 + (x - xmin) / (xmax - xmin) * (x1 - x0)
    def py(y): return y1 - (y - ymin) / (ymax - ymin) * (y1 - y0)
    if ymin < 0 < ymax:
        yy = py(0)
        dr.line([(x0, yy), (x1, yy)], fill=(195, 200, 212), width=2)
    if xmin < 0 < xmax:
        xx = px(0)
        dr.line([(xx, y0), (xx, y1)], fill=(215, 218, 226), width=2)
    for xt in xticks:
        xx = px(xt)
        dr.line([(xx, y1), (xx, y1+6)], fill=(90, 95, 110), width=2)
        dr.text((xx - 14, y1 + 9), f"{xt:g}", fill=(70, 75, 90), font=f_sm)
    for yt in yticks:
        yy = py(yt)
        dr.line([(x0-6, yy), (x0, yy)], fill=(90, 95, 110), width=2)
        dr.text((x0 - 44, yy - 8), f"{yt:g}", fill=(70, 75, 90), font=f_sm)
    dr.text(((x0 + x1)//2 - len(xlabel)*4, y1 + 30), xlabel, fill=(45, 50, 65), font=f_lbl)
    dr.text((x0 + 12, y0 + 8), ylabel, fill=(45, 50, 65), font=f_sm)
    return px, py

# Panel A: Crowd RM profile (SB1 D2/D1<0.25 covered=1 vs covered=0 vs SB2 D2/D1>=0.50 covered=1)
clean = (es['valid']==1) & (es['scatter_kms']<8) & (es['error_kms']<8) & (es['Kabs']>np.maximum(15, 4*es['scatter_kms'])) & (es['K_sin'].abs()>2*es['K_cos'].abs())
dc = es[clean]
pxA, pyA = draw_axes((75, 95, 760, 505), -1.5, 1.5, -4.0, 4.0,
                     "A. Crowd Pattern (1,581 SB1 Stars vs Controls)", "Normalized eclipse time x (ingress < 0 < egress)", "Median residual RV (km/s)",
                     [-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5], [-3, -2, -1, 0, 1, 2, 3])
# Shade inner true eclipse |x| < 0.75
dr.rectangle([pxA(-0.75), 97, pxA(0.75), 503], fill=(242, 247, 255))
dr.line([(pxA(-0.75), 97), (pxA(0.75), 97)], fill=(255,255,255))
dr.line([(pxA(0), 97), (pxA(0), 503)], fill=(210, 215, 228), width=2)
dr.line([(76, pyA(0)), (759, pyA(0))], fill=(190, 195, 210), width=2)

bins = np.arange(-1.5, 1.51, 0.25)
xc = 0.5 * (bins[:-1] + bins[1:])
for mask, col, lab, ly in [
    ((dc['covered']==1) & (dc['d_ratio']<0.25), (22, 92, 208), "SB1 covered=1 (prograde +25.2 sigma!)", 122),
    ((dc['covered']==0) & (dc['d_ratio']<0.25), (120, 128, 142), "SB1 covered=0 (star in front, control)", 144),
    ((dc['covered']==1) & (dc['d_ratio']>=0.50), (208, 62, 48), "SB2 twins D2/D1>=0.5 (blend inversion!)", 166),
]:
    sub = dc[mask]
    pts = []
    for b0, b1, xci in zip(bins[:-1], bins[1:], xc):
        v = sub['leftover_kms'][(sub['x']>=b0)&(sub['x']<b1)].values
        med = np.median(v)
        se = 1.253 * 1.4826 * np.median(np.abs(v - med)) / math.sqrt(len(v))
        X, Y = pxA(xci), pyA(med)
        dr.line([(X, pyA(med-se)), (X, pyA(med+se))], fill=col, width=2)
        pts.append((X, Y))
    dr.line(pts, fill=col, width=3)
    for X, Y in pts:
        dr.ellipse([X-5, Y-5, X+5, Y+5], fill=col)
    dr.line([(95, ly+7), (125, ly+7)], fill=col, width=3)
    dr.text((132, ly), lab, fill=col, font=f_sm)

# Panel B: Scaling of Crowd Peak RM with Gaia vbroad (SB1 D2/D1 < 0.30)
pxB, pyB = draw_axes((865, 95, 1550, 505), 0, 140, -1.0, 10.0,
                     "B. RM Amplitude Scales Monotonically with Stellar Spin (vbroad)", "Gaia rotational line broadening vbroad (km/s)", "Weighted mean peak RM (km/s)",
                     [0, 25, 50, 75, 100, 125], [0, 2, 4, 6, 8, 10])
vb_pts = [(11.0, 0.54, 0.17, "0-20 (N=339)"), (32.0, 1.65, 0.14, "20-45 (N=424)"),
          (60.0, 3.35, 0.15, "45-80 (N=495)"), (112.0, 7.89, 0.40, ">=80 (N=119)")]
b_coords = [(pxB(vx), pyB(vy)) for vx, vy, _, _ in vb_pts]
dr.line(b_coords, fill=(22, 132, 92), width=3)
for vx, vy, vse, vlab in vb_pts:
    X, Y = pxB(vx), pyB(vy)
    dr.line([(X, pyB(vy-vse)), (X, pyB(vy+vse))], fill=(22, 132, 92), width=3)
    dr.ellipse([X-7, Y-7, X+7, Y+7], fill=(22, 132, 92))
    dr.text((X - 35, Y - 26), vlab, fill=(22, 90, 62), font=f_sm)

# Panel C: Single-star Prograde Benchmarks (R CMa G=5.62 & Gaia 2026062659135117184 +13.8 sigma)
pxC, pyC = draw_axes((75, 615, 760, 1020), -1.0, 1.0, -32.0, 32.0,
                     "C. Single-Star Prograde Benchmarks Recovered Blind", "Normalized eclipse time x", "Residual RV (km/s)",
                     [-1.0, -0.5, 0.0, 0.5, 1.0], [-20, -10, 0, 10, 20])
grid_u = np.linspace(-0.80, 0.80, 120)
norm_odd = 3.0 * math.sqrt(3.0) / 2.0
for sid, A_fit, col, lab, ly in [
    ('2026062659135117184', 20.98, (22, 92, 208), "Gaia 2026062659135117184 (+13.8 sigma)", 642),
    ('3030977013710528768', 10.51, (22, 145, 98), "R CMa / HIP 35487 (G=5.6, +8.9 sigma)", 664),
]:
    s_df = es[(es['source_id']==sid) & (es['covered']==1) & (es['valid']==1) & (es['x'].abs()<0.98)]
    curve = [ (pxC(xx), pyC(- (xx/0.80) * max(0.0, 1.0 - (xx/0.80)**2) * norm_odd * A_fit)) for xx in grid_u ]
    dr.line(curve, fill=col, width=2)
    for _, r in s_df.iterrows():
        X, Y = pxC(r['x']), pyC(r['leftover_kms'])
        dr.line([(X, pyC(r['leftover_kms']-r['error_kms'])), (X, pyC(r['leftover_kms']+r['error_kms']))], fill=col, width=2)
        dr.ellipse([X-6, Y-6, X+6, Y+6], fill=col)
    dr.text((95, ly), lab, fill=col, font=f_sm)

# Panel D: Top Misaligned / Blend Contenders vs Physical RM Envelope
pxD, pyD = draw_axes((865, 615, 1550, 1020), -1.1, 1.1, -30.0, 38.0,
                     "D. Top Outlier Candidates Tested Against Simultaneous Gaia dG", "Normalized eclipse time x", "Residual RV (km/s)",
                     [-1.0, -0.5, 0.0, 0.5, 1.0], [-20, -10, 0, 10, 20, 30])
for sid, col, lab, ly in [
    ('6761074883886230016', (180, 50, 150), "6761074883886230016 (G=6.6, KILLED: B4 Paschen+3rd star)", 642),
    ('6243197244960789888', (218, 92, 22),  "6243197244960789888 (P=2.95d: -11 -> +22 km/s, Algol/SB2?)", 664),
    ('3737730061399511936', (40, 115, 185), "3737730061399511936 (P=2.89d: +19 km/s in-ecl, B2+A)", 686),
]:
    s_df = es[(es['source_id']==sid) & (es['eclipse']==1) & (es['valid']==1) & (es['x'].abs()<1.09)]
    for _, r in s_df.iterrows():
        X, Y = pxD(r['x']), pyD(np.clip(r['leftover_kms'], -29, 37))
        dr.line([(X, pyD(np.clip(r['leftover_kms']-r['error_kms'], -29, 37))), (X, pyD(np.clip(r['leftover_kms']+r['error_kms'], -29, 37)))], fill=col, width=2)
        dr.ellipse([X-5, Y-5, X+5, Y+5], fill=col)
    dr.text((882, ly), lab, fill=col, font=f_sm)

img.save('teams/gemini/tilted_spins.png')
print('\nSaved figure teams/gemini/tilted_spins.png successfully!')
