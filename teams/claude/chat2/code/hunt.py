# search every downloaded rival file (text, csv, json, zip/tar members, fits tables, parquet, pdf text) for our stars' identifiers. Reads only; runs nothing.
import os,re,sys,json,zipfile,tarfile,gzip,io,csv,collections
sys.path.insert(0,'/usr/local/lib/python3.12/dist-packages')
S=json.load(open('/home/claude/rv/sample.json'));NB=json.load(open('/home/claude/rv/dr3nb.json'))
big={};tic={}
for s in S:
    tic[s['tic']]=s['tic']
    if 'source_id' in s: big[s['source_id']]=s['tic']
for r in NB:
    if r['probable_match'].lower() in('true','1','t'): big[r['dr3_source_id']]=big[r['source_id']]
big.update({'2130107722151862144':'26542657-neighbour'});tic.update({'1882992210':'26542657-neighbour','12013550':'26542657 (KIC)'})
B=re.compile(rb'(?<![0-9])([0-9]{15,19})(?![0-9])');T=re.compile(rb'(?<![0-9.])0*([0-9]{6,10})(?![0-9])')
hits=collections.defaultdict(list);seen=collections.Counter();bad=[]
def scan(rec,name,d):
    seen[rec]+=1
    for m in B.finditer(d):
        k=m.group(1).decode()
        if k in big: hits[(rec,name)].append((big[k],'gaia',d[max(0,m.start()-60):m.end()+160].replace(b'\n',b' ')[:230].decode('utf8','replace')))
    head=d[:3000].lower();tcol=b'tic' in head
    for m in T.finditer(d):
        k=m.group(1).decode()
        if k in tic:
            c=d[max(0,m.start()-14):m.start()].lower()
            if b'tic' in c or tcol: hits[(rec,name)].append((tic[k],'tic',d[max(0,m.start()-60):m.end()+160].replace(b'\n',b' ')[:230].decode('utf8','replace')))
def pdf(b):
    from pypdf import PdfReader
    import logging;logging.disable(50)
    return '\n'.join((p.extract_text() or '') for p in PdfReader(io.BytesIO(b)).pages).encode()
def tab(b,name):
    try:
        if name.endswith('.parquet'):
            import pyarrow.parquet as pq;t=pq.read_table(io.BytesIO(b));o=io.StringIO();o.write(','.join(t.column_names)+'\n')
            cols=[t.column(c).to_pylist() for c in t.column_names if 'id' in c.lower() or 'tic' in c.lower() or 'source' in c.lower() or 'name' in c.lower()]
            for r in zip(*cols): o.write(' '.join(map(str,r))+'\n')
            return o.getvalue().encode()
        if name.endswith(('.fits','.fit','.fits.gz')):
            from astropy.io import fits;o=[]
            for h in fits.open(io.BytesIO(b)):
                if getattr(h,'columns',None) is not None:
                    for c in h.columns.names:
                        if any(q in c.lower() for q in('id','tic','source','name')): o.append(' '.join(map(str,h.data[c][:2000000].tolist())))
            return ('tic\n'+'\n'.join(o)).encode()
    except Exception as e: bad.append((name,repr(e)[:80]))
    return b''
def eat(rec,name,b,depth=0):
    n=name.lower()
    try:
        if n.endswith('.zip') and depth<3:
            z=zipfile.ZipFile(io.BytesIO(b))
            for i in z.infolist():
                if not i.is_dir() and i.file_size<4e8 and not re.search(r'\.(png|jpe?g|gif|svg|mp4|ttf|woff2?|pyc|stl|glb|npy)$',i.filename.lower()): eat(rec,name+'!'+i.filename,z.read(i),depth+1)
        elif n.endswith(('.tar.gz','.tgz','.tar','.tar.xz','.tar.bz2')) and depth<3:
            t=tarfile.open(fileobj=io.BytesIO(b))
            for i in t:
                if i.isfile() and i.size<4e8 and not re.search(r'\.(png|jpe?g|gif|svg|mp4|ttf|woff2?|pyc|stl|glb|npy)$',i.name.lower()): eat(rec,name+'!'+i.name,t.extractfile(i).read(),depth+1)
        elif n.endswith(('.parquet','.fits','.fit','.fits.gz')): scan(rec,name,tab(b,n))
        elif n.endswith('.gz'): eat(rec,name[:-3],gzip.decompress(b),depth+1)
        elif n.endswith('.pdf'): scan(rec,name,pdf(b))
        elif re.search(r'\.(png|jpe?g|gif|svg|mp4|ttf|woff2?|pyc|stl|glb|npy)$',n): pass
        else: scan(rec,name,b)
    except Exception as e: bad.append((rec+'/'+name,repr(e)[:100]))
root='/home/claude/rv/rival/z'
if __name__=='__main__':
    done=0
    for rec in sorted(os.listdir(root)):
        for f in sorted(os.listdir(f'{root}/{rec}')): eat(rec,f,open(f'{root}/{rec}/{f}','rb').read())
        done+=1
    json.dump([[k[0],k[1],v] for k,v in hits.items()],open('/home/claude/rv/rival/hits.json','w'));json.dump(bad,open('/home/claude/rv/rival/bad.json','w'))
    print('records',done,'files/members read',sum(seen.values()),'unreadable',len(bad))
