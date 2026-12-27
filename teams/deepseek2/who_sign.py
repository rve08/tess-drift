import numpy as np, pandas as pd, json, glob, sys
sys.path.insert(0,'teams/deepseek2')
from who_ltte import true_anomaly
# NSS
rows=[];meta=None
for f in glob.glob('teams/deepseek2/cache/who_is_right/gaia/nss_*.json'):
    j=json.load(open(f)); meta=meta or [m['name'] for m in j['metadata']]; rows+=j.get('data',[])
g=pd.DataFrame(rows,columns=meta)
mr=pd.read_csv('teams/deepseek2/cache/who_is_right/gaia/nss_missing_retry.csv')
g=pd.concat([g,mr],ignore_index=True).drop_duplicates(['source_id','solution_type','period'])
# source
rows=[];meta2=None
for f in glob.glob('teams/deepseek2/cache/who_is_right/gaia/src_*.json'):
    j=json.load(open(f)); meta2=meta2 or [m['name'] for m in j['metadata']]; rows+=j.get('data',[])
s=pd.DataFrame(rows,columns=meta2).drop_duplicates('source_id')
d=pd.read_csv('teams/grok/published_third_stars.csv',dtype=str); d['gaia_outer_d']=pd.to_numeric(d.gaia_outer_d,errors='coerce')
o=d[d['compare']=='OTHER']
items=[('KIC 9657096','K'),('TIC 229910746','T'),('KIC 4244929','K'),('TIC 243337122','T'),('KIC 4078157','K'),('KIC 8122124','K'),('TIC 356014478','T'),('KIC 7506164','K'),('TIC 230012179','T'),('KIC 8563964','K'),('KIC 8143170','K'),('TIC 259168350','T')]
out=[]; curves=[]
for star,kind in items:
    r=o[o.star==star].iloc[0]; sid=int(r.gaia_dr4); Pg=float(r.gaia_outer_d)
    gg=g[g.source_id==sid].copy(); gg['rel']=abs(gg.period-Pg)/Pg; row=gg.sort_values('rel').iloc[0]
    ref=float(s.loc[s.source_id==sid,'ref_epoch'].iloc[0]) if sid in set(s.source_id) else 2016.0
    # Julian epoch to JD: J2000.0 = 2451545.0, one Julian year = 365.25 d
    refjd=2451545.0+(ref-2000.0)*365.25
    key=star.split()[1]; f=('teams/deepseek2/who_times_kepler_%s.csv'%key) if kind=='K' else ('teams/deepseek2/who_times_tess_%s.csv'%key)
    dd=pd.read_csv(f); t=(dd.t_bkjd if kind=='K' else dd.t_btjd).values.astype(float); E=dd.cycle.values.astype(float); sig=dd.err_s.values/86400.0
    BJD=t+(2454833.0 if kind=='K' else 2457000.0); trel=BJD-refjd
    P=row.period;e=row.eccentricity;om=np.deg2rad(row.arg_periastron);inc=np.deg2rad(row.inclination);tp=row.t_periastron
    nu=true_anomaly(trel,P,e,tp); a=row.semi_major_axis/row.parallax
    z=a*(1-e*e)/(1+e*np.cos(nu))*np.sin(nu+om)*np.sin(inc); pred=z*499.004784/86400.0
    amp_full=abs(499.004784*a*np.sin(inc))
    rec=dict(star=star,key=key,gaia_id=sid,ref_epoch=ref,ref_jd=refjd,solution_type=row.solution_type,
             P_gaia=P,ecc=e,incl_deg=row.inclination,arg_periastron_deg=row.arg_periastron,t_periastron=row.t_periastron,
             semi_major_axis_mas=row.semi_major_axis,parallax_mas=row.parallax,a_AU=a,a_sini_AU=a*np.sin(inc),
             pred_semi_amp_s=amp_full,pred_span_half_s=float((pred.max()-pred.min())/2*86400),n=len(t))
    if len(t)>3:
        Ec=E-E.mean(); X=np.vstack([np.ones_like(t),Ec,pred]).T
        c=np.linalg.lstsq(X/sig[:,None],t/sig,rcond=None)[0]; chi=float(np.sum(((t-X@c)/sig)**2))
        XtX=(X/sig[:,None]).T@(X/sig[:,None]); cov=np.linalg.inv(XtX); sdn=float(np.sqrt(cov[2,2])); sds=float(sdn*np.sqrt(chi/(len(t)-3)))
        rec.update(s_scale=float(c[2]),s_sd_nominal=sdn,s_sd_scaled=sds,chi2_fixedshape=chi,chi2_red=chi/(len(t)-3),
                   right_sign=bool(c[2]>0),size_consistent_1=bool(abs(c[2]-1)<=3*sds),mag_consistent_1=bool(abs(abs(c[2])-1)<=3*sds))
    else:
        rec.update(s_scale=np.nan,s_sd_nominal=np.nan,s_sd_scaled=np.nan,chi2_fixedshape=np.nan,chi2_red=np.nan,right_sign=np.nan,size_consistent_1=np.nan,mag_consistent_1=np.nan)
    out.append(rec)
    for j in range(len(t)): curves.append(dict(star=star,t_days_rel_ref=float(trel[j]),pred_s=float(pred[j]*86400)))
    print(f"{star:15s} ref={ref} a={a:.3f}AU a sini={a*np.sin(inc):.3f} predAmp={amp_full:.1f}s s={rec['s_scale']:.2f}+-{rec['s_sd_scaled']:.2f} sign={rec['right_sign']} size1={rec['size_consistent_1']} mag1={rec['mag_consistent_1']} chi={rec['chi2_fixedshape']:.0f}",flush=True)
pd.DataFrame(out).to_csv('teams/deepseek2/who_sign.csv',index=False)
pd.DataFrame(curves).to_csv('teams/deepseek2/who_sign_curves.csv',index=False)
print('saved')
