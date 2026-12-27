# Is this star already listed as variable, eclipsing or multiple? Usage: known.py name ra dec
import sys,re,csv,io,time,math,requests,warnings;warnings.filterwarnings('ignore')
from astroquery.mast import Catalogs
V='https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
S={'B/vsx/vsx':'VSX','J/ApJS/279/50/table3':'TESS Ten Thousand (new)','J/ApJS/279/50/table4':'TESS Ten Thousand (known)','J/ApJS/259/66':'Kostov 2022 quadruples','J/MNRAS/527/3995':'Kostov 2024 quadruples','J/A+A/664/A96':'Zasche 2022 double eclipsers','J/ApJS/258/16':'Prsa 2022 TESS EBs','I/358/veb':'Gaia DR3 eclipsing','I/358/vrm':'Gaia DR3 rotation','II/366/catv2021':'ASAS-SN variables','J/ApJS/249/18':'ZTF variables','J/AJ/156/241':'ATLAS variables','I/357/tbooc':'Gaia DR3 orbits'}
def look(name,ra,dec,rad=6):
    print('=====',name,ra,dec)
    for k in range(4):
        try:
            c=Catalogs.query_region(f'{ra} {dec}',radius=0.0017,catalog='Tic');c.sort('dstArcSec');print('  TIC:',[(str(r['ID']),round(float(r['dstArcSec']),1),'T %.2f'%r['Tmag'],'Teff '+str(r['Teff'])) for r in c[:3]]);break
        except Exception as e:time.sleep(5)
    for s,n in S.items():
        ok=False
        for k in range(3):
            try:
                t=requests.get(f'{V}?-source={s}&-c={ra}{dec:+.6f}&-c.rs={rad}&-out.max=5',timeout=60).text;ok='#RESOURCE' in t or '#Name' in t or 'VizieR' in t[:400];break
            except Exception:time.sleep(3)
        L=[l for l in t.split('\n') if l and not l.startswith('#')] if ok else []
        print('  %-28s'%n,'NOT REACHED' if not ok else (re.sub(r'\s+',' ',L[3])[:230] if len(L)>3 else '-'))
if __name__=='__main__':look(sys.argv[1],float(sys.argv[2]),float(sys.argv[3]))
