"""How long every handwriting stays after its last word is written. The short ones come first; under 0.7 s is too short to read.

    python3 check/hold.py EDIT_DIR
"""
import sys
sys.path.insert(0, sys.argv[1]); import timeline14 as T
f = lambda t: f'{int(t // 60)}:{t % 60:05.2f}'; rows = []; TL = T.build()
def words(p): return [w for l in p['lines'] for w in l[3]]
for s in TL['shots']:
    for p in (s.get('pen') or ()) if isinstance(s.get('pen'), list) else [s['pen']] if s.get('pen') else []:
        w = words(p)
        if w: e = max(x[2] for x in w); rows.append((s['t1'] - e, s['t0'], e, s['t1'], ' '.join(x[0] for x in w)))
for o in TL['over']:
    if o['name'] == 'ink': w = words(o['kw']['pen']); e = max(x[2] for x in w); rows.append((o['t1'] - e, o['t0'], e, o['t1'], ' '.join(x[0] for x in w)))
    if o['name'] == 'label': rows.append((o['t1'] - o['t0'] - .4, o['t0'], o['t0'] + .4, o['t1'], 'label ' + ' / '.join(str(v) for v in o['kw'].values())[:70]))
for h, a, e, z, txt in sorted(rows)[:22]: print(f'{h:5.2f} s   {f(a)} written {f(e)} gone {f(z)}   {txt[:90]}')
