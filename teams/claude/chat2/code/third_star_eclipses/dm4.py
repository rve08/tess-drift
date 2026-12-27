import dmsge as d,numpy as np,pickle
from concurrent.futures import ProcessPoolExecutor
z=pickle.load(open('dm3.pkl','rb'));d.SGN=1;i=d.NM.index('P2')
def one(P):
    d.LO['P2']=P-1e-4;d.HI['P2']=P+1e-4;x=dict(zip(z['NM'],z['x']),P2=P);best=None
    # e cos w moves the second kind of line-up so that S54 and S81 stay fitted
    x['ec']=float(np.clip(x['ec']+(5.5*(P-133.64)/P)*np.pi/2,-.29,.29))
    f=d.fit(x,max_nfev=25);x['ec']=float(np.clip(z['x'][d.NM.index('ec')]-(5.5*(P-133.64)/P)*np.pi/2,-.29,.29));g=d.fit(x,max_nfev=25);f=min((f,g),key=lambda q:q.cost);return P,f.cost,f.x
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:
        R=[]
        for r in ex.map(one,[133.2,133.4,133.5,133.56,133.6,133.62,133.63,133.65,133.66,133.68,133.72,133.8]): R.append(r);print(r[0],round(r[1],1),'ec %.4f mC %.3f'%(r[2][d.NM.index('ec')],r[2][2]),flush=True)
    pickle.dump(R,open('dm4.pkl','wb'));print('END')
