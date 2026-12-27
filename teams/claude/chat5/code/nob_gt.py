import sys;sys.path.insert(0,'code')
import ap,json,numpy as np
G={'271186951':'5329659041142860032','414475823':'5880732619728164736','466187603':'5240486208614271488','29046597':'5328736825763543680','458740670':'5351127310598407680'}
def test(t,Z,n=3000,Pr=None):
    s=Z['stars'][t];p=ap.Pos(ap.load(G[t]));f=lambda P,e,Tp,w,i=np.pi/2:p.tied(P,e,Tp,w,i);W=np.radians
    c,a,O=[float(x[0]) for x in f(s['lap_d'],s['stretch'],s['closest_approach_btjd'],W(s['w_deg']))]
    print(t,'visits',p.n,'%.0f-%.0f'%(p.t.min(),p.t.max()),'noise %.3f mas'%p.floor,'line %.1f (free %d) curve3 %.1f curve5 %.1f'%(p.chi_line,p.n-5,p.poly(3),p.chi_poly),'| frozen orbit %.1f size %.3f mas angle %.0f'%(c,a,O))
    for o in s.get('other_laps',[]):print('    other lap %.0f: %.1f'%(o['lap_d'],f(o['lap_d'],o['stretch'],o['closest_approach_btjd'],W(o['w_deg']))[0][0]))
    rng=np.random.default_rng(1);P0=s['lap_d'];lo,hi=Pr or (100,3000);x=np.array([f(np.exp(rng.uniform(np.log(lo),np.log(hi))),rng.uniform(0,.8),rng.uniform(0,3000),rng.uniform(0,2*np.pi))[0][0] for _ in range(n)]);print('    invented orbits as good: %d of %d; best %.1f'%((x<=c).sum(),n,x.min()))
    # expected gain if the light centre is off by 5% of the separation is computed by the caller
    return p,c,a,O,x
