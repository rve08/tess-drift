
from pl import *
def read3(j,ap=0,gr='AB'):
    """nightly points per ASAS-3 field; first catalogue entry within 20 arcsec of the star"""
    R=[];q=S['vela'][j];ra,de=float(q['ra_deg']),float(q['dec_deg']);ds=-1;cur=None;use=False;miss=[]
    for l in open(D+f'asas3_{j:02d}.txt'):
        if l.startswith('#dataset'): ds=l.split(';')[1].split()[1];sub=l;ra0=None
        elif l.startswith('#ra='): ra0=float(l.split()[1])*15
        elif l.startswith('#dec='): de0=float(l.split()[1]);sep=3600*np.hypot((ra0-ra)*np.cos(np.radians(de)),de0-de);use=sep<20
        elif l[0]!='#' and use:
            w=l.split()
            if len(w)<13: continue
            m=float(w[1+ap]);e=float(w[6+ap]);t=float(w[0])+2450000
            if m>29: miss.append((t,ds,w[11]));continue
            if w[11] in gr: R.append((t,ds,m,e))
    N={}
    for t,f,m,e in R: N.setdefault((f,int(t)),[]).append((t,m,e))
    K=sorted(N,key=lambda k:N[k][0][0]);jd=np.array([np.mean([x[0] for x in N[k]]) for k in K]);d=np.array([np.median([x[1] for x in N[k]]) for k in K]);s=np.array([k[0] for k in K]);w=np.zeros(len(K));keep=np.zeros(len(K),bool)
    for f in np.unique(s):
        i=s==f
        if i.sum()<8: continue
        keep|=i;d[i]-=np.median(d[i]);w[i]=1/max(.03,1.4826*np.median(abs(d[i])))
    return prep(dict(jd=jd[keep],d=d[keep],s=s[keep],w=w[keep])),miss,np.median([r[2] for r in R])
