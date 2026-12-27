import requests,re
from info import viz
pos={'350622185':(87.54095,-56.80621),'298264838':(247.69808,54.90117)}
for t,(ra,dec) in pos.items():
    print('=====',t)
    for c,n in (('J/ApJS/259/66','Kostov 97 quadruples'),('J/MNRAS/527/3995','Kostov 101 quadruples'),('J/A+A/664/A96','Zasche 116 doubly eclipsing'),('J/A+A/682/A164','Vaessen doubly eclipsing'),('J/A+A/630/A128','Zasche 28 doubly eclipsing'),('J/ApJS/249/18','ZTF periodic (Chen 2020)'),('J/A+A/652/A120','OBA eclipsing (IJspeert)'),('J/A+A/674/A16','Gaia DR3 eclipsing'),('J/ApJS/279/50','TESS ten thousand'),('J/ApJS/235/6','Multiple Star Catalog (Tokovinin)'),('IV/39/tic82','control: TIC')):
        h,L=viz(c,ra,dec,8,'_r,*'); L=[l for l in L if l]; print('  %-34s %s %s'%(n,h.split('.')[1] if '.' in h else h,(' | '.join(x.strip() for x in L[-1].split('\t'))[:170]) if len(L)>=4 else 'no row' if h!='FAILED' else L))
    for u in ('https://simbad.cds.unistra.fr/simbad/sim-tap/sync','https://simbad.u-strasbg.fr/simbad/sim-tap/sync'):
        try:
            r=requests.post(u,data=dict(request='doQuery',lang='adql',format='tsv',query=f"SELECT main_id,otype_txt,sp_type,nbref FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.003))=1"),timeout=60); print('  SIMBAD',r.status_code,r.text[:300].replace('\n',' / ')); 
            if r.ok:
                r=requests.post(u,data=dict(request='doQuery',lang='adql',format='tsv',query=f"SELECT r.bibcode,r.title FROM basic b JOIN has_ref h ON h.oidref=b.oid JOIN ref r ON r.oidbib=h.oidbibref WHERE CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',{ra},{dec},0.003))=1"),timeout=60); print('   ',r.text[:2500]); break
        except Exception as e: print('  SIMBAD failed',str(e)[:80])
