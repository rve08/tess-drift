import sys,os,pickle,json,numpy as np;sys.path.insert(0,'/home/claude/work/gd');os.chdir('/home/claude/work/gd')
import po;po.I=json.load(open('ids14.json'))
from po import *
s=S('219373406',None,'A');s.scale();print('n',len(s.T),len(s.V),len(s.W),'inner K',s.K,'v jit',s.jv,'p jit',s.jp,'gains t %.0f v %.0f p %.0f'%(s.tgain,s.vgain,s.pgain),'sep',s.sep)
b=s.fit('tvp',np.geomspace(730,36525,60));print('excess',2*b.cost-sum(s.sep.values()),{k:round(v,2) for k,v in s.phys(b.x).items()})
G=[]
for P in np.geomspace(3,60,24)*YR:
    z=s.fit('tvp',[P],ntop=4,lock=True);z2=s.fit('t',[P],ntop=4,lock=True);G.append((P/YR,2*z.cost,2*z2.cost,s.phys(z.x)))
m0=min(g[1] for g in G);print([(round(g[0],1),round(g[1]-m0,1),round(g[2],1),round(g[3]['e'],2),round(g[3]['m3'],2),round(g[3]['size'],2)) for g in G])
