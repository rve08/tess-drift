import json, glob, os, pandas as pd
TEAM = 'teams/deepseek4'
rows = []
for f in glob.glob(os.path.join(TEAM, 'results', '*.json')):
    r = json.load(open(f))
    if r.get('group') != 'control':
        continue
    dips = r.get('dips', [])
    cand = [d for d in dips if d['z'] >= 6 and d['p_emp'] is not None and d['p_emp'] <= 0.01 and d['depth'] >= 0.003]
    print('\n', r['tic'], 'sec', r.get('nsec'), 'dips', len(dips), 'cand', len(cand))
    for d in dips[:12]:
        tag = 'CAND' if (d['z'] >= 6 and d['p_emp'] is not None and d['p_emp'] <= 0.01 and d['depth'] >= 0.003) else ''
        print('  s%03d t%8.3f L%5.1fh d%.4f z%7.1f p%.4f rep%.2f q%.2f %s' % (
            d['sector'], d['t'], d['L_h'], d['depth'], d['z'], d['p_emp'], d['rep'], d['q'], tag))
    rows.append(dict(tic=r['tic'], ndips=len(dips), ncand=len(cand), top=','.join('%d:%.2f:%.2f:%.1f' % (d['sector'], d['t'], d['depth'], d['z']) for d in cand[:8])))
pd.DataFrame(rows).to_csv(os.path.join(TEAM, 'controls_summary.csv'), index=False)
