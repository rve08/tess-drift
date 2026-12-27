"""Rebuild and save the converged TESS physical solution after a reporting bug
in why_fit_physical.py (a loop variable overwrote n before writing JSON)."""
from pathlib import Path
import sys, json
import numpy as np, pandas as pd
TEAM=Path(__file__).resolve().parent
sys.path.insert(0,str(TEAM))
import why_fit_physical as ff

G=dict(P=9.04168831773813,e=0.14002731114535424,omega_deg=132.81381397940677,
       omega_dot_deg_yr=1.7696414022124278,cosi=0.03460186905465908,
       cosi_dot_yr=-0.010847406643022169,R1a=0.13453273821471823,
       R2a=0.046127871188048515,J=0.5721404798182153,
       Mref=5.7125115781783,alpha=0.94923600577186)
ERR=dict(P=1.3155083840324029e-05,e=0.00015474980825609295,
         omega_deg=0.036880794853006535,omega_dot_deg_yr=0.02364085901765704,
         cosi=0.0009665842298277306,cosi_dot_yr=0.00024494071849381205,
         R1a=0.00024414013344379687,R2a=0.00036249391059209963,
         J=0.002098799547345126,Mref=0.000601043631421517,
         alpha=0.014280504699338347)

def main():
    rows=ff.load_tess_sap()
    vals=[]
    base=[]
    # solve only the three baseline coefficients per sector by linear LS at fixed global model
    xg=[G['P'],G['e'],G['omega_deg'],G['omega_dot_deg_yr'],G['cosi'],G['cosi_dot_yr'],
        G['R1a'],G['R2a'],G['J'],G['Mref'],G['alpha']]
    for rec in rows:
        # model prediction with no baseline
        P,e,om,omdot,cref,cdot,R1a,R2a,J,Mref,alpha=xg
        tyr=(rec['t']-ff.TREF)/365.25; omt=np.deg2rad(om+omdot*tyr); ct=np.clip(cref+cdot*tyr,0,.95)
        dp,ds=ff.pm.depths(rec['t'],P,e,omt,ct,Mref,ff.TREF,R1a,R2a,J,ff.U_LD,rec['texp'])
        v=alpha*(dp+ds)
        dt=rec['t']-rec['t'].mean(); H=np.c_[np.ones(len(dt)),dt,dt*dt]
        w=np.full(len(dt), 1/rec['sigma']**2)
        b=np.linalg.solve(H.T@(H*w[:,None]),H.T@(w*(rec['y']+v)))
        base.append(list(map(float,b))); vals.append(v)
        res=(H@b-v-rec['y'])/rec['sigma']
        print('S',rec['sector'],'b',b,'chi2',float(np.sum(res**2)),'rms/sig',float(np.std(res)),'n',len(res),flush=True)
    x=np.array(xg+sum(base,[]),float)
    d={k:float(G[k]) for k in G}; d.update({k+'_err':float(ERR[k]) for k in ERR})
    d['chi2']=float(np.sum(ff.residuals(x,rows)**2)); d['N']=int(len(rows[0]['t'])+sum(len(r['t']) for r in rows[1:]));
    d['k']=len(x); d['dof']=d['N']-d['k']; d['sectors']=[r['sector'] for r in rows]
    for j,rec in enumerate(rows): d[f'S{rec["sector"]}_baseline']=base[j]
    d['tref']=ff.TREF; d['u_ld']=ff.U_LD
    (TEAM/'fit_tess_physical.json').write_text(json.dumps(d,indent=2))
    np.save(TEAM/'fit_tess_physical_x.npy',x)
    print('chi2',d['chi2'],'N',d['N'],'k',d['k'],'dof',d['dof'])

if __name__=='__main__': main()
