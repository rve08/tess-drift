import sys;sys.path.insert(0,'code')
from common import *
A=pd.read_csv('out/depth_search.csv');T=pd.read_csv('out/tilt_search.csv');V=pd.read_csv('out/tilt_verdict.csv').set_index('tic');Q=dict(pd.read_csv('out/quiet.csv')[['tic','restless']].values);W=pd.read_csv('out/width.csv');cr=W.groupby('tic').crowd.agg(lambda x:x.max()-x.min());R=[]
g=lambda t,ty,q:T[(T.tic==t)&(T.type==ty)&(T.q==q)]
for t in sorted(set(A.tic)|set(V.index)):
    r=dict(tic=t,period_d=round(float(EL.period_d[EL.tic==t].iloc[0]),6),timing_flag=dict(zip(FL.tic,FL['class'])).get(t,''))
    lead=False;leadS=False
    for ty,n in(('p','primary'),('s','secondary')):
        a=A[(A.tic==t)&(A.type==ty)]
        if len(a) and a.p.notna().iloc[0]:r[f'{n}_sectors']=int(a.n.iloc[0]);r[f'{n}_depth_change_pct']=round(100*float(a.pp.iloc[0])*np.sign(a.dir.iloc[0]),2);r[f'{n}_depth_p']=float(a.p.iloc[0]);lead|=a.p.iloc[0]<=.001 and a.pp.iloc[0]>=.03
        s=g(t,ty,'lnS')
        if len(s) and s.p.notna().iloc[0]:r[f'{n}_raw_depth_change_pct']=round(100*float(s.pp.iloc[0])*np.sign(s.dir.iloc[0]),2);r[f'{n}_raw_depth_p']=float(s.p.iloc[0]);leadS|=s.p.iloc[0]<=.001 and s.pp.iloc[0]>=.03
        w=g(t,ty,'lnw')
        if len(w) and w.p.notna().iloc[0]:r[f'{n}_duration_change_pct']=round(100*float(w.pp.iloc[0])*np.sign(w.dir.iloc[0]),3);r[f'{n}_duration_p']=float(w.p.iloc[0])
    r['first_search_lead']=int(lead);r['light_outside_eclipse_restless_pct']=round(100*Q.get(t,np.nan),2);v=''
    if t in V.index:
        x=V.loc[t];r.update(tilt_rate_deg_per_1000d=round(x.rate,4),tilt_rate_err=round(x.rate_err,4),tilt_p=x.p,model_fits=int(x.fits),orbit_tilt_deg=round(x.i,2));C={'tilt':x.chi_tilt,'other light':x.chi_light,'ellipse turns':x.chi_turn,'one star changes brightness':x.chi_J,'sizes':x.chi_size};C={k:c for k,c in C.items() if c==c};v=x.verdict if isinstance(x.verdict,str) else ''
        if C:b=min(C,key=C.get);r['best_single_change']=b;r['chi2_none']=round(x.chi_none);r['chi2_best']=round(C[b]);r['points']=int(x.npts)
    r['verdict']=v or ('' if not lead else 'catalogue correction changed, raw depth steady' if cr.get(t,0)>.03 and not leadS else 'spots likely' if Q.get(t,0)>.03 else 'not a tilt: '+(r.get('best_single_change') if r.get('best_single_change') not in(None,'tilt','sizes') and r.get('chi2_best',9e9)<.6*r.get('chi2_none',1) else 'no single change explains it')) ;R.append(r)
d=pd.DataFrame(R);c=[x for x in d.columns if x!='verdict'];i=c.index('timing_flag')+1;d=d[c[:i]+['verdict']+c[i:]];d.to_csv('/mnt/user-data/outputs/chat5/depth_changes.csv',index=False);print(len(d),d.verdict.value_counts().to_string());print(d[d.first_search_lead==1][['tic','verdict','primary_depth_change_pct','primary_raw_depth_change_pct','secondary_depth_change_pct','secondary_raw_depth_change_pct','light_outside_eclipse_restless_pct','best_single_change','chi2_none','chi2_best','points']].to_string())
