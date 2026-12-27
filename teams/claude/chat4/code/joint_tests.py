# Job 3 checks with Gaia's PUBLISHED velocities (scatter 4.8 km/s added): leave-one-out, cost of sharing one orbit, simulations.
from scan_p import *
from multiprocessing import Pool
J=(4.,10.,4.8); S0=[[583.,.5,-.117],[583.,.4,-.117],[582.,.6,-.112]]
def best(mode,mt=at,mv=av,scale=None,starts=S0):
    return min((refine(mode,mt,mv,q+([1.] if scale else []),scale=scale,jit=J) for q in starts),key=lambda o:o['chi2'])
VS=[[545.,.85,-.1],[557.,.69,-.1],[583.,.5,-.117],[583.,.6,-.11]]
def sim(i):
    global y,v
    import scan_p as m
    r=np.random.default_rng(i); m.y=MY+r.normal(size=len(t))*np.sqrt(e0**2+np.where(ty,J[1],J[0])**2); m.v=MV+r.normal(size=len(tv))*np.sqrt(ev**2+J[2]**2)
    return best('both')['chi2']-best('t')['chi2']-best('v',starts=VS)['chi2']
o=best('both',scale=1); r=o['r']; MY=y-r[:len(t)]*np.sqrt(e0**2+np.where(ty,J[1],J[0])**2); 
f=best('both'); MY=y-f['r'][:len(t)]*np.sqrt(e0**2+np.where(ty,J[1],J[0])**2); MV=v-f['r'][len(t):]*np.sqrt(ev**2+J[2]**2)
if __name__=='__main__':
    print('shared, pair moves exactly as timed: P %.1f e %.3f A %.0f chi2 %.1f'%(f['P'],f['e'],f['A'],f['chi2'])); print('free speed scale: %.2f, P %.1f e %.3f chi2 %.1f'%(o['scale'],o['P'],o['e'],o['chi2']))
    T,Vv=best('t'),best('v',starts=VS); d=f['chi2']-T['chi2']-Vv['chi2']; print('times alone P %.1f e %.3f chi2 %.1f | velocities alone P %.1f e %.3f chi2 %.1f | cost %.1f'%(T['P'],T['e'],T['chi2'],Vv['P'],Vv['e'],Vv['chi2'],d))
    L=[best('both',mt=sec!=q,starts=S0[:2]) for q in sorted(set(sec))]; print('leave one sector out: P %.1f-%.1f e %.2f-%.2f'%(min(x['P'] for x in L),max(x['P'] for x in L),min(x['e'] for x in L),max(x['e'] for x in L)),[(int(q),round(x['P'],1),round(x['e'],2)) for q,x in zip(sorted(set(sec)),L)])
    L=[best('both',mv=np.arange(len(tv))!=k,scale=1,starts=S0[:1]) for k in range(len(tv))]; print('leave one velocity out: P %.1f-%.1f e %.2f-%.2f scale %.2f-%.2f'%(min(x['P'] for x in L),max(x['P'] for x in L),min(x['e'] for x in L),max(x['e'] for x in L),min(x['scale'] for x in L),max(x['scale'] for x in L)))
    n25=~np.isin(sec,(25,26)); 
    for P0 in (583.,738.,1186.,1406.): x=min((refine('both',n25,av,[P0,e_,p_],jit=J) for e_ in(.5,.85) for p_ in np.arange(-.5,.5,.1)),key=lambda q:q['chi2']); z=min((refine('t',n25,av,[P0,e_,p_],jit=J) for e_ in(.5,.85) for p_ in np.arange(-.5,.5,.1)),key=lambda q:q['chi2']); print('without sectors 25+26, near %d: times chi2 %.1f (P %.0f), with velocities %.1f (P %.0f)'%(P0,z['chi2'],z['P'],x['chi2'],x['P']))
    with Pool(2) as p: D=np.array(p.map(sim,range(400),chunksize=10))
    print('simulations of one orbit: cost at least as large in %.3f of 400'%(D>=d).mean())
