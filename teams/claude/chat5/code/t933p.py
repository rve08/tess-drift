# where is the light lost in each kind of eclipse? depth map per pixel, Gaussian centre
import sys;sys.path.insert(0,'code')
import numpy as np,pickle
from pix import centre
O=pickle.load(open('out/t933c.pkl','rb'));R=pickle.load(open('out/t933t.pkl','rb'));ra,de=86.750396,-20.90357
for s,(T,f,P,xy,tr,w,bg) in O.items():
    X=[]
    for n in('A main','B main'):
        q=R[n][0];hw=R[n][1];M=np.zeros(P.shape[1:]);N=0;V=np.zeros(P.shape[1:])
        for c in q[q[:,0]==s,2]:
            i=abs(T-c)<hw*.55;o=(abs(T-c)>hw*1.25)&(abs(T-c)<hw*4)
            if i.sum()<2 or o.sum()<6:continue
            x=T-c;pf=np.polyfit(x[o],P[o].reshape(o.sum(),-1),1);b=(pf[1]+0*pf[0]).reshape(P.shape[1:]);M+=(b-P[i].mean(0));V+=P[o].var(0)*(1/i.sum()+1/o.sum());N+=1
        b,e=centre(M,np.sqrt(V)+1e-6);a,d=w.all_pix2world(b[1],b[2],0);X.append(((float(a)-ra)*np.cos(np.radians(de))*3600,(float(d)-de)*3600,e[1]*21,e[2]*21,N))
    print('s%d'%s,'A: E %+.1f N %+.1f (+-%.1f %.1f, %d dips)'%X[0],'| B: E %+.1f N %+.1f (+-%.1f %.1f, %d dips)'%X[1],'| B minus A %+.1f %+.1f'%(X[1][0]-X[0][0],X[1][1]-X[0][1]))
