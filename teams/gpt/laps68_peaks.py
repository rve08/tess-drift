from laps68_lc import *
rows=list(csv.DictReader(open('laps68_audit.csv')))
def show(i):
    r=rows[i];s=r['source_id'];p,n=map(float,(r['P'],r['N']))
    t,y,a,k=np.load(D/('audit'+s+'.npy')).T
    print(i,r['tic'],np.round([p,n],6))
    for j in np.unique(k):
        x=j==k;u=t[x];v=y[x];z=a[x]
        o=median_filter(v,max(3,int(.027/np.median(np.diff(u)))//2*2+1))
        m=find_peaks(-o,distance=max(3,int(min(.22,p*.37)/np.median(np.diff(u)))))[0]
        if len(m)==0:continue
        w=m[(-o[m]).argsort()[::-1][:5]]
        print(int(j),np.round([mad(v),fold(u,v,p),fold(u,z,p),fold(u,v,p*2)],3),np.round(u[w],4),np.round(-o[w],3))
if __name__=='__main__':
    import sys
    for i in sys.argv[1:]:show(int(i))
