"""Consistency checks of saved artifacts without rerunning the fits."""
from pathlib import Path
import csv, hashlib, re
from xml.etree import ElementTree
root=Path(__file__).resolve().parent
def rows(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
report=(root/'round3.md').read_text(encoding='utf-8')
assert hashlib.sha256((root/'round3_blind.md').read_bytes()).hexdigest().upper()=='4E8956178A013E67ACDD917F098C70DB517B8F321CEF7F2643102D6AFE2F8270'
links=[s for s in re.findall(r'\]\(([^)]+)\)',report) if not s.startswith('https://')]
assert all((root/p).is_file() for p in links)
ElementTree.parse(root/'r3_lp.svg')
ticset=set('427240420 256368884 159298033 30313682 141622065 278296621 261746657 220397947'.split())
noise=rows('r3_noise.csv')
assert {r['tic'] for r in noise}==ticset
assert len({(r['tic'],r['sector']) for r in noise})==131
assert sum(int(r['n_good']) for r in noise if r['width']=='20')==2071825
assert sum(int(r['n']) for r in noise)==6926983
assert len(rows('r3_cross.csv'))==12
assert all(t in report for t in ticset)
assert len(rows('r3_pixels.csv'))==4
assert len(rows('r3_edge.csv'))==11 and all(float(r['sap'])<0 for r in rows('r3_edge.csv'))
assert sum(int(r['observed_eligible_B']) for r in rows('r3_lp_conjunctions.csv'))==139
for dt,d,count,n in [(20,5,4,22),(20,10,21,22),(60,5,17,20),(60,10,20,20),(120,5,18,20),(120,10,20,20)]:
    group=[r for r in rows('r3_injections.csv') if int(r['width'])==dt and int(r['ppt'])==d]
    assert len(group)==24 and sum(int(r['recovered']) for r in group)==count and sum(int(r['searchable']) for r in group)==n
print('PASS: unchanged blind hash,',len(links),'local links, SVG, 8 targets, 131 sectors, 12 Gaia matches, 4 pixel checks, LP controls, coverage and 144 injections')
