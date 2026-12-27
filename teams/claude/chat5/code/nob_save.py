# tables for the report
import sys,csv;sys.path.insert(0,'code')
from nob_o import *
F=sv.all_();W=csv.writer(open('/mnt/user-data/outputs/chat5/laps_nobody_has_times.csv','w'));W.writerow('tic pair eclipse kind sector light btjd_tdb period_d ref_time_btjd late_s error_s depth'.split())
for t,S in sorted(F.items()):
    for (k,j),e in S['E'].items():
        for i in range(S['n']):
            if np.isfinite(e[i,0]) and e[i,2]>4*e[i,3] and e[i,1]*D<600:W.writerow([t,'AB'[k],'main' if j==0 else 'second','TESS',S['sec'][i][0],S['sec'][i][1],round(S['tm'][i],3),'%.7f'%S['P'][k],'%.5f'%(S['T'][k]+S['sh'][k][j][0]*S['P'][k]),round(e[i,0]*D,1),round(e[i,1]*D,1),round(e[i,2],5)])
    f=f'nob/orbg/{t}.pkl'
    if os.path.exists(f):
        r=pickle.load(open(f,'rb'))
        for x in r['R'][r['R'][:,6]==1]:W.writerow([t,'AB'[int(x[1])],'both','ASAS-SN','','',round(x[0],2),'%.7f'%S['P'][int(x[1])],'%.5f'%S['T'][int(x[1])],round(x[2]),round(np.sqrt(max(x[3]**2-1600,1))),''])
W=csv.writer(open('/mnt/user-data/outputs/chat5/laps_nobody_has_sieve.csv','w'));W.writerow('tic P_A P_B seasons_A seasons_B sigma_bend_A sigma_bend_B size_A_s size_B_s sigma_slide_A sigma_slide_B correlation passes best_lap_d lap_low lap_high stretch K_total_s share_B misfit free_numbers next_lap gap laps_within_25'.split())
for t,S in sorted(F.items()):
    j=sv.judge(S);g=lambda k,n=1:'' if j.get(k) is None else round(float(j[k]),n);row=[t,'%.6f'%S['P'][0],'%.6f'%S['P'][1],j['n0'],j['n1'],g('sig0'),g('sig1'),g('amp0',0),g('amp1',0),g('slide0'),g('slide1'),g('corr',2),' '.join(j['pass'])];f=f'nob/orbg/{t}.pkl'
    if os.path.exists(f):
        r=pickle.load(open(f,'rb'));b=r['best'];row+=[round(b[0],1),round(r['range'][0],1),round(r['range'][1],1),round(b[1],2),round(b[4]),round(b[5],2),round(r['chi'],1),r['dof'],round(r['next'][0],1),round(r['gap'],1),f"{r['low']:.0f}-{r['high']:.0f}"]
    W.writerow(row)
