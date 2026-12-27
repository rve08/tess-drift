import sys,time; sys.path.insert(0,'/home/claude/work/j3')
from split import *
import zipfile,io
csv.field_size_limit(10**9)
def scanang(src,tic,t):
    z=zipfile.ZipFile('/home/claude/work/j3/r_EPOCH_ASTROMETRY.bin'); A={}
    for r in csv.DictReader(io.TextIOWrapper(z.open(f'EPOCH_ASTROMETRY_Gaia_DR4_{src}.csv'))):
        a=[float(x) for x in r['scan_pos_angle'].strip('()').split(',') if x.strip() not in('','NaN','null')]; A[r['transit_id']]=np.mean(a) if a else np.nan
    T={float(r['t_btjd_tdb']):r['transit_id'] for r in csv.DictReader(open(U+'teams/claude/rvs_all.csv')) if r['tic']==tic}
    return np.array([A.get(T[min(T,key=lambda q:abs(q-x))],np.nan) for x in t])
CFG={'32000625':dict(src='4642053159495176576',P=750.408,e=.49944,Tp=1955.323,w=np.radians(7.2966),A=435.07,Kab=14.590,KC=18.776,T0=3936.3741865,Pin=.7017656994,c0=-14.52,c1=98.563,tm=2600.,PA=105.3,rho=.334),
     '396486931':dict(src='572053398603065728',P=583.69,e=.509,Tp=3218.07,w=np.radians(91.22),A=283.45,Kab=12.31,KC=25.,T0=2882.5481815,Pin=1.0237597902,c0=0.,c1=0.,tm=2700.,PA=134.6,rho=.2154)}
class Star:
    def __init__(s,tic,keep=None):
        s.d=Data(tic,keep); c=s.c=CFG[tic]; t=s.d.t; s.out,L=outer(t,c['P'],c['e'],c['Tp'],c['w']); oc=c['c0']+c['c1']*(t-c['tm'])/1000+c['A']*L
        s.ph=((t-oc/86400-c['T0'])/c['Pin'])%1; s.sn=np.sin(2*np.pi*s.ph); s.th=scanang(c['src'],tic,t); s.cs=np.cos(np.radians(s.th-c['PA'])); s.nan=np.isnan(s.cs); s.cs=np.where(s.nan,0,s.cs)
    def vC(s,K): return -K*s.out
    def vA(s,K1,Kab=None): return (s.c['Kab'] if Kab is None else Kab)*s.out-K1*s.sn
    def vB(s,K2,Kab=None): return (s.c['Kab'] if Kab is None else Kab)*s.out+K2*s.sn
    def vD(s,kap,v0=0.): return v0+kap*s.c['rho']*s.cs
if __name__=='__main__':
    S=Star('32000625'); d=S.d; print('visits',len(d.t),'in-eclipse visits (phase within .06 of 0 or .5):',[(round(a,1),round(p,3)) for a,p in zip(d.t,S.ph) if min(p,1-p)<.07 or abs(p-.5)<.07])
    ndat=2*(SMAX-SMIN)*len(d.t); print('data points (real)',ndat,'chi2 of flat line %.0f'%d.y2)
    print('--- one star only: speed amplitude of the star against the timing orbit (positive = opposite to the pair)')
    for K in (-15,-10,0,10,15,17.5,18.8,20,22.5,25,30): print('  K_C %6.1f  chi2 %.1f'%(K,d.chi(np.array([S.vC(K)]))))
    x0=d.chi(np.array([S.vC(18.8)]))
    print('--- add the neighbour at a constant speed plus scan shift'); 
    for kap in (-250,-200,-175,-145,-120,-80,-40,0,40,80,120,145,175,200,250): print('  kappa %5d  chi2 drop %.1f'%(kap,x0-d.chi(np.array([S.vC(18.8),S.vD(kap)]))))
