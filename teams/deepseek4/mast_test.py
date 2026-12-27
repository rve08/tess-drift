import json, requests
url = 'https://mast.stsci.edu/api/v0/invoke'
req = {
 'service': 'Mast.Caom.Filtered',
 'format': 'json',
 'params': {
   'columns': 'obsid,obs_id,target_name,provenance_name,t_exptime,sequence_number,dataproduct_type,obs_collection,dataRights',
   'filters': [
     {'paramName': 'target_name', 'values': ['322159738']},
     {'paramName': 'dataproduct_type', 'values': ['timeseries']},
     {'paramName': 'obs_collection', 'values': ['TESS']},
   ],
 }
}
r = requests.post(url, data={'request': json.dumps(req)}, timeout=60)
print(r.status_code, r.text[:2000])
j = r.json()
rows = j.get('data', [])
print('nrows', len(rows))
for row in rows[:5]:
    print(row)
