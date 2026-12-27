import numpy as np,pandas as pd
import sys; sys.path.insert(0,'teams/deepseek2'); import short_data as sd
tpl=np.genfromtxt('teams/deepseek2/short_249892331_template.csv',delimiter=',',names=True); g=tpl['phase'];v=tpl['rel_flux_minus_1']
z=[q for q in sd.load('249892331','QLP',repair=True) if q['sector']==18][0]
P=3.01618564; ph=(z['t']/P)%1; center=.01375; uu=((ph-center+.5)%1)-.5; m=np.abs(uu)<.075; uu2=uu[m]
for d in [0,.001,.01]:
 T=np.interp((center+uu2-d)%1,g,v,period=1.0); print('d',d,'T min',T.min(),'std',T.std(),'mean',T.mean())
T0=np.interp((center+uu2)%1,g,v,period=1.0); T1=np.interp((center+uu2-.01)%1,g,v,period=1.0); print('diff std',np.std(T1-T0),'max',np.max(abs(T1-T0)))
print(g[:5],g[-5:],len(g))
