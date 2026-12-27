import requests
for sql in ["SELECT table_name FROM TAP_SCHEMA.tables WHERE LOWER(table_name) LIKE '%2mass%'", "SELECT table_name FROM TAP_SCHEMA.tables WHERE LOWER(table_name) LIKE '%wise%'"]:
    r=requests.get('https://irsa.ipac.caltech.edu/TAP/sync',params={'QUERY':sql,'FORMAT':'csv'},timeout=120); print(r.status_code,r.text[:2000])
# wider WISE
sql="SELECT designation,ra,dec,w1mpro,w1sigmpro,w2mpro,w2sigmpro,w3mpro,w3sigmpro,w4mpro,w4sigmpro,ph_qual,ext_flg,var_flg,cc_flags FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',287.828098,42.457335,0.03))=1"
r=requests.get('https://irsa.ipac.caltech.edu/TAP/sync',params={'QUERY':sql,'FORMAT':'csv'},timeout=120); print('wide wise',r.status_code,len(r.text)); print(r.text[:4000])
