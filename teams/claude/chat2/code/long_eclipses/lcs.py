import csv,json,time
src=open('/home/claude/rv/et/getlc.py').read().split('for t in sys.argv')[0];exec(src)
T=json.load(open('tic.json'));R=[r for r in csv.DictReader(open('list.csv')) if r['gaia_dr4'] in T];J=json.load(open('jobs.json')) if os.path.exists('jobs.json') else {}
def lst(r):
    t=str(T[r['gaia_dr4']][0][0])
    if t in J: return
    for k in range(4):
        try: d=mast('Mast.Caom.Filtered',{'columns':'provenance_name,sequence_number,t_exptime,dataURL','filters':[{'paramName':'target_name','values':[t]},{'paramName':'dataproduct_type','values':['timeseries']}]})['data'];break
        except Exception: d=None;time.sleep(3)
    if d is None: return
    S={}
    for x in d:
        u=x['dataURL'] or ''
        if 'dvt' in u or not u.endswith('.fits') or x['t_exptime']<100: continue
        s=str(int(x['sequence_number']));p={'SPOC':0,'TESS-SPOC':1,'QLP':2}.get(x['provenance_name'],9)
        if p<9 and (s not in S or p<S[s][0]): S[s]=(p,u,x['provenance_name'].replace('-',''),int(x['t_exptime']))
    J[t]=S
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lst,R))
json.dump(J,open('jobs.json','w'));print(len(J),'stars',sum(len(v) for v in J.values()),'sector files',flush=True)
A=[]
for t,S in J.items():
    os.makedirs(f'lc/{t}',exist_ok=True);K=sorted(S,key=int)
    if len(K)>14:   # many sectors: keep a spread over the years (first, last and every n-th)
        st=len(K)/14;K=[K[int(i*st)] for i in range(14)]+[K[-1]]
    A+=[(S[s][1],f"lc/{t}/s{int(s):04d}_{S[s][2]}_{S[s][3]}.fits") for s in dict.fromkeys(K)]
print(len(A),'to get',flush=True);t0=time.time()
with cf.ThreadPoolExecutor(5) as ex:
    for i,x in enumerate(ex.map(lambda a:get(*a),A)):
        if i%100==0: print(i,round(time.time()-t0),flush=True)
print('DONE',flush=True)
