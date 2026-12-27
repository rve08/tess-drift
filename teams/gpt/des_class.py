from des_eval import *
def annotate():
    rows=list(csv.DictReader(open('the_desert.csv')))
    orbits=allrows()
    alt={'50794269':4.10,'353979585':6.20,'332775189':13.7,'382047529':8.55,'336871935':4.43}
    slow={'281602300':116.62,'238713658':61.790}
    preferred={r['source_id']:r for r in short}
    audit=[]
    for r in orbits:
        s=r['source_id']
        if s not in preferred:continue
        audit.append(dict(source_id=s,tic=data[s]['tic'],table=r['table'],kind=r['solution_type'],P=r['period'],significance=r['significance'],preferred=int(r==preferred[s])))
    write('desert_orbits.csv',audit)
    for r in rows:
        u=r['tic'];s=r['source_id']
        own=(r['own']=='1' or u in slow)
        r['own']=int(own)
        r['revised_period_d']=slow.get(u,alt.get(u,''))
        r['identification']='slow EB' if own else 'wrong inner period' if u in alt else 'fast pair'
        r['shape']='likely contact' if r['contact']==r['continuous']=='1' else ('contact candidate' if r['contact']=='1' else 'broad uncertain' if r['broad']=='1' else 'close or detached')
        if own or u in alt:r['shape']='excluded'
        r['nss_alternatives']=' '.join(f"{z['kind']}={float(z['P']):.4f}" for z in audit if z['source_id']==s and not z['preferred'])
        r['harmonic_flag']=int(abs(num(r,'P')/num(r,'pin')-round(num(r,'P')/num(r,'pin')))<.02)
        warnings=[]
        if num(r,'window')>.35 and num(r,'window_p',1)<.05:warnings.append('sampling')
        if num(r,'scan_corr')>.5 and num(r,'scan_p',1)<.05:warnings.append('angle')
        if u in ['358550446','23074502']:warnings.append('long alternative')
        if 'ScanAngle' in r['kind']:warnings.append('scan RV')
        r['warning']=' '.join(warnings)
        r['signed_G_scale']=num(r,'fitG_s')/num(r,'K_s') if r['zG'] else ''
        r['G_support']=int(bool(r['zG']) and abs(num(r,'zG'))>=4 and num(r,'pG',1)<=.01 and num(r,'gaia_stable') and 1/3<=abs(num(r,'signed_G_scale'))<=3)
        r['result']='excluded' if r['shape']=='excluded' else ('timed' if r['strong']=='1' else ('Gaia clock' if r['G_support'] else ('suggestive' if r['match']=='1' else 'unresolved')))
        if r['result'] in ['timed','Gaia clock'] and warnings:r['result']+=' check'
    write('the_desert.csv',rows)
    print(collections.Counter(a['result'] for a in rows))
    print(collections.Counter(a['shape'] for a in rows))
    print('coverage',[(k,sum(bool(r[k]) for r in rows)) for k in ['nG','n_scan','zT']])
    for sel in [rows,[r for r in rows if r['shape']!='excluded'],[r for r in rows if r['shape']=='likely contact']]:
        print(len(sel),[(k,round(sum(num(r,k) for r in sel),3)) for k in ['strong','swap_strong','match','swap_match','eligible','injection','G_support']])
    print('warnings',[(r['tic'],r['warning'],r['result']) for r in rows if r['warning']])
    print('G',[(r['tic'],round(num(r,'zG'),2),round(num(r,'signed_G_scale'),2),r['result']) for r in rows if abs(num(r,'zG'))>=3])
    print('weak fold',[(r['tic'],round(num(r,'fastR'),2),r['shape']) for r in rows if r['nG'] and num(r,'fastR')<.5])
    print('own',[(r['tic'],r['shape']) for r in rows if r['own']])
if __name__=='__main__':annotate()
