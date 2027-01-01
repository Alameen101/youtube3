# shown.py EDIT_DIR : which reels are shown, and how long
import sys, os; os.chdir(sys.argv[1]); sys.path.insert(0, '.'); import timeline14 as T, film14 as F
d = {}
for s in T.build()['shots']:
    if s.get('q'): d.setdefault(s['q']['reel'], []).append(s['t1'] - s['t0'])
for k, v in d.items(): print(k, F.REELS[k], len(v), 'scenes', round(sum(v), 1), 's')
print('not shown:', [k for k in F.REELS if k not in d])
