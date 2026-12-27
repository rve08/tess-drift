import numpy as np,csv,ast,re
from pathlib import Path
C=Path('../deepseek/cache/gaia_194');D=Path('../deepseek3/cache/right_measure_194')
def read(f):return {r['source_id']:r for r in csv.DictReader(open(f))}
o=read(C/'vimo_orbits.csv');g=read(D/'extra_gaia_source.csv');e=read(D/'vari_eclipsing_binary_all.csv')
ref=dict(re.findall(r'(\d{17,19}) (\d+)',Path('../grok/cache/triple_eclipses_known/extract/arenou.txt').read_text(encoding='utf8').split('Table F.1. Value')[-1]))
targets={'2193616755020113536':276984693,'4583434208889857152':320829443,'5399303172779467776':57403673,'1561491847871239680':141875983}
seq={}
for l in next(D.glob('EEM*txt')).read_text(encoding='utf8').splitlines()[23:]:
    a=l.split()
    if len(a)==32:
        try:seq.setdefault(float(a[30]),float(a[13]))
        except ValueError:pass
m,mg=np.array(sorted(seq.items())).T
ix=np.argsort(mg)
def mass(M):return np.interp(M,mg[ix],m[ix],left=np.nan,right=np.nan)
def lum(u):return np.where((u>=.075)&(u<=5.4),np.interp(u,m,mg),np.nan)
def mag(f):return -2.5*np.log10(np.maximum(f,1.e-12))
def flux(M):return 10**(-.4*M)
def solve(A,P,pair):
    f=A**3/(P/365.25)**2
    z=f+np.cbrt(f*pair**2)
    for i in range(10):z-=(z**3/(pair+z)**2-f)*(pair+z)**3/(z**2*(3*pair+z))
    return z
def get(r,k,default=np.nan):return float(r.get(k) or default)
def raw(s):
    a,b,c=o[s],g[s],e[s]
    keys=['parallax','semi_major_axis','period','flux_factor_cms_vim']
    v=np.array([get(a,k) for k in keys]);err=np.array([get(a,k+'_error') for k in keys])
    R=np.eye(13);R[np.tril_indices(13,-1)]=ast.literal_eval(a['correlations']);R+=np.tril(R,-1).T
    j=[2,5,10,12];R=R[np.ix_(j,j)]
    depth=[]
    for h in ['primary','secondary']:
        k='derived_'+h+'_ecl_depth'
        depth.append(np.clip(1-flux(max(0,get(c,k,get(a,'eb_'+h+'_depth'))-get(c,k+'_error',0))),0,.98))
    G=get(b,'phot_g_mean_mag')
    return dict(v=v,err=err,R=R,depth=depth,G=G,AG=get(b,'ag'),bias=get(b,'tentative_parallax_bias',0),sig=1.0857*get(b,'phot_g_mean_flux_error')/get(b,'phot_g_mean_flux'),gs=get(b,'parallax'),ge=get(b,'parallax_error'),ref=float(ref.get(s,np.nan))/get(b,'phot_g_mean_flux'),peak=flux(get(c,'geom_model_reference_level')-G))
def cut(v,err,G,AG,bias,sig,depth,sign=1,ratio=1):
    p,a,P,F=v;pe,ae,Pe,Fe=err
    pc=p+sign*bias;M=G-AG+5*np.log10(pc/100)
    se=np.sqrt(sig**2+(.3)**2+((1.0857 if sign==1 else 2.17147)*pe/pc)**2)
    l,h=max(.5,depth[0]),min(.98,1-depth[1])
    if not np.isfinite(l+h) or h<=l+.01:l,h=.5,.98
    grid=np.linspace(l,h,15)
    A=a/pc*(1-np.hypot(ae/a,pe/pc))
    split=(M+np.array([-se,0,se])[:,None])+mag(np.array([grid,1-grid])[:,None,:])
    mm=mass(split).sum(axis=0)
    if not np.isfinite(mm).any() or A<=0 or F+Fe<=0:return np.nan
    pair=np.nanmin(mm);third=solve(A,P+Pe,pair)
    return M-se+mag((F+Fe)*third/(pair+third)*ratio)-lum(third)-.5
def save(f,rows):
    with open(f,'w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
rng=np.random.default_rng(60035)
def stars():
    orig=read('../deepseek3/right_measure_194.csv')
    rows=[];detail=[]
    for s in o:
        r=raw(s);v=r['v'];err=r['err'];p,a,P,F=v
        a1=[r[k] for k in ['G','AG','bias','sig','depth']]
        ds=cut([r['gs'],a,P,F],[r['ge'],*err[1:]],*a1)
        change=cut([r['gs'],a,P,F],[r['ge'],*err[1:]],*a1,sign=-1)
        new=cut(v,err,*a1,sign=-1,ratio=r['ref'])
        rows.append(dict(source_id=s,tic=targets.get(s,''),published=orig[s]['flag1_robust'],replica=ds,corrected_sign_error=change,orbit_reference=new))
        if s not in targets:continue
        print(targets[s],r['R'][1,3],r['ref'],r['peak'],r['depth'],ds,new)
        # Draw joint Gaia orbit. Infer constant flux and pair mass iteratively from maximum light.
        n=40000
        X=rng.multivariate_normal(v,r['R']*err*err[:,None],n).T
        pi,axis,period,f=X
        pc=pi-r['bias']
        M=r['G']+rng.normal(0,r['sig'],n)-np.maximum(0,r['AG']+rng.normal(0,.20,n))+5*np.log10(pc/100)
        offset=rng.normal(0,.25,n)
        fraction=np.full(n,.15)
        u=rng.random(n)
        d1,d2=r['depth']
        for k in range(8):
            pairflux=r['peak']-fraction
            lower=np.maximum(.5,d1*r['peak']/pairflux);upper=1-d2*r['peak']/pairflux
            split=lower+u*(upper-lower)
            pair=mass(M+mag(pairflux*split)-offset)+mass(M+mag(pairflux*(1-split))-offset)
            third=solve(axis/pc,period,pair)
            fraction=f*r['ref']*third/(pair+third)
        valid=(upper>=lower)&(fraction>0)&(fraction<r['peak'])&np.isfinite(lum(third))
        obs=M+mag(fraction)
        delta=obs-lum(third)-offset-rng.normal(0,.5,n)
        twin=obs-lum(third/2)+mag(.5)-offset
        ordinary=mass(obs-offset)
        needed=np.sqrt(ordinary**3/(axis/pc)**3)*(period/365.25)-ordinary
        def med(x):return np.nanmedian(x[valid])
        rec=dict(tic=targets[s],sid=s,valid=sum(valid),corr=r['R'][1,3],ref_ratio=r['ref'],pair=med(pair),third=med(third),beta=med(fraction),MG3=med(obs),dim=med(delta),p025=np.nanpercentile(delta[valid],2.5),p975=np.nanpercentile(delta[valid],97.5),twin_delta=med(twin),pair_for_normal=med(needed),fraction_dim=np.mean(delta[valid]>.5),margin=new)
        print({k:round(float(x),4) for k,x in rec.items() if k!='sid'})
        detail.append(rec)
    for k in ['replica','corrected_sign_error','orbit_reference']:
        print(k,sum(np.isfinite(a[k]) for a in rows),sum(a[k]>0 for a in rows),'diff',sum((a[k]>0)!=(a['published']=='True') for a in rows))
    save('audit35_all.csv',rows);save('audit35_four.csv',detail)
def simulate(matched=False):
    # Matched errors and true distance scales, independent synthetic masses.
    pool=[raw(s) for s in o if get(o[s],'period')<2009 and get(o[s],'significance')>=10 and np.isfinite(get(g[s],'ag'))]
    rows=[]
    if matched:pool=[raw(s) for s in o if np.isfinite(get(g[s],'ag'))]
    for j in range(1000):
        r=pool[rng.integers(len(pool))]
        p,a,P,F=r['v'];pc=p-r['bias']
        m1=rng.uniform(.8,1.55);m2=m1*rng.uniform(.55,1);m3=rng.uniform(.42,min(m1,1.25))
        if matched:
            trial=np.linspace(.35,1.6*m1,200)
            rel=flux(lum(trial))/(flux(lum(trial))+flux(lum(m1))+flux(lum(m2)))
            m3=trial[np.argmin(abs(rel*(m1+m2+trial)/trial-F))]
        masses=np.array([m1,m2,m3]);common=rng.normal(0,.22)
        L=flux(lum(masses)+common+rng.normal(0,.13,3))
        q=m3/sum(masses)
        loss=rng.uniform(.45,.95)
        depths=loss*np.array([L[0]*(m2/m1)**1.6,L[1]])/L.sum()
        depth=np.maximum(0,depths+rng.normal(0,.012,2)-.012)
        mean=L.sum()*(1-.09*sum(depths))
        beta=L[2]/mean
        axis=pc*q*(sum(masses)*(P/365.25)**2)**(1/3)
        v=np.array([p,axis,P,beta/q])
        err=r['err']/r['v']*v
        noise=rng.multivariate_normal(np.zeros(4),r['R'])
        obs=v+err*noise
        G=mag(mean)+r['AG']-5*np.log10(pc/100)+rng.normal(0,r['sig'])
        AG=max(0,r['AG']+rng.normal(0,.2))
        args=[G,AG,r['bias'],r['sig'],depth]
        # Stress: a larger fitted orbit preserving the mean photocentre displacement.
        bad=obs.copy();bad[1]*=1.2;bad[3]=1-(1-bad[3])/1.2
        rows.append(dict(index=j,primary=m1,secondary=m2,third=m3,beta=beta,parallax=p,axis=axis,period=P,factor=beta/q,original=cut(obs,err,*args),corrected=cut(obs,err,*args,sign=-1),axis_stress=cut(bad,err,*args),dust_stress=cut(obs,err,G,max(0,AG-.5),*args[2:]),scatter_stress=cut(v+2*noise*err,err,*args)))
    for k in list(rows[0])[-5:]:print(k,sum(np.isfinite(r[k]) for r in rows),sum(r[k]>0 for r in rows))
    save('audit35_matched.csv' if matched else 'audit35_sim.csv',rows)
if __name__=='__main__':stars();simulate();simulate(True)
