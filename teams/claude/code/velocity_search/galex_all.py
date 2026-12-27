# far-ultraviolet brightness (GALEX, MAST) of all eclipsing pairs of Gaia DR4 down to G 15; one request at a time
import json,urllib.request,urllib.parse,pandas as pd,numpy as np,time,sys,os
W='/home/claude/tess-drift/bulk/'
def post(q,to=300):
    d=('request='+urllib.parse.quote(json.dumps(q))).encode()
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',data=d,headers={'Content-Type':'application/x-www-form-urlencoded'}),timeout=to).read())
        except Exception as e: err=repr(e); time.sleep(4)
    return {'err':err}
def match(t,rad=0.0010):
    q={'service':'Mast.Galex.Crossmatch','format':'json','data':{'fields':[{'name':'sid','type':'string'},{'name':'ra','type':'float'},{'name':'dec','type':'float'}],'data':[{'sid':str(a),'ra':float(b),'dec':float(c)} for a,b,c in t]},'params':{'raColumn':'ra','decColumn':'dec','radius':rad},'timeout':280}
    return post(q)
if __name__=='__main__':
    src,out,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); t=pd.read_csv(W+src,usecols=['source_id','ra_deg','dec_deg']).drop_duplicates('source_id'); t=[(int(q.source_id),q.ra_deg,q.dec_deg) for q in t.itertuples()]; acc=[]; t0=time.time()
    for i in range(0,len(t),N):
        x=match(t[i:i+N])
        if 'err' in x or x.get('status')=='ERROR': print(i,str(x)[:200],flush=True); continue
        d=pd.DataFrame(x['data']); acc.append(d); print(i,len(d),'%.0f s'%(time.time()-t0),flush=True); pd.concat(acc).to_csv(W+out,index=False)
