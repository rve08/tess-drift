from r5_extra import *
def epoch(product):
    file=root/(product+'.zip')
    if file.exists():return
    try:
        r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=','.join(sids),RELEASE='Gaia DR4',RETRIEVAL_TYPE=product,FORMAT='csv',DATA_STRUCTURE='DATAMODEL_STANDARD'),timeout=120)
        if r.ok:
            print(product,r.status_code,len(r.content),r.content[:80],flush=True)
            file.write_bytes(r.content)
        else:print(r.status_code,r.text[840:1300],flush=True)
    except Exception as e:print(e)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        for k in ['nss_resolved_pair_supp','nss_resolved_pair']:
            pool.submit(query,(k+'_both',f"SELECT * FROM gaiadr4.{k} WHERE source_id IN ({','.join(sids)}) OR source_id_secondary IN ({','.join(sids)})"))
        list(pool.map(epoch,['EPOCH_PARAMETERS_RVS_SINGLE','EPOCH_PHOTOMETRY']))
