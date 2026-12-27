import warnings, time, re, sys
import pandas as pd
warnings.filterwarnings('ignore')
from astroquery.mast import Observations
from pathlib import Path
out=Path('teams/deepseek2/cache/who_is_right'); out.mkdir(parents=True,exist_ok=True)
tics=['229910746','243337122','356014478','230012179','259168350']
metas=[];prods=[]
for t in tics:
    r=None
    for attempt in range(3):
        try:
            r=Observations.query_criteria(obs_collection='TESS', target_name=t).to_pandas(); break
        except Exception as e:
            print(t,'query err',repr(e)[:120],flush=True); time.sleep(4)
    if r is None or len(r)==0: print(t,'NO OBS',flush=True); continue
    r['tic']=t
    metas.append(r)
    print(t,len(r),r['provenance_name'].value_counts().to_dict(),flush=True)
    # product list in chunks of 20 observations
    for i in range(0,len(r),20):
        chunk=r.iloc[i:i+20]
        for attempt in range(3):
            try:
                p=Observations.get_product_list(chunk).to_pandas()
                p['tic']=t
                prods.append(p); break
            except Exception as e:
                print(t,'prod err',i,repr(e)[:120],flush=True); time.sleep(4)
        print(t,'products so far',sum(len(x) for x in prods),flush=True)
m=pd.concat(metas,ignore_index=True) if metas else pd.DataFrame()
m.to_csv(out/'tess_meta_all.csv',index=False)
p=pd.concat(prods,ignore_index=True) if prods else pd.DataFrame()
p.to_csv(out/'tess_products_all.csv',index=False)
lc=p[p['productSubGroupDescription'].astype(str).str.upper()=='LC'].copy()
lc=lc.drop_duplicates('productFilename')
# sector parse
def sec(oid):
    mm=re.search(r'-s(\d{4})-',str(oid))
    return int(mm.group(1)) if mm else -1
lc['sector']=lc['obs_id'].apply(sec)
lc.to_csv(out/'tess_lc_manifest.csv',index=False)
print('LC products',len(lc),'by tic',lc.groupby('tic').size().to_dict(),flush=True)
print(lc.groupby('tic')['sector'].apply(lambda x: sorted(set(x))).to_string(),flush=True)
print('total MB',round(lc['size'].sum()/1e6,1),flush=True)
