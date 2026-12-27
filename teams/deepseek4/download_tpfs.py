import os, sys, time, requests
TEAM = os.path.abspath('teams/deepseek4')
OUT = os.path.join(TEAM, 'cache', 'tpf')
os.makedirs(OUT, exist_ok=True)
jobs = {
 '387107961_s104': 'mast:TESS/product/tess2026137223500-s0104-0000000387107961-0306-s_tp.fits',
 '441738417_s054': 'mast:HLSP/tess-spoc/s0054/target/0000/0004/4173/8417/hlsp_tess-spoc_tess_phot_0000000441738417-s0054_tess_v1_tp.fits',
 '441738417_s086': 'mast:HLSP/tess-spoc/s0086/target/0000/0004/4173/8417/hlsp_tess-spoc_tess_phot_0000000441738417-s0086_tess_v1_tp.fits',
 '187261476_s059': 'mast:HLSP/tess-spoc/s0059/target/0000/0001/8726/1476/hlsp_tess-spoc_tess_phot_0000000187261476-s0059_tess_v1_tp.fits',
}
for key, uri in jobs.items():
    dest = os.path.join(OUT, key + '.fits')
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        print('cached', key, os.path.getsize(dest)); continue
    t0 = time.time(); ok = False
    for k in range(4):
        try:
            r = requests.get('https://mast.stsci.edu/api/v0.1/Download/file', params={'uri': uri}, timeout=(20, 300), stream=True)
            print(key, r.status_code, r.headers.get('content-length'), flush=True)
            r.raise_for_status()
            tmp = dest + '.part'
            with open(tmp, 'wb') as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
            os.replace(tmp, dest)
            print('saved', key, os.path.getsize(dest), round(time.time() - t0, 1), flush=True)
            ok = True; break
        except Exception as e:
            print('retry', key, repr(e)[:200], flush=True); time.sleep(5)
    if not ok:
        print('FAILED', key)
