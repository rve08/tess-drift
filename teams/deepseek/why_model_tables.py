"""Per-sector observed versus physical-model times, widths, depths and angles."""
from pathlib import Path
import sys,json
import numpy as np,pandas as pd
TEAM=Path(__file__).resolve().parent; sys.path.insert(0,str(TEAM))
import why_fit_physical as ff, why_model as pm

x=np.load(TEAM/'fit_tess_physical_x.npy')
P,e,om,omdot,c,cdot,R1a,R2a,J,Mref,alpha=x[:11]
rows=ff.load_tess_sap()
obs=pd.read_csv(TEAM/'tess_sector_own_p4.csv'); obs=obs[obs.kind=='SAP_FLUX'].set_index('sector')
out=[]
for r in rows:
    sec=r['sector']; t=r['t']; texp=r['texp']; op=obs.loc[sec]
    g=np.arange(t.min(),t.max(),1/1440.)
    tyr=(g-ff.TREF)/365.25; omg=np.deg2rad(om+omdot*tyr); cg=np.clip(c+cdot*tyr,0,.95)
    dp,ds=pm.depths(g,P,e,omg,cg,Mref,ff.TREF,R1a,R2a,J,ff.U_LD,texp)
    dp*=alpha; ds*=alpha
    vals={'sector':sec}
    for name,a,guess in [('p',dp,op.Tp),('s',ds,op.Ts)]:
        sel=np.abs(g-guess)<P/2
        im=int(np.where(sel)[0][np.argmax(a[sel])]); mx=float(a[im]);
        half=mx/2.; i0=im
        while i0>0 and a[i0]>half: i0-=1
        i1=im
        while i1<len(a)-1 and a[i1]>half: i1+=1
        def cross(i,j,side):
            # interpolate across the half-height between i0 (above) and neighbor below
            if side=='left':
                if a[i0]>half: return g[i0]
                return g[i0]+(g[i0+1]-g[i0])*(half-a[i0])/max(1e-30,a[i0+1]-a[i0])
            else:
                if a[i1]>half: return g[i1]
                return g[i1]+(g[i1-1]-g[i1])*(half-a[i1])/max(1e-30,a[i1-1]-a[i1])
        left=cross(i0,i0+1,'left'); right=cross(i1,i1-1,'right')
        tc=0.5*(left+right)
        vals[f't_{name}_model']=float(tc); vals[f'depth_{name}_model']=mx; vals[f'fwhm_{name}_h_model']=float((right-left)*24)
        vals[f'omega_{name}_model']=float(om+omdot*(tc-ff.TREF)/365.25); vals[f'i_{name}_model']=float(np.degrees(np.arccos(c+cdot*(tc-ff.TREF)/365.25)))
    vals['sep_model']=float((vals['t_s_model']-vals['t_p_model'])%P)
    vals['Tp_obs']=float(op.Tp); vals['Ts_obs']=float(op.Ts)
    vals['dp_obs']=float(op.dp); vals['ds_obs']=float(op.ds)
    vals['fwhm_p_h_obs']=float(op.fwhm_p_h); vals['fwhm_s_h_obs']=float(op.fwhm_s_h); vals['sep_obs']=float(op.sep)
    vals['resid_sigma']=float(op.resid_sigma); vals['n']=int(op.n)
    out.append(vals)
md=pd.DataFrame(out)
md['dt_p_model_minus_obs_min']=(md.t_p_model-md.Tp_obs)*1440
md['dt_s_model_minus_obs_min']=(md.t_s_model-md.Ts_obs)*1440
md['dsep_model_minus_obs_min']=(md.sep_model-md.sep_obs)*1440
md['ratio_model_obs_p']=md.depth_p_model/md.dp_obs
md['ratio_model_obs_s']=md.depth_s_model/md.ds_obs
md.to_csv(TEAM/'tess_model_vs_obs.csv',index=False)
print(md.to_string(index=False))
print('\ndepth ratios p',md.ratio_model_obs_p.values,'s',md.ratio_model_obs_s.values)
print('dtp min',md.dt_p_model_minus_obs_min.values,'dts min',md.dt_s_model_minus_obs_min.values,'dsep',md.dsep_model_minus_obs_min.values)
