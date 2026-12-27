import json, os, sys, urllib.request
out = os.path.abspath('teams/deepseek4/pylibs')
os.makedirs(out, exist_ok=True)
pkgs = sys.argv[1:] or ['astropy', 'pyerfa', 'PyYAML', 'packaging']
for name in pkgs:
    with urllib.request.urlopen('https://pypi.org/pypi/%s/json' % name, timeout=30) as r:
        j = json.load(r)
    ver = j['info']['version']
    files = j['urls']
    pick = None
    for f in files:
        fn = f['filename']
        if fn.endswith('.whl') and ('win_amd64' in fn or 'any.whl' in fn):
            if 'cp314' in fn or 'abi3' in fn or 'py3-none' in fn:
                pick = f
                if 'cp314' in fn and 'win_amd64' in fn:
                    break
    if pick is None:
        print('NO WHEEL', name, [f['filename'] for f in files][:10])
        continue
    print(name, ver, pick['filename'])
    dest = os.path.join(out, pick['filename'])
    if not os.path.exists(dest):
        urllib.request.urlretrieve(pick['url'], dest)
        print('downloaded', os.path.getsize(dest))
