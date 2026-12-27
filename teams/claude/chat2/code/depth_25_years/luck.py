from hist import *
L=json.load(open(D+'old2rows.json'));L=[q for q in L if min(q['n'])>=5 and min(q['tess'])>.02]
def cand(old,e,new,mt,sc):
    z=[(np.log(max(old[i],2e-3)/new[i])-mt[i]) for i in(0,1)];s=[np.hypot(e[i]/max(old[i],.3*new[i]),sc[i]) for i in(0,1)]
    return z[0]*z[1]>0 and min(abs(z[0]),abs(z[1]))>.15 and min(abs(z[0])/s[0],abs(z[1])/s[1])>3
R=np.array([[np.log(max(q['asas'][i],2e-3)/q['tess'][i]) for i in(0,1)] for q in L]);mt=np.median(R,0);sc=1.4826*np.median(abs(R-mt),0)*.6;print(len(L),'pairs, usual ln(old/TESS)',mt.round(2),'scatter used',sc.round(2))
c=[q for q in L if cand(q['asas'],q['e'],q['tess'],mt,sc)];print('candidates of the rule:',len(c),{p:sum(q['part']==p for q in c) for p in 'ABK'})
for q in c: print('  ',q['key'],q['part'],[round(x,3) for x in q['asas']],[round(x,3) for x in q['tess']],[round(x,3) for x in q['gaia']])
rng=np.random.default_rng(4);X=np.array([[np.log(q['tess'][0]),np.log(q['tess'][1]),(SB[q['key']].get('bp_rp') or .6)*.5] for q in L]);N=[]
for _ in range(300):
    n=0
    for i,q in enumerate(L):
        d=np.sum((X-X[i])**2,1);j=np.argsort(d)[1:6];k=rng.choice(j);n+=cand(q['asas'],q['e'],L[k]['tess'],mt,sc)
    N.append(n)
print('with the TESS depths of one of the five most similar pairs: %.1f candidates on average, 95%% below %d'%(np.mean(N),np.percentile(N,95)))
