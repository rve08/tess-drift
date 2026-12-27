"""Fix the predictions BEFORE any non-TESS brightness data is downloaded."""
from orbit import *
import json,hashlib
J=fit();TT=fit('time');S=fit('time',q0=(758,0,1953,0),fix=[1,3]);V=fit('rv');R=fit('time',q0=V['q'],fix=[0,1,2,3])
c0,_=lin(np.c_[np.ones_like(t),(t-tm)/TS,sec],y,s)
rng=np.random.default_rng(20261224)
mt=DT(t,J['q'],sec)@J['C'][0];mv=np.c_[np.ones_like(tv),F(tv,J['q'])]@J['C'][1]
draws=[fit(Y=mt+rng.normal(size=len(t))*s,V=mv+rng.normal(size=len(tv))*ev,q0=J['q']) for _ in range(600)]
P,e,Tp,w=J['q']
grid=np.arange(-1100,4400,30.)
D=np.array([delay(grid,m) for m in draws]);lo,hi=np.percentile(D,[16,84],0)
early,late=(-.24,-.13),(.05,.12)
def window(m,ab,ks=range(-3,4)):
    T=np.concatenate([Tp+(k+np.linspace(*ab,41))*P for k in ks]);return float(np.mean(wave(T,m)))
def step(m):return window(m,late)-window(m,early)
st=np.array([step(m) for m in draws])
out=dict(
 star='TIC 32000625',written_before='any ASAS-SN, NEOWISE or Gaia brightness data was downloaded or opened by this chat',
 clock=dict(primary_epoch_btjd_tdb=p0,secondary_epoch_btjd_tdb=s0,period_d=PIN),
 delay_formula='lateness(T) = c0 + c1*(T-2679.413)/1000 + c2*[secondary] + A*((cosE-e)*sin w + sqrt(1-e^2)*sinE*cos w), seconds',
 models={n:dict(P=float(m['q'][0]),e=float(m['q'][1]),Tperi=float(m['q'][2]),w=float(m['q'][3]),coef=[float(x) for x in m['C'][0]],chi2_on_its_own_data=float(m['chi2'])) for n,m in dict(joint_orbit=J,timing_only_orbit=TT,velocity_shape=R,plain_sine=S).items()},
 no_wave=dict(coef=[float(x) for x in c0]),
 gap=dict(outer_phase_from=-.243,outer_phase_to=.127,why='no TESS sector mean falls in here; phase 0 = closest approach, Tperi + n*P of joint_orbit'),
 step_s=dict(definition='mean wave at outer phase .05..12 minus mean wave at -.24..-.13',joint_orbit=[step(J),*np.percentile(st,[16,84]).tolist()],timing_only_orbit=step(TT),velocity_shape=step(R),plain_sine=step(S),no_wave=0),
 analysis=dict(
  model='brightness = zero point per camera/filter/season + scaled TESS eclipse shape at phase shifted by c + c1 term + k*wave(T). c is free per survey and filter because clocks differ.',
  main_number='k_gap: k fitted to data inside the gap only, with c shared with the data outside it. Joint orbit predicts 1, no wave predicts 0.',
  control='k_out: the same outside the gap, where TESS already showed the wave. It must come out near 1, or the method or survey is not trustworthy.',
  clipping='only by quality flags and by distance from a running median, never by distance from a predicted eclipse',
  errors='bootstrap over visits (nights or satellite passes), not over single exposures'),
 decision=dict(holds='|k_gap-1| < 2 sigma and k_gap > 5 sigma',breaks='|k_gap-1| > 3 sigma with sigma < 0.25 while k_out is within 3 sigma of 1',otherwise='undecided'),
 table=[dict(btjd=float(T),joint=float(a),lo68=float(l),hi68=float(h),timing_only=float(b),velocity_shape=float(r),sine=float(z)) for T,a,l,h,b,r,z in zip(grid,delay(grid,J),lo,hi,delay(grid,TT),delay(grid,R),delay(grid,S))])
json.dump(out,open('predictions.json','w'),indent=1)
print(json.dumps(out['step_s'],indent=1));print('bootstrap P %.1f+-%.1f e %.3f+-%.3f'%(np.mean([m['q'][0] for m in draws]),np.std([m['q'][0] for m in draws]),np.mean([m['q'][1] for m in draws]),np.std([m['q'][1] for m in draws])))
i=[np.argmin(abs(grid-x)) for x in(-900,-300,300,900,1250)];print([(grid[k],round(delay(grid[k],J)[0]),round(lo[k]),round(hi[k])) for k in i])
np.save('draws.npy',np.array([[*m['q'],*m['C'][0]] for m in draws]))
print(hashlib.sha256(open('predictions.json','rb').read()).hexdigest())
