import json,csv,numpy as np
from verdict import *
U=json.load(open(W+'allclocks.json'));V=json.load(open(W+'verdict.json'));bn=json.load(open(W+'bend.json'));rows=[]
for s in ST:
    t=s['tic'];o=U.get(t,{});m=(o.get('modern') or [None]*4)[3];r=R.get(t,{});a=A.get(t,{});n=S.get(t,{});v=V[t];sc=max(1,np.sqrt(m['chi2']/max(1,m['n']-m['k']))) if m else 1
    ok=m and t not in('122501841','419472072','51172131','210037094','278520683','243569925','429045307','422252417','390299306') and m['sP']*sc<150
    g=lambda o,k,j='alone':o[j][k] if j in o else ''
    rows.append(dict(tic=t,gaia_dr4=s['gaia'],role=s['role'],earlier_verdict=s['verdict'],asas3=v['a3'][0],asas3_how=v['a3'][1],asas3_gain_expected=g(a,'expect','fixed'),asas3_gain=g(a,'gain'),asas3_size_s=g(a,'A'),asas3_size_err=g(a,'sA'),asas3_luck=g(a,'better'),asas3_luck_both=B.get(t,{}).get('cheaper',''),asassn=v['sn'][0],asassn_gain_expected=g(n,'expect','fixed'),asassn_gain=g(n,'gain'),asassn_size_s=g(n,'A'),asassn_size_err=g(n,'sA'),earlier_size_s=(n or a).get('A',''),asassn_luck=g(n,'better'),earlier_lap_d=r['p'][0]*1000,new_lap_d=m['P'] if ok else '',new_lap_err=m['sP']*sc if ok else '',new_stretch=m['e'] if ok else '',bend_s_per_1000d2=m['c2'] if ok else '',bend_err=m['sc2']*sc if ok else ''))
f3=lambda x:round(x,3) if isinstance(x,float) else x
with open('/mnt/user-data/outputs/chat2/data/second_witness.csv','w',newline='') as f:
    w=csv.DictWriter(f,rows[0].keys());w.writeheader();[w.writerow({k:f3(v) for k,v in r.items()}) for r in rows]
for r in rows:
    if r['role']=='target': print(r['tic'],r['earlier_verdict'],'|',r['asassn'],'%s of %s'%(r['asassn_gain'] and round(r['asassn_gain']),r['asassn_gain_expected'] and round(r['asassn_gain_expected'])),'| size',r['asassn_size_s'] and '%.0f+-%.0f'%(abs(r['asassn_size_s']),r['asassn_size_err']),'vs',round(abs(r['earlier_size_s'])),'luck',r['asassn_luck'],'| A3',r['asas3'],'| lap',round(r['earlier_lap_d']),'->',r['new_lap_d'] and '%.0f+-%.0f'%(r['new_lap_d'],r['new_lap_err']),'e',r['new_stretch'] and round(r['new_stretch'],2))
