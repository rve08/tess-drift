from des_eval import *
from scipy.ndimage import median_filter
def event_times(r):
    s=r['source_id'];m=data[s]
    q=[(k,tag,Path(old.get(name,Path('cache/length/lc')/name))) for _,k,tag,name in m['items']]
    if not q:q=[(int(f.stem.split('_')[1]),'cut',f) for f in D.glob(s+'_*.zip')]
    f=D/(s+'_slow.csv');events=[]
    if not f.exists():
        for k,tag,file in q:
            try:
                if tag=='cut':t,y=readzip(r,file)
                else:_,_,t,y,c=next(curves(file,k,tag,True))
                if not len(t):continue
                c=np.median(np.diff(t))
                b=np.floor((t-t.min())/.025).astype(int)
                n=np.bincount(b)
                ok=n>0
                t,y=[np.bincount(b,weights=v)[ok]/n[ok] for v in [t,y]]
                loss=median_filter(y,91,mode='nearest')-y
                mask=loss>max(.008,6*mad(loss))
                idx=np.where(mask)[0]
                for h in np.split(idx,np.where(np.diff(t[idx])>.15)[0]+1):
                    if len(h)<3:continue
                    mid=np.average(t[h],weights=loss[h])
                    events.append(dict(sec=k,btjd=mid,depth=max(loss[h]),span=np.ptp(t[h])))
            except Exception as e:fail(s,'events '+str(k),e)
        if events:write(f,events)
    else:events=list(csv.DictReader(open(f)))
    return events
def check(r,events):
    s=r['source_id'];t=np.array([num(v,'btjd') for v in events])
    p,e,tp,w,K=orbit(r)
    print(data[s]['tic'],p,'events',[(round(num(q,'btjd'),3),round(num(q,'depth'),3)) for q in events][:15])
    phot=getphot(s)
    if phot:
        ta,y,sn=phot;dip=y-np.median(y);tg=ta[dip>max(.015,5*mad(dip))]
        print('Gaia',tg.round(3)[:16])
    else:tg=[]
    for u in [np.pi/2,1.5*np.pi]:
        E=2*np.arctan2(np.sqrt(1-e)*np.sin((u-w)/2),np.sqrt(1+e)*np.cos((u-w)/2))
        ep=tp+p*(E-e*np.sin(E))/TAU
        print('line',u,'tess',((t-ep+p/2)%p-p/2).round(2)[:10],'gaia',((np.array(tg)-ep+p/2)%p-p/2).round(2)[:12])
    alltimes=np.sort(np.r_[t,tg]); pairs=[]
    for a in alltimes:
        for b in alltimes:
            n=round((b-a)/p)
            if n>0 and abs((b-a)/n-p)<max(3*num(r,'period_error'),.5/n):
                pairs.append(round((b-a)/n,4))
    print('periods',pairs[:14])
if __name__=='__main__':
    a=json.loads((D/'tess.json').read_text())
    for r in short:
        if not a[r['source_id']].get('sectors') or data[r['source_id']]['tic'] in ['50794269','332775189']:
            check(r,event_times(r))
