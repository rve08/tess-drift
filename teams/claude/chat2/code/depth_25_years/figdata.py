"""numbers for the figure: hidden share of each star at mid eclipse, per telescope and season, and eclipse length per TESS sector"""
from tilt import *
H=json.load(open(D+'hist.json'));J=json.load(open(D+'tilt.json'));TC=json.load(open(D+'tic.json'));o={}
K=['G5615836663438325632','G3028014688866810880','G5832340398580067328','G3411497990709162624','G6054925704310074112','G6064520386343724032','G5855910831165802880','G5336166260239050752','G4533913957533027328','G4087864905014199808']
B={'ASAS-3 V':'V','ASAS-SN V':'V','ASAS-SN g':'g','Gaia G':'G'}
for k in K:
    T,R,ck=data(k)
    for d in R: d['P']=ck['P0']
    p=np.array(J[k]['p']);q,amp,S,L=cost(p,R,True);r1,r2=np.exp(p[:2]);yr=np.arange(2000,2028,.25);b=abs(height(p,yr));m1=cur(b,r1,r2,.45,0.);m2=cur(b*np.exp(p[2]),r2,r1,.45,0.)
    pts=[]
    for r in H[k]['rows']:
        if r['all'] and any((not x['all']) and x['tel']==r['tel'] for x in H[k]['rows']): continue
        for i in(0,1):
            a=amp.get((B[r['tel']],i),0);n=r['n'][i];e=r['e'][i]
            if n<(2 if r['tel']=='Gaia G' else 5) or a<=0 or not np.isfinite(e): continue
            v=r['s'][i]*T.dep[i]/a;ee=np.hypot(max(e,.02)*T.dep[i],r['sg']/np.sqrt(n))/a
            if ee<.35: pts.append((r['tel'],i,r['yr'],v,ee))
    for r in ST[k]['rows']:
        for i in(0,1):
            z=r.get(f'e{i+1}');a=amp.get(('T',i),0)
            if r['src']=='S' and z and a>0: pts.append(('TESS',i,r['yr'],z['s']*T.dep[i]/a,.02*T.dep[i]/a))
    w=[(r['src'],i,r['yr'],100*np.exp(z['lw']),100*max(z['elw'],.004)) for r in ST[k]['rows'] for i in(0,1) for z in [r.get(f'e{i+1}')] if z and z['elw']<.05 and z['es']<.1]
    # model length: full width where 5% of the peak is hidden
    ln=[]
    for bb in(b,b*np.exp(p[2])): 
        ra,rb=(r1,r2) if bb is b else (r2,r1);l=[]
        for v in bb: x=np.linspace(0,1.05*(r1+r2),400);h=cur(np.sqrt(v*v+x*x),ra,rb,.45,0.);l.append(2*x[h>.05*max(h.max(),1e-9)].max() if h.max()>.002 else np.nan)
        ln.append(l)
    iy=int(np.argmin(abs(yr-2021)));o[k]=dict(tic=TC[k]['tic'],P=SB[k]['P'],lap3=SB[k]['lap3'],yr=yr.tolist(),m1=m1.tolist(),m2=m2.tolist(),pts=pts,w=w,l1=(100*np.array(ln[0])/ln[0][iy]).tolist(),l2=(100*np.array(ln[1])/ln[1][iy]).tolist(),gain=(J[k]['steady']-J[k]['q'])/(J[k]['q']/J[k]['n']),limit=float(r1+r2),h=height(p,yr).tolist())
    print(TC[k]['tic'],'gain %.0f'%o[k]['gain'],[(x[0],x[1]+1,round(x[2],1),round(x[3],2),round(x[4],2)) for x in pts][:40])
json.dump(o,open(D+'figdata.json','w'))
