"""where does the far-ultraviolet light of a star sit? GALEX count pictures (MAST), frame tied to other blue Gaia stars in the same picture"""
import json,urllib.request,urllib.parse,os,gzip,io,time,sys,numpy as np,pandas as pd
W='/home/claude/tess-drift/bulk/galex/'
def post(q,to=170):
    d=('request='+urllib.parse.quote(json.dumps(q))).encode(); err=''
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request('https://mast.stsci.edu/api/v0/invoke',data=d,headers={'Content-Type':'application/x-www-form-urlencoded'}),timeout=to).read())
        except Exception as e: err=repr(e); time.sleep(3)
    return {'err':err}
def dl(uri):
    f=W+uri.split('/')[-1]
    if os.path.exists(f) and os.path.getsize(f)>1e4: return f
    b=urllib.request.urlopen('https://mast.stsci.edu/api/v0.1/Download/file?uri='+urllib.parse.quote(uri,safe=':/'),timeout=120).read(); open(f,'wb').write(b); return f
def rd(f):
    b=gzip.open(f).read(); h={}; i=0
    while True:
        blk=b[i:i+2880]; i+=2880; end=False
        for k in range(36):
            c=blk[80*k:80*k+80].decode('ascii','replace')
            if c.startswith('END'): end=True; break
            if '=' in c[:10]: h[c[:8].strip()]=c[10:].split('/')[0].strip().strip("'").strip()
        if end: break
    n1,n2=int(h['NAXIS1']),int(h['NAXIS2']); bp=int(h['BITPIX']); dt={-32:'>f4',16:'>i2',32:'>i4',-64:'>f8'}[bp]; a=np.frombuffer(b[i:i+n1*n2*abs(bp)//8],dt).reshape(n2,n1).astype(float); return h,a*float(h.get('BSCALE',1))+float(h.get('BZERO',0))
def tap(q):
    d=urllib.parse.urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q}).encode()
    for k in range(8):
        try: return pd.read_csv(io.BytesIO(urllib.request.urlopen('https://gea.esac.esa.int/tap-server/tap/sync',data=d,timeout=60).read()))
        except Exception as e: err=e; time.sleep(5)
    raise err
def tan(ra,de,h):
    r0,d0=np.radians(float(h['CRVAL1'])),np.radians(float(h['CRVAL2'])); r,d=np.radians(ra),np.radians(de); c=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(r-r0); return float(h['CRPIX1'])-1+np.degrees(np.cos(d)*np.sin(r-r0)/c)/float(h['CDELT1']),float(h['CRPIX2'])-1+np.degrees((np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(r-r0))/c)/float(h['CDELT2'])
def cen(a,x,y,rad=4.,it=12):
    cx,cy=x,y
    for _ in range(it):
        i0,j0=int(round(cx)),int(round(cy)); yy,xx=np.mgrid[j0-12:j0+13,i0-12:i0+13]; s=a[max(j0-12,0):j0+13,max(i0-12,0):i0+13]
        if s.shape!=(25,25): return None
        r=np.hypot(xx-cx,yy-cy); bg=s[(r>8)&(r<12)].mean(); q=(s-bg)*np.exp(-r**2/2/1.6**2)*(r<rad); t=q.sum()
        if t<=0: return None
        cx,cy=cx+1.2*((q*xx).sum()/t-cx),cy+1.2*((q*yy).sum()/t-cy)
        if np.hypot(cx-x,cy-y)>4: return None
    return cx,cy,(s-bg)[r<rad].sum(),bg
def star(nm,sid,ra0,de0):
    a=post({'service':'Mast.Caom.Filtered.Position','format':'json','params':{'columns':'*','filters':[{'paramName':'obs_collection','values':['GALEX']}],'position':'%f, %f, 0.003'%(ra0,de0)}}); d=pd.DataFrame(a.get('data',[])); d=d[d.filters=='FUV'] if len(d) else d; print('\n%s: %d far-UV visits'%(nm,len(d)),a.get('err',''),flush=True)
    G=tap("SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(%f,%f,0.55)) AND phot_g_mean_mag<18.5 AND (bp_rp<0.75 OR source_id=%d)"%(ra0,de0,sid))
    for ob,te,tm in d[['obsid','t_exptime','t_min']].drop_duplicates('obsid').sort_values('t_exptime',ascending=False).head(3).itertuples(index=False):
        P=pd.DataFrame(post({'service':'Mast.Caom.Products','format':'json','params':{'obsid':int(ob)},'pagesize':2000,'page':1}).get('data',[]))
        if len(P)==0: print('  no list',ob); continue
        for u in P[P.productFilename.str.endswith('-fd-cnt.fits.gz')].dataURI.drop_duplicates().head(2):
            try: h,a=rd(dl(u))
            except Exception as e: print('  ',repr(e)[:150]); continue
            ep=2000+(tm-51544.5)/365.25; c1=float(h['CDELT1'])*3600; R=[]
            for g in G.itertuples():
                dt=ep-2016.; x,y=tan(g.ra+(0 if np.isnan(g.pmra) else g.pmra)*dt/3.6e6/np.cos(np.radians(g.dec)),g.dec+(0 if np.isnan(g.pmdec) else g.pmdec)*dt/3.6e6,h)
                if not (20<x<a.shape[1]-20 and 20<y<a.shape[0]-20): continue
                q=cen(a,x,y)
                if q and q[2]>20 and q[2]/np.sqrt(q[2]+50*max(q[3],0))>4.5: R.append((g.source_id,(q[0]-x)*c1,(q[1]-y)*abs(c1),q[2]))
            R=pd.DataFrame(R,columns=['id','E','N','cts']); o=R[R.id!=sid]; me=R[R.id==sid]
            if len(o)==0 or len(me)==0: print('   %s: other stars %d, this star %d'%(u.split('/')[-1],len(o),len(me))); continue
            sE,sN=1.48*np.median(abs(o.E-o.E.median())),1.48*np.median(abs(o.N-o.N.median())); er=np.sqrt(max(sE,sN,.25)**2/len(o)+2.2**2/me.cts.iloc[0]); print('   %s %.0f s, %.1f: far-UV light sits E %.2f N %.2f arcsec from the star, +- %.2f (%.0f counts; frame from %d stars, scatter %.2f %.2f)'%(u.split('/')[-1],te,ep,me.E.iloc[0]-o.E.median(),me.N.iloc[0]-o.N.median(),er,me.cts.iloc[0],len(o),sE,sN),flush=True)
if __name__=='__main__':
    x=pd.read_csv('/home/claude/tess-drift/bulk/fuv_excess.csv').set_index('source_id')
    for s in map(int,sys.argv[1:]):
        try: star('TIC %d'%x.loc[s].TIC,s,x.loc[s].ra_deg,x.loc[s].dec_deg)
        except Exception as e: print('failed',s,repr(e)[:200],flush=True)
