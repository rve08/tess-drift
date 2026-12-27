"""Compare nested model fits and their predicted per-sector eclipse changes."""
from __future__ import annotations
import sys,json,math
from pathlib import Path
import numpy as np,pandas as pd
TEAM=Path(__file__).resolve().parent; sys.path.insert(0,str(TEAM))
import why_fit_physical as ff, why_model as pm
N=24361
# load full
full=json.loads((TEAM/'fit_tess_physical.json').read_text()); XF=np.load(TEAM/'fit_tess_physical_x.npy')
rows=ff.load_tess_sap()
obs=pd.read_csv(TEAM/'tess_sector_own_p4.csv'); obs=obs[obs.kind=='SAP_FLUX'].set_index('sector')

def predict_summary(x):
    P,e,om,omdot,c,cdot,R1a,R2a,J,Mref,alpha=x[:11]
    out={}
    for r in rows:
        sec=r['sector']; op=obs.loc[sec]; g=np.arange(r['t'].min(),r['t'].max(),1/1440.)
        tyr=(g-ff.TREF)/365.25; omg=np.deg2rad(om+omdot*tyr); cg=np.clip(c+cdot*tyr,0,.95)
        dp,ds=pm.depths(g,P,e,omg,cg,Mref,ff.TREF,R1a,R2a,J,ff.U_LD,r['texp']); dp*=alpha; ds*=alpha
        vals={}
        for nm,a,g0 in [('p',dp,op.Tp),('s',ds,op.Ts)]:
            sel=np.abs(g-g0)<P/2; im=int(np.where(sel)[0][np.argmax(a[sel])]); mx=float(a[im]); half=mx/2
            i0=im
            while i0>0 and a[i0]>half: i0-=1
            i1=im
            while i1<len(a)-1 and a[i1]>half: i1+=1
            def cr(i,j): return g[i]+(g[j]-g[i])*(half-a[i])/(a[j]-a[i])
            left=cr(i0,i0+1) if a[i0]<=half else g[i0]; right=cr(i1,i1-1) if a[i1]<=half else g[i1]
            vals['fwhm_'+nm+'_h']=float((right-left)*24); vals['depth_'+nm]=mx; vals['t_'+nm]=.5*(left+right)
        vals['sep_h']=float((vals['t_s']-vals['t_p'])%P*24); vals['i_deg']=float(np.degrees(np.arccos(c+cdot*(.5*(vals['t_p']-ff.TREF))/365.25)))
        out[sec]=vals
    return out

def get_model(name):
    if name=='both': return XF
    return np.array(json.loads((TEAM/f'fit_variant_{name}.json').read_text())['x'])

res=[]
for name,label in [('both','both omega-dot and tilt'),('turns_only','omega-dot only (tilt fixed)'),('tips_only','tilt only (omega fixed)'),('static','no precession')]:
    x=get_model(name)
    if name=='both': chi=full['chi2']; k=23
    else:
        j=json.loads((TEAM/f'fit_variant_{name}.json').read_text()); chi=j['chi2']; k=22 if name!='static' else 21
    res.append(dict(model=name,label=label,chi2=chi,k=k,BIC=chi+k*np.log(N),delta_BIC_vs_both=(chi+k*np.log(N))-(full['chi2']+23*np.log(N)),
                    omega=float(x[2]),omdot=float(x[3]),cosi=float(x[4]),cdot=float(x[5]),e=float(x[1]),P=float(x[0])))
summary=pd.DataFrame(res); summary.to_csv(TEAM/'model_comparison.csv',index=False); print(summary.to_string(index=False))
preds={}
for name in ['both','turns_only','tips_only']:
    ps=predict_summary(get_model(name)); preds[name]=ps
    for sec in [7,34,61,88]:
        v=ps[sec]; o=obs.loc[sec]
        print(name,sec,'fwhm %.2f %.2f obs %.2f %.2f dep %.4f %.4f obs %.4f %.4f sep %.2f obs %.2f'%(v['fwhm_p_h'],v['fwhm_s_h'],o.fwhm_p_h,o.fwhm_s_h,v['depth_p'],v['depth_s'],o.dp,o.ds,v['sep_h'],o.sep*24))
# fractional predicted changes from S7 to S88
for name in preds:
    p=preds[name]; print('CHANGE',name,'pFWHM',p[7]['fwhm_p_h'],'->',p[88]['fwhm_p_h'],'sFWHM',p[7]['fwhm_s_h'],'->',p[88]['fwhm_s_h'],'pdep',p[7]['depth_p'],'->',p[88]['depth_p'],'sdep',p[7]['depth_s'],'->',p[88]['depth_s'])
# flat dict to JSON for report
json.dump({name:{str(k):v for k,v in p.items()} for name,p in preds.items()},open(TEAM/'model_predictions_by_variant.json','w'),indent=2)
