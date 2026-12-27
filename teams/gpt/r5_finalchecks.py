from r5_external import *
def rival(tic):
    rows=combined(tic)
    m=Fit(tic,rows)
    d=read('r5_fits_'+tic+'.csv')[0]
    p=float(d['P_d']);tp=float(d['Tperi_btjd'])
    ph=((m.t-tp)/p)%1
    phase=np.sort(ph)
    gap=np.diff(np.r_[phase,phase[0]+1]);j=gap.argmax()
    print(tic,'gap',phase[j],phase[j]+gap[j],max(gap))
    print('step',min(m.cost([np.maximum(0,m.tn-z)]) for z in np.linspace(-.48,.48,999)))
    print('clock',(np.ptp(m.y)/max(m.t.min(),1)), 'pp',np.ptp(m.y))
    print('fitted Pdt/P amplitude',TAU*float(d['K_s'])/(p*86400))
    a=read('r5_resid_'+tic+'.csv')
    b=[float(r['residual']) for r in sorted(a,key=lambda r:int(r['sector'])) if r['type']=='p']
    c=[float(r['residual']) for r in sorted(a,key=lambda r:int(r['sector'])) if r['type']=='s']
    print('corr residuals',np.corrcoef(b,c)[0,1])
    rng=np.random.default_rng(814)
    sol=[m.span/p,float(d['e']),(m.epoch-tp)/p]
    v,res,K,w,co=m.solve(sol,True)
    y0=m.y-res
    # Propagate formal and added independent sector noise within the selected mode.
    stats=[]
    for i in range(300):
        m.y=y0+rng.normal(size=len(m.t))/m.w
        opt=m.optimize(sol)
        q=m.describe(opt)
        stats.append([q['P_d'],q['e'],q['K_s'],q['mass_function_solar']])
    print(tic,'MC',np.round(np.percentile(stats,[16,50,84],axis=0),4))
    if tic==ids[1]:
        cut=Fit(tic,[r for r in rows if r['sector'] not in [25,26]])
        t,y,err=rvdata(tic)
        delay,v=orbit(tic)(t)
        ph=TAU*(t-float(diag[tic]['p'])-delay/86400)/float(diag[tic]['period'])
        for r in cut.search(n=90)[:4]:
            desc=cut.describe(r);vel=orbit(tic,cut,desc)(t)[1]
            print('drop 25/26',round(desc['P_d'],2),round(r[0],3),'RV',line(np.column_stack([np.ones_like(t),np.sin(ph),np.cos(ph),vel]),y,np.hypot(err,5))[2:])
    # original independent local timings, examine the high eccentricity boundary
    m=Fit(tic,rows)
    for r in [r for r in read('r5_fits_'+tic+'.csv') if r['stage']=='joint'][:6]:
        f=m.span/float(r['P_d']);start=[f,float(r['e']),float(r['M_cycles'])]
        fit=minimize(lambda x:m.solve(x),start,jac=True,bounds=[(.94*f,1.06*f),(0,.975),(None,None)],method='L-BFGS-B',options=dict(maxls=80))
        print('extended cap',round(m.span/fit.x[0],3),round(fit.x[1],3),round(fit.fun,2))
if __name__=='__main__':
    with ProcessPoolExecutor(2) as pool:list(pool.map(rival,ids))
