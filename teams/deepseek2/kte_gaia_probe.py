import requests, time, re
u = 'https://gea.esac.esa.int/tap-server/tap/async/44e2b530-0173-11f2-97d3-bc97e148b76b-O'
for i in range(20):
    r = requests.get(u, timeout=60)
    ps = re.findall(r'<uws:phase>([^<]+)', r.text)
    print(i, r.status_code, ps, flush=True)
    if ps and ps[0] in ('COMPLETED', 'ERROR', 'ABORTED'):
        print(r.text[:2000].replace('\n', ' '))
        break
    time.sleep(2)
r = requests.get(u + '/results?format=json', timeout=60)
print('results', r.status_code, len(r.text), r.text[:500].replace('\n', ' '))
