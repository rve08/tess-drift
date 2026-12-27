import json, sys
import pandas as pd
import numpy as np
src = sys.argv[1] if len(sys.argv) > 1 else 'teams/deepseek4/mast_products_top50.json'
dst = sys.argv[2] if len(sys.argv) > 2 else 'teams/deepseek4/plan_top50.csv'
j = json.load(open(src))
d = pd.DataFrame(j['data'])
d['tic'] = d['target_name'].astype(str).str.replace(r'\.0$', '', regex=True)
d['fn'] = d['dataURL'].fillna('').str.split('/').str[-1]
d['sector'] = pd.to_numeric(d['sequence_number'], errors='coerce')
d = d[d.provenance_name.isin(['SPOC', 'TESS-SPOC', 'QLP'])]
# light-curve products only
is_lc = ((d.provenance_name == 'SPOC') & d.fn.str.endswith('_s_lc.fits')) | \
        ((d.provenance_name == 'TESS-SPOC') & d.fn.str.contains('_lc.fits', regex=False)) | \
        ((d.provenance_name == 'QLP') & d.fn.str.contains('_llc.fits', regex=False))
d = d[is_lc].copy()
d['exptime'] = pd.to_numeric(d['t_exptime'], errors='coerce')
d = d[d.exptime.notna() & (d.exptime <= 1800)]
# priority: longest cadence <= 1800 first, then TESS-SPOC > QLP > SPOC
prov_rank = {'TESS-SPOC': 0, 'QLP': 1, 'SPOC': 2}
d['prov_rank'] = d.provenance_name.map(prov_rank)
d = d.sort_values(['tic', 'sector', 'exptime', 'prov_rank'], ascending=[True, True, False, True])
plan = d.drop_duplicates(['tic', 'sector'], keep='first').sort_values(['tic', 'sector'])
plan = plan[['tic', 'sector', 'provenance_name', 'exptime', 'dataURL', 'fn', 't_min', 't_max', 'obs_id']]
plan.to_csv(dst, index=False)
print('tics', plan.tic.nunique(), 'products', len(plan))
print(plan.groupby('provenance_name').size().to_string())
print(plan.groupby('exptime').size().to_string())
print(plan.groupby('tic').size().describe().round(2).to_string())
print(plan.head(10).to_string(index=False))
print('tics', plan.tic.nunique(), 'of', d.tic.nunique())
