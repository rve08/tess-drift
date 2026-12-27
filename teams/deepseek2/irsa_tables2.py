import requests
T='https://irsa.ipac.caltech.edu/TAP/sync'
def q(sql):
    r=requests.get(T,params={'QUERY':sql,'FORMAT':'csv'},timeout=120); return r.status_code,r.text
for pat in ['%2mass%','%wise%','%psc%']:
    sc,t=q("SELECT table_name FROM TAP_SCHEMA.tables WHERE LOWER(table_name) LIKE '"+pat+"'")
    print('TABLES',pat,sc,t[:1200].replace('\n',' '))
for sql in [
 "SELECT designation,ra,dec,w1mpro,w1sigmpro,w2mpro,w3mpro,w4mpro,ph_qual,ext_flg,var_flg,tmass_key FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',287.828098,42.457335,0.002))=1",
 "SELECT designation,ra,dec,w1mpro,w1sigmpro,w2mpro,w3mpro FROM allwise_p3as_psd WHERE designation LIKE 'J191118%'",
]:
    sc,t=q(sql); print('QUERY',sc,len(t)); print(t[:3000])
