import requests
uris = [
 'mast:TESS/product/tess2026137223500-s0104-0000000387107961-0306-s_tp.fits',
 'mast:HLSP/tess-spoc/s0054/target/0000/0004/4173/8417/hlsp_tess-spoc_tess_phot_0000000441738417-s0054_tess_v1_tp.fits',
 'mast:HLSP/tess-spoc/s0086/target/0000/0004/4173/8417/hlsp_tess-spoc_tess_phot_0000000441738417-s0086_tess_v1_tp.fits',
 'mast:HLSP/tess-spoc/s0081/target/0000/0001/7018/5718/hlsp_tess-spoc_tess_phot_0000000170185718-s0081_tess_v1_tp.fits',
]
for u in uris:
    try:
        r = requests.get('https://mast.stsci.edu/api/v0.1/Download/file', params={'uri': u}, stream=True, timeout=(20, 60))
        print(r.status_code, r.headers.get('content-length'), r.headers.get('content-type'), u)
        print('  first', next(r.iter_content(40))[:40])
        r.close()
    except Exception as e:
        print('ERR', repr(e)[:200], u)
