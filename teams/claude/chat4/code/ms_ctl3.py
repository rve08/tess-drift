# Rule test for the third star: gain on top of A+B, real outer shape against 200 shuffles over the visits; odd and even halves; both signs.
import sys; from joint3 import *; from multiprocessing import Pool
BEST={'268404844':((7969,5182,5854),[74.2,18.5,-25,21.7,-20,32,126.2,19.7]),'427240420':((3187,3020,3020),[42.6,21.9,-7.9,24.1,-8.6,12.6,110.8,1]),'164557531':((6587,4868,4464),[79.4,19.4,-39.3,20.9,-35.3,0,136.1,37]),'141685465':((5854,4108,3187),[50.2,.6,.2,15,.2,0,73.8,3.4]),'164784457':((6587,4912,4464),[99.7,54.8,9.5,26,-10,60,160.7,1])}
def init(tic,orb):
    global S,E,T,b0,base,g,vsC; T,q=BEST[tic]; S=Gen(tic,orbit=orb); E=Fit(S); q=np.array(q,float); S.white(q[2]-q[0]*S.sn+S.Kab*S.out); E.set(); h=opt(lambda p:E.chi(stars(S,p,(T[0],T[1]),2)),[q[0],q[1],q[2],q[6],q[7]],[2,2,2,5,5],900); base=stars(S,h[1],T[:2],2); b0=h[0]; g=h[1][2]; vsC=max(1,min(q[5],35)); return h
def gain(out,KG=range(4,61,4)):
    best=(0,0,0,0)
    for vs in sorted({0,vsC}):
        for K in KG:
            for d in range(-15,16,5):
                x,l,_=E.chi(base+[(T[2],vs,g+d-K*out)],True)
                if l[-1]>0 and b0-x>best[0]: best=(b0-x,K,d,l[-1])
    return best
def f(i): return gain(S.out[np.random.default_rng(i).permutation(len(S.out))])[0]
if __name__=='__main__':
    for tic in sys.argv[2:]:
        h=init(tic,sys.argv[1]); r=gain(S.out); m=gain(S.out,range(-60,0,4))
        with Pool(2,initializer=init,initargs=(tic,sys.argv[1])) as p: z=np.array(p.map(f,range(200),chunksize=10))
        q=np.r_[h[1][:3],r[1],g+r[2],vsC,h[1][3:]]; j=opt(lambda p:E.chi(mod(S,p,T)),q,[1,1,1,3,3,3,4,4],1500); x,l,s=E.chi(mod(S,j[1],T),True)
        print('==',sys.argv[1],tic,T,'gain of C %.1f at K %d, offset %d, light %.3f | wrong sign %.1f | 200 shuffles: median %.1f, 95%% %.1f, max %.1f, as good %d | free fit gain %.1f K_C %.1f v_C-g %.1f vsC %.1f light %.3f+-%.3f K1 %.1f K2 %.1f'%(*r,m[0],np.median(z),np.quantile(z,.95),z.max(),(z>=r[0]).sum(),b0-x,j[1][3],j[1][4]-j[1][2],j[1][5],l[1]/l.sum(),s[1]/l.sum(),j[1][0],j[1][6]),flush=True)
        i=np.arange(len(S.d.t))
        for nm,mk in (('even',i%2==0),('odd',i%2==1)):
            E.set(mk); k=opt(lambda p:E.chi(mod(S,np.r_[j[1][:3],p,j[1][5:]],T)),j[1][3:5],[5,4]); x,l,s=E.chi(mod(S,np.r_[j[1][:3],k[1],j[1][5:]],T),True); print('     %s visits: K_C %.1f v_C %.1f light %.3f+-%.3f'%(nm,*k[1],l[1]/l.sum(),s[1]/l.sum()),flush=True)
