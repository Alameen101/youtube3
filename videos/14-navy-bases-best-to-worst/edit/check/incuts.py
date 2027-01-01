# incuts.py EDIT_DIR : shots that run across a cut in the old film (also the film that plays in the letters of a card). Places that were looked at and are fine: OK
import sys, os; os.chdir(sys.argv[1]); sys.path.insert(0, '.'); import timeline14 as T
OK = {}
f = lambda x: f'{int(x // 60)}:{x % 60:05.2f}'; n = 0
for i, s in enumerate(T.build()['shots']):
    q = s.get('q')
    if not q: continue
    a, b = q['tin'], q['tin'] + (s['t1'] - s['t0']) * q['speed']; c = sorted({y for x in T.SCENES.get(q['reel'], []) for y in x[:2]}); bad = [x for x in c if a + .04 < x < min(b, q.get('tout') or b) - .04 and not any(abs(x - y) < .03 for y in OK.get(q['reel'], []))]
    if bad: n += 1; print('LOOK', i, f(s['t0']), s['kind'], q['reel'], f(a), '-', f(b), 'cut at', [f(x) for x in bad])
print(n, 'places to look at')
