"""How long every caption stays on screen after it is written out in full. Short ones come first; under half a second is too short.

    python3 check/hold.py EDIT_DIR
"""
import sys
sys.path.insert(0, sys.argv[1]); import timeline11 as T
f = lambda t: f'{int(t // 60)}:{t % 60:05.2f}'; rows = []
for o in T.build()['over']:
    k, n = o['kw'], o['name']
    if n == 'written':
        run = o['t0']
        for l in k['lines']: run = (l[1] if l[1] is not None else run) + len(l[0]) / k.get('cps', 20)
        rows.append((run, o, ' / '.join(l[0] for l in k['lines'])))
    elif n == 'painted': rows.append((max(l[1] for l in k['lines']) + .3, o, ' / '.join(l[0] for l in k['lines'])))
    elif n == 'total': rows.append((k['tl'] + .2, o, '1960 - 20'))
    elif n == 'form': rows.append((k['rows'][-1][1] + .5, o, ' / '.join(r[0] for r in k['rows'])))
for e, o, txt in sorted(rows, key=lambda r: r[1]['t1'] - r[0]): print(f"{o['t1'] - .18 - e:5.2f} s   {f(o['t0'])} written {f(e)} gone {f(o['t1'])}   {txt}")
