from others_get import *
import io
def req(rows,style=0):
    pos=[f"{float(r['ra']):.8f} {float(r['dec']):+.8f}" for r in rows]
    params={'-source':'IV/38/tic','-out':'TIC,RAJ2000,DEJ2000,Tmag,GAIA','-out.add':'_q,_r','-out.max':'unlimited','-c.rs':'5','-c':'<<;'+';'.join(pos)}
    url='https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
    if style==1:params['-c']='<<\n'+'\n'.join(pos)+'\n===='
    if style==2:
        params.pop('-c')
        return requests.post(url,params=params,data='-c=<<\n'+'\n'.join(pos)+'\n====\n',timeout=120).content
    a=requests.post(url,data=params,timeout=(15,210));a.raise_for_status()
    return a.content
def table(d):
    lines=[x for x in d.decode(errors='ignore').splitlines() if x.strip() and not x.startswith('#')]
    return [r for r in csv.DictReader(lines,delimiter='\t') if r.get('_q','').strip().isdigit()]
if __name__=='__main__':
    for j in [0,1,2]:
        try:
            d=req(list(eb.values())[:10],j)
            print(j,len(table(d)),d.decode(errors='ignore')[-560:],flush=True)
            (L/('viz'+str(j)+'.txt')).write_bytes(d)
            if len(table(d))>=8:break
        except Exception as e:print(e,flush=True)
