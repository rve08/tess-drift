from pathlib import Path
import math,csv,pymupdf
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
name='observe_contact_triple'
c=Canvas(name+'.pdf',pagesize=(595,842))
c.setTitle('TIC 322159738 | February 2027 observing guide')
navy='#102D45';teal='#00695D';rust='#A73C16';paper='#ECF4F4';muted='#385567'
md=[]
def box(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,842-y-h,w,h,fill=1,stroke=0)
def txt(x,y,s,size=10,col=navy,b=False):
    c.setFillColor(HexColor(col));c.setFont('Helvetica-Bold' if b else 'Helvetica',size);c.drawString(x,842-y,s)
def head(i,s):
    box(0,0,595,94,navy)
    txt(36,31,'TIC 322159738    /    OBSERVING GUIDE                                     FEBRUARY 2027     •     UTC',10,'#B3E8D9',True)
    txt(36,69,s,23,'#FFFFFF',True)
    txt(36,822,'TESS DRIFT     /     FIELD NOTES                                      TIC 322159738                     '+str(i)+'   /   2',9,muted,True)
    md.append(('# TIC 322159738  |  ' if i==1 else '# ')+s+'\n')
def sub(y,s):
    txt(36,y,s,14,teal,True);md.append('## '+s+'\n')
def para(y,s,x=36,w=521,sz=10.6,step=14,col=navy,b=False):
    for line in simpleSplit(s,'Helvetica-Bold' if b else 'Helvetica',sz,w):
        txt(x,y,line,sz,col,b);y+=step
    md.append(s+'\n');return y
def tab(y,rows,xs,H=21,size=10):
    for i,r in enumerate(rows):
        if not i or i%2:box(36,y,523,H,teal if not i else paper)
        for x,s in zip(xs,r):txt(x,y+H*.69,s,size,'#FFFFFF' if not i else navy,not i or x==xs[0])
        y+=H
        md.append('| '+' | '.join(r)+' |')
        if not i:md.append('| '+' | '.join(['---']*len(r))+' |')
    md.append('')
head(1,'Watch the waves disappear')
para(118,'All times UTC. In Belgium add one hour in February. Aim for continuous runs on 11, 12 and 13 February. The star is G 13.98, near magnitude 13.9 in red light. Expect a 12-15% dip lasting about a day. Look for the usual 3-6% waves every 3.1 hours to stop for roughly 6-7 hours.')
box(36,164,523,71,'#FFF0E6')
txt(47,183,'BEST CENTRE     13 FEB 2027   /   02:00 UTC',13,rust,True)
txt(47,203,'Start 12 Feb 13:00      •      Bottom 12 Feb 23:00 to 13 Feb 05:00      •      End 13 Feb 15:00',10,navy,True)
txt(47,222,'Allow 7 hours early to 12 hours late for the whole event, plus about 2 hours for the edges.',10,navy)
md.append('**Best centre 13 Feb 2027 at 02:00 UTC.** Start 12 Feb 13:00, bottom 12 Feb 23:00 to 13 Feb 05:00, end 13 Feb 15:00. Allow 7 hours early to 12 hours late for the whole event, plus about 2 hours for the edges.\n')
sub(259,'Cover the handovers')
para(277,'Sun below -15°, star at least 30° high. These are sample sites. Use the same hours on neighbouring nights to catch a shifted dip and record normal waves. Keep going through brightening.')
tab(311,[['Site','UTC dates and hours','Best chance to see'],['Japan, central Honshu','12 and 13 Feb 09:35-16:55','Start, then end next day'],['Almaty, Kazakhstan','12 and 13 Feb 13:40-21:55','Fading, then recovery'],['Leuven, Belgium','12 Feb 18:25 to 13 Feb 03:55','Fading and bottom'],['Southern Ontario','13 Feb 00:05-08:30','Bottom and first return'],['Southern Arizona','13 Feb 02:20-09:15','Return of waves'],['Hawaii Island','13 Feb 05:25-10:50','Brightening, overlap Japan']],[43,194,385],20,9.7)
sub(477,'Belgium   /   Leuven, looking northeast then northwest')
para(495,'Each pair gives star / Moon height in degrees. Negative means below the horizon. The last two hours fall on the following date. The last column gives Moon separation and illumination at 22:00.')
tab(528,[['Evening','19:00','22:00','01:00','04:00','Moon at 22:00'],['11 Feb','78 / 32','71 / 5','49 / -17','30 / -25','68°   25%'],['12 Feb','78 / 43','71 / 16','48 / -8','30 / -20','57°   35%'],['13 Feb','79 / 53','70 / 27','48 / 2','30 / -14','47°   45%']],[44,136,208,280,352,433])
sub(639,'How firm is the clock?')
para(658,'I fitted the TESS dip and the nightly ASAS-SN, ZTF and Gaia measurements together, using the Gaia orbit as a loose period check. Gaia missed the bottom. Four shapes give a period near 154.731 days. The combined model puts 95% of centres between 12 Feb 22:35 and 13 Feb 07:50. Resampling whole cycles widens this to about 12 Feb 19:00 through 13 Feb 14:00. Use the wider range for planning.')
para(742,'Next centres in 2027 are 17 July near 19:45 UTC and 19 December near 13:05 UTC. Allow at least 14 hours either way and update after February. The July event is harder in northern summer.',sz=11,col=rust,b=True)
c.showPage()
head(2,'Find the star and test the eclipse')
para(116,'Target T   /   05h 45m 31.38s   +58° 59\' 21.8"    •    Gaia DR4 270031882460719360',sz=11,b=True)
rows=list(csv.DictReader(open('cache/contact/near.csv')))
ids=['270031882460719360','270032153042375808','270019684754224512','270020097070452608']
box(36,132,250,250,paper)
c.setStrokeColor(HexColor('#C6DCD9'));c.setLineWidth(.4)
for j in range(1,5):
    v=36+j*50;c.line(v,460,v,710);c.line(36,460+j*50,286,460+j*50)
for a in rows:
    G=float(a['phot_g_mean_mag'] or 99)
    dx=-(float(a['ra'])-86.38077005)*math.cos(math.radians(58.98939))*3600
    dy=(float(a['dec'])-58.98938927)*3600
    if G>18 or math.hypot(dx,dy)>143:continue
    x=161+dx*5/6;y=257-dy*5/6
    idx=ids.index(a['source_id']) if a['source_id'] in ids else -1
    col=rust if idx==0 else teal if idx>0 else navy
    c.setFillColor(HexColor(col));c.circle(x,842-y,max(.85,5.6-.88*(G-12)),stroke=0,fill=1)
    if idx>=0:
        c.setStrokeColor(HexColor(col));c.setLineWidth(1)
        c.circle(x,842-y,8,stroke=1,fill=0)
        txt(x+10,y-6,['T','C1','C2','K'][idx],11,col,True)
txt(43,147,'N up   /   E left',9,muted,True)
box(45,368,50,1,navy);txt(49,363,'1 arcmin',8)
md.append('![Finder chart, north up and east left](contact_finder.png)\n')
para(146,'Gaia finder   /   5 arcmin across',303,255,12,15,teal,True)
para(167,'Stars to G 18 inside a 2.4 arcmin radius. Grid spacing 1 arcmin. Use the mean of C1 and C2 after normalizing each. Keep K as a separate check.',303,255,10.3,13)
for y,s,a in [(239,'C1   G 13.27','86.396808   +59.012452'),(274,'C2   G 13.73','86.365932   +58.956176'),(309,'K     G 12.84','86.433332   +58.986142')]:
    txt(303,y,s,10,navy,True);txt(396,y,a,10);md.append(s+'   /   '+a+' degrees\n')
para(332,'Coordinates in degrees. Each comparison stayed within 0.005 mag of its median on 38-40 Gaia nights. K is bluer. Watch for drift as the star gets low.',303,255,10.1,13)
sub(410,'Keep the wave visible')
para(429,'Use a guided 25-30 cm telescope, a monochrome camera and Sloan r. Start with 90 s exposures, less than two minutes apart. At r 14.4 a 25 cm scope at 25% throughput gives about 22,000 electrons per frame. With 19.5 mag per square arcsecond sky and a 4 arcsec radius, counting noise is about 0.8% before comparison errors. Average five frames and aim for less than 1% scatter in the check.')
para(498,'Take darks and flats, avoid saturation and keep the filter and aperture fixed. The closest catalogued neighbour is 13.4 arcsec away. Save UTC mid-times, errors, sky and original images. Divide by the comparisons, keep the same scale between nights and measure the waves in flux, without flattening the dip.')
sub(563,'What would the result mean?')
para(582,'Waves disappear and return with the dip. This supports the entire close pair passing behind the larger star. Compare at least two 3.1-hour waves on and off the bottom.')
para(621,'Waves persist. A smaller signal suggests partial coverage. Unchanged absolute waves favour a separate eclipsing source or the opposite eclipse geometry. Check focus, sky and neighbours before deciding.')
para(664,'No dip. Complete coverage of the wider window would challenge the clock or a repeatable eclipse. One clear night alone cannot rule it out.')
sub(709,'Weighing the stars')
para(728,'Take high-resolution spectra (R at least 30,000, signal to noise above 50) on and off the bottom to isolate the larger star. Sample its opposite velocity extremes around 30 Dec 2026 and 14 Apr 2027, allowing a week. Repeat across the orbit. A 1.3-solar-mass third star would move by about 30 or 36 km/s either side of average for pair masses of 1.4 or 1.9 Suns. Outside the dip use 5-10 minute spectra over 6.2 hours to separate the two broad moving lines and measure the mass ratio.',sz=10,step=13)
c.showPage();c.save()
Path(name+'.md').write_text('\n'.join(md),encoding='utf8')
doc=pymupdf.open(name+'.pdf')
for i,page in enumerate(doc):
    page.get_pixmap(matrix=pymupdf.Matrix(.85,.85)).save(d:=f'cache/contact/page{i}.png')
    print(i,len(page.get_text()),max(b[2] for b in page.get_text('blocks')))
doc[1].get_pixmap(clip=pymupdf.Rect(36,132,286,382),matrix=pymupdf.Matrix(3,3)).save('contact_finder.png')
