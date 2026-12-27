from others_get import *
def req(host,rows):
    cols=['-source=IV/38/tic','-out=TIC,RAJ2000,DEJ2000,Tmag,GAIA','-out.add=_q,_r','-out.max=unlimited','-c.rs=5','-c=<<;']
    data='\n'.join(cols+[f"{float(r['ra']):.8f} {float(r['dec']):+.8f}" for r in rows]+['====',''])
    a=requests.post('https://vizier.'+host+'/viz-bin/asu-tsv',data=data,headers={'Content-Type':'text/plain'},timeout=(15,120))
    a.raise_for_status()
    return a.content
if __name__=='__main__':
    for host in ['cfa.harvard.edu','cds.unistra.fr']:
        try:
            d=req(host,list(eb.values())[:10])
            print(host,d.decode(errors='ignore')[-960:],flush=True)
            (L/(host+'.txt')).write_bytes(d)
        except Exception as e:print(e,flush=True)
