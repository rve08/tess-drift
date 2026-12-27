"""Make a self-contained HTML evidence atlas and one row of metrics per target."""
from r2_common import *
from astropy.io import fits
from html import escape
import math
def keyed(name):return {r['tic']:r for r in load('r2_'+name+'.csv')}
def subset(name,tic):return [r for r in load('r2_'+name+'.csv') if r['tic']==tic]
checks=keyed('checks'); seasons=keyed('seasons');activity=keyed('activity')
uncertain={'140659978','25078924','243248327','201176965','372758722','256368884'}
def make_row(tic):
    c=checks[tic];b=seasons[tic];d=diag[tic]
    nearest=next(r for r in subset('neighbors',tic) if int(r['n_inside'])>0)
    plots=[r for r in subset('locations',tic) if r['type']=='p']
    a=np.array([(n,t) for j in obs[tic] for n,t,_ in ev[tic,j,'p']])
    light=subset('budget',tic)
    tests=subset('tests',tic)
    n,t=a.T
    r=dict(tic=tic,majority_class=next(s['majority_class'] for s in short if s['tic']==tic),
           verdict='undecided' if tic in uncertain else 'survives',period_d=d['period'],
           period_change_s=(d['period']-float(pilot[tic]['period_d']))*DAY,
           max_event_resid_cycles=max(abs(residual(n,t)))/d['period'],
           other_tic=nearest['other'],sep_arcsec=nearest['sep_arcsec'],delta_mag=nearest['dmag'],
           crowd_min=min(float(v['crowdsap']) for v in subset('apertures',tic)),
           offset_early_pix=plots[0]['offset_pixel'],offset_late_pix=plots[1]['offset_pixel'],
           sectors_loss_above_budget=sum(float(v['loss'])>float(v['contam']) for v in light),
           median_sap_loss=np.median([float(v['loss']) for v in light]),
           linear_pass=tests[0]['flag'],cubic_pass=tests[1]['flag'],
           season_pass=b['survive'],season_tested=b['tested'],conditional_bic=max(float(b['cond_q']),float(b['cond_h'])),
           fixed_contrast_r=b['r_quad'])
    r.update(c)
    return r
def scatter(tic,which):
    p=team['gpt'][tic,'p'];s=team['gpt'][tic,'s']
    series=[]
    if which==0:
        keys=sorted(p)
        for group,lbl,color in [(p,'Primary','#155984'),(s,'Secondary','#bf4c26')]:
            js=sorted(group)
            if len(js)<3:continue
            t=np.array([group[j]['time_btjd'] for j in js])
            y=residual([group[j]['cycle'] for j in js],[group[j]['oc_seconds'] for j in js])
            err=np.hypot([group[j]['err_seconds'] for j in js],5)
            series.append((js,t,y,err,lbl,color))
        label='Barycentric time (BTJD)'
    elif which==1:
        for name,color in [('claude','#278b76'),('gpt','#155984'),('grok','#8b55a2')]:
            group=team[name][tic,'p'];js=sorted(group)
            t=np.array([group[j]['time_btjd'] for j in js])
            y=residual(t,[group[j]['oc_seconds'] for j in js])
            series.append((js,t,y,np.zeros(len(y)),name,color))
        label='Barycentric time (BTJD)'
    else:
        rr=subset('series',tic);js=[int(r['sector']) for r in rr]
        x=[p[j]['cycle'] for j in js]
        t=residual(x,[float(r['quad_diff']) for r in rr])*1000
        y=residual(x,[p[j]['oc_seconds'] for j in js])
        series.append((js,t,y,np.zeros(len(y)),'Primary','#155984'))
        label='Quadrature contrast (parts per thousand)'
    tx=np.concatenate([q[1] for q in series])
    lim=max(np.max(abs(q[2])) for q in series)*1.12
    X=lambda x:62+330*(x-tx.min())/np.ptp(tx)
    Y=lambda y:118-82*y/lim
    v=['<svg viewBox="0 0 412 252" role="img">']
    for tick in [-lim,-lim/2,0,lim/2,lim]:
        c='#9cb1be' if tick==0 else '#e3e9ee'
        v.append(f'<path d="M56 {Y(tick)}H400" stroke="{c}"/><text x="50" y="{Y(tick)+4}" text-anchor="end">{tick:.0f}</text>')
    for x in np.linspace(tx.min(),tx.max(),4):
        v.append(f'<text x="{X(x)}" y="221" text-anchor="middle">{x:.1f}</text>')
    for i,(js,t,y,e,name,color) in enumerate(series):
        v.append(f'<text x="{56+i*100}" y="17" style="fill:{color};font-weight:bold">{name}</text>')
        for j,da,dy,err in zip(js,t,y,e):
            cx=X(da)+(-1.6+i*1.6 if which==1 else 0)
            v.append(f'<g fill="{color}" stroke="{color}"><title>{name} · S{j} · {dy:.1f} s</title><path d="M{cx} {Y(max(-lim,dy-err))}V{Y(min(lim,dy+err))}" opacity=".55"/><circle cx="{cx}" cy="{Y(dy)}" r="3.3" opacity=".8"/></g>')
    return ''.join(v)+f'<text x="222" y="245" text-anchor="middle">{label}</text></svg>'

def stamp(tic,r):
    j=int(r['sector'])
    image=np.load(out/f'{tic}-{j}-p.npy')
    mask=(fits.getdata(filename(obs[tic][j]),2)&2)>0
    ny,nx=image.shape
    scale=min(172/nx,172/ny)
    v=['<svg viewBox="0 0 188 214" role="img">']
    peak=np.nanmax(image)
    for (y,x),flux in np.ndenumerate(image):
        f=np.sqrt(max(0,flux/peak))
        color='rgb(%d,%d,%d)'%(14+235*f,39+177*f,61+44*f)
        v.append(f'<rect x="{8+x*scale}" y="{8+(ny-1-y)*scale}" width="{scale+.1}" height="{scale+.1}" fill="{color}"/>')
    for y,x in np.argwhere(mask):
        for dx,dy in [(0,1),(0,-1),(-1,0),(1,0)]:
            if 0<=x+dx<nx and 0<=y+dy<ny and mask[y+dy,x+dx]:continue
            u=8+(x+.5+dx*.5)*scale;z=8+(ny-.5-y-dy*.5)*scale
            v.append(f'<path d="M{u-abs(dy)*scale/2} {z-abs(dx)*scale/2} l{abs(dy)*scale} {abs(dx)*scale}" stroke="#78e6db" fill="none"/>')
    x=8+(float(r['target_x'])+.5)*scale;y=8+(ny-.5-float(r['target_y']))*scale
    u=x+float(r['dx_pixel'])*scale;z=y-float(r['dy_pixel'])*scale
    v.append(f'<circle cx="{x}" cy="{y}" r="6" stroke="white" fill="none" stroke-width="1.8"/><path d="M{u-4} {z}h8 M{u} {z-4}v8" stroke="#ad1b48" stroke-width="2.3"/>')
    v.append(f'<text x="94" y="201" text-anchor="middle">S{j} · {float(r["offset_pixel"]):.2f} px</text></svg>')
    return ''.join(v)
def build():
    rows=[make_row(tic) for tic in tics]
    save('r2_summary.csv',rows)
    html=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TESS eclipse timing | Round 2</title><style>
body{background:#edf1f3;color:#193448;font:16px/1.5 system-ui;margin:auto;max-width:1450px;padding:2vw}h1{font-size:clamp(28px,4vw,48px);margin:8px 0}
h2{font-size:24px;margin:0}h3{font-size:15px;font-weight:600;margin:8px 0}article{padding:22px;background:white;margin:20px auto;border-top:4px solid #197865;break-inside:avoid}
.hold{border-color:#b15c25}svg{width:100%;display:block}text{font:12px system-ui;fill:#375262}
a{color:#145879}nav{display:flex;flex-wrap:wrap;gap:6px}nav a{background:white;padding:3px 9px;text-decoration:none}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(345px,100%),1fr));gap:22px}.pixel{display:flex}.pixel svg{width:50%}p{max-width:1000px}small{color:#516c7c}summary{cursor:pointer;color:#145879;margin:10px 0}
@media print{body{padding:0;background:white}nav{display:none}.grid{grid-template-columns:repeat(3,1fr)}article{padding:0}}
</style><body><header id="top">TESS DRIFT &nbsp; / &nbsp; GPT &nbsp; / &nbsp; ROUND 2</header><h1>Do the eclipse times hold up?</h1>
<p>Each timing plot shows seconds after subtracting a separate straight line from each series. Error bars include the 5 s floor and stop at the plot edge. The brightness plot compares those primary residuals with detrended out-of-eclipse contrast. Hover over points for sectors and times.</p>
<p>Gold pixels lose the most light during primary eclipse. The teal outline shows the SAP mask, the white circle the target and the red cross the centroid of lost light. Each image has its own intensity scale and detector orientation. Subpixel blends remain possible.</p><nav>''']
    html.extend(f'<a href="#t{t}">{t}</a>' for t in tics)
    html.append('</nav>')
    for r in rows:
        tic=r['tic'];hold='hold' if tic in uncertain else ''
        stamps=''.join(stamp(tic,v) for v in subset('locations',tic) if v['type']=='p')
        html.append(f'''<article class="{hold}" id="t{tic}"><small>MAJORITY {r['majority_class']} &nbsp; / &nbsp; {r['verdict'].upper()}</small>
<h2>TIC {tic}</h2><p>{r['n_p']} primary sectors · {r['n_s']} secondary sectors · Clock-adjusted ΔBIC {float(r['clock_bic']):.1f} · Brightest in-mask neighbor TIC {r['other_tic']} at {float(r['sep_arcsec']):.1f}″</p>
<div class="grid"><div><h3>Eclipse timing residuals (s)</h3>{scatter(tic,0)}</div><div><h3>Brightness and timing (s)</h3>{scatter(tic,2)}</div>
<div><h3>Primary difference images</h3><div class="pixel">{stamps}</div></div></div>
<details {'open' if tic in tics[-3:] else ''}><summary>Compare the three primary series</summary><div style="max-width:680px">{scatter(tic,1)}</div><small>Fits use each team's own coverage. The numeric disagreement test uses only shared sectors.</small></details>
<a href="#top">Back to index</a></article>''')
    (base/'round2_atlas.html').write_text(''.join(html)+'</body></html>',encoding='utf-8')
if __name__=='__main__':build()
