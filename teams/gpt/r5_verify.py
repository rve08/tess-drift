"""Validate saved products in place, without regenerating the blind tests."""
from r5_data import *
import hashlib,re,ast
from xml.etree import ElementTree as ET
for name,expected in [('round5_blind.md','79EFD2934FF2595ACFDE6856F6029422D331A00E387957875AB37A4EA11A0265'),
    ('r5_predictions.csv','A174BE86DA881FBF80721407EA35B232D7669698780685F34D59E3FD473EDDE5'),
    ('r5_ffi.csv','2EBCAD6FB6406CA88059D67349697CDC0C46AB38F5C49823160BA33655103C8A'),
    ('times_extended.csv','419a0833f313a8c43cea230f0f112f456436e5a06d7944745105bfc9c37900bb')]:
    assert hashlib.sha256((base/name).read_bytes()).hexdigest().lower()==expected.lower(),name
for f in base.glob('r5_*.py'):ast.parse(f.read_text(encoding='utf-8'))
report=(base/'round5.md').read_text(encoding='utf-8')
links=[k for k in re.findall(r'\]\(([^)]+)\)',report) if not k.startswith('https://')]
assert all((base/k).is_file() for k in links)
for svg in ['r5_pixels.svg','r5_evidence.svg']:ET.parse(base/svg)
assert len(list(root.glob('*.fits')))==113
assert len(read(root/'parents.csv'))==4 and not read(root/'nss_two_body_orbit.csv')
for i,tic in enumerate(ids):
    def sel(name):return [r for r in read(name) if r['tic']==tic]
    new=[r for r in sel('r5_ffi.csv') if not r['old'] and r['product']=='qlp' and r['flux']!='SAP_FLUX' and r['type']=='p']
    assert len(new)==[9,1][i]
    assert set(r['sector'] for r in new)==set(r['sector'] for r in sel('r5_predictions.csv'))
    assert round(np.sqrt(np.mean([float(r['difference'])**2 for r in new])))==[21,17][i]
    fits1=sel('r5_fits_'+tic+'.csv')[0]
    assert round(float(fits1['P_d']),2)==[750.66,582.71][i]
    assert len(sel('r5_pixels.csv'))==10
    assert len(read('r5_rv_'+tic+'.csv'))==[29,31][i]
    assert len(sel('r5_resid_'+tic+'.csv'))==[68,20][i]
    assert round(float(sel('r5_velocity.csv')[1]['scale']),3)==[-1.301,.743][i]
    assert len(sel('r5_colours.csv'))==6
print('PASS: blind hashes, original timing hash, scripts,',len(links),'links, SVGs, all 113 FITS, 10 new sectors, 88 timings, 20 difference images, Gaia archive checks, 60 RV transits, light budgets')
