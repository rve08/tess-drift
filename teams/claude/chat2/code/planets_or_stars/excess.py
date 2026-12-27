"""turning left over after relativity and the stars' own tides, from own times and own stretch"""
from turn import *
RV=json.load(open(D+'rvorb.json'));N=20000
CL="""123951716 .003 .002|81741369 .02 .01|293225466 0 0|457579488 .01 .01|158330804 .032 .001|286310830 .02 .02|274182408 .06 .05|292357653 .02 .03|124282654 .008 .008|51629874 .04 .04|396170777 .05 .04|56023695 1.2 .7|253270207 .10 .09|82893635 .01 .01|146204045 .005 .003|283651681 .03 .03|61656788 .2 .1|444544588 .11 .06|139699256 .07 .04|252497283 .1 .1|196989952 .4 .2|167699456 .003 .008|343127696 .2 .1|115396972 .03 .02|399127035 .1 .1|355503224 .04 .02|95622298 .1 .1|64366964 5.9 1.5|291751499 .11 .08|198242678 .3 .3|84546771 .2 .1|167756615 .001 .001|441496809 .08 .09|165615442 .08 .09|121092916 .02 .02|342356517 .008 .009"""
CL={r.split()[0]:(float(r.split()[1]),float(r.split()[2])) for r in CL.split('|')}
O={};rng=np.random.default_rng(3)
for k in TAB:
    o=EC[k];P=o['P'];f=(o['p'][1]-o['p'][0])%1;_,_,_,el=shape(k);r=RV.get(k,{});src='lengths';es,ees=el,max(.03,.2*abs(el))
    if r.get('good') and (r['hi']-r['lo'])/4<max(.03,.15*abs(r['es'])) and r['sg']<9: 
        s2=max(.005,(r['hi']-r['lo'])/4);src='speeds'
        if abs(r['es']-el)<.1: w=1/s2**2,1/ees**2;es=(w[0]*r['es']+w[1]*el)/(w[0]+w[1]);ees=(w[0]+w[1])**-.5
        else: es,ees=r['es'],s2
    m=r['m'] if r.get('kind')=='two' and r.get('good') and min(r['m'])>.8 else None;Mt=sum(m) if m else mass(k)[0]*1.75;eM=.03*Mt if m else .15*Mt
    a,ea,sg,n,both,u,Nl=own(k);S=[]
    for i in range(300):
        e_=rng.normal(es,ees);
        try: c=solve(f,e_)
        except Exception: continue
        if not np.isfinite(c): continue
        e=min(.94,np.hypot(c,e_));w=np.arctan2(e_,c);d=(gap(e,w+1e-4)-gap(e,w-1e-4))/2e-4;tot=np.degrees(rng.normal(a,ea)/(d*P*86400))*1e3
        gr=360e3*3*9.871e-9*rng.normal(Mt,eM)**(2/3)/((P/365.25)**(2/3)*(1-e*e));cl=max(0,rng.normal(*CL[k]));S.append((tot,gr,cl,tot-gr-cl,e,d*P*86400*np.radians(gr+cl)*1e-3))
        if i>=299 and k in(): break
    S=np.array(S);q=lambda j:np.percentile(S[:,j],[16,50,84]);need=np.median(S[:,5]);sgn=(a-need)/np.hypot(ea,S[:,5].std())
    O[k]=dict(P=P,es=float(es),ees=float(ees),src=src,M=float(Mt),m=m,e=float(np.median(S[:,4])),tot=q(0).tolist(),gr=float(np.median(S[:,1])),cl=CL[k][0],ex=q(3).tolist(),lim=float(np.percentile(S[:,3],97.5)),drift=float(a),edrift=float(ea),natural=float(need),sig=float(sgn),paper=PT[k],pex=(TAB[k]['w'],TAB[k]['ew']),sect=u,both=both,laps=float(Nl))
    x=O[k];print(f"{k} e {x['e']:.2f} esinw {es:+.3f}+-{ees:.3f} {src} M {Mt:.1f}{'*' if m else ''} | drift {a:+.2f}+-{ea:.2f} s/lap, relativity+tides give {need:+.2f}: {sgn:+.1f} sigma | total {x['tot'][1]:.2f} ({x['tot'][0]:.2f}..{x['tot'][2]:.2f}) paper {PT[k][0]} | gr {x['gr']:.2f} cl {CL[k][0]} | left over {x['ex'][1]:.2f} ({x['ex'][0]:.2f}..{x['ex'][2]:.2f}) <{x['lim']:.2f} paper {TAB[k]['w']}+-{TAB[k]['ew']}")
json.dump(O,open(D+'excess.json','w'))
