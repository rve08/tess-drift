import urllib.request,urllib.parse,sys,time
sys.path.insert(0,'.')
from data import cat
def viz(src,ra,dec,r=6,cols=None):
    u='https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?'+urllib.parse.urlencode({'-source':src,'-c':f'{ra} {dec}','-c.rs':r,'-out.max':5,'-out':cols or '*'})
    try:d=urllib.request.urlopen(u,timeout=60).read().decode()
    except Exception as x:return [repr(x)[:80]]
    return [l for l in d.split('\n') if l and l[0]!='#'][:8]
if __name__=='__main__':
    for tic in sys.argv[1:]:
        c=cat[tic];print('==',tic,c['ra'],c['dec'],'Tmag',c['tmag'],'P',round(float(c['period_d']),4))
        for s,cols in(('B/vsx/vsx','Name,Type,Period,max'),('I/239/hip_main','HIP,Vmag,SpType'),('I/239/tyc_main','TYC,HIP'),('III/135A/catalog','HD,SpT'),('J/ApJS/254/42/table4','HIP,chisq,RVGaia')):
            r=viz(s,c['ra'],c['dec'],8,cols);print('  ',s,[x.replace('\t',' | ') for x in r[2:] if not set(x)<=set('- \t')][:3]);time.sleep(.5)
