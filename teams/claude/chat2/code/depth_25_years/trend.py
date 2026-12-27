"""slope of depth and of length in both eclipses. depth: official sectors only. length: all sectors"""
import json,numpy as np,sys
D='/home/claude/rv/dep/';S={q['key']:q for q in json.load(open(D+'stars.json'))};A={}
for f in('stf.json',): A.update(json.load(open(D+f)))
def sl(yr,y,e):
    if len(y)<2 or np.ptp(yr)<.8: return None
    W=1/e**2;m=np.sum(W*yr)/W.sum();x=yr-m;b=np.sum(W*x*y)/np.sum(W*x*x);rr=y-np.sum(W*y)/W.sum()-b*x;c=max(1,np.sqrt(np.sum(W*rr**2)/max(1,len(y)-2))) if len(y)>2 else 1.;s=c/np.sqrt(np.sum(W*x*x));sp=float(np.ptp(yr));return [float(100*b*sp),float(100*s*sp),sp,len(y),float(100*np.ptp(y))]
def rows(o,e,src,fe=.004,fl=.004):
    r=[(q['yr'],np.log(q[e]['s']),max(q[e]['es']/q[e]['s'],fe),q[e]['lw'],max(q[e]['elw'],fl*(1 if q['te']<700 else 2)),q['sector'],q['src']) for q in o['rows'] if q['src'] in src and q.get(e) and .15<q[e]['s']<6 and q[e]['es']<.08*max(1,q[e]['s']) and q[e]['elw']<.1 and abs(q[e]['lw'])<.5];return r
T={}
for k,o in A.items():
    z=dict(key=k,part=S[k]['part'],P=o['P'],dep=o['dep'],half=o['half_h'],lap3=S[k].get('lap3'),mag=S[k].get('G',S[k].get('V')),crowd=min([q['crowd'] for q in o['rows'] if q['src']=='S'] or [None]))
    for i in(1,2):
        r=rows(o,f'e{i}','S')
        z[f'd{i}']=sl(*[np.array([v[j] for v in r]) for j in(0,1,2)]) if len(r)>1 else None
        r=rows(o,f'e{i}','SQ');z[f'l{i}']=sl(*[np.array([v[j] for v in r]) for j in(0,3,4)]) if len(r)>1 else None
    T[k]=z
json.dump(T,open(D+'trends.json','w'))
if __name__=='__main__':
    print(len(T),'pairs measured; by part',{p:sum(z['part']==p for z in T.values()) for p in 'ABK'})
    L=[z for z in T.values() if z['l1'] and z['l2']];a=np.array([[z['l1'][0],z['l2'][0]] for z in L]);print('length change, both eclipses,',len(L),'pairs; 16/50/84%',np.round(np.percentile(a,[16,50,84],axis=0),2).tolist(),'| 2.5/97.5%',np.round(np.percentile(a,[2.5,97.5],axis=0),1).tolist())
    zz=lambda v:v[0]/v[1]
    C=[(min(abs(zz(z['l1'])),abs(zz(z['l2']))),z) for z in L if z['l1'][0]*z['l2'][0]>0 and min(abs(z['l1'][0]),abs(z['l2'][0]))>1.2 and min(abs(zz(z['l1'])),abs(zz(z['l2'])))>2.5]
    print(len(C),'pairs whose BOTH eclipses change length the same way')
    for s,z in sorted(C,key=lambda v:-v[0]):
        f=lambda v:'%.1f+-%.1f(%.1fy n%d)'%tuple(v[:4]) if v else '-'
        print(z['key'],z['part'],'P %.3f lap3 %s mag %.1f dep %.3f %.3f half %.1f %.1f c %s | depth'%(z['P'],z['lap3'] and round(z['lap3']),z['mag'],*z['dep'],*z['half'],z['crowd']),f(z['d1']),f(z['d2']),'| length',f(z['l1']),f(z['l2']))
