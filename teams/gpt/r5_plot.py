"""Plot measured sector delays and transit velocities against the TESS orbit."""
from r5_external import *
from xml.etree import ElementTree as ET
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="765" viewBox="0 0 1120 765"><title>TESS eclipse times and Gaia DR4 velocities folded by the timing orbit</title><rect width="100%" height="100%" fill="white"/><g font-family="Segoe UI,Arial,sans-serif" fill="#192d49">']
def label(x,y,s,size=14,anchor='start',color='#192d49',weight=400):
    out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-size="{size}" fill="{color}">{s}</text>')
def line(x1,y1,x2,y2,c,w=1):
    out.append(f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{c}" stroke-width="{w}"/>')
def dot(x,y,c,box=False):
    if box:out.append(f'<rect x="{x-4}" y="{y-4}" width="8" height="8" fill="{c}" stroke="white"/>')
    else:out.append(f'<circle cx="{x}" cy="{y}" r="4.3" fill="{c}" stroke="white"/>')
label(50,37,'Two independent checks on the outer orbit',25,weight=650)
blue='#006996';orange='#cc570d';purple='#733aa6';grey='#44536d'
for xx,c,name,box in [(54,blue,'Primary',False),(166,orange,'Secondary',False),(302,grey,'Full-frame sector',True),(490,purple,'Gaia velocity',False)]:
    dot(xx,67,c,box);label(xx+12,72,name)
line(665,67,699,67,grey,2.4);label(710,72,'TESS orbit with fitted velocity scale')
for j,tic in enumerate(ids):
    d=read('r5_fits_'+tic+'.csv')[0]
    p,e,tp=[float(d[k]) for k in ('P_d','e','Tperi_btjd')]
    m=Fit(tic,combined(tic));q=[m.span/p,e,(m.epoch-tp)/p]
    c=m.solve(q,True)[-1]
    model=orbit(tic,m)
    ph=np.linspace(-.2,.8,501)
    t,y,err=rvdata(tic)
    oc,vel=model(t)
    angle=TAU*(t-float(diag[tic]['p'])-oc/86400)/float(diag[tic]['period'])
    u=np.hypot(err,[2,5][j]);X=np.column_stack([np.ones_like(t),np.sin(angle),np.cos(angle)])
    coef=linefit=np.linalg.lstsq(np.column_stack([X,vel])/u[:,None],y/u,rcond=None)[0]
    left=78+544*j;right=left+465
    label(left,114,f'TIC {tic}    /    {p:.1f} days',19,weight=650)
    for panel in [0,1]:
        top=164+295*panel
        label(left,top-12,['Eclipse delay (seconds)','Velocity after inner orbit subtraction (km/s)'][panel],15)
        low,high,step=((-500,500,200) if not panel else (-32,24,10))
        fx=lambda a:left+465*(a+.2)
        fy=lambda a:top+213*(high-a)/(high-low)
        for h in np.arange(-.2,.81,.2):
            line(fx(h),top,fx(h),top+213,'#d7e0ea')
            label(fx(h),top+233,f'{round(h,1):g}',13,'middle')
        for h in range(-2*step,2*step+1,step):
            line(left,fy(h),right,fy(h),'#9cabb9' if h==0 else '#d7e0ea')
            label(left-11,fy(h)+5,str(h),13,'end')
        E=kepler(TAU*ph,e)
        if panel:
            curve=model(tp+p*ph)[1]*coef[-1]
            data=y-X@coef[:-1];unc=u;tt=t
        else:
            curve=c[-2]*np.cos(E)+c[-1]*np.sin(E)
            data=m.y-m.X@c[:-2];unc=1/m.w;tt=m.t
        assert min(data-unc)>=low and max(data+unc)<=high
        pts=' '.join(f'{fx(x):.2f},{fy(z):.2f}' for x,z in zip(ph,curve))
        out.append(f'<polyline points="{pts}" stroke="{grey}" stroke-width="2.1" fill="none"/>')
        for i,(h,b,s) in enumerate(zip(((tt-tp)/p+.2)%1-.2,data,unc)):
            col=purple if panel else orange if m.s[i] else blue
            line(fx(h),fy(b-s),fx(h),fy(b+s),col,1.3)
            dot(fx(h),fy(b),col,not panel and m.rows[i]['source']=='qlp')
label(560,730,'Outer phase from periastron',15,'middle')
label(560,754,'The velocity curves use the timing shape. The signed scale is fitted separately in each system.',14,'middle',grey)
out.append('</g></svg>')
doc=''.join(out)
ET.fromstring(doc)
(base/'r5_evidence.svg').write_text(doc,encoding='utf-8')
