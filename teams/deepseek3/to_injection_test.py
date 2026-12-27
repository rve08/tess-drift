import numpy as np
from to_clock_test import P_OUT,E_OUT,TP_BTJD,OMEGA_OUT,K_OUT,P_ORB,FREQ,T0
from to_clock_test import design_for_phase
z=np.load('tight_one_phase_data.npz')
T=z['t']; Y=z['y']; W=z['w']; ISEC=z['sec']; PHI=z['phi']; DTF=z['dtf']; RSS0=float(z['rss0'])
NS=5
SEC=np.eye(NS)[ISEC]
X0=np.column_stack([design_for_phase(PHI,ISEC),SEC,DTF*(T-T0)/(P_ORB*86400.0)])
# add? design_for_phase includes only Fourier, and we add constants & drift.
X0w=X0*W[:,None]; yw=Y*W
Q,_=np.linalg.qr(X0w,mode='reduced')
def yperp(yw_): return yw_ - Q@(Q.T@yw_)
def test_clock(tau_s):
    newY=Y + DTF*tau_s/(P_ORB*86400.0)
    ypw=yperp(newY*W)
    om=2*np.pi/P_OUT
    der=DTF/(P_ORB*86400.0)
    C=np.column_stack([der*np.sin(om*(T-T0)),der*np.cos(om*(T-T0))])*W[:,None]
    Cp=C-Q@(Q.T@C)
    G=Cp.T@Cp; h=Cp.T@ypw
    beta=np.linalg.solve(G,h)
    drss=float(h@beta)
    base=float(ypw@ypw)
    return drss,beta,base
# observed
print('observed',test_clock(np.zeros(len(T)))[:2])
# sinusoidal injections in seconds
for amp in [10,20,50,100,200]:
    for phase in [0,np.pi/2]:
        tau=amp*np.sin(2*np.pi*(T-T0)/P_OUT+phase)
        drss,beta,base=test_clock(tau)
        print('sine amp',amp,'phase',round(phase,2),'dchi2',round(drss,2),'beta',beta,'base',round(base,1))
# actual LTTE shape for L=100, normalized; formula
def kepE(M,e):
    E=M+e*np.sin(M)+0.5*e*e*np.sin(2*M)
    for _ in range(20): E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def ltte(t,L):
    M=2*np.pi*(t-TP_BTJD)/P_OUT
    E=kepE(M,E_OUT)
    nu=2*np.arctan2(np.sqrt(1+E_OUT)*np.sin(E/2),np.sqrt(1-E_OUT)*np.cos(E/2))
    return -L*(1-E_OUT**2)*np.sin(nu+OMEGA_OUT)/(1+E_OUT*np.cos(nu))
for L in [50,100,150]:
    tau=ltte(T,L)
    drss,beta,base=test_clock(tau)
    print('LTTE L',L,'dchi2',round(drss,2),'beta',beta,'base',round(base,1))
