"""Reproduce the targeted deletion tests, check completeness and write the audit table."""
from r2_common import *
from detect import detect
from r2_spots import analyze
from html.parser import HTMLParser
import re
class Atlas(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.plots=0
    def handle_starttag(self,tag,attrs):
        if tag=='article':self.ids.append(dict(attrs)['id'])
        if tag=='svg':self.plots+=1
def run():
    assert len(set(tics))==len(tics)==18
    results=load('r2_summary.csv')
    assert [r['tic'] for r in results]==tics
    tests=load('r2_tests.csv')
    assert len(tests)==36 and all(r['flag']=='True' for r in tests)
    assert all(r['clock_pass']=='True' for r in results)
    assert len(load('r2_apertures.csv'))==sum(len(obs[t]) for t in tics)
    assert len([r for r in load('r2_locations.csv') if r['type']=='p'])==36
    for tic in tics:
        assert (out/(tic+'.json')).exists()
        for j in (min(obs[tic]),max(obs[tic])):
            assert (out/(obs[tic][j]['obs_id']+'_tp.fits')).exists()
    html=(base/'round2_atlas.html').read_text(encoding='utf-8')
    doc=Atlas();doc.feed(html)
    assert doc.ids==['t'+t for t in tics] and doc.plots==90
    assert not re.search(r'\b(nan|inf)\b',html,re.I)
    pairs=load('r2_pairs.csv')
    for s in short:
        worst=max(float(r['score']) for r in pairs if r['tic']==s['tic'] and r['b'] in team and not r['drop'])
        assert abs(float(s['worst_pair_disagreement'])-worst)<.0051
    verdict=[]
    for tic in tics[-3:]:
        for q in team:
            def use(j):
                if tic=='364186197':return j>=52
                if tic=='256368884':return j!=82
                return j>=88 and j not in (94,96)
            rows=[dict(v,type='p',sector=j) for j,v in team[q][tic,'p'].items() if use(j)]
            verdict.append(dict(tic=tic,team=q,**detect(rows,diag[tic]['period'])))
    save('r2_restricted.csv',verdict)
    details=[]
    for tic in tics:
        a=[r for r in load('r2_split.csv') if r['tic']==tic]
        if len(a)<7:continue
        for i in [0,1]:
            records=[dict(cycle=team['gpt'][tic,'p'][int(r['sector'])]['cycle'],
                          shift=float(r['oc'+str(i)]),
                          err=np.sqrt(2)*team['gpt'][tic,'p'][int(r['sector'])]['err_seconds'],
                          contrast=float(r['asym'+str(1-i)])) for r in a]
            row=analyze(tic,records)
            row['r_asym']=row.pop('r_quad');row.pop('contrast_ppm')
            details.append(dict(split=i,**row))
    save('r2_asymmetry.csv',details)
    print(Counter(r['verdict'] for r in results),'PASS')
if __name__=='__main__':run()
