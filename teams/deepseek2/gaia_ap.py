import sys; sys.path.insert(0,'teams/deepseek2')
import io, pandas as pd
import gaia_get as gg
for tab in ['ap_xp','ap_rvs','ap_hot','ap_class']:
    try:
        s=gg.query(f"SELECT * FROM gaiadr4.{tab} WHERE source_id={gg.SOURCE}", f"{tab}.csv")
        d=pd.read_csv(io.StringIO(s))
        print('=====',tab,len(d),d.columns.tolist()[:60])
        if len(d):
            for k,v in d.iloc[0].items():
                if pd.notna(v): print(' ',k,'=',v)
    except Exception as e: print(tab,'ERR',e)
