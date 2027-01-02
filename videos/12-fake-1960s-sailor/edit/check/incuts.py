# incuts.py EDIT_DIR : shots that run across a cut in the old film (also the film that lies in the coffee). Looked at and fine: see OK
import sys, os; os.chdir(sys.argv[1]); sys.path.insert(0, '.'); import timeline12 as T
OK = {'CM': [22.38], 'RP': [470.25]}
f = lambda x: f'{int(x // 60)}:{x % 60:05.2f}'; SC = {k: sorted({y for x in v for y in (x[0], x[1])} if v and isinstance(v[0], (list, tuple)) else v) for k, v in T.SCENES.items()}; n = 0
def look(i, t0, reel, a, b):
    global n
    q = [x for x in SC.get(reel, []) if a + .04 < x < b - .04 and not any(abs(x - y) < .03 for y in OK.get(reel, []))]
    if q: n += 1; print('LOOK', i, f(t0), reel, f(a), '-', f(b), 'cut at', [f(x) for x in q])
S = T.build()['shots']
for i, s in enumerate(S):
    if s['kind'] == 'film': look(i, s['t0'], s['reel'], s['tin'], s['tin'] + (s['t1'] - s['t0']) * s['speed'])
    p = s.get('pool')
    if p and p.get('q'): q = p['q']; look(f'{i} (coffee)', p['t'], q['reel'], q['tin'], q['tin'] + (s['t1'] - p['t']) * q['speed'])
print(n, 'places to look at')
