import warnings, pandas as pd
warnings.filterwarnings('ignore')
from astroquery.mast import Observations
from pathlib import Path
out = Path('teams/deepseek2/cache/who_is_right')
out.mkdir(parents=True, exist_ok=True)
tics = [229910746,243337122,356014478,230012179,259271740,259168350,377105433,441806190,229972643]
rows=[]
for t in tics:
    try:
        r = Observations.query_criteria(obs_collection='TESS', target_name=str(t), dataproduct_type='timeseries')
        r = r.to_pandas() if hasattr(r,'to_pandas') else pd.DataFrame(r)
        print(t, len(r), r['provenance_name'].value_counts().to_dict() if len(r) else '')
        if len(r):
            for _,x in r.iterrows():
                rows.append(dict(tic=t, obsid=x.get('obsid'), obs_id=x.get('obs_id'), target_name=x.get('target_name'),
                                 provenance=x.get('provenance_name'), exptime=x.get('t_exptime'),
                                 t_min=x.get('t_min'), t_max=x.get('t_max'), dataURL=x.get('dataURL')))
    except Exception as e:
        print(t, 'FAILED', repr(e))
pd.DataFrame(rows).to_csv(out/'tess_meta.csv', index=False)
print('saved', len(rows))
