"""which stars have TESS light on a line-up date"""
import json,numpy as np,glob
from dates import *
SEC={int(k):v for k,v in json.load(open('/home/claude/rv/te/sectors.json')).items()}
SEC.update({3:(1381.9,1410.0),30:(2115.0,2143.2),42:(2447.7,2473.2),46:(2552.0,2578.7),91:(3775.5,3802.),92:(3802.5,3829.8),95:(3882.3,3907.9),97:(3933.6,3989.2),105:(4205.4,4232.5)})
def load():
    G=json.load(open('groups.json'));C={}
    for r in json.load(open('corr.json')): C[(r['source_id'],r['solution_type'],r['period'])]=r['correlations']
    for k in G:
        for r in G[k]: r['correlations']=C.get((r['source_id'],r['solution_type'],r['period']))
    return G
if __name__=='__main__':
    G=load();T=json.load(open('tic.json'))
    out={}
    for k in 'EFN':
        n=0;use=[]
        for r in G[k]:
            if r['solution_type'] in('OrbitalPoorlyConstrained',): pass
            W,src=windows(r);P=g(r['period']);W=[w for w in W if w[1]<=min(6,.06*P)]
            if not W: continue
            n+=1;t=T.get(r['source_id'])
            if not t or not t['sec']: continue
            hit=sorted({s for w in W for s in t['sec'] if s in SEC and SEC[s][0]<w[0]+w[1] and SEC[s][1]>w[0]-w[1]})
            if hit: use.append(dict(id=r['source_id'],typ=r['solution_type'],Plap=P,Ppair=1/g(r['frequency']),G=g(r['phot_g_mean_mag']),tic=t['tic'],Tmag=t['Tmag'],ra=g(r['ra']),dec=g(r['dec']),i=g(r['inclination']),si=g(r['inclination_error']),e=g(r['eccentricity']),win=[list(w) for w in W],hit=hit,sec=t['sec'],src=src,dep=[g(r['derived_primary_ecl_depth']),g(r['derived_secondary_ecl_depth'])],dur=g(r['derived_primary_ecl_duration']),sig=g(r['significance']),plx=g(r['parallax'])))
        out[k]=use;print(k,len(G[k]),'good dates',n,'with TESS on a date',len(use),'Tmag<13.5',sum(u['Tmag']<13.5 for u in use),'sectors to get',sum(len(u['hit']) for u in use))
    json.dump(out,open('plan.json','w'))
