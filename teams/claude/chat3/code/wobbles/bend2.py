from bend import *
A,B=sample();done=set(A+B);X=[]
for tic,v in T.items():
    if tic in flag or tic in done:continue
    n=[int((v[k]['typ']==0).sum()) for k in('claude','gpt')];e=np.mean([np.median(v[k]['e'][v[k]['typ']==0]) if n_ else 99 for k,n_ in zip(('claude','gpt'),n)])
    if min(n)>=8 and e<40:X.append(tic)
print('extra stars',len(X))
def f(t):
    try:return bend(t)
    except Exception as x:return dict(tic=t,p=9,err=repr(x))
with ProcessPoolExecutor(2) as ex:R=list(ex.map(f,X))
pickle.dump(R,open('bend2.pkl','wb'));bad=[r for r in R if r['p']==9];print('failed',len(bad),bad[:2]);R=[r for r in R if r['p']<9]
pv=np.array([r['p'] for r in R]);dp=np.array([r['Dp'] for r in R if 'Dp' in r]);print('S: p<.05 %d, <.01 %d, <.002 %d of %d'%(*((pv<x).sum() for x in(.05,.01,.002)),len(pv)),'| D: <.05 %d, <.01 %d, <.002 %d of %d'%(*((dp<x).sum() for x in(.05,.01,.002)),len(dp)))
for r in sorted(R,key=lambda r:r['p']):
    if r['p']<.002:print(r['tic'],'n%d P_in %.2f Tmag %.1f bend %.1f+-%.1f half swing %.0f s p %.4f err %.1f | b %s c %s d %s e %s | ps %s cor %.2f rmsS %.1f rmsD %.1f Dp %s'%(r['n'],float(cat[r['tic']]['period_d']),float(cat[r['tic']]['tmag']),r['a'],r['ea'],r['amp'],r['p'],r['err'],r['b'],r['c'],r['d'],r['e'],[tuple(float(x) for x in q) for q in r['ps']] if r.get('ps') else None,r.get('cor',np.nan),r['rmsS'],r.get('rmsD',np.nan),round(r['Dp'],4) if 'Dp' in r else '-'))
