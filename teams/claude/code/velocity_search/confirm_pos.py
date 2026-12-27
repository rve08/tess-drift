"""Gaia position orbit -> eclipse delays for a dark third body (nothing free but the size), measured with TESS.
usage: confirm_pos.py OUT.csv id id ...      size s_T = 1 means: the path of the light is the path of the pair itself"""
import sys, json, numpy as np, pandas as pd
W='/home/claude/tess-drift/bulk/'; sys.path.insert(0,W)
import etv, quadcheck
from confirm import tic_of, amp, delay, BT
from dark import REF, AU, D
x=pd.concat([pd.read_csv(W+'eb_orbital.csv'),pd.read_csv(W+'eb_outer.csv').query("solution_type=='AstroSpectroSB1'")],ignore_index=True).drop_duplicates('source_id').set_index('source_id'); R=[]
for sid in map(int,sys.argv[2:]):
    r=x.loc[sid]; a=r.semi_major_axis/r.parallax; e=r.eccentricity; si=np.sin(np.radians(r.inclination)); K=2*np.pi*a*AU*si/(r.period*D*np.sqrt(1-e*e)); w=np.radians(r.arg_periastron)
    mk=lambda P,T0,ee,ww:np.array([2*np.pi*a*AU*si/(P*D*np.sqrt(1-ee*ee)),P,np.sqrt(ee)*np.cos(ww),np.sqrt(ee)*np.sin(ww),REF+T0]); p=mk(r.period,r.t_periastron,e,w)
    tic,T=tic_of(r.ra_deg,r.dec_deg,r.g_median); o=dict(source_id=sid,tic=tic,T=T,P_out=round(r.period,2),A_pred=round(a*AU*si/299792.458,1)); z=quadcheck.get(tic,60)
    if not z: o['note']='no TESS'; R.append(o); print(o); continue
    Pin=1/r.frequency; Q=etv.times(tic,Pin,z)
    if Q is None: o['note']='fewer than 2 sectors'; R.append(o); print(o); continue
    info,L=Q; np.save(W+'conf/pos_%d.npy'%tic,np.array([(a_[0],a_[1],a_[2],a_[3],0 if a_[4]=='p' else 1,a_[5],a_[6]) for a_ in L])); L=[q for q in L if q[3]<400]; kinds=[k for k in 'ps' if sum(q[4]==k for q in L)>=2]; L=[q for q in L if q[4] in kinds]
    o.update(P_tess=info['P'],d1=round(info['d1'],4),d2=round(info['d2'],4),ph2=round(info['ph2'],4),nsec=len({q[0] for q in L}),med_te=round(float(np.median([q[3] for q in L])),1))
    b,y0,_=amp(L,p,info['P'],kinds); o.update({k:round(v,3) for k,v in b.items()})
    G=[]                                                      # lap time and date free inside two of Gaia's errors
    for dP in np.linspace(-2,2,9):
        for dT in np.linspace(-2,2,17):
            q=mk(r.period+dP*r.period_error,r.t_periastron+dT*r.t_periastron_error,e,w); c=amp(L,q,info['P'],kinds)[0]; G.append((c['jit1'],-c['dchi'],c['s'],c['s_err'],dP,dT))
    g=min(G); o.update(best_s=round(g[2],3),best_err=round(g[3],3),best_jit=round(g[0],1),at=(g[4],g[5])); rng=np.random.default_rng(1); N=[]
    for _ in range(500):
        q=mk(r.period*np.exp(rng.uniform(-.7,.7)),0,min(rng.uniform(0,.8),.8),rng.uniform(0,2*np.pi)); q[-1]=REF+r.t_periastron+rng.uniform(0,1)*q[1]; c=amp(L,q,info['P'],kinds)[0]; N.append(c['jit1'])
    o['luck']=round(float(np.mean(np.array(N)<=b['jit1']+1e-9)),4); R.append(o); print(json.dumps(o,default=str)); print('  sector late +- (s):',' '.join('%d%s:%.0f+-%.0f'%(q[0],q[4],v,q[3]) for q,v in zip(L,y0)))
pd.DataFrame(R).to_csv(sys.argv[1],index=False)
