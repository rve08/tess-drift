import pathlib, time
import pandas as pd, requests
TEAM=pathlib.Path('teams/deepseek2')
OUT=TEAM/'cache'/'triple_eclipses_gaia'
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
IDS=[270031882460719360,4515264384911734016,5329503318496519680,5786621090154074240,5772491919057111424,2073575717651114752,2228101077501418240,1870771652581668352,1849392443551822848,2054971259344550528,3057233935495286528,5639580479597482112,4538147214732828032,2058085351143518464,3116700197246549632,4973506334166805376]
cols='source_id, frequency, derived_primary_ecl_depth, derived_secondary_ecl_depth, derived_primary_ecl_duration, sample_classification'
sql=f"SELECT {cols} FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ("+",".join(map(str,IDS))+")"
dest=OUT/'controls_eb.csv'
for attempt in range(10):
    r=requests.get(TAP, params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':sql}, timeout=(60,300))
    print('status',r.status_code,len(r.content))
    if r.status_code==200 and len(r.content)>30:
        dest.write_text(r.text,encoding='utf-8'); break
    print(r.text[:500]); time.sleep(10)
d=pd.read_csv(dest); print(d.shape); print(d.to_string())
