"""Run our gap/turning conversion on three Thornton et al. controls using the
independent DeepSeek2 per-sector times and the DeepSeek2 geometry (e, omega).
These controls are excluded from the 200-pair sample and are not discoveries.
"""
from pathlib import Path
import pandas as pd,numpy as np,math
TEAM=Path(__file__).resolve().parent
m=pd.read_csv(TEAM.parent/'deepseek2'/'cache'/'planet_claim'/'planet_times_all.csv')
own=pd.read_csv(TEAM.parent/'deepseek2'/'cache'/'planet_claim'/'planet_turning_own.csv')
th=pd.read_csv(TEAM.parent/'claude'/'chat2'/'planets_or_stars.csv')
rows=[]
for tic in [123951716,253270207,82893635]:
 P=float(th[th.tic==tic].lap_d.iloc[0]); x=m[(m.tic==tic)&(m.kind=='best')]
 p=x[x.type=='p'][['sector','time_btjd','err_seconds','prov']].rename(columns={'time_btjd':'tp','err_seconds':'ep','prov':'provp'})
 s=x[x.type=='s'][['sector','time_btjd','err_seconds','prov']].rename(columns={'time_btjd':'ts','err_seconds':'es','prov':'provs'})
 z=p.merge(s,on='sector'); z['D']=((z.ts-z.tp)%P); z['gap_cyc']=z.D/P-.5; z['t']=0.5*(z.tp+z.ts); z['e_sec']=np.hypot(z.ep,z.es)
 # weighted fit with jitter to chi2red=1
 y=z.gap_cyc.values*P*86400; e=z.e_sec.values; t=z.t.values; t0=np.average(t,weights=1/e**2); xyr=(t-t0)/365.25
 j2=0.
 for _ in range(20):
  var=e*e+j2; X=np.c_[np.ones(len(t)),xyr]; C=np.linalg.inv((X/var[:,None]).T@X); b=C@((X/var[:,None]).T@y); res=y-X@b; red=np.sum(res**2/var)/max(len(t)-2,1)
  if red<=1: break
  j2+=max((red-1)*np.mean(var)*.5,1e-6)
 
 # DeepSeek2 clean geometry: use the Gaia-speed line if present, otherwise width
 q=own[(own.tic==tic)&(own.kind=='clean')]
 q=q[q.stretch=='gaia'] if (q.stretch=='gaia').any() else q.iloc[:1]
 e0,om=float(q.e.iloc[0]),math.radians(float(q.w_deg.iloc[0]))
 P0=P
 def gapom(o):
  def M(nu):
   Ea=2*math.atan(math.sqrt((1-e0)/(1+e0))*math.tan(nu/2)); return Ea-e0*math.sin(Ea)
  return ((M(1.5*math.pi-o)-M(.5*math.pi-o))/(2*math.pi))%1-.5
 h=1e-4; dg=(gapom(om+h)-gapom(om-h))/(2*h)
 turn=float(b[1]/(dg*P*86400)*180/math.pi); e_turn=float(np.sqrt(C[1,1])/(abs(dg)*P*86400)*180/math.pi)
 # also a direct slope-interpretation historically used (claude1's turning_orbits.csv)
 ct=pd.read_csv(TEAM.parent/'claude'/'turning_orbits.csv'); cr=ct[ct.tic.astype(str)==str(tic)]
 pub=th[th.tic==tic].iloc[0]
 rows.append(dict(tic=tic,source='Thornton et al. 2026',P_d=P,n_sectors=len(z),span_yr=float(np.ptp(t)/365.25),gap_mean=float(np.average(z.gap_cyc,weights=1/z.e_sec**2)),e=e0,omega_deg=math.degrees(om),drift_s_per_yr=float(b[1]),drift_err=float(np.sqrt(C[1,1])),dg_domega=dg,turn_deg_yr=turn,turn_err_deg_yr=e_turn,
                  claude2_turning_1e3_lap=float(pub.turning_own),claude2_paper_1e3_lap=float(pub.turning_paper),claude_turning_deg_yr=(float(cr.turning_deg_per_yr.iloc[0]) if len(cr) else np.nan)))
out=pd.DataFrame(rows); out['turn_1e3_deg_lap']=out.turn_deg_yr*out.P_d/365.25*1000; out['claude2_turn_deg_yr']=out.claude2_turning_1e3_lap*1e-3*365.25/out.P_d
out.to_csv(TEAM/'turning_controls_own.csv',index=False); print(out.to_string(index=False))
