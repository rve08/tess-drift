import glob, os, zipfile
out = os.path.abspath('teams/deepseek4/pylibs')
for w in glob.glob(os.path.join(out, '*.whl')):
    with zipfile.ZipFile(w) as z:
        z.extractall(out)
    print('extracted', os.path.basename(w))
