import sys,pickle,glob;sys.path.insert(0,'code')
import numpy as np
d=np.pi/180
def imut(i1,i2,dO):return np.degrees(np.arccos(np.clip(np.cos(i1*d)*np.cos(i2*d)+np.sin(i1*d)*np.sin(i2*d)*np.cos(dO*d),-1,1)))
if __name__=='__main__':
    for t,i0 in ((260502102,87.8685),(141685465,88.9726),(373915220,89.0977)):
        L=[]
        for f in glob.glob(f'out/tb2_{t}_*.pkl'):L+=pickle.load(open(f,'rb'))[0]
        if not L:continue
        L.sort(key=lambda b:b[0]);print(t,len(L),'starts')
        for c,x,inn in L[:14]:print('  chi2 %7.1f  m %.2f %.2f %.2f  h %.3f k %.3f  Po %6.0f eo %.2f wo %4.0f  io %5.1f dOm %6.1f  mutual tilt %5.1f'%(c,x[0],x[1],x[2],x[3],inn[1],np.exp(x[5]),np.hypot(x[6],x[7]),np.degrees(np.arctan2(x[6],x[7]))%360,x[9],(x[10]+180)%360-180,imut(i0+x[4],x[9],x[10])))
