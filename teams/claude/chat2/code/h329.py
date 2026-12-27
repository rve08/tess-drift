import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/rv/et/a329.py').read().split("if __name__=='__main__':")[0])
for w in 'AB': K[w]=np.array([K[w][0],K[w][1],0.])   # only the straight clock; the lap moves eclipses by less than 10 minutes
R=[]
for q in csv.DictReader(open('astro/5843019985045477504_EPOCH_PHOTOMETRY.csv')):
    try:R.append([float(q['g_obs_time'])-1802.5,float(q['g_flux']),float(q['bp_flux'] or 'nan'),float(q['rp_flux'] or 'nan')])
    except ValueError: pass
R=np.array(sorted(R));t=R[:,0];print('Gaia visits',len(t),(2014.94+t.min()/365.25).round(2),(2014.94+t.max()/365.25).round(2))
LT,pT=loss(t,'T');LC,pC=loss(t,'C');inn=(LT>2e-4)|(LC>2e-4);G_=R[:,1]/np.median(R[~inn,1])
# known rhythms taken out with the outside points
def clean(y,fr=(1.36,1.42,1.58)):
    best=None
    X=[np.ones(len(t))]
    for f0 in fr:
        fs=np.arange(f0-.03,f0+.03,.0002);c=[]
        for ff in fs: XX=np.array(X+[np.cos(2*np.pi*ff*t),np.sin(2*np.pi*ff*t)]).T;q=np.linalg.lstsq(XX[~inn],y[~inn],rcond=None)[0];c.append(((y-XX@q)[~inn]**2).sum())
        ff=fs[int(np.argmin(c))];X+=[np.cos(2*np.pi*ff*t),np.sin(2*np.pi*ff*t)]
    XX=np.array(X).T;q=np.linalg.lstsq(XX[~inn],y[~inn],rcond=None)[0];dof=max(1,(~inn).sum()-13);return y-XX@q,np.sqrt(((y-XX@q)[~inn]**2).sum()/dof)
for lab,y in(('as measured',G_-1),):
    s0=1.48*np.median(abs(y[~inn]));print(lab,'scatter outside %.4f'%s0)
    c,sc=clean(y);print('after removing three rhythms (few points, honest noise) %.4f'%sc)
for k in np.where(inn)[0]: print('  %.2f A phase %.3f B phase %.3f | Gaia %.2f%% | tipping: A %.2f B %.2f | as 2019: A %.2f B %.2f'%(2014.94+t[k]/365.25,(t[k]-TA)/PA%1,(t[k]-TB)/PB%1,-100*(G_[k]-1),100*pT['A'][k],100*pT['B'][k],100*pC['A'][k],100*pC['B'][k]))
s=max(s0,.002)
for nme,M in(('tipping',LT),('as in 2019',LC),('none',0*LT)): print(nme,'chi2 %.1f'%((((1-G_)-M)[inn]/s)**2).sum(),'for',inn.sum())
M=LT[inn];print('size of the forecast %.2f +- %.2f'%((M*(1-G_[inn])).sum()/(M*M).sum(),s/np.sqrt((M*M).sum())))
# start of A's eclipses, forecast
st=[];fc={y:[] for y in(2027.5,2029.,2031.)}
for q in list(BS)+[p]:
    i=np.degrees(np.arccos(q[8:8+n]));c=np.polyfit(yrs-2022,i,1);st.append(2022+(np.degrees(np.arccos(q[0]))-c[1])/c[0])
    for y in fc:
        o1=[]
        for w,a in(('A',0),('B',1)): rs=q[a];k,l1,l2=q[2+3*a:5+3*a];r1=rs/(1+k);ti=tilt(w,y,q);v=lost(np.array([0.,.5]),np.cos(np.radians(ti)),r1,rs-r1,PA if w=='A' else PB);o1+=[l1*v[0][0],l2*v[1][1]]
        fc[y].append(o1)
print("start of A's eclipses (straight line): %.1f +- %.1f"%(np.mean(st),np.std(st)))
for y in fc: v=100*np.array(fc[y]);print(y,'depth (own light, 30-min): A main %.2f+-%.2f second %.2f+-%.2f, B main %.2f+-%.2f second %.2f+-%.2f'%tuple(x for j in range(4) for x in(v[:,j].mean(),v[:,j].std())))
