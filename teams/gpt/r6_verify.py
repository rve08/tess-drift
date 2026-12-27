"""Cross-check the exported fits, summaries and Markdown links without refitting."""
from r6_fit import *
from xml.etree import ElementTree as ET
import textwrap,re,ast
for name in ['report_draft.md','round6.md']:
    doc=(base/name).read_text(encoding='utf-8')
    assert '758.26' in doc and 'TTS-0002' in doc
    assert all((base/p).is_file() for p in re.findall(r'\]\(([^)]+)\)',doc) if not p.startswith('https://'))
draft=(base/'report_draft.md').read_text(encoding='utf-8')
visible=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',draft)
units=sum(max(1,len(textwrap.wrap(line,72)))+int(line.startswith('#'))+int(line.startswith('|')) for line in visible.splitlines())
assert units<90
ET.parse(base/'r6_orbit.svg')
for p in base.glob('r6_*.py'):ast.parse(p.read_text(encoding='utf-8'))
jo,to,ro=read('r6_solutions.csv')
data=read('r6_data.csv')
assert len(data)==97 and len(set(d['sector'] for d in data if d['sector']))==34
assert [sum(d['channel']==k for d in data) for k in ['primary','secondary','rv']]==[34,34,29]
for mode,r in zip(['joint','time','rv'],[jo,to,ro]):
    use=[d for d in data if mode=='joint' or (mode=='rv')==(d['channel']=='rv')]
    key='prediction' if mode=='joint' else 'separate_prediction'
    cost=sum(((float(d['y'])-float(d[key]))/float(d['sigma']))**2 for d in use)
    assert abs(cost-float(r['chi']))<1e-6
    assert r['fit']==mode
# Independent conversion using velocities, days, km/s and nominal solar GM.
K1,K2,P,e=map(float,[jo['K_AB'],jo['K_C'],jo['P'],jo['e']])
mc=P*86400*(1-e*e)**1.5*K1*(K1+K2)**2/(2*np.pi*1.3271244e11)
assert abs(mc-float(jo['M_C_proj']))<1.e-6
draws=read('r6_draws.csv')
dv=float(jo['chi'])-float(to['chi'])-float(ro['chi'])
assert len(draws)==2400 and sum(float(r['dchi'])>=dv for r in draws)==764
for r in read('r6_intervals.csv'):
    v=np.array([float(d[r['key']]) for d in draws])
    if r['key'].endswith('omega'):v=(v+180)%360-180
    assert np.allclose(np.percentile(v,[2.5,16,50,84,97.5]),list(map(float,list(r.values())[1:])))
assert len(read('r6_light_draws.csv'))==4800
assert all(r['converged']=='True' for r in read('r6_search.csv'))
print('PASS: 34 sector pairs, 29 velocities, three chi squares, projected mass',round(mc,6),'solar, 2400 trials and all intervals, 4800 light checks, links and SVG.')
print('Draft layout estimate at 72 characters per line with heading/table allowances:',units,'line equivalents.')
