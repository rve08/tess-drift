import sys;sys.path.insert(0,'/home/claude/rv/et');sys.path.insert(0,'/home/claude/rv');from tri3 import *;from lib import tap
m=M('102929927','1121970222222273280');H=np.load('tri3_102929927.npy')
def orb(h,qp,yr):
    t=(np.asarray(yr)-2014.94)*365.25;P,e,tp,w,O=h[:5];E=E_((T2*(t-tp)/P)%T2,e);X=np.cos(E)-e;Z=np.sqrt(1-e*e)*np.sin(E);u=X*np.cos(w)-Z*np.sin(w);v=X*np.sin(w)+Z*np.cos(w);return u*np.sin(O)*qp[5]+v*np.cos(O)*qp[6],u*np.cos(O)*qp[5]-v*np.sin(O)*qp[6]
V={k:[] for k in('com','dr1','dr2','dr3','dr4','long')}
for h in H[::max(1,len(H)//150)]:
    q=m.parts(h[:5])[5];V['com'].append(q[3:5])
    for k,(a,b) in dict(dr1=(2014.56,2015.71),dr2=(2014.56,2016.39),dr3=(2014.56,2017.4),dr4=(2014.56,2020.05)).items(): y=np.linspace(a,b,60);ea,no=orb(h,q,y);V[k].append((q[3]+np.polyfit(y,ea,1)[0],q[4]+np.polyfit(y,no,1)[0]))
    ea,no=orb(h,q,np.linspace(2014.6,2015.7,12));e1,n1=orb(h,q,[1991.4]);V['long'].append((q[3]+(ea.mean()-e1[0])/23.7,q[4]+(no.mean()-n1[0])/23.7))
for k,v in V.items(): v=np.array(v);print(k,'%.2f +- %.2f  %.2f +- %.2f'%(v[:,0].mean(),v[:,0].std(),v[:,1].mean(),v[:,1].std()))
ra,de=131.9288915,71.2601400
for t,c,w in(('gaiadr1.tgas_source','ra,dec,ref_epoch,pmra,pmra_error,pmdec,pmdec_error,parallax,astrometric_excess_noise','ra,dec'),('gaiadr2.gaia_source','ra,dec,ref_epoch,pmra,pmra_error,pmdec,pmdec_error,parallax,phot_g_mean_mag','ra,dec'),('gaiadr3.gaia_source','ra,dec,ref_epoch,pmra,pmra_error,pmdec,pmdec_error,parallax,phot_g_mean_mag','ra,dec'),('public.tycho2','ra_deg,de_deg,e_ra_deg,e_de_deg,ep_ra1990,ep_de1990,pm_ra,pm_de,e_pm_ra,e_pm_de,ep_ra_m,ep_de_m','ra_deg,de_deg')):
    try:
        for x in tap(f"SELECT {c} FROM {t} WHERE 1=CONTAINS(POINT({w}),CIRCLE({ra},{de},0.002))",tries=3)[:3]: print(t,x)
    except SystemExit as e: print(t,str(e)[:80])
