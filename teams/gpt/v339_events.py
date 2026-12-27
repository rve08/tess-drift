from v339_time import *
p=timing(r,k,x,s,opt,y,L)
epoch=T+p[0]; period=P+p[1]
phase=r.t-epoch-k*period
with open('v339_night.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow('JDminus2450000,band,camera,n,mag,cycle,day,global_loss,adjusted_loss,optical_fit'.split(','))
    for i,a in enumerate(r): w.writerow([round(a.t,6),a.b,a.c,a.n,round(a.m,5),k[i],round(phase[i],4),round(y[i],5),round(L[i],5),int(opt[i])])
def agg(i,n):
    t=r.t[i]; v=L[i]; d=np.floor(t+.5)
    return np.array(sorted((np.median(t[d==j])-epoch-period*n,np.median(v[d==j])) for j in np.unique(d))).reshape(-1,2).T
def num(x):return round(float(x),2) if np.isfinite(x) else ''
def measure(n,kind,left,right,threshold,margin):
    tc=epoch+n*period
    i=opt&(k==n)
    z,v=agg(i,n)
    m=(z>=left)&(z<right)
    out=[n,kind,date(tc+(left+right)/2)[:10],sum(m)]
    if not m.any():return out+['gap']+['']*10
    good=np.flatnonzero(m)
    h=good[np.argmax(v[good])]
    out+=['weak/edge' if v[h]<threshold else 'sampled',date(tc+z[h])[:10],num(tc+z[h]),num(v[h]*100)]
    if v[h]<threshold:return out+['']*7
    # Contiguous observed run over half sampled maximum. No interpolation through missing edge.
    l=u=h
    while l>0 and z[l-1]>=left-margin and v[l-1]>=v[h]/2 and z[l]-z[l-1]<=margin:l-=1
    while u+1<len(z) and z[u+1]<right+margin and v[u+1]>=v[h]/2 and z[u+1]-z[u]<=margin:u+=1
    a=z[l]; b=z[u]; d=z[l-1] if l and z[l]-z[l-1]<=margin and v[l-1]<v[h]/2 else np.nan
    e=z[u+1] if u+1<len(z) and z[u+1]-z[u]<=margin and v[u+1]<v[h]/2 else np.nan
    return out+[num(b-a),num(e-d),num((a+b)/2+tc) if np.isfinite(e-d) else '',*[num(tc+j) for j in [d,a,b,e]]]
if __name__=='__main__':
    with open('v339_events.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow('cycle,component,window_mid_date,n_nights,status,deepest_date,deepest_JDminus2450000,peak_loss_pct,span_above_half_d,outer_bound_d,inner_mid_JDminus2450000,preceding_below,first_above,last_above,following_below'.split(','))
        for n in range(-9,10):
            print('%3d'%n,end=' ')
            for a in [('sharp',-5,5,.15,6),('middle',22,55,.07,10),('broad',60,106,.07,12)]:
                row=measure(n,*a);w.writerow(row)
                print('%2d %10s %5s %5s-%5s'%(row[3],row[5],row[7],row[8],row[9]),end=' | ')
            print()
    for b in ['A','z','G','W','all','early','late','even','odd']:
        i=opt if b!='W' else s=='W'
        if len(b)==1:i=i&(s==b)
        elif b!='all':i=i&{'early':k<0,'late':k>=0,'odd':k%2==1,'even':k%2==0}[b]
        print(b)
        for a,h in [(-110,-15),(-2.2,2.2),(15,25),(38,51),(54,61),(50,105),(72,91),(114,120)]:
            j=i&(phase>=a)&(phase<h)
            if not j.any():continue
            u=np.array([np.median(L[j&(k==n)]) for n in np.unique(k[j])])
            print(a,h,'rows',sum(j),'med global/local',np.round([np.median(y[j]),np.median(L[j])],3),'cycles',len(u),'med',round(np.median(u),3),'>.05',sum(u>.05))
    for n in range(-9,10):
        z,v=agg(opt&(k==n),n)
        print('%3d'%n,end=' ')
        for a,h in [(15,25),(38,51),(54,61),(72,91)]:
            j=(z>=a)&(z<h)
            print('%3d/%2d'%(np.median(v[j])*100,sum(j)) if j.any() else '     -',end=' ')
        print()
    for j in range(2,7):
        a=opt&(abs((phase+period/(2*j))%(period/j)-period/(2*j))<2.5)&(abs(phase)>10)
        print('P/',j,sum(a),np.median(L[a]),sum(L[a]>.25))
    for b in ('zg','zr','G','BP','RP','W1','W2'):
        for a,h in [(-2.5,2.5),(38,51),(72,91)]:
            i=(r.b==b)&(phase>=a)&(phase<h)
            if i.any():print(b,a,sum(i),np.round(np.percentile(y[i],[10,50,90]),3))
    for b,c in [('zg','zr'),('BP','RP'),('W1','W2')]:
        u=[]
        for i in np.flatnonzero(r.b==b):
            j=np.flatnonzero((r.b==c)&(abs(r.t-r.t[i])<.15))
            if len(j):u.append([phase[i],r.m[i]-r.m[j[0]]])
        z,v=np.array(u).T
        v-=np.median(v[(z<-15)&(z>-110)])
        for a,h in [(-110,-15),(-2.5,2.5),(38,51),(72,91)]:
            j=(z>=a)&(z<h)
            if j.any():print('color',b,c,a,sum(j),np.round(np.percentile(v[j],[16,50,84]),4))
