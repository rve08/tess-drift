import dmsge as d,numpy as np,pickle
z=pickle.load(open('dm3.pkl','rb'));d.SGN=1;x=dict(zip(z['NM'],z['x']))
for i2,i1 in((89.5,89.36),(90.5,89.36),(89.5,89.9)):
    f=d.fit(dict(x,i2=i2,i1=i1,dO=-x['dO']),max_nfev=40);q=dict(zip(d.NM,f.x));print(i2,'cost',round(f.cost,1),'i1 %.2f i2 %.2f dO %.2f mC %.3f RC %.3f'%(q['i1'],q['i2'],q['dO'],q['mC'],q['RC']),flush=True)
