# choice of ten and freeze (RULE_next_laps.md 3 and 4)
import sys,glob,pickle,json,csv;sys.path.insert(0,'code')
import nob_n as n,numpy as np
DONE={458740670,271186951,414475823,466187603,29046597,148942773,386900081,447369043,327885074,401924368}
if __name__=='__main__':
    L=[]
    for f in glob.glob('nob/ns/*.pkl'):
        r=pickle.load(open(f,'rb'));u=r['u'];g=sum(r['steady'])-u['best'][0];d=r['n']-r['m'];c=u['best'][7]/max(d,1);why=[]
        if min(r['seasons'])<2:why.append('one pair timed in fewer than 2 seasons')
        if g<100:why.append('gain below 100')
        if c>=4:why.append('TESS times do not fit')
        L.append((r['t'],u['high']/u['low'],g,c,why,r))
    L.sort(key=lambda a:(bool(a[4]),a[1]));k=0;Z={'rule':'RULE_next_laps.md','convention':'delay of pair A = share_B*(K*(x sin w + y cos w)+pull), of pair B = share_A*(-K*(...)+pull); x=cosE-e, y=sqrt(1-e^2) sinE, mean anomaly = 2 pi ((t-t0)/lap - phase); constant and drift per pair from the TESS times','stars':{},'extra_note':'extra = every other star with gain above 100 and fitting TESS times, frozen at the same moment, reported apart from the ten','extra':{}}
    W=csv.writer(open('/mnt/user-data/outputs/chat5/laps_nobody_has_2_all.csv','w'));W.writerow('tic P_A P_B best_lap_d lap_low lap_high stretch K_total_s share_B weight_edge_on gain_over_steady tess_misfit tess_free next_lap next_worse_by light_points seasons_A seasons_B frozen why_not'.split())
    for t,ra,g,c,why,r in L:
        u=r['u'];b=u['best'];fz=not why and t not in DONE and k<10;P=n.o.fit_(t)['P']
        ex=not fz and t not in DONE and g>=100 and c<4
        if fz:k+=1
        if fz or ex:
            Z['stars' if fz else 'extra'][str(t)]=dict(rank=k if fz else None,t0_btjd=float(n.o.fit_(t)['Tm0']),lap_low=float(u['low']),lap_high=float(u['high']),best=[float(x) for x in b[1:7]],rivals=[[float(x) for x in q[1:7]]+[float(q[0]-b[0])] for q in u['rivals']],gain=float(g))
        W.writerow([t,'%.5f'%P[0],'%.5f'%P[1],round(b[1],1),round(u['low'],1),round(u['high'],1),round(b[2],2),round(b[5]),round(b[6],2),round((b[5]/499.005)**3/(b[1]/365.25)**2,1),round(g),round(b[7],1),r['n']-r['m'],round(u['next'][0],1),round(u['next'][1],1),r['nl'],*r['seasons'],'yes' if fz else ('extra' if ex else ''),'done before' if t in DONE else '; '.join(why)])
        print(t,'%.0f (%.0f-%.0f) ratio %.2f gain %.0f chi %.1f'%(b[1],u['low'],u['high'],ra,g,c),'FROZEN %d'%k if fz else ('done' if t in DONE else ', '.join(why)),len(u['rivals']))
    json.dump(Z,open('/mnt/user-data/outputs/chat5/laps_nobody_has_frozen_3.json','w'),indent=1)
