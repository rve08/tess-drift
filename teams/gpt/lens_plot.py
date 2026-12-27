from pathlib import Path
import csv
from html import escape
import numpy as np
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import pymupdf
data=Path('cache/length/vet')
c=Canvas('length_figure.pdf',pagesize=(940,580))
def txt(x,y,s,size=11,bold=False,color='#213648',align='l'):
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.setFillColor(HexColor(color))
    {'l':c.drawString,'m':c.drawCentredString,'r':c.drawRightString}[align](x,580-y,s)
def line(x,y,a,b,color='#dce2e5',w=1):
    c.setStrokeColor(HexColor(color));c.setLineWidth(w);c.line(x,580-y,a,580-b)
def dot(x,y,color,filled):
    c.setLineWidth(1.5);c.setStrokeColor(HexColor(color));c.setFillColor(HexColor(color) if filled else HexColor('#ffffff'));c.circle(x,580-y,3.8,stroke=1,fill=1)
txt(36,33,'TESS    /    ECLIPSE DURATION                                            2019 - 2026',10,True,'#12665e')
txt(36,68,'How long each eclipse lasts at half depth',25,True)
txt(36,92,'TESS raw aperture photometry. Each point is a season. Error bars include scatter and a 0.5% minimum uncertainty.',12)
for i,(tic,note) in enumerate([('303874203','Both grow longer'),('227590969','Early primary uncertain'),('11470093','Opposite trends below the cut')]):
    x0=64+i*298
    txt(x0+108,127,'TIC '+tic,16,True,align='m')
    txt(x0+108,146,note,11,False,'#435566',align='m')
    for j in [0,1]:
        path=data/(tic+'.seasons.csv')
        rows=[r for r in csv.DictReader(open(path)) if int(r['ap'])==1 and int(r['dip'])==j]
        xx=np.array([float(r['btjd']) for r in rows]);yy=np.array([float(r['width']) for r in rows]);ee=np.array([float(r['se']) for r in rows])
        center=round((yy.min()+yy.max())/4)*2
        span=max(8,np.ceil(max(abs(yy-center)+ee)/2)*2)
        xc=lambda t:x0+215*(t-1470)/2820
        y0=238+j*175
        yc=lambda v:y0-58*(v-center)/span
        color=['#006c62','#aa4927'][j]
        for v in [center-span,center,center+span]:
            line(x0,yc(v),x0+215,yc(v))
            txt(x0-8,yc(v)+3,str(int(v)),10,False,'#536474','r')
        for k in range(len(rows)):
            x=xc(xx[k]);y=yc(yy[k]);a=yc(yy[k]+ee[k]);b=yc(yy[k]-ee[k])
            if k:line(xc(xx[k-1]),yc(yy[k-1]),x,y,color,1.3)
            line(x,a,x,b,color,1.2);line(x-3,a,x+3,a,color);line(x-3,b,x+3,b,color)
            dot(x,y,color,True)
        txt(x0,168+j*175,['PRIMARY   /   MINUTES','SECONDARY   /   MINUTES'][j],9,True,color)
        if j==1:
            for year in [2019,2021,2023,2025]:
                x=xc((year-2015)*365.25+23.5)
                txt(x,493,str(year),10,False,'#536474','m')
line(36,517,904,517)
txt(36,539,'Independent raw-flux check',11,True)
txt(36,559,'Each panel uses its own vertical scale. The main search used two apertures. The final column shows a near miss.',11)
c.save()
doc=pymupdf.open('length_figure.pdf');doc[0].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save('length_figure.png')
