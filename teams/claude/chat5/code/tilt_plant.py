# Sensitivity: planted trends in stars that no team flagged for timing and that show no change themselves
import sys,json;sys.path.insert(0,'code')
from tilt_eval import *
from depth_search import par
f=set(FL.tic);V=pd.read_csv('out/tilt_verdict.csv');R={r['tic']:r for r in json.load(open('out/tilt_all.json')) if 'sec' in r};Q=[t for t in V[V.fits&(V.p>.05)].tic if t not in f];print('stars for planting',len(Q));rng=np.random.default_rng(5)
for rate in(.01,.02,.04,.08):
    n=k=0
    for t in Q:
        r=dict(R[t]);tm=np.mean([x[2] for x in r['sec']]);g=rng.choice([-1,1]);r['sec']=[[a,b,c,d+g*rate*(c-tm)/1000,e,A,m] for a,b,c,d,e,A,m in r['sec']];v=verdict(r,{},2000);n+=1;k+=bool(v['p']<=.001 and v['same'] and v['rate']*g>0)
    print(f'planted tilt of {rate} deg per 1000 d: found in {k} of {n} ({100*k/n:.0f}%)')
W=pd.read_csv('out/width.csv');qq=set(pd.read_csv('out/quiet.csv').query('restless<.015').tic);D=pd.read_csv('out/depth_search.csv');ok=[t for t in D[(D.type=='p')&(D.p>.05)].tic if t in qq and t not in f];dp=pd.read_csv(U+'teams/claude/shared/depths.csv');print('quiet stars for depth planting',len(ok))
for pc in(.02,.05,.10):
    k=0
    for t in ok:
        d=dp[(dp.tic==t)&(dp.type=='p')&(dp.depth_ratio>0)&(dp.depth_ratio_err>0)].sort_values('sector');x=d.mid_time_btjd.values;y=np.log(d.depth_ratio.values)+rng.choice([-1,1])*pc*(x-x.mean())/np.ptp(x);o=par(x,y,(d.depth_ratio_err/d.depth_ratio).values,n=2000,seed=1);k+=bool(o['p']<=.001 and o['pp']>=.03)
    print(f'planted depth trend of {pc*100:.0f}% over the TESS years: found by the first search in {k} of {len(ok)}')
Vf=V.copy();Vf['gain']=Vf.chi_none/Vf.chi_J;z=Vf[(Vf.chi_J/Vf.npts<3)&(Vf.chi_J<.5*Vf.chi_none)&(Vf.chi_J<=Vf[['chi_tilt','chi_light','chi_turn','chi_size']].min(axis=1))];print('only one star changes brightness explains it best:');print(z[['tic','P','n','chi_none','chi_J','chi_light','chi_size','chi_tilt','npts','restless']].round(3).to_string())
z=Vf[(Vf.chi_turn/Vf.npts<3)&(Vf.chi_turn<.6*Vf.chi_none)&(Vf.chi_turn<=Vf[['chi_tilt','chi_light','chi_J','chi_size']].min(axis=1))];print('only the ellipse turns:');print(z[['tic','P','n','chi_none','chi_turn','chi_tilt','chi_J','chi_light','npts','restless']].round(3).to_string())
z=Vf[(Vf.chi_light/Vf.npts<3)&(Vf.chi_light<.5*Vf.chi_none)&(Vf.chi_light<=Vf[['chi_tilt','chi_turn','chi_J','chi_size']].min(axis=1))];print('only other light in the aperture changes:',len(z),z.tic.tolist())
