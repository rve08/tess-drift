"""TAP upload query, asynchronous"""
import urllib.request,io,json,csv,time,sys,uuid,re
U='https://gea.esac.esa.int/tap-server/tap/async'
def vot(rows,cols):
    h='<?xml version="1.0"?><VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE><TABLE name="t">'+''.join(f'<FIELD name="{n}" datatype="{d}"/>' for n,d in cols)+'<DATA><TABLEDATA>'
    return (h+''.join('<TR>'+''.join(f'<TD>{v}</TD>' for v in r)+'</TR>' for r in rows)+'</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>').encode()
def query(q,rows,cols,maxwait=1500):
    b=uuid.uuid4().hex;F=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',PHASE='RUN',QUERY=q,UPLOAD='t,param:tab',MAXREC='100000');body=b''
    for k,v in F.items():body+=f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    body+=f'--{b}\r\nContent-Disposition: form-data; name="tab"; filename="t.vot"\r\nContent-Type: application/x-votable+xml\r\n\r\n'.encode()+vot(rows,cols)+f'\r\n--{b}--\r\n'.encode()
    t0=time.time();loc=None
    while time.time()-t0<maxwait and not loc:
        try:r=urllib.request.urlopen(urllib.request.Request(U,data=body,headers={'Content-Type':'multipart/form-data; boundary='+b}),timeout=170);loc=r.geturl()
        except Exception as x:
            print('submit',repr(x)[:120],(x.read().decode()[-300:] if hasattr(x,'read') else ''),flush=True);time.sleep(25)
    while loc and time.time()-t0<maxwait:
        try:p=urllib.request.urlopen(loc+'/phase',timeout=60).read().decode().strip()
        except Exception:time.sleep(10);continue
        if p=='COMPLETED':
            for _ in range(6):
                try:return list(csv.DictReader(io.StringIO(urllib.request.urlopen(loc+'/results/result',timeout=300).read().decode())))
                except Exception as x:time.sleep(10)
        if p in('ERROR','ABORTED'):print('job',p,re.sub(r'<[^>]+>',' ',urllib.request.urlopen(loc+'/error',timeout=60).read().decode())[-500:]);return None
        time.sleep(6)
    return None
