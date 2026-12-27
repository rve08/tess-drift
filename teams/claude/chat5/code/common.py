import pandas as pd,numpy as np,os
U='/mnt/user-data/uploads/tess-drift/'
FL=pd.read_csv(U+'teams/claude/shared/flagged.csv',dtype={'gaia_dr4_source_id':'string'})
ALLF=pd.concat([pd.read_csv(U+'teams/claude/flags.csv'),pd.read_csv(U+'teams/claude/flags_extended.csv')],ignore_index=True)
EL=pd.concat([pd.read_csv(U+'data/pilot.csv'),pd.read_csv(U+'data/extended.csv')],ignore_index=True)
def ids():
    r=pd.read_csv(U+'teams/claude/rvs_all.csv',usecols=['tic','gaia_dr4_source_id'],dtype={'gaia_dr4_source_id':'string'}).drop_duplicates().dropna()
    d=dict(zip(r.tic,r.gaia_dr4_source_id))
    for t,s in zip(FL.tic,FL.gaia_dr4_source_id):
        if isinstance(s,str) and s:d.setdefault(int(t),s)
    return d
TM=pd.concat([pd.read_csv(U+'teams/claude/times.csv'),pd.read_csv(U+'teams/claude/times_extended.csv')],ignore_index=True)
