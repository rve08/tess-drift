import numpy as np, pandas as pd, json
import sfv_lib as L
meta=pd.read_csv(L.OUT/'sfv_controls_meta.csv')
dips=json.load(open('teams/claude/chat2/data/third_star_dips.json'))
for tic in [353151196,185615681,178010808,265274458,170740143,276162169,298714297]:
    m=meta[meta.tic==tic].iloc[0]
    P,e,om,Tp=m.P,m.e,np.radians(m.omega_deg),m.Tp_btjd
    q=[x for x in dips if str(x['tic'])==str(tic) and x['d']>=0.015 and x['crowd']<=2]
    us=[]
    for x in sorted(q,key=lambda x:-x['z'])[:12]:
        u=float(np.degrees((L.nu_of(np.array([x['t']]),P,e,Tp)[0]+om)%(2*np.pi)))
        us.append((round(x['t'],2),round(u,1),round(x['d'],3),round(x['L'],1)))
    print(tic,'P',round(P,2),'e',round(e,2),'w',round(m.omega_deg,1),'Tp',round(Tp,1))
    print('  top dips (t,u,dep,Lh):',us)
