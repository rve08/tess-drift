import sys,time,csv,io,glob,os,numpy as np; sys.path[:0]=['/home/claude/work/sp/tpl','/home/claude/work/sp']; from tap import q
H={r['tic']:r for r in csv.DictReader(open('/home/claude/work/hunt/hunt_stars.csv'))}; W=[os.path.basename(f)[:-4] for f in glob.glob('/home/claude/work/hunt/out3/times/*.csv')]
def Q(s):
    for k in range(7):
        try: c,x=q(s,120)
        except Exception as e: c,x=0,str(e)[:80]
        if c in(200,400): return x
        time.sleep(4)
    return ''
out=open('nss_hunt3.csv','w'); hd=False
for i in range(0,len(W),40):
    w=' OR '.join('(ra BETWEEN %.5f AND %.5f AND dec BETWEEN %.5f AND %.5f)'%(float(H[t]['ra'])-.0008/np.cos(np.radians(float(H[t]['dec']))),float(H[t]['ra'])+.0008/np.cos(np.radians(float(H[t]['dec']))),float(H[t]['dec'])-.0008,float(H[t]['dec'])+.0008) for t in W[i:i+40])
    x=Q("SELECT source_id,ra,dec,solution_type,period,period_error,eccentricity,eccentricity_error,t_periastron,arg_periastron,inclination,inclination_error,semi_major_axis,parallax,significance FROM gaiadr4.nss_two_body_orbit WHERE "+w)
    if not x: print('failed',i); continue
    for r in csv.DictReader(io.StringIO(x)):
        d=[(np.hypot((float(H[t]['ra'])-float(r['ra']))*np.cos(np.radians(float(r['dec']))),float(H[t]['dec'])-float(r['dec']))*3600,t) for t in W[i:i+40]]; t=min(d)[1]
        if not hd: out.write('tic,P_eclipse,'+','.join(r)+'\n'); hd=True
        out.write(t+','+H[t]['period_d']+','+','.join(r.values())+'\n')
        if float(r['period'] or 0)>3*float(H[t]['period_d']): print(t,H[t]['period_d'],r['solution_type'],r['period'][:8],'+-',r['period_error'][:5],'e',r['eccentricity'][:5],'i',r['inclination'][:5],'sig',r['significance'][:5],flush=True)
