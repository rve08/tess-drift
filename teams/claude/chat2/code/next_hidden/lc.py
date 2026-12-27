"""TIC numbers and TESS light for the stars that pass test 1 (skips what is there)"""
import json,sys,os
src=open('/home/claude/rv/sl/tess/getlc.py').read().split('for t in sys.argv')[0];exec(src)
N='/home/claude/rv/nh/';M={c['gaia_dr4']:c for c in json.load(open(N+'list.json'))};R=json.load(open(N+'first.json'));F=N+'tic.json';T=json.load(open(F)) if os.path.exists(F) else {}
for s,r in R.items():
    if s in T or not(r.get('p',1)<=.005 and r['swing']>=1.5*r['rms']): continue
    c=M[s]
    try:
        d=mast('Mast.Catalogs.Tic.Cone',{'ra':float(c['ra']),'dec':float(c['dec']),'radius':.003})['data'];d=[x for x in d if x.get('GAIAmag') and abs(x['GAIAmag']-c['G'])<.7]
        if not d: print(s,'no TIC');T[s]=None;continue
        x=min(d,key=lambda x:x['dstArcSec']);T[s]=dict(tic=str(x['ID']),sep=x['dstArcSec'],teff=x.get('Teff'),lum=x.get('lum'))
        json.dump(T,open(F,'w'))
    except Exception as e: print(s,repr(e)[:100]);continue
json.dump(T,open(F,'w'))
for s,x in T.items():
    if not x or os.path.exists('lc/'+x['tic']+'/ok'): continue
    try: d=mast('Mast.Caom.Filtered',{'columns':'obs_id,provenance_name,sequence_number,t_exptime,dataURL','filters':[{'paramName':'target_name','values':[x['tic']]},{'paramName':'dataproduct_type','values':['timeseries']}]})['data']
    except Exception as e: print(s,repr(e)[:80]);continue
    S={}
    for y in d:
        u=y['dataURL'] or ''
        if 'dvt' in u or not u.endswith('.fits') or y['t_exptime']<100: continue
        k=int(y['sequence_number']);pr={'SPOC':0,'TESS-SPOC':1,'QLP':2}.get(y['provenance_name'],9)
        if pr<9 and k<200 and (k not in S or pr<S[k][0]): S[k]=(pr,u,y['provenance_name'])
    os.makedirs('lc/'+x['tic'],exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex: r=list(ex.map(lambda k:get(S[k][1],f"lc/{x['tic']}/s{k:04d}_{S[k][2]}.fits"),sorted(S)))
    open('lc/'+x['tic']+'/ok','w').write('1');print(s,x['tic'],sorted(S),sum(q is not None for q in r),flush=True)
