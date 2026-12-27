from des_tap import *
no_tap.C=D
q=(D/'multiple_orbits.sql').read_text().replace('AND n.period BETWEEN','AND n.period2 BETWEEN')
(D/'second.sql').write_text(q)
try:tap(q,'second')
except Exception as e:fail('sample','period2',e)
