# V516 Cam: (1) where on the detector both eclipses come from, (2) is there anything pulling in Gaia's positions?
import sys,io,contextlib,glob;sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()):
    from v516c import *
import ap,os
o={'p':[],'s':[]}
for f in sorted(glob.glob('lc4/365936982_*.npz')):
    d=np.load(f);t,y,x_,y_=d['t'],d['sap'].astype(float),d['x'].astype(float),d['y'].astype(float);k=np.isfinite(y+x_+y_);t,y,x_,y_=t[k],y[k],x_[k],y_[k]
    for ty in 'ps':
        ph=((t-T0)/P-C0[ty]+.5)%1-.5;n=np.round((t-T0)/P-C0[ty]).astype(int)
        for e in np.unique(n):
            j=(n==e)&(np.abs(ph)<.045);i=j&(np.abs(ph)<.008);u=j&(np.abs(ph)>HW[ty]*1.05)
            if i.sum()<30 or (u&(ph<0)).sum()<40 or (u&(ph>0)).sum()<40:continue
            dp=1-np.mean(y[i]/np.polyval(np.polyfit(ph[u],y[u],2),ph[i]));dx=[np.mean(q[i]-np.polyval(np.polyfit(ph[u],q[u],2),ph[i])) for q in(x_,y_)];o[ty].append([-(1-dp)/dp*dx[0],-(1-dp)/dp*dx[1]])
for ty in 'ps':a=np.array(o[ty]);md=np.median(a,0);print({'p':'main','s':'second'}[ty],'eclipse comes from',md.round(3),'+-',(1.4826*np.median(np.abs(a-md),0)/np.sqrt(len(a))).round(3),'pixels from the light centre (',len(a),'eclipses )')
f='/root/work/astro/1693176545894941568.csv'
if os.path.exists(f):
    V=ap.load('1693176545894941568');p=ap.Pos(V);print('Gaia positions: visits',len(V),'kept',p.n,'floor %.3f mas'%p.floor,'multipeak %d blended %d'%(V[:,6].sum(),V[:,7].sum()),'| straight line chi2 %.0f, degree 2 %.0f, 3 %.0f, 4 %.0f, 5 %.0f'%(p.chi_line,p.poly(2),p.poly(3),p.poly(4),p.chi_poly))
    q=np.linalg.lstsq(p.base*p.W[:,None],p.w*p.W,rcond=None)[0];print('   parallax %.3f mas, motion %.2f %.2f'%tuple(q[2:]))
    # best single orbit
    B=[]
    for P_ in np.geomspace(60,12000,90):
        for e in(0,.3,.6):
            for k in range(1 if e==0 else 6):B.append((p.free(P_,e,1000+k*P_/6)[0],P_,e))
    B.sort();print('   best orbits (chi2, days, stretch):',[(round(c),round(P_),e) for c,P_,e in B[:6]])
