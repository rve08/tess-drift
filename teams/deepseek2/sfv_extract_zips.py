import pathlib, sys, zipfile
import pandas as pd

OUT = pathlib.Path('teams/deepseek2/cache/triple_eclipses_gaia')
CSVD = OUT / 'epoch_csv'
ZIPD = OUT / 'epoch_zip'
for arg in sys.argv[1:]:
    zf = ZIPD / arg
    with zipfile.ZipFile(zf) as z:
        for name in z.namelist():
            if not name.lower().endswith('.csv'):
                continue
            data = z.read(name)
            tmp = CSVD / '_tmp_extract.csv'
            tmp.write_bytes(data)
            try:
                x = pd.read_csv(tmp, nrows=2)
                sid = str(int(x.source_id.iloc[0])) if 'source_id' in x.columns else None
            except Exception:
                sid = None
            if sid is None:
                sid = ''.join(ch for ch in name if ch.isdigit())
            dest = CSVD / f'{sid}.csv'
            if not dest.exists():
                dest.write_bytes(data)
                print('wrote', dest.name)
            else:
                print('exists', dest.name)
    (CSVD / '_tmp_extract.csv').unlink(missing_ok=True)
print('total csv', len(list(CSVD.glob('*.csv'))))
