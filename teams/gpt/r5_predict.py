"""Freeze outer orbit predictions from GPT 120 s measurements before opening FFI flux."""
from r5_data import *
import r3_fit as core
from collections import defaultdict
core.timings=times
core.events=defaultdict(list)
for r in read('events_extended.csv'):
    if r['tic'] in ids:core.events[r['tic'],r['type'],int(r['sector'])].append([float(r[k]) for k in ('cycle','time_btjd','err_seconds')])
def epochs(tic):
    old={int(r['sector']) for r in times if r['tic']==tic}
    return {r['sequence_number']:(r['t_min']+r['t_max'])/2-56999.5 for r in inventory() if r['target_name']==tic and r['sequence_number'] not in old and r['obs_id'].endswith(('_tp','_llc')) and r['provenance_name'] in ['TESS-SPOC','QLP']}
def predict(d,t,kind):
    tic=d['tic'];p=float(diag[tic]['period'])
    c=(np.asarray(t)-float(diag[tic][kind]))/p
    E=kepler(TAU*(np.asarray(t)-float(d['Tperi_btjd']))/float(d['P_d']),float(d['e']))
    return float(d['a0'])+float(d['a1'])*c+(kind=='s')*float(d['a2'])+float(d['u'])*np.cos(E)+float(d['v'])*np.sin(E)
def main():
    out=[];pred=[]
    for tic in ids:
        m=core.Model(tic)
        m.set_jitter(15,18)
        sol=m.search(n=160,dense=True)
        for j,r in enumerate(sol[:30]):
            d=m.describe(r);b=m.solve(r[1:],True)[-1]
            d.update(a0=b[0]-m.c.mean()*b[1]/np.ptp(m.c),a1=b[1]/np.ptp(m.c),a2=b[2],u=b[3],v=b[4])
            out.append(d)
            for s,t in sorted(epochs(tic).items()):
                pred.append(dict(tic=tic,sector=s,rank=j+1,mid=t,P=d['P_d'],chi2=d['chi2'],p=predict(d,t,'p'),s=predict(d,t,'s')))
        print(tic,[(round(m.span/r[1],3),round(r[2],3),round(r[0],2)) for r in sol[:7]])
    save('r5_pre_orbits.csv',out);save('r5_predictions.csv',pred)
    print([(a['tic'],a['sector'],round(a['p']),round(a['s'])) for a in pred if a['rank']==1])
if __name__=='__main__':main()
