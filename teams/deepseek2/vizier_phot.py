import sys, warnings
warnings.filterwarnings('ignore')
from astroquery.vizier import Vizier
Vizier.ROW_LIMIT=-1
coord='287.828098 42.457335'
for cat in ['II/246/out','II/328/allwise']:
    try:
        r=Vizier.query_region(coord, radius='10s', catalog=cat)
        print('===',cat, len(r))
        for t in r:
            print(t.colnames)
            print(t.to_pandas().to_string(max_colwidth=30))
    except Exception as e: print('ERR',cat,repr(e)[:300])
