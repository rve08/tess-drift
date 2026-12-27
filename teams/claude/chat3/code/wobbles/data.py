"""Eclipse times of all 411 stars from the four teams, same layout. Residuals against one straight clock per star and team."""
import csv,numpy as np,collections
U='/mnt/user-data/uploads/tess-drift/'
TEAMS=('claude','gpt','grok','deepseek')
flag={r['tic'] for r in csv.DictReader(open(U+'teams/claude/shared/flagged.csv'))}
cat={r['tic']:r for f in('pilot','extended') for r in csv.DictReader(open(f'{U}data/{f}.csv'))}
def load():
    D={}
    for k in TEAMS:
        for f in('times','times_extended'):
            for r in csv.DictReader(open(f'{U}teams/{k}/{f}.csv')):
                D.setdefault(r['tic'],{}).setdefault(k,{})[(r['type'],int(r['sector']))]=(float(r['time_btjd']),float(r['oc_seconds']),float(r['err_seconds']),int(float(r['n_eclipses'])))
    return D
