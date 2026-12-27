import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import epoch_astrometry as ea
V,w0=ea.load()
P=420.7989607671729; e=0.15349181084416819; tp0=62.932911192718166-1802.5
res=[]
for frac in np.linspace(-1,1,161,endpoint=False):
    tp=tp0+frac*P
    q,r,chi2,*_=ea.linear_solution(V,P,e,tp)
    res.append((frac,tp,chi2))
res=np.array(res); i=np.argsort(res[:,2])[:15]
print('best tp phases (frac of P from NSS-converted tp):')
for j in i: print('frac %.4f tp %.2f chi2 %.1f'%(res[j,0],res[j,1],res[j,2]))
print('chi2 at frac -1,0,+0.5:',res[0,2],res[80,2],res[120,2] if len(res)>120 else '')
