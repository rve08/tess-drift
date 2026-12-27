from laps_joint import *
J=Joint(ids[2],0,np.pi,np.pi,False,108)
x=extract(read('laps_converged.csv')[0])
rows=[]
for i,u in enumerate(J.us):
    a=u.a
    dt=u.pred(J.separate(x,i),i,108)
    for s in np.unique(a.sector):
        mask=a.sector==s
        w=1/a.e[mask]**2
        y=np.average(a.res[mask],weights=w)
        err=max(1/np.sqrt(w.sum()),np.std((a.res+dt*0)[mask])/np.sqrt(mask.sum()))
        model=y+np.average(dt[mask],weights=w)
        rows.append(dict(pair=a.pair,sector=int(s),time=np.average(a.t[mask],weights=w),observed=y,error=err,model=model))
save('laps_459_plot.csv',rows)
v=['<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="570" viewBox="0 0 1020 570"><rect width="1020" height="570" fill="#ffffff"/>']
def label(x,y,t,size=16,color='#1c3449',anchor='start',weight=400):
    v.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}">{t}</text>')
def line(x,y,x1,y1,color,w=1):
    v.append(f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" stroke="{color}" stroke-width="{w}"/>')
label(42,40,'TIC 459333241   |   Eclipse delays by TESS sector',25,weight=650)
label(42,69,'Seconds from a steady clock for each pair. The two clocks usually move in opposite directions.',17)
A='#066a76';B='#ba4a22'
for X,col,t in [(65,A,'Pair A'),(190,B,'Pair B')]:
    v.append(f'<circle cx="{X}" cy="104" r="6" fill="{col}"/>')
    label(X+14,110,t,16,col,weight=600)
line(330,104,355,104,'#263d56',4)
label(365,110,'Orbit model',16)
label(550,110,'Dots and bars show sector means and errors',15,'#506373')
Y=lambda y:325-y*.29
for n in range(-400,601,200):
    line(92,Y(n),978,Y(n),'#a1afbb' if n==0 else '#e2e8ec',2 if n==0 else 1)
    label(78,Y(n)+5,str(n),15,anchor='end')
sectors=sorted(set(r['sector'] for r in rows))
for idx,s in enumerate(sectors):
    x=148+idx*110
    label(x,506,str(s),16,anchor='middle',weight=600)
    for r in rows:
        if r['sector']!=s:continue
        color,px=(A,x-13) if r['pair']=='A' else (B,x+13)
        y=Y(r['observed'])
        h=r['error']*.29
        line(px,y-h,px,y+h,color,1.8)
        for t in (y-h,y+h):line(px-4,t,px+4,t,color,1.8)
        v.append(f'<circle cx="{px}" cy="{y}" r="5.6" fill="{color}" stroke="white" stroke-width="1"/>')
        line(px-10,Y(r['model']),px+10,Y(r['model']),'#263d56',3.3)
label(532,544,'Sector number   ·   gaps in observing time are compressed',15,anchor='middle')
v.append('</svg>')
Path('laps_459.svg').write_text('\n'.join(v),encoding='utf8')
