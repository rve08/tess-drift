from v339_data import *
r=nightly()
k,x=fold(r.t,9062.35,240.45)
base=(x<-15)&(x>-110)
y=norm(r,base)
s=np.array([b[0] for b in r.b])
for b in np.unique(r.b):
    i=(r.b==b)&base
    print(b,sum(i),np.round(np.percentile(y[i],[10,50,90]),3))
for j in range(-120,120,4):
    print('%4d'%j,end=' ')
    for a in ('A','z','G','W'):
        i=(s==a)&(x>=j)&(x<j+4)
        print('%3d/%3d'%(np.median(y[i])*100,sum(i)) if i.any() else '     --',end=' ')
    print()
for n in np.unique(k):
    i=(k==n)&(abs(x)<10)&~np.isin(r.b,['BP','RP'])
    print(n,date(9062.35+n*240.45),' '.join('%s%.1f/%d'%(b,t,round(a*100)) for b,t,a in zip(r.b[i],x[i],y[i])))
for n in np.unique(k):
    i=(k==n)&np.isin(s,['A','z','G'])
    print('%3d'%n,end=' ')
    for j in range(-120,120,5):
        h=i&(x>=j)&(x<j+5)
        print('%3d'%round(np.median(y[h])*100) if h.any() else '  .',end='')
    print()
for t,a,b in zip(x[s=='W'],y[s=='W'],r.b[s=='W']):
    if abs(a)>.10:print(b,round(t,1),round(a,2))
