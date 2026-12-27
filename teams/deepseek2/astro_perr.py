import sys; sys.path.insert(0,'teams/deepseek2')
import numpy as np
import epoch_astrometry as ea
V,_=ea.load()
P0=420.542187;e0=0.154249071;tp0=-2363.01311
ch0=ea.linear_solution(V,P0,e0,tp0)[2]
print('chi2 at best',ch0)
for dp in [0.1,0.2,0.3,-0.1,-0.2,-0.3]:
    ch=ea.linear_solution(V,P0+dp,e0,tp0)[2]; print(dp,ch,ch-ch0)
# coarse scan
Ps=np.linspace(419,422,61); chis=[ea.linear_solution(V,p,e0,tp0)[2] for p in Ps]
print('best',Ps[np.argmin(chis)],min(chis))
lo=Ps[np.argmin(chis)]+np.array([-0.001]); 
import numpy as np
# solve delta chi2=1 around min via interp
print('approx sigma P:', 0.2/np.sqrt(ea.linear_solution(V,P0+0.2,e0,tp0)[2]-ch0))
