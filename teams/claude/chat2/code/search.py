# driver: python3 search.py ours|tts out.json [part nparts]
import csv,json,sys,os,subprocess,collections,numpy as np,time
U='/mnt/user-data/uploads/tess-drift/';R='/home/claude/rv/'
rd=lambda f:list(csv.DictReader(open(f,encoding='utf-8')))
mode,out=sys.argv[1:3];part,npart=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,1)
EP={};V=collections.defaultdict(list)
if mode=='ours':
    for f in('data/pilot.csv','data/extended.csv'):
        for r in rd(U+f): EP[r['tic']]=(float(r['t0_btjd']),float(r['period_d']))
    T=collections.defaultdict(list)
    for f in('teams/gpt/times.csv','teams/gpt/times_extended.csv','teams/claude/times.csv','teams/claude/times_extended.csv'):
        loc=collections.defaultdict(list)
        for r in rd(U+f):
            if r['type']=='p': loc[r['tic']].append((float(r['cycle']),float(r['time_btjd']),float(r['err_seconds'])))
        for k,v in loc.items():
            if len(v)>=3 and k not in T: T[k]=v
    for k,v in T.items():
        a=np.array(v);w=1/np.hypot(a[:,2],10);c=np.polyfit(a[:,0],a[:,1],1,w=w)
        if k in EP and abs(c[0]/EP[k][1]-1)<3e-3: EP[k]=(c[1],c[0])
    for r in rd(U+'teams/claude/rvs_all.csv'):
        if r['valid'].lower()=='true' and r['rv_kms'] not in('','nan') and r['rv_err_kms'] not in('','nan'): V[r['tic']].append((float(r['t_btjd_tdb']),float(r['rv_kms']),float(r['rv_err_kms'])))
    W={}
    for r in json.load(open(R+'lead.json')):
        ps=[]
        for k in'cgd':
            if k+'P' in r:
                gain=(min(r[k+'c0'],r[k+'cq'])-r[k+'cs'])/max(1,r[k+'red'])
                if gain>25: ps.append(r[k+'P'])
        if len(ps)>=2:
            u=[]
            for p in ps:
                if not any(abs(p/q-1)<.1 for q in u): u.append(p)
            W[r['tic']]=u
else:
    for r in rd(R+'tt/searches/TTS-0002/etv_summary.csv'):
        try: EP[r['tic']]=(float(r['p_T0']),float(r['p_P']))
        except ValueError:
            pass
    for r in rd(R+'tt/searches/TTS-0002/etv_ranked.csv'):
        if r['tic'] not in EP or abs(EP[r['tic']][1]/float(r['period'])-1)>.01: EP[r['tic']]=(2000.,float(r['period']))
    S=json.load(open(R+'sample.json'));tt={s['tic'] for s in S if s['src']=='tts2'}
    for t in tt:
        f=R+f'ep1/{t}.csv'
        if os.path.exists(f):
            for r in rd(f):
                if r['rv_validity_flag'].lower()=='true' and r['radial_velocity'] not in('','NaN','null'): V[t].append((float(r['obs_time_rv'])-1802.5,float(r['radial_velocity']),float(r['radial_velocity_error'])))
    W={}
    for r in rd(R+'tt/searches/TTS-0002/etv_ranked.csv'):
        try:
            a,b=float(r['p_Psin']),float(r['s_Psin'])
            if abs(a/b-1)<.12 and a<5000: W[r['tic']]=[(a+b)/2]
        except ValueError: pass
J=2.0
def clusters(t):
    c=[0]
    for i in range(1,len(t)): c.append(c[-1]+(t[i]-t[i-1]>.5))
    return c
def H(ph,nh):return np.column_stack([np.ones_like(ph)]+[f(2*np.pi*k*ph) for k in range(1,nh+1) for f in(np.sin,np.cos)])
def inner(t,y,e,t0,P):
    w=1/np.hypot(e,J);n=len(t);best=[]
    for m in(.5,1,2):
        for nh in range(4):
            k=1+2*nh
            if k>n/3 or (nh==0 and m!=1): continue
            ph=((t-t0)/(P*m))%1;X=H(ph,nh)*w[:,None];q=np.linalg.lstsq(X,y*w,rcond=None)[0];c=((y*w-X@q)**2).sum()
            K=np.hypot(q[1],q[2]) if nh else 0
            best.append((n*np.log(c/n+1e-9)+(k+(m!=1))*np.log(n),m,nh,c,K))
    return min(best)
proc=subprocess.Popen(['./outer'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
def run(t,y,e,ph,cl,nh,P0,ns,seed,w0,w1):
    s=f'{len(t)} {nh} {J} {P0} 5000 {ns} {seed} {w0} {w1}\n'+''.join('%.6f %.5f %.5f %.7f %d\n'%z for z in zip(t,y,e,ph,cl))
    proc.stdin.write(s);proc.stdin.flush();a=list(map(float,proc.stdout.readline().split()))
    return dict(zip('c0 c1 P e tp stat cnt ns rP re rc wP we wtp wstat wcnt nc'.split(),a))
res=json.load(open(out)) if os.path.exists(out) else {}
L=sorted(V);T0=time.time()
for ii,tic in enumerate(L):
    if ii%npart!=part or tic in res: continue
    a=np.array(sorted(V[tic]));
    if len(a)<12 or tic not in EP: res[tic]=dict(skip=len(a));continue
    t,y,e=a.T;cl=clusters(t);t0,P=EP[tic];b=inner(t,y,e,t0,P);_,mm,nh,ci,K=b;ph=((t-t0)/(P*mm))%1;P0=max(20,5*P*max(1,mm))
    ws=[p for p in W.get(tic,[]) if P0<p<4800] or [0];o=dict(n=len(t),P=P,mult=mm,nh=nh,Kin=round(float(K),2),chi_inner=round(float(ci),2),rvsd=round(float(y.std()),2),span=round(float(np.ptp(t))),win=[])
    first=None
    for p in ws:
        r=run(t,y,e,ph,cl,nh,P0,200,1,p*.9,p*1.1)
        if first is None: first=r
        if p: 
            if r['wcnt']/200<.03: r=run(t,y,e,ph,cl,nh,P0,5000,2,p*.9,p*1.1)
            o['win'].append((round(p,1),r['wP'],r['we'],r['wtp'],r['wstat'],(r['wcnt']+1)/(r['ns']+1)))
    if first['cnt']/200<.03:
        first=run(t,y,e,ph,cl,nh,P0,5000,2,ws[0]*.9,ws[0]*1.1)
        if first['cnt']/5000<.01 and len(t)>1+2*(nh+1)+6:
            r2=run(t,y,e,ph,cl,nh+1,P0,2000,3,0,0);o['more']=dict(P=r2['P'],e=r2['e'],p=(r2['cnt']+1)/2001,c0=r2['c0'],c1=r2['c1'])
    o.update({k:first[k] for k in('c0','c1','P','e','tp','stat','rP','re','rc','nc')});o['Pout']=first['P'];o['P']=P;o['p']=(first['cnt']+1)/(first['ns']+1);res[tic]=o
    if ii%20<npart: json.dump(res,open(out,'w'));print(ii,'/',len(L),round(time.time()-T0),'s',flush=True)
json.dump(res,open(out,'w'));print('finished',len(res),round(time.time()-T0))
