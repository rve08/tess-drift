"""Print-ready Leuven observing guide. Generate only after the seven field stars pass."""
from pathlib import Path
import math,csv,sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
import pymupdf
def read(name):return list(csv.DictReader(open(name)))
nights=read('obs_nights.csv')
draft='draft' in sys.argv
stars=[a for a in read('obs_stars.csv') if a['Gaia_pass']=='1' and (draft or a['ASAS_pass']=='1')][:7]
assert len(stars)==7
name='tmp/preview' if draft else 'observe_v339cas'
blue='#132F48';green='#006960';pale='#E1F4F0';red='#B23F20';paper='#F0F4F7'
labs=['C1','C2','C3','C4','C5','K1','K2']
def star(a,label):
    return [label,'%.5f'%float(a['ra']),'%+.5f'%float(a['dec']),'%.2f'%float(a['G']),'%.2f'%float(a['BP_RP']),a['nG'],a['ng'] or '-',('%.3f'%float(a['sg'])) if a['sg'] else '-']
def night(a):
    d=a['date'][5:].replace('02-','Feb ').replace('03-','Mar ')
    return [d,a['start']+'-'+a['end'],a['alt_21']+'/'+a['az_21'],a['moon_alt21']+'/'+a['moon_sep21'],a['moon_rise_set'],a['V'],a['r'],a['i'],a['G'],'%.2f-%.2f'%(float(a['low_loss_mag']),float(a['high_loss_mag']))]
head=['Night','Dark CET','Star','Moon','Crossing','V','r','i','G','Fade range']
ch=['ID','RA deg','Dec deg','G','BP-RP','N Gaia','N g','g scatter']
intro='Leuven, 50.88° N, 4.70° E. Use local CET (UTC + 1). Midpoint 2 Mar 2027 near 21:53 CET, allow ±3 days. Start at darkness, take 10 × 60 s near 21:00 and repeat an hour later, especially 25 Feb to 8 Mar. Keep the same comparison ensemble, focus, aperture and filter.'
legend='Evening date. Darkness runs to the next morning with the Sun below -18°. At 21:00, Star gives altitude/azimuth from north through east. Moon gives altitude/separation from target. All angles are degrees. Negative altitude is below the horizon. Crossings are geometric within darkness. The target is northwest, lower near dawn (26-28°).'
spread='At 21:00. V, ZTF r and i, and Gaia G are nominal magnitudes. For the timing range, add either end of the last column to the quiet levels 13.71, 13.47, 13.26, 13.54 respectively. Then allow ±0.10 mag in V, r, G and ±0.16 in i for baseline, colour and shape. These are planning margins. Only one i night sampled the reference phase. Gaia G is not Sloan g.'
model='A 35.95% grey loss with 6.19 d half-depth width and 2.13 d edges sets the table. The timing range shifts this model by ±3 d. A flat bottom and abrupt repeatable edges favour a sharp boundary. Smooth, changing wings or reddening favour diffuse material. One chord cannot distinguish a disc from an opaque cloud. Alternate r and i with close time stamps for colour.'
decision='Use calibrated flux relative to the median on 22-23 Feb and 10-11 Mar, with both check stars stable within 2%. Pass if at least two nights within ±4 d lose 20% or more, both sides recover, and the midpoint between half-depth crossings is within ±3 d. Fail if nightly coverage through ±6 d shows no 15% loss, or a well-bracketed midpoint is outside ±3 d. Gaps, unstable checks or ambiguous crossings mean inconclusive.'
counts='At r = 14.5 and town sky 18 mag per square arcsecond, assume 560-690 nm, 25% total efficiency including air, 5 arcsec aperture radius, 1 arcsec pixels, 3 electrons read noise, 0.05 electrons/s dark current. Source electrons = 60 × area × 0.25 × (3631 Jy / h) × ln(690/560) × 10^(-0.4r), converting Jy to SI. Sky scales by aperture area and relative brightness.'
noise='Ten exposures. Count variance = source + sky + 79 × (9 + 3) per frame, before comparison and systematic errors. A guided 20 cm telescope and monochrome CMOS camera with an r filter, at least 20 arcmin field and flats is the practical choice. A 10 cm can reach 2-3% with good tracking and a dark enough sky. Double the stack under bright sky. On 40 cm check saturation and shorten exposures. Aim for checks below 2%.'
actions='Bias or dark correct, flat-field, align and sky-subtract with a clean annulus. Divide each star by its own baseline. Divide the target by the median of C1-C5 and keep K1-K2 out of that median. Log exposure mid-times in UTC. Reject cloud or tracking failures. Check the target aperture for neighbours at 7.4 arcsec.'
criteria='Positions in degrees, Gaia DR4. N gives usable nights. Gaia scatter <0.012 mag, maximum deviation <=0.05 mag. ASAS-SN g scatter is 1.4826 × MAD. The checks test stability at this precision only.'
equipment=[['10 cm','2,136','6,678','21.6','1.46%'],['20 cm','8,544','26,714','44.9','0.70%'],['40 cm','34,175','106,856','90.7','0.35%']]
eh=['Aperture','Star e- / 60 s','Sky e- / 60 s','S/N per frame','10-frame noise']
md=[]
def table(lines):
    return '\n'.join(['| '+' | '.join(s)+' |' for s in [lines[0],['---']*len(lines[0]),*lines[1:]]])
def drawfield(c,x0,y0,L):
    c.saveState();c.translate(x0,y0);c.scale(L/600,L/600)
    c.setFillColor(HexColor('#F7FAFC'));c.rect(0,0,600,600,stroke=0,fill=1)
    def xy(a):
        return 300-(float(a['ra'])-9.490718)*.4944*60*25,300+(float(a['dec'])-60.373201)*60*25
    targets={s['source_id']:lab for s,lab in zip(stars,labs)}
    targets['427087807010098048']='V339'
    labels=[]
    for a in read('cache/noorbit/field.csv'):
        x,y=xy(a);m=float(a['phot_g_mean_mag'])
        if m>16.2 or not (4<x<596 and 4<y<596):continue
        lab=targets.get(a['source_id'])
        col=red if lab=='V339' else green if lab else blue
        c.setFillColor(HexColor(col));c.circle(x,y,min(8,1.05*10**(.145*(16.2-m))),stroke=0,fill=1)
        if lab:labels.append((x,y,lab,col))
    assert len(labels)==8
    for x,y,lab,col in labels:
        c.setLineWidth(2);c.setStrokeColor(HexColor(col));c.circle(x,y,9,stroke=1,fill=0)
        c.setFillColor(HexColor(col));c.setFont('Helvetica-Bold',19)
        xx=x+12 if x<545 else x-38
        path=c.beginText(xx,y+7);path.setFont('Helvetica-Bold',19);path.setTextRenderMode(2);path.textOut(lab);path.setTextRenderMode(0)
        c.setLineWidth(4);c.setStrokeColor(HexColor('#F7FAFC'));c.drawText(path)
        c.setStrokeColor(HexColor(col));c.drawString(xx,y+7,lab)
    c.setFillColor(HexColor('#FFFFFF'));c.rect(5,5,220,36,fill=1,stroke=0)
    c.setFillColor(HexColor(blue));c.setStrokeColor(HexColor(blue));c.setLineWidth(3)
    c.line(18,21,143,21);c.line(18,16,18,26);c.line(143,16,143,26)
    c.setFont('Helvetica-Bold',17);c.drawString(155,15,"5 arcmin")
    c.setFillColor(HexColor('#FFFFFF'));c.rect(8,505,92,87,fill=1,stroke=0)
    c.setFillColor(HexColor(blue));c.line(77,521,77,563);c.line(77,521,37,521)
    c.drawString(70,570,'N');c.drawString(17,515,'E')
    c.restoreState()
if not draft:
    md=['# V339 Cas from Leuven | 22 February to 11 March 2027',intro,legend,table([head,*map(night,nights)]),spread,model,'## How to judge the prediction',decision,'<div style="break-before:page"></div>','## Finding and measuring V339 Cas','J2000 field centre **00h 37m 57.77s, +60° 22′ 23.5″**. North up, east left. [24 arcmin finder chart](v339_finder.png).',table([ch,*[star(a,l) for a,l in zip(stars,labs)]]),criteria,actions,counts,table([eh,*equipment]),noise,'[Two-page field copy](observe_v339cas.pdf) · [Nightly geometry](obs_nights.csv) · [Star IDs and checks](obs_stars.csv) · [Prediction and inputs](kill_v339cas.md)']
    Path(name+'.md').write_text('\n\n'.join(md)+'\n',encoding='utf8')
c=Canvas(name+'.pdf',pagesize=(595,842))
c.setTitle('V339 Cas | Leuven field guide, 2027')
def tx(x,y,s,size=10,b=False,color=blue):
    c.setFillColor(HexColor(color));c.setFont('Helvetica-Bold' if b else 'Helvetica',size);c.drawString(x,842-y,s)
def para(x,y,s,width=523,size=10,step=13):
    for line in simpleSplit(s,'Helvetica',size,width):
        tx(x,y,line,size);y+=step
    return y
def tab(y,heads,rows,cols,h=17,size=9,marked=()):
    for j,row in enumerate([heads]+rows):
        c.setFillColor(HexColor(blue if j==0 else pale if j in marked else paper if j%2 else '#FFFFFF'))
        c.rect(35,842-y-h,525,h,fill=1,stroke=0)
        for k,(x,v) in enumerate(zip(cols,row)):
            tx(x,y+h*.70,v,size,k==0 or j==0,'#FFFFFF' if j==0 else green if j in marked else blue)
        y+=h
    return y
def heading(i,title):
    tx(36,38,'LEUVEN    /    2027                                       V339 CAS     •     OBSERVING GUIDE',9,True,green)
    tx(36,73,title,23,True)
    tx(36,820,'TESS-DRIFT     /     Gaia DR4, ASAS-SN Sky Patrol V3, ZTF and Astropy     /     Planning estimates',8,False,green)
    tx(536,820,str(i)+' / 2',9,True)
heading(1,'Follow the fade from Leuven')
y=para(36,98,intro)
y=para(36,y+7,legend)
y=tab(y+3,head,list(map(night,nights)),[40,90,153,196,243,304,349,393,435,484],18,9,[9])
y=para(36,y+19,spread)
tx(36,y+15,'What the shape can tell you',13,True,green)
y=para(36,y+33,model)
tx(36,y+15,'How to judge the prediction',13,True,green)
print('page 1 bottom',para(36,y+33,decision))
c.showPage()
heading(2,'Find the star and measure its light')
tx(36,98,'00h 37m 57.77s    +60° 22\' 23.5"     /     24 arcmin square    /    north up, east left    /    Gaia G to 16.2',10,True)
drawfield(c,36,842-370,260)
tx(313,130,'Differential photometry',13,True,green)
y=para(313,152,actions,245,10,13)
print('side text',para(313,y+10,criteria,245,9.5,12))
tx(313,321,'C1-C5   comparison ensemble',10,True,green)
tx(313,338,'K1-K2   independent checks',10,True,green)
tx(313,355,'V339     target at field centre',10,True,red)
y=tab(384,ch,[star(a,l) for a,l in zip(stars,labs)],[40,84,150,224,274,344,415,485],16,9.4)
tx(36,y+23,'Is the camera sensitive enough?',13,True,green)
y=para(36,y+42,counts,523,9.6,12.5)
y=tab(y+4,eh,equipment,[40,125,235,345,450],16,9.5,[2])
print('page 2 bottom',para(36,y+18,noise,523,9.6,12.5))
c.save()
doc=pymupdf.open(name+'.pdf')
assert len(doc)==2
for i,p in enumerate(doc):p.get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(f'tmp/obs_page{i}.png')
doc[1].get_pixmap(matrix=pymupdf.Matrix(6,6),clip=pymupdf.Rect(36,110,296,370)).save('tmp/obs_chart.png' if draft else 'v339_finder.png')

