import json,re,numpy as np
def load():
    R=[]
    for l in open('/home/claude/rv/dep/ACVS.1.1'):
        if l[0]=='#': continue
        w=l.split();i=w[0]
        try: ra=(int(i[:2])+int(i[2:4])/60+int(i[4:6])/3600)*15;sg=-1 if i[6]=='-' else 1;de=sg*(int(i[7:9])+float(i[9:])/60);R.append(dict(id=i,ra=ra,dec=de,P=float(w[1]),t0=float(w[2]),V=float(w[3]),amp=float(w[4]),type=w[5],name=w[6]))
        except Exception as e: pass
    return R
if __name__=='__main__':
    R=load();E={x['source_id']:x for x in json.load(open('/home/claude/rv/nh/eb_all.json'))};S={x['source_id']:x for x in json.load(open('/home/claude/rv/nh/src_all.json'))}
    k=[r for r in R if ('ED' in r['type'] or 'ESD' in r['type']) and .8<=r['P']<=20 and 7.<r['V']<12.3];print('all',len(R),'ED/ESD .8-20 d',len(k))
    g=[(s,float(S[s]['ra']),float(S[s]['dec'])) for s in S if s in E];a=np.array([(x[1],x[2]) for x in g]);v=lambda r,d:np.c_[np.cos(np.radians(d))*np.cos(np.radians(r)),np.cos(np.radians(d))*np.sin(np.radians(r)),np.sin(np.radians(d))]
    from scipy.spatial import cKDTree
    T=cKDTree(v(a[:,0],a[:,1]));d,j=T.query(v(np.array([r['ra'] for r in k]),np.array([r['dec'] for r in k])));d=np.degrees(d)*3600
    print('nearest Gaia pair, arcsec',np.percentile(d,[10,25,50,75,80,85,90,95]).round(1))
    for lim in(30,45,60,90): print(lim,np.sum(d<lim))
    no=[r for r,x in zip(k,d) if x>60];from collections import Counter;print('not a Gaia pair',len(no),Counter(r['type'] for r in no).most_common(12));pure=[r for r in no if r['type'] in('ED','ESD','ESD/ED','ED/ESD')];print('pure',len(pure),'amp>.15',sum(r['amp']>.15 for r in pure))
    json.dump(no,open('/home/claude/rv/dep/acvs_no.json','w'))
