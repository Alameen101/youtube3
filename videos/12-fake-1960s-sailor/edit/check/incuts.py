# incuts.py EDIT_DIR : shots that run across a cut in the old film. Looked at and fine (27 Dec): see OK
import sys, os; os.chdir(sys.argv[1]); sys.path.insert(0, '.'); import timeline11 as T
OK = {'NK': [336.04, 132.67], 'AD': [81.58, 427.29, 429.88], 'AM': [329.79], 'BA': [672.17, 284.75, 574.46], 'TJ': [81.62], 'NJ': [20.71, 52.5, 53.08, 53.67], 'EN': [313.83], 'TR': [346.67, 439.83], 'GO': [161.0, 170.17, 170.42, 170.83], 'TI': [81.08], 'BI': [95.25], 'BG': [300.71]}
f = lambda x: f'{int(x // 60)}:{x % 60:05.2f}'; SC = {k: [x[0] if isinstance(x, list) else x for x in v] for k, v in T.SCENES.items()}; n = 0
for i, s in enumerate(T.build()['shots']):
    if s['kind'] == 'still': continue
    a = s['tin']; b = a + (s['t1'] - s['t0']) * s['speed']; q = [x for x in SC[s['reel']] if a - .02 < x < b - .02 and not any(abs(x - y) < .03 for y in OK.get(s['reel'], [])) and x > a + .04]
    if q: n += 1; print('LOOK', i, f(s['t0']), s['reel'], f(a), '-', f(b), 'cut at', [f(x) for x in q])
print(n, 'new places to look at')
