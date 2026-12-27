"""Plot measured S77 residuals and nominal LP overlap windows. No interpolation across gaps."""
from r3_fit import *
from xml.etree import ElementTree as ET
def plot():
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="475" viewBox="0 0 1000 475" role="img"><title>LP 107-25, TESS sector 77 at nominal superior conjunction of C</title><rect width="100%" height="100%" fill="white"/><g font-family="Segoe UI,Arial,sans-serif" fill="#172f47">']
    def label(x,y,s,size=14,anchor='start',color='#172f47',weight=400):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" font-size="{size}" fill="{color}">{s}</text>')
    def line(x1,y1,x2,y2,c,w=1):
        out.append(f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{c}" stroke-width="{w}"/>')
    def band(x1,x2,y1,y2,c):
        out.append(f'<rect x="{x1}" width="{x2-x1}" y="{y1}" height="{y2-y1}" fill="{c}"/>')
    label(64,36,'LP 107-25   /   TESS sector 77',23,weight=650)
    label(64,62,'Flux after subtracting the inner binary template, in parts per thousand. Each point covers 20 minutes.')
    left=75;right=962
    x=lambda t:left+(right-left)*(t-3416.8)/1.2
    y=lambda v:242-v*12
    band(left,x(3417.15056),98,386,'#e6eaf0')
    for start,end in [(3416.85,3416.957),(3417.0653,3417.1764),(3417.4611,3417.5445),(3417.75,3417.8313)]:
        band(x(start),x(end),98,386,'#deeeda' if start>3417.15 else '#c6d9cd')
        line(x(start),98,x(end),98,'#458352',4)
    band(x(3417.286),x(3417.363),100,386,'#f9ead5')
    for v in [-10,-5,0,5,10]:
        line(left,y(v),right,y(v),'#8da0af' if v==0 else '#cad4dd')
        label(62,y(v)+5,str(v),anchor='end')
    for t in np.arange(3416.8,3418.01,.2):
        label(x(t),410,f'{t:.1f}',anchor='middle')
    line(x(3417.39516),98,x(3417.39516),386,'#423e5f',1.8)
    label(x(3417.39516),90,'Nominal conjunction',13,'middle')
    label(194,197,'No data',16,'middle',weight=650)
    for row in read('r3_lp_flux.csv'):
        if float(row['btjd'])>3418:continue
        for k,c in [('PDCSAP','#005b88'),('SAP','#bb4513')]:
            out.append(f'<circle cx="{x(float(row["btjd"]))}" cy="{y(float(row[k]))}" r="3.1" fill="{c}"/>')
    for xx,c,v in [(71,'#005b88','PDCSAP'),(186,'#bb4513','SAP'),(274,'#458352','Possible B–C overlap for some node'),(557,'#f2cd96','Inner eclipse mask')]:
        band(xx,xx+14,440,454,c)
        label(xx+21,452,v)
    label(961,452,'Time (BTJD)',anchor='end')
    out.append('</g></svg>')
    doc=''.join(out)
    ET.fromstring(doc)
    (base/'r3_lp.svg').write_text(doc,encoding='utf-8')
if __name__=='__main__':plot()
