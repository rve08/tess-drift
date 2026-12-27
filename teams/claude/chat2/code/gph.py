import requests,time,sys
sid=sys.argv[1]
for k in range(6):
    try:
        r=requests.get('https://gea.esac.esa.int/data-server/data',params=dict(ID=sid,RELEASE='Gaia DR4',FORMAT='csv',RETRIEVAL_TYPE='EPOCH_PHOTOMETRY'),timeout=140)
        if r.ok and r.content[:11]==b'solution_id': open(f'astro/{sid}_EPOCH_PHOTOMETRY.csv','wb').write(r.content);print('ok',len(r.content));break
        print(r.status_code,len(r.content))
    except Exception as e: print(str(e)[:80])
    time.sleep(6)
