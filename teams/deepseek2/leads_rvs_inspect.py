import pandas as pd,numpy as np
for tic in ['238878215','76748236']:
    d=pd.read_csv(f'teams/deepseek2/cache/leads/lead_{tic}_RVS.csv')
    print('\n====',tic,d.shape,list(d.columns)[:14])
    print(d[['radial_velocity','radial_velocity_error','obs_time_rv','obs_time_bary_corr','rv_validity_flag','outlier_status']].describe().T.to_string())
    print('valid',d.rv_validity_flag.value_counts().to_dict(),'n=',len(d))
    print(d[['obs_time_rv','radial_velocity','radial_velocity_error','rv_validity_flag','outlier_status']].sort_values('obs_time_rv').to_string(index=False))
