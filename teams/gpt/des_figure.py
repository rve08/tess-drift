from des_eval import *
import pymupdf,io
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
W,H=932,538
out=io.BytesIO();c=Canvas(out,pagesize=(W,H))
navy='#163246';blue='#22637E';teal='#007963';pale='#CFDFE8';muted='#455F70';grid='#D9E5E8';orange='#BB4A20'
def txt(x,y,s,size=11,col=navy,b=False,align='left'):
    c.setFillColor(HexColor(col));c.setFont('Helvetica-Bold' if b else 'Helvetica',size)
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,H-y,str(s))
def line(x,y,x1,y1,color=grid,w=1):
    c.setStrokeColor(HexColor(color));c.setLineWidth(w);c.line(x,H-y,x1,H-y1)
def box(x,y,a,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,a,h,stroke=0,fill=1)
box(0,0,W,H,'#FFFFFF')
txt(36,40,'Likely contact pairs have companions inside the proposed gap',24,navy,True)
txt(36,65,'Gaia DR4 and TESS    /    Inner periods 0.2-0.6 days    /    Candidate contact systems selected by width, depth, colour and size',12,muted)
line(35,82,898,82)
txt(36,114,'A    Fewer short orbits than expected',15,navy,True)
txt(36,134,'Gaia Orbital solutions only, 40-150 days',11,muted)
rows0=[r for r in csv.DictReader(open('desert_transfer.csv')) if r['sample']=='contact' and float(r['donor_min'])==150 and float(r['donor_max'])==365.25 and float(r['threshold'])==5][:3]
top=183;bottom=418
for i in [0,30,60,90,120]:
    y=bottom-i*1.82;line(63,y,429,y);txt(53,y+4,i,10,muted,False,'right')
for j,r in enumerate(rows0):
    x=122+123*j
    for v,dx,col in [(float(r['projection']),-21,pale),(float(r['observed']),21,teal)]:
        h=v*1.82;box(x+dx-19,bottom-h,38,h,col)
        txt(x+dx,bottom-h-7,round(v),12,navy,True,'center')
    txt(x,439,str(int(float(r['pmin'])))+'-'+str(int(float(r['pmax']))),11,navy,True,'center')
txt(240,459,'Outer period (days)',11,muted,False,'center')
box(65,151,12,10,pale);txt(83,160,'Projected from 150-365 days',10)
box(272,151,12,10,teal);txt(291,160,'Observed',10)
line(459,101,459,462)
txt(480,114,'B    Two eclipse clocks follow Gaia',15,navy,True)
txt(480,134,'TESS delays in seconds, after removing a linear trend',11,muted)
res={r['tic']:r for r in csv.DictReader(open('the_desert.csv'))}
for j,tic in enumerate(['207496306','141621375']):
    row=res[tic];s=row['source_id'];r=next(r for r in short if r['source_id']==s)
    o=np.array([orbit(r)]);p,e,tp,w,K=o[0]
    t,k,dt,err,h4,e4=np.loadtxt(D/(s+'.times')).T
    A=np.c_[np.ones(len(t)),t-t.mean()]
    shape=template(t,o)[0];coef=float(row['fitT_s'])
    y=dt-A@ls(A,dt-shape*coef)
    y-=coef*1.5*e*np.sin(w)*(-1)
    ph=(t-tp)%p/p;centre=224+j*154
    txt(482,centre-62,'TIC '+tic+'    /    '+str(round(p,2))+' d',11,navy,True)
    unit=.51 if not j else .92
    for val in ([-80,0,80] if j==0 else [-40,0,40]):
        line(524,centre-val*unit,889,centre-val*unit)
        txt(514,centre-val*unit+4,val,10,muted,False,'right')
    for m in range(13):
        a,b=m/13,(m+1)/13;v=(ph>=a)&(ph<b)
        if not v.any():continue
        x=524+365*np.median(ph[v]);oy=centre-np.median(y[v])*unit
        er=unit*max(3,mad(y[v]))/np.sqrt(sum(v))
        line(x,oy-er,x,oy+er,teal,1.3);c.setFillColor(HexColor(teal));c.circle(x,H-oy,3,fill=1,stroke=0)
    q=np.linspace(0,1,160);yy=centre-unit*coef*(template(tp+q*p,o)[0]+1.5*e*np.sin(w))
    for a,b,y1,y2 in zip(q,q[1:],yy,yy[1:]):line(524+a*365,y1,524+b*365,y2,orange,1.8)
for i in range(5):txt(524+365*i/4,440,str(i/4),10,muted,False,'center')
txt(711,459,'Gaia orbital phase from periastron',11,muted,False,'center')
box(34,476,863,43,'#EFF5F6')
txt(44,493,'A. Projection assumes equal numbers per log period and applies Gaia axis and parallax cuts. Other selection effects remain.',10.7)
txt(44,509,'B. Points are phase-bin medians with scatter errors. Lines use the Gaia orbit with the signed amplitude fitted to TESS.',10.7)
c.showPage();c.save()
doc=pymupdf.open(stream=out.getvalue(),filetype='pdf')
doc[0].get_pixmap(matrix=pymupdf.Matrix(2,2)).save('desert_figure.png')
doc[0].get_pixmap().save(str(D/'preview.png'))
