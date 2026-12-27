import numpy as np, pandas as pd

for name in ['A','B']:
    df=pd.read_csv('cache/disc_spectra/gaia/%s_stacked_rp.csv'%name)
    print('\n================',name,'================')
    # show Halpha neighbourhood
    print(df[(df.wavelength_nm>620)&(df.wavelength_nm<710)][['i','u_rp','wavelength_nm','med_all','std_all','med_out','med_in','med_wide']].to_string(index=False))
    for col in ['med_all','med_out','med_in','med_wide']:
        y=df[col].values; w=df.wavelength_nm.values
        # use points 620-700, exclude Halpha window 650-661
        m=(w>=620)&(w<=700)&~((w>=650)&(w<=662))&np.isfinite(y)
        if m.sum()<5: continue
        # fit cubic in normalized x
        x=(w[m]-656.0)/20.0
        coef=np.polyfit(x,y[m],3)
        ypred=np.polyval(coef,(w-656.0)/20.0)
        # residual around Halpha
        mm=(w>=645)&(w<=665)
        print('\n',col)
        for i in np.where(mm)[0]:
            print('i%2d w%7.2f y%.5f pred%.5f resid%+.5f (%+.2f%%)'%(i,w[i],y[i],ypred[i],y[i]-ypred[i],100*(y[i]/ypred[i]-1)))
        # integrated EW over 645-665 using (1-y/ypred) * dlambda; use trapezoid over samples in window
        idx=np.where(mm)[0]
        # local pixel wavelength spans midpoints
        edges=np.concatenate([[w[0]], (w[:-1]+w[1:])/2, [w[-1]]])
        ew=0.; ewvar=0.
        # assume std error from med column
        for i in idx:
            if not np.isfinite(y[i]): continue
            frac=1-y[i]/ypred[i]
            dl=edges[i+1]-edges[i] # nm
            ew += frac*dl*10 # Angstrom
        print('integrated EW (Angstrom, positive = absorption) over 645-665: %.2f'%ew)
