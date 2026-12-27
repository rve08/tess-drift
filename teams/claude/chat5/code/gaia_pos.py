# Gaia DR4 epoch products for a few ids, one request at a time: gaia_pos.py TYPE id...
import sys,io,zipfile,requests,time
ty=sys.argv[1]
for s in sys.argv[2:]:
    for k in range(4):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=s,RELEASE='Gaia DR4',RETRIEVAL_TYPE=ty,FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=400)
            if r.ok and len(r.content)>500 and r.content[:2]!=b'PK':f=(f'astro/{s}.csv' if ty=='EPOCH_ASTROMETRY' else f'data/sc_{s}_{ty}.csv');open(f,'wb').write(r.content);print(f,len(r.content),flush=True);break
            if r.ok and r.content[:2]==b'PK':
                z=zipfile.ZipFile(io.BytesIO(r.content))
                for n in z.namelist():
                    c=z.read(n);f=(f'astro/{s}.csv' if ty=='EPOCH_ASTROMETRY' else f'data/sc_{s}_{n.split("/")[-1][:40]}');open(f,'wb').write(c);print(f,len(c),n,flush=True)
                break
            print(s,r.status_code,r.content[:200],flush=True)
        except Exception as e:print(repr(e)[:150],flush=True)
        time.sleep(6)
