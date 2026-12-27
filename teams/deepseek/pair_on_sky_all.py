"""Full outer-orbit + TESS-pinned inner-node screening for the bright sample."""
from __future__ import annotations
import pathlib, math
import numpy as np
import pandas as pd
from astropy.time import Time

TEAM=pathlib.Path(__file__).resolve().parent
CACHE=TEAM/"cache"; OUT=TEAM/"pair_on_sky_results"; OUT.mkdir(exist_ok=True)
REF_BTJD=Time(2017.5,format="jyear",scale="tcb").jd-2457000.0
CAT=pd.read_csv(CACHE/"fresh_idea_candidates_merged.csv")
CAT=CAT[CAT.parallax>2.5].copy()

def parse_arr(s):
    if not isinstance(s,str):return np.array([])
    s=s.strip().strip('"');
    if s.startswith("("):s=s[1:-1]
    out=[]
    for x in s.split(","):
        x=x.strip()
        if x=="" or x.lower()=="nan":out.append(np.nan)
        elif x.lower()=="true":out.append(True)
        elif x.lower()=="false":out.append(False)
        else:
            try:out.append(float(x))
            except:out.append(np.nan)
    return np.array(out)

def flatten(sid:str):
    fp=CACHE/f"fresh_idea_{sid}_EPOCH_ASTROMETRY.csv"
    if not fp.exists():return None
    d=pd.read_csv(fp);rows=[]
    for _,r in d.iterrows():
        tarr=parse_arr(r.obs_time_tcb);psiarr=parse_arr(r.scan_pos_angle)
        warr=parse_arr(r.centroid_pos_al);err=parse_arr(r.centroid_pos_error_al);used=parse_arr(r.used_by_agis_al)
        ok=np.array([bool(x) for x in used])&np.isfinite(tarr)&np.isfinite(warr)&np.isfinite(err)&(err>0)&np.isfinite(psiarr)
        if not ok.any():continue
        wgt=1/err[ok]**2
        rows.append(dict(t=float(np.mean(tarr[ok]+r.obs_time_bary_corr)/86400e9-1802.5),
                         w=float(np.sum(warr[ok]*wgt)/np.sum(wgt)),
                         sig=float(1/math.sqrt(float(np.sum(wgt)))),
                         psi=float(np.mean(psiarr[ok])),plaxfac=float(r.parallax_factor_al),n=int(ok.sum())))
    z=pd.DataFrame(rows)
    z.to_csv(CACHE/f"fresh_idea_epoch_flat_{sid}.csv",index=False)
    return z

def outer_basis(t,row):
    P=row.period;e=row.eccentricity;tp=REF_BTJD+row.t_periastron
    M=(2*np.pi*(t-tp)/P)%(2*np.pi);E=M.copy()
    for _ in range(60):
        dE=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=dE
        if np.max(np.abs(dE))<1e-12:break
    X=np.cos(E)-e;Y=np.sqrt(1-e*e)*np.sin(E)
    return X,Y

def fit_star(catrow,orow):
    sid=str(catrow.gaia_dr4);z=flatten(sid)
    if z is None or len(z)<20:return dict(gaia_dr4=sid,status="FAIL",reason="no/too few epoch transits")
    Pin=float(catrow.pair_period_d);T0=float(catrow.main_eclipse_btjd)
    t0=z.t.values;ph0=((t0-T0)/Pin)%1
    mask=(np.minimum(ph0,1-ph0)>.06)&(np.abs(ph0-.5)>.06)
    if mask.sum()<20:return dict(gaia_dr4=sid,status="FAIL",reason=f"only {mask.sum()} transits outside eclipse mask")
    t=z.t.values[mask];w=z.w.values[mask];sig=z.sig.values[mask];psi=np.radians(z.psi.values[mask]);pf=z.plaxfac.values[mask]
    phi=2*np.pi*(t-T0)/Pin;xn=(t-t.mean())/365.25
    try:
        X,Y=outer_basis(t,orow)
    except Exception as e:return dict(gaia_dr4=sid,status="FAIL",reason=f"outer basis: {e}")
    base=np.column_stack([np.sin(psi),np.cos(psi),xn*np.sin(psi),xn*np.cos(psi),pf])
    outer=np.column_stack([X*np.sin(psi),X*np.cos(psi),Y*np.sin(psi),Y*np.cos(psi)])
    inner=[]
    for fun in [np.cos(phi),np.sin(phi)]:inner += [fun*np.cos(psi),fun*np.sin(psi)]
    Z0=np.column_stack([base,outer]);Z1=np.column_stack([base,outer]+inner)
    def chi(Z):
        c=np.linalg.lstsq(Z/sig[:,None],w/sig,rcond=None)[0]
        return float(np.sum(((w-Z@c)/sig)**2)),c
    chi0,c0=chi(Z0);chi1,c1=chi(Z1);dchi=chi0-chi1
    dof=len(t)-Z1.shape[1]
    s2=chi1/max(1,dof);cov=s2*np.linalg.inv((Z1/sig[:,None]).T@(Z1/sig[:,None]));se=np.sqrt(np.diag(cov))[-4:]
    cs=c1[-4:];Acos=float(np.hypot(cs[0],cs[1]));Asin=float(np.hypot(cs[2],cs[3]))
    sAcos=float(np.sqrt((cs[0]**2*se[0]**2+cs[1]**2*se[1]**2)/(Acos**2))) if Acos>0 else float(np.sqrt(se[0]**2+se[1]**2))
    sAsin=float(np.sqrt((cs[2]**2*se[2]**2+cs[3]**2*se[3]**2)/(Asin**2))) if Asin>0 else float(np.sqrt(se[2]**2+se[3]**2))
    rng=np.random.default_rng(12345+int(sid)%100000)
    fake=rng.uniform(3,30,300);fake=fake[np.abs(fake/Pin-1)>.02]
    dc=[]; fake_pass=0; fake_shape_only=0
    for Pf in fake:
        ph=2*np.pi*(t-T0)/Pf;fi=[]
        for fun in [np.cos(ph),np.sin(ph)]:fi += [fun*np.cos(psi),fun*np.sin(psi)]
        Zf=np.column_stack([Z0]+fi);ci=np.linalg.lstsq(Zf/sig[:,None],w/sig,rcond=None)[0]
        fd=chi0-np.sum(((w-Zf@ci)/sig)**2);dc.append(fd)
        fAcos=float(np.hypot(ci[-4],ci[-3])); fAsin=float(np.hypot(ci[-2],ci[-1]))
        fshape=(fAcos<3*sAcos and fAcos<.3*fAsin and fAsin>5*sAsin and sAsin>0)
        if fshape: fake_shape_only+=1
        if fd>=dchi and fshape: fake_pass+=1
    dc=np.array(dc);p=float((1+np.sum(dc>=dchi))/(1+len(dc)))
    # mapped sky vectors: [cos*cospsi (delta), cos*sinpsi (alpha), sin*cospsi, sin*sinpsi]
    PA=float(np.degrees(np.arctan2(cs[3],cs[2]))%180) if Asin>0 else np.nan
    # nominal criteria
    pass_p=p<.005; pass_shape=(Acos<3*sAcos and Acos<.3*Asin and Asin>5*sAsin)
    status="PASS" if (pass_p and pass_shape) else "no"
    reasons=[]
    if not pass_p:reasons.append("p")
    if not (Acos<3*sAcos):reasons.append("Acos>3sig")
    if not (Asin>5*sAsin):reasons.append("Asin<5sig")
    if not (Acos<.3*Asin):reasons.append("Acos/Asin")
    return dict(gaia_dr4=sid,tic=str(catrow.get("ID",catrow.get("tic",""))),G=catrow.G,parallax=catrow.parallax,
                Pin=Pin,Pout=orow.period,outer_e=orow.eccentricity,outer_i=orow.inclination,outer_Omega=orow.pos_ascending_node,
                N=len(t),N0=len(z),n_mask=int(mask.sum()),chi0=chi0,chi1=chi1,dchi=dchi,dof=dof,p=p,
                Acos=Acos,Acos_err=sAcos,Asin=Asin,Asin_err=sAsin,PA=PA,
                fake_pass=fake_pass,fake_shape_only=fake_shape_only,n_fake=len(dc),
                cos_alpha=cs[1],cos_delta=cs[0],sin_alpha=cs[3],sin_delta=cs[2],
                status=status,reason=";".join(reasons))

def main():
    orb=pd.read_csv(CACHE/"fresh_idea_all_outer_orbit_full.csv")
    rows=[]
    for i,cr in CAT.iterrows():
        sid=str(cr.gaia_dr4)
        oo=orb[(orb.source_id.astype(str)==sid)&(orb.solution_type=="Orbital")].copy()
        if len(oo)==0:
            rows.append(dict(gaia_dr4=sid,status="FAIL",reason="no Orbital row"))
            pd.DataFrame(rows).to_csv(OUT/"pair_on_sky_table.csv",index=False)
            continue
        # choose row with period nearest the shared outer lap
        oo["dp"]=abs(oo.period-cr.lap_d);orow=oo.sort_values("dp").iloc[0]
        try:r=fit_star(cr,orow)
        except Exception as e:r=dict(gaia_dr4=sid,status="FAIL",reason=f"exception {e}")
        rows.append(r);print(i,sid,r.get("status"),r.get("p"),r.get("Asin"),flush=True)
        pd.DataFrame(rows).to_csv(OUT/"pair_on_sky_table.csv",index=False)
    print("DONE",len(rows),pd.Series([r.get("status") for r in rows]).value_counts().to_dict())

if __name__=="__main__":main()
