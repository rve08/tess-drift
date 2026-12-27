"""Print-friendly orbital comparison. Each line uses its own nuisance ephemeris or gamma."""
from r6_fit import *
from xml.etree import ElementTree as ET
jit=jitfit()
jo,to,ro=triple(jit,sample=full)
sig=noise(jit)
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="704" viewBox="0 0 1040 704"><title>TIC 32000625. Shared orbit and independent fits at the observation dates</title><rect width="100%" height="100%" fill="white"/><g font-family="Segoe UI,Arial,sans-serif" fill="#192d49">']
def label(x,y,s,size=14,anchor='start',color='#192d49',weight=400):
    out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-size="{size}" fill="{color}">{s}</text>')
def line(x1,y1,x2,y2,c,w=1,dash='none'):
    out.append(f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
def dot(x,y,c,box=False):
    if box:out.append(f'<rect x="{x-3.6}" y="{y-3.6}" width="7.2" height="7.2" fill="{c}" stroke="white" stroke-width=".6"/>')
    else:out.append(f'<circle cx="{x}" cy="{y}" r="4.3" fill="{c}" stroke="white" stroke-width=".6"/>')
navy='#18314c';grey='#8e7883';blue='#007b93';orange='#ca5800';purple='#765593'
label(68,32,'TIC 32000625   /   One orbit fitted to two datasets',24,weight=650)
line(74,61,110,61,navy,2.4);label(121,66,'Shared orbit')
line(241,61,276,61,grey,2.4,'6 4');label(285,66,'Separate fit')
for x,name,color,box in [(436,'Primary',blue,False),(564,'Secondary',orange,True),(720,'Gaia velocity',purple,False)]:
    dot(x,61,color,box);label(x+13,66,name)
def curve(o,tt,rv):
    p,e,tp,w,a,k=o['q'];co=o['co']
    E=kepler(TAU*(tt-tp)/p,e);b=np.sqrt(1-e*e)
    if rv:
        return co[-1]-k*((np.cos(E)-e)*np.cos(w)-b*np.sin(E)*np.sin(w))/(1-e*np.cos(E))-k*e*np.cos(w)
    return co[0]+co[1]*(tt-tess.epoch)/tess.span+a*((np.cos(E)-e)*np.sin(w)+b*np.sin(E)*np.cos(w))
for panel in (0,1):
    y0=108+294*panel
    lo,hi,low,high,ticks,values=[(1200,4200,-520,570,range(1200,4201,500),range(-400,401,200)),(-200,2000,-30,39,range(-200,2001,200),range(-20,31,10))][panel]
    fx=lambda v:80+924*(v-lo)/(hi-lo)
    fy=lambda v:y0+214*(high-v)/(high-low)
    label(80,y0-12,['TESS eclipse delays relative to the original linear clock (s)','Gaia DR4 radial velocities (km/s)'][panel],16,weight=600)
    for h in ticks:
        line(fx(h),y0,fx(h),y0+214,'#e1e7eb')
        label(fx(h),y0+234,str(h),13,'middle')
    for h in values:
        line(80,fy(h),1004,fy(h),'#b2c0c9' if h==0 else '#e1e7eb')
        label(68,fy(h)+4,str(h),13,'end')
    for fit,stroke,style in [(to if panel==0 else ro,grey,'7 4'),(jo,navy,'none')]:
        ts=np.linspace(lo,hi,1401)
        v=curve(fit,ts,panel)
        assert v.min()>=low and v.max()<=high,(v.min(),v.max())
        pts=' '.join(f'{fx(u):.1f},{fy(z):.1f}' for u,z in zip(ts,v))
        out.append(f'<polyline points="{pts}" stroke="{stroke}" stroke-width="2.2" stroke-dasharray="{style}" fill="none"/>')
    for i in np.flatnonzero((kind==2)==panel):
        v=y[i]-jo['co'][2]*(kind[i]==1)
        x=fx(t[i]);color=[blue,orange,purple][kind[i]]
        line(x,fy(v-sig[i]),x,fy(v+sig[i]),color,1.5)
        dot(x,fy(v),color,kind[i]==1)
label(542,666,'Barycentric Julian date (TDB) − 2457000     •     The two panels span different dates.',14,'middle')
label(542,690,'The fitted secondary offset is removed. Error bars include estimated extra scatter.',14,'middle')
out.append('</g></svg>')
doc=''.join(out)
ET.fromstring(doc)
(base/'r6_orbit.svg').write_text(doc,encoding='utf-8')
