import sys;sys.path.insert(0,'code')
from k3087b import *
import gq,time
from gfold import rd
for k in range(5):
    r=gq.q(f"SELECT source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{de},0.0125)) AND phot_g_mean_mag<15.5")
    if not isinstance(r,str):break
    time.sleep(5)
print('---- neighbours');r['E']=(r.ra-ra)*np.cos(np.radians(de))*3600;r['N']=(r.dec-de)*3600;print(r[['phot_g_mean_mag','E','N']].round(1).sort_values('phot_g_mean_mag').to_string())
# difference between the place of the light and the coordinates: centre of the star itself
for s,(T,y,P,xy,w,_,_) in O.items():
    M=np.median(P,0);X=np.arange(M.shape[1]);k=(slice(int(round(xy[1]))-1,int(round(xy[1]))+2),slice(int(round(xy[0]))-1,int(round(xy[0]))+2));m=M[k]-np.percentile(M,30);Y,Xg=np.mgrid[k];print('s%d star light centred %.2f %.2f pixels from the catalogue place'%(s,(m*Xg).sum()/m.sum()-xy[0],(m*Y).sum()/m.sum()-xy[1]))
# folded limit in the late sectors, any phase, periods within 1%
for n,P0 in(('A',PA),('B',PB)):
    for tag,ss in(('2023',(65,)),('2026',(102,103))):
        t=np.concatenate([W[(65,102,103).index(s)][0] for s in ss]);z=np.concatenate([W[(65,102,103).index(s)][1] for s in ss]);g=np.isfinite(z)&~((t>4170.5)&(t<4172.3));t,z=t[g],z[g];b=[]
        for P_ in P0*np.linspace(.99,1.01,41):
            x=((t-t[0])/P_)%1
            for c in np.arange(0,1,.004):
                i=abs((x-c+.5)%1-.5)*P_*24<1.6
                if i.sum()>=6:b.append((1-z[i].mean(),P_,c,i.sum()))
        print(n,tag,'deepest folded 3-hour dip %.3f%% (P %.4f, %d points)'%(100*max(b)[0],max(b)[1],max(b)[3]))
g=rd('308731030');t,f,e=g.T;y=f/np.median(f);R=np.load('out/k3087_dips.npy');
# early clocks: B from 1605.8293..., A
B1=np.array([1605.8293,1617.0059,2342.8616,2354.0291]);nb=np.round((B1-1605.8293)/11.1670);pb=np.polyfit(nb,B1,1);B2=np.array([1622.5446,2337.2464,2348.3975,2359.5702]);n2=np.round((B2-1622.5446)/11.167);p2=np.polyfit(n2,B2,1);print('B main',pb,'resid h',((B1-np.polyval(pb,nb))*24).round(2),'| second',p2,((B2-np.polyval(p2,n2))*24).round(2))
A1=np.array([1601.7048,1618.1549,2341.3893,2349.6040,2357.8231]);na=np.round((A1-1601.7048)/8.2186);pa=np.polyfit(na,A1,1);A2=np.array([2345.4979,2353.7172]);print('A main',pa,((A1-np.polyval(pa,na))*24).round(2))
off=lambda t,c,P:((t-c)/P+.5)%1*P-.5*P
print('Gaia',len(y),'scatter %.4f'%(1.48*np.median(abs(y-1))))
for j in np.argsort(y)[:10]:print('  %.2f %.3f hours from B main %.1f B second %.1f A main %.1f A second %.1f'%(t[j],y[j],*[24*off(t[j],c,P) for c,P in((pb[1],pb[0]),(p2[1],p2[0]),(pa[1],pa[0]),(2345.4979,pa[0]))]))
