# Figure: one gravity model per star against eclipse times, tilt and Gaia positions
import sys,glob;sys.path.insert(0,'code')
from tb_pos import *
import tb_post,os
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
B,O,INK,MUT,BG,GR='#257de0','#f47230','#0b0b0b','#52514e','#fcfcfb','#8b8982'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.edgecolor':'#c9c7c0','axes.linewidth':.8,'text.color':INK,'axes.labelcolor':MUT,'xtick.color':MUT,'ytick.color':MUT})
yr=lambda t:2014+(np.asarray(t,float)+2457000-2456658.5)/365.25
def bins(t,v,e,gap=60):
    o=np.argsort(t);t,v,e=t[o],v[o],e[o];k=np.r_[0,np.cumsum(np.diff(t)>gap)];R=[]
    for j in np.unique(k):
        m=np.where(k==j)[0]
        for a in np.array_split(m,max(1,int(np.ceil((t[m].max()-t[m].min())/200)))):w=1/e[a]**2;R.append((np.average(t[a],weights=w),np.average(v[a],weights=w),1/np.sqrt(w.sum())))
    return np.array(R).T
def sky(pos,p,mir,nb=10):
    """2-D points: the leftovers of the shared fit in each stretch of visits (east, north) are added to the model path at the mean date"""
    Po,e,Tp,w,i=outer(p);i=i if mir>0 else np.pi-i;q,_=pos.plx(Po,e,Tp,w,i)
    def path(t):X,Y=ap.kep(np.atleast_1d(t),Po,e,Tp);cw,sw,ci=np.cos(w),np.sin(w),np.cos(i);u=X*cw-Y*sw;v=ci*(X*sw+Y*cw);N=u*q[5]-v*q[6];E=u*q[6]+v*q[5];return E,N
    E,N=path(pos.t);r=pos.w-pos.base@q[:5]-E*pos.s-N*pos.c;o=np.where(pos.keep)[0];o=o[np.argsort(pos.t[o])];R=[]
    for a in np.array_split(o,nb):
        W=1/np.hypot(pos.e[a],pos.floor);A=np.c_[pos.s[a],pos.c[a]]*W[:,None];z,*_=np.linalg.lstsq(A,r[a]*W,rcond=None);C=np.linalg.inv(A.T@A);tm=np.average(pos.t[a],weights=W**2);E,N=path(tm);R.append((tm,z[0]+E[0],z[1]+N[0],np.sqrt(C[0,0]),np.sqrt(C[1,1])))
    return np.array(R).T,path,Po,Tp
def main(out,src):
    fig,ax=plt.subplots(3,3,figsize=(15,14.2),facecolor=BG,gridspec_kw=dict(width_ratios=[1.15,1,1]));T0=(260502102,141685465,373915220);txt={}
    for row,t in enumerate(T0):
        b,mir,fl,lab=src[t];S=setup(t,PR[t],'both',TBP);S.jit=4.;p=b[2];S.inner=list(b[3]);S.inner,_z,_o=S.solve(p,b[3],5);q=S.expand(p);ty,tm,inc,dm=S.model(q,1200.,4150.)
        a=ax[row,0]
        for k,c,col in(('p',0,B),('s',1,O)):
            x=tm[ty==c];T_,P_=S.ck[k];N=np.round((x-T_)/P_);oc=(x-T_-N*P_)*86400;cy,o,e,tt=S.obs[k];a.plot(yr(x),oc/60,color=col,lw=1.4,zorder=2);a.errorbar(yr(tt),o/60,e/60,fmt='o',ms=5,mfc=col,mec=BG,mew=.6,ecolor=col,elinewidth=1,zorder=3)
        a.set_ylabel('1. Eclipse late by (minutes)');a.set_xlim(2018.2,2026.2)
        a=ax[row,1];im=np.interp(S.tt,tm,inc)-S.i0;w=1/S.te**2;A=np.c_[im,np.ones_like(im)];H=(A*w[:,None]).T@A+np.diag([1/.15**2,0]);g=(A*w[:,None]).T@S.tv+np.array([1/.15**2,0]);c=np.linalg.solve(H,g);off=c[1]+c[0]*(np.interp(S.tt.min(),tm,inc)-S.i0);a.plot(yr(tm),c[0]*(inc-S.i0)+c[1]-off,color=INK,lw=1.4,zorder=2);x,v,e=bins(S.tt,S.tv-off,S.te);a.errorbar(yr(x),v,e,fmt='o',ms=7,mfc=B,mec=BG,mew=.8,ecolor=B,elinewidth=1.6,zorder=3);a.set_ylabel('2. Change in tilt (degrees)');a.set_xlim(2018.2,2026.2)
        a=ax[row,2];V=ap.load(SID[t]);pos=ap.Pos(V,floor=fl);R,path,Po,Tp=sky(pos,p,mir);E,N=path(np.linspace(Tp,Tp+Po,600));a.plot(E,N,color='#c9c7c0',lw=1.6,zorder=1);E,N=path(np.linspace(pos.t.min(),pos.t.max(),300));a.plot(E,N,color=INK,lw=1.8,zorder=2);a.errorbar(R[1],R[2],xerr=R[3],yerr=R[4],fmt='o',ms=7,mfc=O,mec=BG,mew=.8,ecolor=O,elinewidth=1.4,zorder=3);a.plot(0,0,'+',color=GR,ms=11,mew=1.4)
        for j,ha in((0,'start'),(-1,'end')):a.annotate('%.0f'%np.floor(yr(R[0][j])),(R[1][j],R[2][j]),xytext=(10,-16) if (row,j) in ((0,0),) else (9,8),textcoords='offset points',fontsize=10.5,color=MUT)
        a.set_aspect('equal','datalim');a.invert_xaxis();a.set_xlabel('East (milliarcseconds)');a.set_ylabel('3. North (milliarcseconds)')
        for a in ax[row]:
            a.set_facecolor(BG);a.grid(color='#e8e6df',lw=.7);a.set_axisbelow(True)
            for s in('top','right'):a.spines[s].set_visible(False)
        ax[row,0].set_title(f'TIC {t}',loc='left',fontsize=14,fontweight='bold',pad=26);ax[row,0].text(0,1.03,lab,transform=ax[row,0].transAxes,fontsize=11.5,color=MUT)
    for a,h in zip(ax[0][1:],('2. Tilt of the pair (TESS)','3. Path on the sky (Gaia)')):a.text(0 if a is not ax[0,0] else 0,1.17 if a is ax[0,0] else 1.03,h,transform=a.transAxes,fontsize=12.5,fontweight='bold',color=INK) if a is not ax[0,0] else a.text(0,-9,'',transform=a.transAxes)
    fig.legend(handles=[Line2D([],[],marker='o',color=B,mfc=B,mec=BG,ms=7,lw=1.4,label='main eclipse, tilt'),Line2D([],[],marker='o',color=O,mfc=O,mec=BG,ms=7,lw=1.4,label='second eclipse, Gaia'),Line2D([],[],color=INK,lw=1.8,label='gravity model'),Line2D([],[],color='#c9c7c0',lw=1.6,label='rest of the outer orbit'),Line2D([],[],marker='+',color='none',mec=GR,ms=11,mew=1.4,label='centre of mass')],loc='lower center',ncol=5,frameon=False,fontsize=11.5,bbox_to_anchor=(.5,.004))
    fig.suptitle('One hidden star explains the times, the tipping and the path on the sky',x=.012,ha='left',fontsize=19,fontweight='bold',y=.988);fig.text(.012,.95,'Each row is one gravity model of three stars, fitted to all three columns. Date, shape and tilt of the path were predicted from columns 1 and 2 before the Gaia file was opened.',fontsize=12,color=MUT)
    fig.subplots_adjust(left=.062,right=.988,top=.885,bottom=.085,hspace=.42,wspace=.24);fig.savefig(out,dpi=110,facecolor=BG)
if __name__=='__main__':
    src={}
    for t,f,lab in((260502102,'out/all_260502102_a.pkl','Third star 0.67 Suns, 13.7 years, orbits 54° apart'),(141685465,'out/all_141685465_pro.pkl','Third star 0.49 Suns, 7.6 years, orbits 27 to 56° apart'),(373915220,'out/all_373915220_a.pkl','Third star 1.16 Suns, 6.7 years, orbits 35° apart')):
        d=pickle.load(open(f,'rb'));src[t]=(d['best'],d['mir'],d['floor'],lab)
    main('out/tilted_orbits.png',src)
