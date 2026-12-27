s=open("oe2_combined.py",encoding="utf-8").read()
s=s.replace('''    cols=[np.ones(len(t)),x]+[ (it==1).astype(float) if (it==1).any() else np.zeros(len(t))]
    X0=np.column_stack(cols)
    def chi(X):
        b=np.linalg.solve(X.T@(w[:,None]*X),X.T@(w*y)); return np.sum(w*(y-X@b)**2),b
    c0,_=chi(X0)
    L=L_curve(t,float(s.P_outer),float(s.ecc),float(s.argperi),float(s.tperi),float(s.K))
    X1=np.column_stack([X0[:,0],x,np.ones(len(t))*(it==1),L])
    # drop duplicate intercept col if no asassn: X0 above has intercept and asassn indicator; fine
    c1,b1=chi(X1)''','''    cols=[x]
    if (it==0).any(): cols.append((it==0).astype(float))
    if (it==1).any(): cols.append((it==1).astype(float))
    X0=np.column_stack(cols)
    def chi(X):
        b=np.linalg.solve(X.T@(w[:,None]*X),X.T@(w*y)); return np.sum(w*(y-X@b)**2),b
    c0,_=chi(X0)
    L=L_curve(t,float(s.P_outer),float(s.ecc),float(s.argperi),float(s.tperi),float(s.K))
    X1=np.column_stack([X0,L])
    c1,b1=chi(X1)''')
open("oe2_combined.py","w",encoding="utf-8").write(s)
