import pandas as pd, numpy as np
B='teams/deepseek2/'
cl=pd.read_csv(B+'who_clean.csv')
single=pd.read_csv(B+'who_models_single.csv')
both=pd.read_csv(B+'who_models_both.csv')
sign=pd.read_csv(B+'who_sign.csv')
fakes=pd.read_csv(B+'who_fakes.csv')
ftop=pd.read_csv(B+'who_fakes_refined_top.csv')
tested=['KIC 9657096','TIC 229910746','KIC 4244929','TIC 243337122','KIC 4078157','KIC 8122124','TIC 356014478','KIC 7506164','TIC 230012179','KIC 8563964','KIC 8143170','TIC 259168350']
final={'KIC 9657096':"CAN'T TELL",'TIC 229910746':'GAIA','KIC 4244929':'GAIA','TIC 243337122':'GAIA','KIC 4078157':"CAN'T TELL",'KIC 8122124':"CAN'T TELL",'TIC 356014478':'PAPER','KIC 7506164':'GAIA','TIC 230012179':"CAN'T TELL",'KIC 8563964':'GAIA','KIC 8143170':"CAN'T TELL",'TIC 259168350':"CAN'T TELL"}
notes={
'KIC 9657096':'clock ties paper/Gaia (dBIC 43.6 vs 43.9); Gaia orbit sign right but size 2.8x too big (s=2.77+-0.23); fake lap of TIC243337122 refined dBIC 44.0 > 43.9',
'TIC 229910746':'GAIA clock strongly preferred (129.9 vs 57.1); Gaia orbit |size| matches (|s|=1.00+-0.03) but sign opposite (s=-1.00); fake lap 1853d ties 129.7 vs 129.9',
'KIC 4244929':'clock alone ties all paper laps and Gaia (43.3-43.5); Gaia orbit reproduces sign and size (s=1.12+-0.07); fake lap 1294d 43.4 vs 43.5',
'TIC 243337122':'GAIA clock strongly preferred (79.2 vs -1.1); Gaia orbit sign/size matches (s=0.85+-0.31); formal two-lap fit beats single by 17.5 dBIC but fake pairs fit even better and single fake lap 1035d gets 91.4 > 79.2; not called BOTH',
'KIC 4078157':'paper 19.1 vs Gaia 26.1 (difference 7<10); Gaia orbit fails sign and size (s=-13.7+-2.8); formal two-lap BOTH uses 10 params on 11 points (dof 1) and amplitudes ~1.7e4s, impossible; fake top 25.3 vs 26.1',
'KIC 8122124':'neither lap is significant (paper 2.4, Gaia 3.4); Gaia orbit sign/size poor (s=-0.77+-0.34); 29/200 fake laps beat Gaia refined dBIC',
'TIC 356014478':'PAPER strongly preferred (30.4 vs -10.3); 0/200 fake laps fit; Gaia orbit unconstrained (s=-1.16+-4.11); paper period wins out of sample',
'KIC 7506164':'clock ties paper 1300 (32.2) and Gaia 1560 (31.2); Gaia orbit reproduces sign and size (s=1.02+-0.09); fake lap 1294d ties 32.2',
'TIC 230012179':'only 2 consecutive sectors (26.8 d baseline); 2 times, no degrees of freedom; Gaia orbit predicts 363s semi-amplitude but clock cannot test it',
'TIC 259168350':'baseline only 322 d for a 1158/1293 d lap; neither period fits (dBIC -3.1/-3.3); Gaia orbit predicted s=-0.21+-0.08, no clock wave seen',
'KIC 8563964':'GAIA clock preferred (62.8 vs 51.7, difference 11.1); Gaia orbit reproduces sign and size (s=0.94+-0.04); fake lap 1103d refined 64.2 > 62.8, so exact period not unique',
'KIC 8143170':'clock ties paper 1580.5 (32.0) and Gaia (31.9); Gaia orbit unconstrained (s=0.41+-4.42); formal two-lap BOTH needs ~1e5 s amplitudes (1.2 d), impossible for 1500 d orbit; fake top 31.6 vs 32.0'}
rows=[]
for _,r in cl.iterrows():
    star=r.star; row=r.to_dict()
    row['tested']=(star in tested)
    row['verdict_final']=final.get(star,'') if row['real_contradiction'] else ''
    row['notes']=notes.get(star,'')
    if star in tested:
        ss=single[single.star==star]
        pp=ss[ss.typ=='paper']; gp=ss[ss.typ=='gaia']
        if len(pp):
            pb=pp.sort_values('dBIC',ascending=False).iloc[0]
            row.update(paper_best_period=pb.period,paper_best_dBIC=pb.dBIC,paper_best_source=pb.source)
        if len(gp):
            row.update(gaia_fit_chi2=gp.iloc[0].chi2,gaia_dBIC=gp.iloc[0].dBIC,gaia_fit_A_s=gp.iloc[0].A_s,gaia_fit_e=gp.iloc[0].e)
        bb=both[both.star==star]
        if len(bb):
            b=bb.iloc[0]; row.update(dBIC_both_vs_best_single=b.dBIC_vs_best_single,dBIC_both_vs_null=b.dBIC_null,
                                     both_dof=b.dof,both_A1_s=b.A1_s,both_A1_sd=b.A1_sd,both_A2_s=b.A2_s,both_A2_sd=b.A2_sd)
            both_ok=(b.dBIC_vs_best_single>=10 and abs(b.A1_s)>=b.A1_sd and abs(b.A2_s)>=b.A2_sd)
        else: both_ok=False
        paper_best=row.get('paper_best_dBIC',np.nan); gaia_b=row.get('gaia_dBIC',np.nan)
        if both_ok: vclock='BOTH (formal)'
        elif paper_best>=10 and paper_best-gaia_b>=10: vclock='PAPER'
        elif gaia_b>=10 and gaia_b-paper_best>=10: vclock='GAIA'
        else: vclock="CAN'T TELL"
        if star=='TIC 230012179': vclock="CAN'T TELL (2 points)"
        row['verdict_clock']=vclock
        sg=sign[sign.star==star]
        if len(sg):
            s=sg.iloc[0]; row.update(gaia_s_scale=s.s_scale,gaia_s_sd_scaled=s.s_sd_scaled,gaia_pred_amp_s=s.pred_semi_amp_s,
                                      gaia_a_AU=s.a_AU,gaia_right_sign=s.right_sign,gaia_size_consistent_1=s.size_consistent_1,
                                      gaia_mag_consistent_1=s.mag_consistent_1,gaia_fixedshape_chi2=s.chi2_fixedshape)
        fk=fakes[fakes.star==star]
        if len(fk):
            row.update(fake_n=len(fk),fake_median_dBIC=fk.dBIC_grid.median(),fake_p95_dBIC=fk.dBIC_grid.quantile(.95),
                       fake_max_grid_dBIC=fk.dBIC_grid.max(),fake_grid_beats_realgrid=int(fk.beats_real_grid.sum()),
                       fake_grid_beats_refined_threshold=int(fk.beats_real_refined.sum()))
        ft=ftop[ftop.star==star]
        if len(ft):
            j=ft.dBIC_refined.idxmax(); row['fake_top_refined_dBIC']=ft.loc[j].dBIC_refined
            row['fake_top_refined_period']=ft.loc[j].period
            row['fake_top_refined_beats_real']=bool(ft.loc[j].dBIC_refined>=ft.loc[j].realwin)
        # times counts
        key=star.split()[1]; kind='K' if star.startswith('KIC') else 'T'
        tf=pd.read_csv(B+(f'who_times_kepler_{key}.csv' if kind=='K' else f'who_times_tess_{key}.csv'))
        tt=(tf.t_bkjd if kind=='K' else tf.t_btjd)
        row.update(n_times=len(tf),baseline_d=float(tt.max()-tt.min()),
                   instrument=('Kepler long cadence, folded per quarter' if kind=='K' else ('TESS SPOC 120 s, folded per sector' if key in ['229910746','230012179','259168350'] else 'TESS QLP FFI, folded per sector')))
    rows.append(row)
out=pd.DataFrame(rows)
out.to_csv(B+'who_is_right.csv',index=False)
cols=['star','real_contradiction','tested','n_times','baseline_d','paper_best_period','paper_best_dBIC','gaia_dBIC','dBIC_both_vs_best_single','verdict_clock','verdict_final','gaia_s_scale','gaia_s_sd_scaled','gaia_pred_amp_s','gaia_right_sign','gaia_size_consistent_1','gaia_mag_consistent_1','fake_grid_beats_realgrid','fake_grid_beats_refined_threshold','fake_median_dBIC','fake_max_grid_dBIC','fake_top_refined_period','fake_top_refined_dBIC','fake_top_refined_beats_real']
print(out[out.real_contradiction][cols].to_string(index=False))
print('rows',len(out),'real',out.real_contradiction.sum(),'tested',out.tested.sum())
