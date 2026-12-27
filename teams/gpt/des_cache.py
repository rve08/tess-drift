from des_get import *
def existing():
    ids=set(r['source_id'] for r in pick())
    found={}
    for root,dirs,files in os.walk('..'):
        dirs[:]=[s for s in dirs if not s.startswith('.')]
        if 'cache' not in root:continue
        for f in files:
            if not f.endswith(('.csv','.csv.gz','.fits')):continue
            if f.endswith('.fits'):
                if f.endswith(('_lc.fits','_llc.fits')):found[f]=str(Path(root)/f)
                continue
            s=next((x for x in re.findall('[0-9]{15,20}',f) if x in ids),None)
            if s and not f.endswith('.gz'):
                file=Path(root)/f
                with open(file,'rb') as h:head=h.readline()[:3000]
                for k,sub in zip(kinds,[b'g_obs_time' if False else b'scan_pos_angle',b'g_obs_time']):
                    if sub in head:found[s+'_'+k]=str(file)
    (D/'found.json').write_text(json.dumps(found))
    print(len(found),collections.Counter(k.split('_')[-1] for k in found if 'EPOCH' in k))
if __name__=='__main__':existing()
