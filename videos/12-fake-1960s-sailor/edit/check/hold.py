"""How long every torn slip on the film stays after it is written out in full. Short ones come first; under half a second is too short.

    python3 check/hold.py EDIT_DIR
"""
import sys
sys.path.insert(0, sys.argv[1]); import timeline12 as T
f = lambda t: f'{int(t // 60)}:{t % 60:05.2f}'; rows = []
for o in T.build()['over']:
    k = o['kw']
    if o['name'] == 'slip': rows.append((max(l[1] + len(l[0]) / k.get('cps', 24) for l in k['lines']), o, ' / '.join(l[0] for l in k['lines'])))
    elif o['name'] == 'label': rows.append((o['t0'] + .5, o, 'label ' + ' / '.join(str(v) for v in k.values())[:70]))
for e, o, txt in sorted(rows, key=lambda r: r[1]['t1'] - r[0])[:14]: print(f"{o['t1'] - .20 - e:5.2f} s   {f(o['t0'])} written {f(e)} gone {f(o['t1'])}   {txt}")
