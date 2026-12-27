from d3_get import *
p=R/'spec.zip'
if not p.exists():
    for attempt in range(3):
        try:
            r=requests.get('https://gea.esac.esa.int/data-server/data?ID='+','.join(sid.values()),params=dict(RELEASE='Gaia DR4',RETRIEVAL_TYPE='EPOCH_SPECTRUM_RVS',FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=200)
            r.raise_for_status()
            z=zipfile.ZipFile(io.BytesIO(r.content))
            print(len(z.namelist()),z.namelist()[:1],flush=True)
            p.write_bytes(r.content)
            break
        except Exception as e:print(str(e)[:160],flush=True)
