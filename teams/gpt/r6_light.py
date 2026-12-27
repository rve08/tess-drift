"""An illustrative light-budget screen for a single normal dwarf C.
This is a feasibility calculation, not an inclination posterior."""
from r6_fit import *
from r5_colour import seq,mag,flux,lib,root
def evaluate():
    q=derived(Problem(jitter=jitfit(),sample=full).fit()['q'])
    a,b=sorted([r for r in read(root/'parents.csv') if r['parent_source_id']=='4642053159495176576'],key=lambda x:float(x['phot_g_mean_mag']))
    br=float(next(r for r in read(root/'dr4.csv') if r['source_id']==a['parent_source_id'])['bp_rp'])
    g0,g1=[float(r['phot_g_mean_mag']) for r in (a,b)]
    out=[];ranges=[]
    draws=read('r6_draws.csv')
    sample=np.array([[float(r['joint_ratio']),float(r['joint_M_C_proj'])] for r in draws])
    # Evaluate each orbit draw against the same grid in true C mass.
    # For speed use the inner mass ratio rounded to a grid in K_C/K_AB.
    for pi in [float(a['parallax']),2.81502429]:
        dm=10-5*np.log10(pi)
        mc,frac,ag=np.meshgrid(np.arange(.84,1.51,.002),np.arange(.30,.501,.005),np.arange(0,.301,.025),indexing='ij')
        ma=mc*q['ratio']*(1-frac);mb=mc*q['ratio']*frac
        wide=np.interp(g1-dm-ag,lib[::-1,2],lib[::-1,0])
        F=lambda j:sum(flux(seq(s,j)) for s in (ma,mb,mc))
        blend=lambda j:F(j)+flux(seq(wide,j))
        g=mag(F(2))+dm+ag;colour=mag(blend(3)/blend(4))+.5*ag
        ks=mag(blend(5))+dm+.12*ag
        d1=flux(seq(ma,4))/blend(4)*(seq(mb,1)/seq(ma,1))**2
        d2=flux(seq(mb,4))/blend(4)
        ok=(abs(g-g0)<.20)&(abs(colour-br)<.08)&(abs(ks-9.746)<.22)&(d1>=.084)&(d2>=.068)
        if ok.any():
            print('admissible',pi,mc[ok].min(),mc[ok].max())
        else:print('none',pi,'min dr',np.min(abs(colour-br)))
        for i in [90,80,75,70,68,67,66,65,60]:
            m=q['M_C_proj']/np.sin(np.deg2rad(i))**3
            # Find closest example with fixed inclination to grid resolution
            merit=((g-g0)/.2)**2+((colour-br)/.08)**2+((ks-9.746)/.22)**2
            merit+=np.maximum(0,(.084-d1)/.008)**2+np.maximum(0,(.068-d2)/.005)**2
            j=np.unravel_index(np.argmin(merit+1.e9*(mc-m)**2),mc.shape)
            out.append(dict(pi=pi,inc=i,A=ma[j],B=mb[j],C=mc[j],Ag=ag[j],G=g[j],BP_RP=colour[j],Ks=ks[j],pmax=d1[j],smax=d2[j],ok=ok[j]))
        for ratio in np.unique(sample[:,0].round(2)):
            u=(sample[:,0].round(2)==ratio)
            a0=mc*ratio*(1-frac);b0=mc*ratio*frac
            def f(j):return flux(seq(a0,j))+flux(seq(b0,j))+flux(seq(mc,j))
            def total(j):return f(j)+flux(seq(wide,j))
            passed=(abs(mag(f(2))+dm+ag-g0)<.2)&(abs(mag(total(3)/total(4))+.5*ag-br)<.08)
            passed&=(abs(mag(total(5))+dm+.12*ag-9.746)<.22)
            passed&=(flux(seq(a0,4))/total(4)*(seq(b0,1)/seq(a0,1))**2>=.084)&(flux(seq(b0,4))/total(4)>=.068)
            allowed=np.unique(mc[passed])
            for idx in np.flatnonzero(u):
                vals=allowed[allowed>=sample[idx,1]]
                ranges.append(dict(pi=pi,draw=idx,ratio=ratio,MC_proj=sample[idx,1],lo=min(vals) if len(vals) else '',hi=max(vals) if len(vals) else ''))
        r=[v for v in ranges if v['pi']==pi and v['lo']!='']
        print('draws with solutions',len(r),'lo, hi endpoints',np.percentile([v['lo'] for v in r],[2.5,50,97.5]),np.percentile([v['hi'] for v in r],[2.5,50,97.5]))
    save('r6_light.csv',out)
    save('r6_light_draws.csv',ranges)
if __name__=='__main__':evaluate()
