import pandas as pd, numpy as np
TEAM = 'teams/deepseek4'
C = pd.read_csv(f'{TEAM}/cand_with_lineups.csv', dtype={'tic': str})
info = pd.read_csv(f'{TEAM}/unsearched_ranked.csv', dtype={'tic': str})
info['tic'] = info['tic'].str.replace(r'\.0$', '', regex=True)
info = info.set_index('tic')

REAL = {'441738417'}
LIKELY = {'170185718', '387107961', '176615103', '187261476', '430002604', '431878376'}
DOUBTFUL = {'308044813', '238959616'}
known = {
    '441738417': 'Mitnyan et al. 2024 (arXiv 2402.01486), timing lap 471.7+-0.7 d; third star known, extra dips not previously listed here',
    '387107961': 'TTS-0074 timing period 465.2+-1.9 d (claude2 public_list.csv); third star known, extra dips not previously listed here',
    '349202681': 'known triple in project (TIPS, third lap 228.1437 d)',
}
notes = {
 '441738417': 'REAL: two events, one on each Gaia conjunction branch (s54 & s86), depths 9.3% and 16.7%; pixel loss on target (peak 0.4 px, 83% of positive lost light in target 3x3).',
 '170185718': 'LIKELY: one clean 12.7% dip in s81; offset -7.6 d against 7.7 d Gaia line-up error; pixel loss on target (peak 0.38 px).',
 '387107961': 'LIKELY: one event, two dips 20 h apart in s104, 12.4% and 7.8%; matches Gaia line-up (0.7 sigma); pixel loss on target (peak 0.66 px).',
 '176615103': 'LIKELY: one clean 26.6% dip (22 h) in s6; 1.9 sigma from Gaia line-up; pixel loss on target (peak 0.41 px).',
 '187261476': 'LIKELY: one clean 38.7% dip (17 h) in s59; 2.1 sigma from Gaia line-up; pixel loss on target (peak 0.39 px, 83% positive lost light in target 3x3).',
 '430002604': 'LIKELY: one clean 2.0% dip (13 h) in s56; 1.7 sigma from Gaia line-up; pixel peak 0.36 px from target.',
 '431878376': 'LIKELY: one clean 28.8% dip (34 h) in s88; 0.7 sigma from Gaia line-up; pixel peak 0.18 px from target.',
 '308044813': 'DOUBTFUL: one 35% dip matches the Gaia conjunction (0.25 sigma) but four other deep dips (8-38%) sit far from the orbit; not a clean triple sequence.',
 '238959616': 'DOUBTFUL: six deep dips (13-20%) in apparent 16.6-d pairs; neither the Gaia SB1 32.0-d nor Orbital 786.9-d solution fits them well; not counted.',
 '289335451': 'NO: FFI cutout at the dip time shows no dip on the target (target 3x3 light is 17% brighter in-dip); lost light is not on this star (likely neighbour/blend).',
 '299219025': 'NO: slow eclipser. All 13 dips follow the Gaia SB1 outer orbit 46.1445 d (this is the actual binary period); in claude2 third_star_slow_eclipsers.csv.',
 '1423207692': 'NO: slow eclipser. All three dips follow the 25.456-d Gaia outer orbit; no TESS inner-pair eclipse.',
 '63122603': 'NO: slow eclipser. Deep+shallow eclipses repeat every 30.10 d = the Gaia outer orbit (primary+secondary of one binary).',
 '349202681': 'NO: candidate dip is one of the periodic inner-pair eclipses (pair lap 9.0408 d, raw light shows the whole sequence); pair-model residual.',
 '466459390': 'NO: weak 4% dip is a residual of the inner-pair eclipses (Gaia pair 5.004 d; raw light has a periodic eclipse sequence).',
 '384031569': 'NO: deep dips repeat every ~10.4 d / 20.8 d, not the Gaia inner pair (4.108 d) or outer (1476.5 d) period; pair-model/neighbour residual.',
 '147800851': 'NO: dips repeat every ~10.2 d / 20.5 d, not either Gaia period; self-eclipsing or neighbour.',
 '175605295': 'NO: dips repeat every 2.748 d = Gaia inner pair period/2; inner-eclipse residual.',
 '184312567': 'NO: dips repeat on a short period unrelated to the Gaia outer lap; inner-pair residual.',
 '390758939': 'NO: periodic inner-pair/other eclipses, not the Gaia outer lap.',
 '412634543': 'NO: dips repeat periodically, not on the Gaia outer lap.',
 '306961230': 'NO: periodic inner-pair/other eclipses (alternating depths), not the Gaia outer lap.',
 '467309744': 'NO: periodic dips at ~3.3 d (pair/neighbour), not on the Gaia outer lap.',
 '50794269': 'NO: many periodic sharp dips in the raw light (inner-pair/neighbour), not a clean third-star sequence.',
 '470019013': 'NO: periodic eclipses every ~6-7 d in the raw light, not the Gaia outer lap.',
 '146316410': 'NO: dips every ~4.8 d with alternating depth; inner-pair residual.',
 '273745624': 'NO: four deep dips, none within the Gaia outer-orbit conjunction windows; unexplained, not counted.',
 '43330575': 'NO: raw flux contains huge spikes/outliers; candidate not reliable.',
 '363876308': 'NO: raw light shows inner eclipses every ~4.4 d; candidate is a residual of them.',
 '373501041': 'NO: dips every ~16 d match inner-pair eclipses (pair lap 8.03 d).',
 '384648626': 'NO: periodic dips every ~7.5 d (inner-pair/other), not the Gaia outer lap.',
 '301083042': 'NO: periodic inner/other eclipses, not the Gaia outer lap.',
 '172422432': 'NO: periodic eclipses, not the Gaia outer lap.',
 '270131215': 'NO: periodic eclipses, not the Gaia outer lap.',
 '42555272': 'NO: single dip does not match the Gaia line-up (7 sigma) and no repeat in covered light.',
 '408834852': 'NO: not on the Gaia outer-orbit line-up.',
 '258920306': 'NO: 108 dips; periodic/other variability, not a clean third-star sequence.',
 '470691250': 'NO: dips are not on the Gaia outer-orbit line-up (huge orbit error makes nominal match meaningless).',
 '342437726': 'NO: many periodic dips, not a clean third-star sequence.',
 '122933843': 'NO: many periodic dips at pair phase; candidate is a residual.',
 '219469945': 'NO: single candidate dip is ~4.6 sigma from the Gaia line-up.',
 '331079655': 'NO: candidate dip is ~4 sigma from the Gaia line-up.',
 '282596337': 'NO: candidate dip is ~3.3 sigma from the Gaia line-up.',
 '360700529': 'NO: candidate dip is ~3.1 sigma from the Gaia line-up.',
 '391543776': 'NO: candidate dip is a residual of the inner 3.85-d eclipses.',
 '71060909': 'NO: candidate dip is a residual of inner 1.126-d eclipses.',
 '604864861': 'NO: candidate dip is a residual of inner 0.930-d eclipses.',
 '273790855': 'NO: candidate dip is a residual of inner 0.322-d eclipses.',
 '422385308': 'NO: periodic/contact eclipses (inner 11.16 d / 5.5 d), not the Gaia outer lap.',
 '448434780': 'NO: periodic inner/other eclipses (eclipses every ~3.9 d), not the Gaia outer lap.',
 '50794269': 'NO: many periodic dips, not a clean third-star sequence.',
 '155034041': 'NO: no Gaia conjunction match (2 dips, min 10.8 sigma).',
 '350336454': 'NO: no Gaia conjunction match (14.7 sigma).',
 '116841422': 'NO: no Gaia conjunction match (19.7 sigma).',
 '1869777919': 'NO: no Gaia conjunction match (14.8 sigma).',
 '866875855': 'NO: three dips, all ~3.6-8 sigma from the Gaia line-up; likely unrelated.',
 '422385308': 'NO: many eclipses with a short period, not on the Gaia outer lap.',
 '258356312': 'NO: raw light shows many sharp eclipses at a few-day period; inner-pair residual.',
 '376963666': 'NO: contact-binary waves/eclipses (pair 1.249 d); candidate is an inner-eclipse residual and its outer orbit is poorly constrained (2.3 sigma).',
 '470737593': 'NO: single dip 11 sigma from the Gaia line-up.',
 '50794269': 'NO: many periodic dips, not a clean third-star sequence.',
 '448434780': 'NO: periodic inner/other eclipses, not the Gaia outer lap.',
}
# compute star level
rows = []
for tic, g in C.groupby('tic'):
    r = info.loc[tic] if tic in info.index else None
    verdict = 'REAL' if tic in REAL else ('LIKELY' if tic in LIKELY else ('DOUBTFUL' if tic in DOUBTFUL else 'NO'))
    best = g.iloc[g['zlap'].abs().argmin()]
    note = notes.get(tic)
    if note is None:
        note = 'NO: candidate dips do not match the Gaia outer-orbit conjunctions; likely inner-pair/other periodic residual or chance.'
    rows.append(dict(tic=tic, rank=int(g['rank'].iloc[0]), G=float(r.G) if r is not None else np.nan,
                     outer_lap_d=float(r.outer_lap_d) if r is not None else np.nan,
                     outer_lap_err=float(r.outer_lap_err) if r is not None else np.nan,
                     pair_lap_d=float(r.pair_lap_d) if r is not None else np.nan,
                     n_candidate_dips=len(g), max_z=float(g.z.max()), max_depth=float(g.depth.max()),
                     best_dip_t=float(best.t), best_dip_sector=int(best.sector),
                     best_zlap=float(best.zlap), best_lineup_offset_d=float(best.off),
                     best_lineup_error_d=float(best.sigd), best_lineup_kind=str(best.kind),
                     verdict=verdict, known_third_star=known.get(tic, ''), note=note))
S = pd.DataFrame(rows).sort_values(['verdict', 'rank'] if False else ['rank'])
S.to_csv(f'{TEAM}/triples_without_dates.csv', index=False)
D = C.copy()
D['verdict_star'] = D.tic.map(dict(zip(S.tic, S.verdict)))
D.to_csv(f'{TEAM}/triples_without_dates_dips.csv', index=False)
print(S.verdict.value_counts().to_string())
print(S[S.verdict.isin(['REAL','LIKELY','DOUBTFUL'])][['tic','rank','verdict','n_candidate_dips','max_z','max_depth','best_dip_t','best_zlap']].to_string(index=False))
print('\nchosen rows', len(S), 'dip rows', len(D))
