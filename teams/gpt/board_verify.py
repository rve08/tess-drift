from pathlib import Path
import hashlib,csv,math
from k280_physical import *
def digest(n):return hashlib.sha256(Path(n).read_bytes()).hexdigest().upper()
assert digest('RULE_cross_v548cyg.md')=='C88A50CB400DBD8F54CA4933E4AD5406F2F69E88B80C372B44762CED3E719B0B'
assert digest('v548_independent.md')=='01244521137AAC0A96095891A33695577319FB09BB4F1A3A640D4E6B8C1C571A'
assert Path('cross_v548cyg.md').read_bytes().startswith(Path('v548_independent.md').read_bytes())
for n in ('kill_280321964.md','cross_v548cyg.md'):assert Path(n).read_text(encoding='utf8').startswith('STANDS')
t=np.genfromtxt('v548_clock_sap.csv',delimiter=',',names=True)
assert len(t)==11 and np.allclose((t['pulse_s']-t['residual_s'])/t['primary_s'],-2.0361,atol=.00005)
v=np.genfromtxt('v548_sap.csv',delimiter=',',names=True)
assert round(v['re0'].mean(),3)==1.039
a=Model(ffi=True,inner=True)
assert list(map(lambda x:len(x.t),a.all))==[16,43,111]
assert abs(a.T.y[-2]+1451.89)<.01
for pht,period,chi in [('shape',11.02,71.3),('actual',10.87,70.58)]:
    f=Physical(a,phot=pht)
    assert f.fit().success and abs(f.d['year']-period)<.006 and abs(f.d['tot']-chi)<.01
assert len(list(csv.DictReader(open('k280_uncertainty.csv'))))==600
assert len(list(csv.DictReader(open('k280_lines.csv'))))==43
assert len(list(csv.DictReader(open('k280_ffi.csv'))))==44
assert read('tts74_sort80')[26]['tic']=='280321964'
assert not any(None in r for r in csv.DictReader(open('failed.csv')))
print('Reports, SHA256, clocks, input counts, two physical refits, repeated fits, prior row and failure table verified.')
