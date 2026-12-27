# TESS on the predicted dates: downloads every sector (max 5 at a time), then looks for the dip where ASAS-SN + Gaia say it should be
import sys,json,os,requests,time,glob,csv,re,concurrent.futures as cf
src=open('/home/claude/rv/et/getlc.py').read().split('for t in sys.argv')[0];exec(src)
pre=sys.argv[1];os.chdir('/home/claude/rv/le');sys.argv=['x','0','all.json'];h=open('hits.py').read().split("if __name__=='__main__'")[0];exec(h)
r,H,M=judge(load(pre));V=json.load(open('tess.json')) if os.path.exists('tess.json') else {}
SID={}
for f in('as_all.log','as_big.log'):
    for l in open(f):
        m=re.match(r"\('(\d+)', (\d+), \d+\)",l)
        if m: SID[m[1]]=m[2]
def tic(g):
    if g in V: return
    for k in range(4):
        try:
            sid=SID.get(g) or json.load(open(f'as/{g}.json'))['rows'][0]['star_id'];j=requests.get(f'https://asassn-v3.ifa.hawaii.edu/v3/stars/{sid}',timeout=60).json();a={x['catalog']:x['name'] for x in j.get('aliases',[])};t=a.get('tic','').replace('TIC ','');break
        except Exception as e: t='';a={};time.sleep(3)
    S={}
    if t:
        for k in range(4):
            try: d=mast('Mast.Caom.Filtered',{'columns':'provenance_name,sequence_number,t_min,t_max,t_exptime,dataURL','filters':[{'paramName':'target_name','values':[t]},{'paramName':'dataproduct_type','values':['timeseries']}]})['data'];break
            except Exception: d=[];time.sleep(3)
        for x in d:
            u=x['dataURL'] or ''
            if 'dvt' in u or not u.endswith('.fits') or x['t_exptime']<100: continue
            s=str(int(x['sequence_number']));p={'SPOC':0,'TESS-SPOC':1,'QLP':2}.get(x['provenance_name'],9)
            if p<9 and (s not in S or p<S[s][0]): S[s]=(p,u,x['provenance_name'].replace('-',''),int(x['t_exptime']),x['t_min'],x['t_max'])
    V[g]=dict(tic=t,alias=a,S=S)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(tic,[o['g'] for o in H]))
json.dump(V,open('tess.json','w'))
J=[]
for o in H:
    v=V[o['g']];P,T=o['best'][1],o['best'][2];os.makedirs(f"lc/{o['g']}",exist_ok=True)
    for s,x in v['S'].items():
        a,b=x[4]+2400000.5-2457000,x[5]+2400000.5-2457000
        if np.isfinite(a) and any(a-1.5<T+n*P<b+1.5 for n in range(int((a-T)/P)-2,int((b-T)/P)+3)): J.append((x[1],f"lc/{o['g']}/s{int(s):04d}_{x[2]}_{x[3]}.fits"))
print(len(J),'sectors with a predicted date',flush=True)
with cf.ThreadPoolExecutor(5) as ex: list(ex.map(lambda a:get(*a),J))
