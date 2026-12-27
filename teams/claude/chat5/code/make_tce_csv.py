import json,pandas as pd
V={}
def a(v,why,*t):
    for x in t:V[x]=(v,why)
K='known multiple star (found blind)'
a(K,'already published or in VSX as a multiple',441794509,424508303,278956474,367448265,63291675,168789840,229804573,13968858,395459736,375422201,104909909,63459761)
a(K,'found by claude1 on 24 Dec 2026',350622185)
a('known planet or candidate','TOI or CTOI',118389230,198382308,35655828,364395234,261261490,211380233,275083922,270380593,77044471,230050959,120826158,364107753)
a('neighbour, known variable','VSX variable close by has this period',336434532,293954660,284925600,102195674,388196465,117099990,320524751)
a('neighbour, known variable','CzeV2961, true period 0.56265 d',122224804)
a('listed period of the pair is wrong','the extra period is the true one',332079835,417885833,722865779,274762761,66356824,458199516,22120766,287151976,58540876,219016721,316182273,150031040,44890224,193545440,122304494)
a('spots or unclear','',350131674,436103335,158979332,206537272,302995864,233720276)
a('NEW: second eclipsing pair','both pairs in one Gaia star, prediction passed',93373156)
a('NEW: second contact-type pair (likely)','same light, orbit likely, not proven',161287859)
a('NEW: neighbour is an eclipsing pair (likely bound)','red dwarf 8.2 arcsec away',158635832)
a('NEW: neighbour is a contact pair','G 16.0 star 38 arcsec away, unrelated',443494454)
a('unexplained','0.015% dips, probably a faint neighbour',308085294)
c=pd.read_csv('out/tce_candidates.csv').set_index('tic');R=[]
for f in('out/tce_lc_others.json','out/tce_lc_twins.json'):
    for d in json.load(open(f)):
        t=d['tic'];q=c.loc[t];v=V.get(t,('','')) if d['lead'] else ('no lead','fails step 4')
        if d['lead'] and t not in V:print('no verdict',t)
        R.append(dict(tic=t,ra=round(q.ra,5),dec=round(q.dec,5),tmag=q.tmag,pair_period_d=round(d['P_pair'],6),table_period_d=q.P_extra,refined_period_d=round(d['p'],6),dip_depth_pct=round(d['depth_pct'],4),score=round(d['score'],1),dips=d['ndips'],share_down=round(d['down'],2),against_upside_down=round(d['upside'],2),weakest_with_third_left_out=round(d['keep'],1),sectors=d['nsec'],near_twin=int(q.twin),lead=d['lead'],verdict=v[0],why=v[1]))
D=pd.DataFrame(R).sort_values(['lead','verdict','score'],ascending=[False,True,False]);D.to_csv('/mnt/user-data/outputs/chat5/tce_mining.csv',index=False);print(D[D.lead==1].verdict.value_counts());print(len(D))
