import numpy as np,ctypes as C
L=C.CDLL('./bls.so');d=C.POINTER(C.c_double);P=lambda a:a.ctypes.data_as(d)
z=np.load('s557.npz');t,y=z['t'],z['y']-np.median(z['y']);s=1.48*np.median(abs(y));t=np.ascontiguousarray(t-2036.);y=np.ascontiguousarray(y/s)
df=.12/np.ptp(t)*.12;f0,f1=1/20.,1/1.;nf=int((f1-f0)/df);o=np.zeros(nf);ph=np.zeros(nf);print('frequencies',nf)
L.bls.argtypes=[C.c_int,d,d,C.c_int,C.c_double,C.c_double,C.c_int,C.c_int,C.c_int,d,d]
L.bls(len(t),P(t),P(y),nf,f0,df,150,1,4,P(o),P(ph));fr=f0+df*np.arange(nf);seen=[]
for i in np.argsort(-o):
    if all(abs(fr[i]/q-1)>.002 for q in seen): seen.append(fr[i]);print('P %.5f d strength %.1f T0 %.4f'%(1/fr[i],o[i],2036+ph[i]/fr[i]))
    if len(seen)>9: break
print('median strength %.1f'%np.median(o))
