import csv,json,sys,os,math,collections;sys.path.insert(0,'claude')
import order
U='/mnt/user-data/uploads/tess-drift/teams/gpt/'
E=[r for r in csv.DictReader(open('data/extended.csv'))]
w=csv.writer(open('grokext/times_extended.csv','w'));w.writerow('tic type sector time_btjd cycle oc_seconds err_seconds n_eclipses'.split());f=csv.writer(open('grokext/flags_extended.csv','w'));f.writerow('tic class delta_bic peak_to_peak_s median_err_s r_ps note'.split());fl=csv.writer(open('grokext/failed_extended.csv','w'));fl.writerow(['tic','reason'])
import io
for r in E:
    j=json.load(open(f"/home/claude/grokrun/out/{r['tic']}.json"))
    if 'fail' in j:fl.writerow(j['fail']);continue
    w.writerows(j['T']);f.writerow(j['F'])
for x in(w,f,fl):pass
del w,f,fl
import gc;gc.collect()
T={'claude':'claude/times_extended.csv','gpt':U+'times_extended.csv','grok':'grokext/times_extended.csv'};F={'claude':'claude/flags_extended.csv','gpt':U+'flags_extended.csv','grok':'grokext/flags_extended.csv'}
cls={t:{r['tic']:(r['class'].strip().upper() if r['class'].strip().upper() in('T','A','U') else '') for r in csv.DictReader(open(p))} for t,p in F.items()}
print({t:collections.Counter(v.values()) for t,v in cls.items()})
O={t:order.run(p) for t,p in T.items()}
G=json.load(open('data/gaia_dr4_all.json'));P={r['tic']:float(r['period_d']) for r in E};X={r['tic']:r for r in E}
orb=collections.defaultdict(list);acc={}
for tb in('nss_two_body_orbit','nss_multiple_orbits'):
    for r in G[tb]:
        if r['tic'] in P and float(r.get('period',0) or 0)>5*P[r['tic']]:orb[r['tic']].append(f"{float(r['period']):.0f}d {r.get('solution_type','multi')[:14]}")
for r in G['nss_acceleration_astro']:acc[r['tic']]=round(float(r.get('significance',0)),0)
def dis(a,b,t,D={}):
    for n in(a,b):
        if n not in D:
            D[n]=collections.defaultdict(dict)
            for r in csv.DictReader(open(T[n])):
                if r['type']=='p':D[n][r['tic']][r['sector']]=(float(r['time_btjd']),float(r['oc_seconds']),float(r['err_seconds']))
    k=sorted(D[a][t].keys()&D[b][t].keys())
    if len(k)<5:return float('nan')
    x=[D[a][t][i][0] for i in k];y=[D[a][t][i][1]-D[b][t][i][1] for i in k];mx=sum(x)/len(x);my=sum(y)/len(y);s=sum((i-mx)*(j-my) for i,j in zip(x,y))/sum((i-mx)**2 for i in x)
    return math.sqrt(sum(((yy-my-s*(xx-mx))/math.hypot(D[a][t][i][2],D[b][t][i][2],5))**2 for i,xx,yy in zip(k,x,y))/(len(k)-2))
pp={r['tic']:(float(r['peak_to_peak_s'] or 0),float(r['median_err_s'] or 0)) for r in csv.DictReader(open(F['claude']))}
rows=[]
for t in P:
    c=[cls[n].get(t,'') for n in T]
    if not all(c):continue
    p=[O[n].get(t,(0,0,1))[2] for n in T];rows.append(dict(tic=t,classes='/'.join(c),nT=c.count('T'),nA=c.count('A'),strong=sum(q<.01 for q in p)>=2,p='/'.join('%.4f'%q for q in p),n=O['claude'][t][0],pp=pp[t][0],err=pp[t][1],P=P[t],tmag=X[t]['tmag'],elat=X[t]['elat'],dis=max(dis(a,b,t) for a,b in(('claude','gpt'),('claude','grok'),('gpt','grok'))),orbit='; '.join(orb.get(t,[])),acc=acc.get(t,'')))
rows.sort(key=lambda r:(not r['strong'],-r['nT'],-r['nA'],r['dis']))
json.dump(rows,open('data/round4.json','w'))
v2=sum(sum(bool(cls[n].get(t,'')) for n in T)==2 for t in P)
print('flagged by all three:',len(rows),'| by two:',v2,'| strong:',sum(r['strong'] for r in rows),'| strong with majority T:',sum(r['strong'] and r['nT']>=2 for r in rows),'majority A:',sum(r['strong'] and r['nA']>=2 for r in rows))
S=[r for r in rows if r['strong']];print('strong with Gaia outer orbit',sum(bool(r['orbit']) for r in S),'acceleration only',sum(bool(r['acc']) and not r['orbit'] for r in S),'neither',sum(not r['orbit'] and not r['acc'] for r in S))
for r in rows:print(r['tic'].rjust(10),'STRONG' if r['strong'] else 'other ',r['classes'],'n=%d pp=%.0fs err=%.0fs P=%.3f T=%.1f dis=%.2f'%(r['n'],r['pp'],r['err'],r['P'],float(r['tmag']),r['dis']),'p',r['p'],'| ORBIT '+r['orbit'] if r['orbit'] else ('| acc %s'%r['acc'] if r['acc'] else ''))
