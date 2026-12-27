import requests, time, pandas as pd, os
TEAM=os.path.dirname(os.path.abspath(__file__))
ids=pd.read_csv(os.path.join(TEAM,'gaia_sweep_candidates.csv')).source_id.astype(int).tolist()
T='https://gea.esac.esa.int/tap-server/tap/sync'
def q(sql):
    for k in range(5):
        try:
            r=requests.post(T,data={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql},timeout=120)
            if r.status_code==200 and not r.text.lstrip().startswith('<'): return r.text
        except Exception: pass
        time.sleep(3+k*3)
    return ''
idstr=','.join(map(str,ids))
eb=q("SELECT * FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN (%s)"%idstr)
open(os.path.join(TEAM,'gaia_sweep_cand_eb_all.csv'),'w',encoding='utf-8').write(eb)
print('EB rows',len(eb.splitlines())-1)
cls=q("SELECT * FROM gaiadr4.vari_classifier_result WHERE source_id IN (%s)"%idstr)
open(os.path.join(TEAM,'gaia_sweep_cand_class_all.csv'),'w',encoding='utf-8').write(cls)
print('class rows',len(cls.splitlines())-1)
if len(eb.splitlines())>1:
    d=pd.read_csv(os.path.join(TEAM,'gaia_sweep_cand_eb_all.csv'))
    print(d[['source_id','frequency','derived_primary_ecl_duration','derived_primary_ecl_depth','derived_primary_ecl_phase','derived_secondary_ecl_depth','sample_classification','classification_score']].to_string(index=False))
