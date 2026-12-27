import sys,io,contextlib;sys.path.insert(0,'code')
with contextlib.redirect_stdout(io.StringIO()):
    from check_3200b import *
def masses(q,kl,y):
    P,e=np.exp(q[0]),q[1];a1=abs(kl)/499.0048;a3=abs(y[1])*P*86400*np.sqrt(1-e*e)/2/np.pi/1.495978707e8;return a1,a3
b=fit((1,1,1),st,sr);base=(tt.copy(),oc.copy(),oe.copy(),sec.copy(),rt.copy(),rvv.copy(),re.copy());rng=np.random.default_rng(3);out=[];import check_3200b as M
q0=b.x
def run(ix,iy,iz,use=(1,1,1),x0=q0):
    M.tt,M.oc,M.oe,M.sec=[a[ix] for a in base[:4]];M.rt,M.rvv,M.re=[a[iy] for a in base[4:]];M.p=P2(V[iz],f);r=least_squares(lambda q:np.concatenate([r for r,u in zip(model(q,st,sr)[0],use) if u]),x0,bounds=([np.log(600),0,1500,-10,0],[np.log(900),.92,2400,10,np.pi]),x_scale=[.01,.1,20,.2,.2],max_nfev=40);R,kl,y,x=model(r.x,st,sr);a1,a3=masses(r.x,kl,y);s=np.sin(r.x[4]) if use[2] else 1.;Mt=((a1+a3)/s)**3/(np.exp(r.x[0])/365.25)**2;m3=Mt*a1/(a1+a3);return np.exp(r.x[0]),r.x[1],r.x[2],np.degrees(r.x[3])%360,np.degrees(r.x[4]),a1,a3,Mt,m3,Mt-m3
n1,n2,n3=len(base[0]),len(base[4]),len(V);I=np.arange
print('point:',np.round(run(I(n1),I(n2),I(n3)),3))
for lab,use,x0 in (('all three',(1,1,1),q0),('times + speeds, tilt 90',(1,1,0),q0)):
    B=np.array([run(rng.integers(n1,size=n1),rng.integers(n2,size=n2),rng.integers(n3,size=n3),use,x0) for _ in range(160)]);print(lab);
    for j,l in enumerate(('P','e','Tp','w','i','pair orbit AU','third orbit AU','total','third star','pair')):print('   %-15s %.3f (68%%: %.3f to %.3f)'%(l,*np.percentile(B[:,j],[50,16,84])))
k=np.arange(n3);k=k[abs(V[:,0]-1187)>1.5];print('without the visit at 1187:',np.round(run(I(n1),I(n2),k),3))
