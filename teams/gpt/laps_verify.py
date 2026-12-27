from pathlib import Path
import csv,math,hashlib,re,xml.etree.ElementTree as ET
def rows(name):
    with open(name,encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
md=Path('quad_laps.md').read_text(encoding='utf8')
assert re.findall(r'^(PASS|FAIL|UNDECIDED) — TIC (\d+)',md,flags=re.M)==[('UNDECIDED','219469945'),('UNDECIDED','308731030'),('PASS','459333241')]
for name in re.findall(r'\]\(([^)]+)\)',md):assert Path(name).is_file()
assert len(list(Path('cache/laps').glob('*.fits')))==28
assert hashlib.sha256(Path('RULE_quad_laps.md').read_bytes()).hexdigest().upper()=='277D73697AD9BBE7EE2BE78DD237549613AE7A7746B2BD29A618D50B4C63139D'
main=rows('laps_main.csv')
checks=rows('laps_tests.csv')
for tic,nums,wrong in [('219469945',[78,13],452),('308731030',[7,6],154),('459333241',[64,65],0)]:
    for pair,n in zip('AB',nums):
        sel=[r for r in main if r['tic']==tic and r['pair']==pair and r['status']=='ok']
        assert len(sel)==n and len({(r['kind'],r['cycle']) for r in sel})==n
        assert all(math.isfinite(float(r['mid'])) and float(r['err'])>0 for r in sel)
        r=next(r for r in checks if r['tic']==tic and r['pair']==pair and r['test']=='box')
        assert int(r['joint_wrong'])==wrong
d=[r for r in checks if r['test'].startswith('drop')]
assert len(d)==16 and max(int(r['joint_wrong']) for r in d)==1
assert all((float(r['amp'])>0)==(r['pair']=='B') for r in d)
r=rows('laps_converged.csv')[0]
assert abs(float(r['ratio'])-float(r['A'])/float(r['B']))<1e-8 and float(r['errstep'])<.05
assert len(rows('laps_explore.csv'))==80 and len(rows('laps_missing.csv'))==54
ET.parse('laps_459.svg')
assert len(rows('laps_459_plot.csv'))==16
print('Verified rule hash, three verdicts, report links, 28 curves, 233 unique timings, random rankings, eight deletion tests, amplitude ratio, convergence, depth tests and chart.')
if __name__=='__main__':
    fail=rows('laps_failed.csv')
    for tic in ('219469945','308731030','459333241'):
        fail.append(dict(tic=tic,type='',sector='',stage='quad_laps Gaia',reason='Two ESA resets. Three-source epoch photometry recovered on retry.'))
    fail.append(dict(tic='219469945',type='',sector='',stage='quad_laps dynamics',reason='Four initial conditions unusable. No satisfactory three-body timing solution for B among tested starts. See quad_laps.md.'))
    old=rows('failed.csv')
    with open('failed.csv','a',newline='',encoding='utf8') as h:
        w=csv.DictWriter(h,fieldnames=['tic','type','sector','stage','reason'])
        w.writerows(r for r in fail if r not in old)
    assert all(r in rows('failed.csv') for r in fail)
    print('Failure log checked.')
