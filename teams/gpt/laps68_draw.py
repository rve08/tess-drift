from pathlib import Path
import duckdb,csv,random,collections,hashlib
D=Path('cache/laps68');D.mkdir(exist_ok=True)
root=Path('../deepseek/cache/wrong_laps')
def db():
    con=duckdb.connect(config={'threads':3,'temp_directory':str(D/'temp')})
    con.execute(f"create view eb as select * from '{root}/eb_all.parquet' where g_median<14.5")
    con.execute(f"create view ns as select * from '{root}/nss_in_eb.parquet'")
    return con
def group(q):
    if abs(q-1)<=.01:return 'same'
    if any(abs(q/k-1)<=.01 or abs(q*k-1)<=.01 for k in range(2,11)):return 'multiple'
    return 'other'
if __name__=='__main__':
    c=db()
    q=c.execute('select eb.source_id,eb.frequency,max(ns.period) from eb join ns using(source_id) group by eb.source_id,eb.frequency').fetchall()
    g={s:group(f*p) for s,f,p in q}
    ids=sorted(s for s in g if g[s]=='other')
    print(len(q),len(g),collections.Counter(g.values()))
    assert len(g)==65130 and len(ids)==13842
    a=random.Random(681226037).sample(ids,60)
    b=(''.join(str(s)+'\n' for s in a)).encode()
    (D/'ids.txt').write_bytes(b);print('IDs SHA256',hashlib.sha256(b).hexdigest())
    stmt=f"""select eb.*,ns.* exclude(source_id) from eb join ns using(source_id) where eb.source_id in ({','.join(map(str,a))}) qualify row_number() over(partition by eb.source_id order by ns.period desc,ns.solution_type)=1 order by eb.source_id"""
    c.execute(f"copy ({stmt}) to '{D}/sample.csv' (format csv,header)")
    print(c.execute(f"select count(*),count(ra),count(dec),min(period),max(period) from ({stmt})").fetchall())
