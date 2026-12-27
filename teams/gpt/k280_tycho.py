from k280_data import *
columns=tap.tap("SELECT column_name,description FROM TAP_SCHEMA.columns WHERE table_name='public.tycho2'",'tycho_cols',True)
names=[x['column_name'] for x in columns]
print(names,flush=True)
if 'ra_deg' in names:where='ra_deg BETWEEN 41.572 AND 41.576 AND de_deg BETWEEN 70.717 AND 70.721'
elif 'tycho2_id' in names:where="tycho2_id='4316-940-1'"
else:
    a,b=next((x,y) for x,y in [('ra','dec'),('ra_deg','dec_deg'),('ra_icrs','de_icrs')] if x in names)
    where=f"1=CONTAINS(POINT('ICRS',{a},{b}),CIRCLE('ICRS',41.57422,70.71890,0.002))"
print(tap.tap('SELECT * FROM public.tycho2 WHERE '+where,'tycho',True))
