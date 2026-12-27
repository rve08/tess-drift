from d3_fit import *
from pathlib import Path
assert len(d.read('audit_match.csv'))>=28
for t in sid:
    z=sample(t,True);o=orbit(t);a=fit(t,z)
    x,y,s,sec,k,H=z
    assert len(np.unique(sec))==7 and np.all(s>0) and np.isfinite(x+y+s).all()
    assert len(np.unique(x))==len(x)
    for u,h in series(t).items():
        assert np.all(np.diff(h[0])>0)
    L,_,M,S=shapes(x,o,init(t)[0])
    print(t,'rawdrop',np.round([fit(t,sample(t,True,drop=h))[0] for h in np.unique(sec)],4),'A',a[0]*o[-1]*499.0048*np.sin(o[4]))
    for sig in [-1,1]:
        print(sig,'chi',round(np.linalg.norm(H@(y-sig*L-frac(t,o)*2*M/3))**2,1))
    print('free gravity',np.linalg.lstsq(H@np.c_[L,2*M/3],H@y,rcond=None)[0])
    print('phase-cor',np.corrcoef(H@L,H@M)[0,1])
    print('raw no grav',fit(t,z,q=0))
    print('raw split',fit(t,sample(t,True,split=True)))
    for typ in 'ps':print(typ,fit(t,sample(t,True,typ)))
    print('depths',[(typ,np.median([float(v['depth']) for v in d.read('d3_main.csv') if v['tic']==t and v['type']==typ])) for typ in 'ps'])
assert len(d.read('d3_main.csv'))==374
assert len(d.read('d3_sap.csv'))==375
assert sum(len(d.read(R/(t+'_rv.csv'))) for t in sid)==112
print('checks passed')
