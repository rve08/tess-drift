exec(open('/home/claude/rv/pub/test.py').read().split("if __name__=='__main__'")[0])
import sys,time;part=int(sys.argv[1]);RV={r['tic']:rvdata(r) for r in L};RV={k:v for k,v in RV.items() if v};keys=sorted(RV);n=k=k1=0;P_=[];T0=time.time();rng=np.random.default_rng(100+part)
for i,r in enumerate(L):
    if r['tic'] not in RV or i%2!=part: continue
    F=family(r)
    if not F: continue
    if len(F)>120: F=[F[0]]+[F[j] for j in rng.choice(range(1,len(F)),119,replace=False)]
    for o in rng.choice([q for q in keys if q!=r['tic']],20,replace=False):
        y=test(F,RV[o],499);n+=1
        if y['p']<=.002 and ok(y): k+=1;k1+=int(y['ratio']>0);P_.append((r['tic'],o,round(y['ratio'],2),round(y['err'],2)))
    json.dump(dict(n=int(n),k=int(k),k1=int(k1),P=[list(map(str,p)) for p in P_]),open(f'control_{part}.json','w'))
print('done',n,k,k1,P_,round(time.time()-T0))
