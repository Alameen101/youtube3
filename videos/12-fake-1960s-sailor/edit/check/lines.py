# lines.py EDIT_DIR [FROM TO] : every shot with the words that are spoken over it
import sys, os; os.chdir(sys.argv[1]); sys.path.insert(0, '.'); import timeline12 as T
r = T.build(); f = lambda x: f'{int(x // 60)}:{x % 60:05.2f}'; a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 999)
W = [(T.OFF[s] + x[1], x[0]) for s in range(1, 7) for x in T.AL[s]]; W.sort()
for i, s in enumerate(r['shots']):
    if a <= i < b: print(f"#{i} {f(s['t0'])} {s['t1'] - s['t0']:.1f}s {s.get('reel') or '       ' + s['kind'] + ('*' if s.get('stage') else '')} {f(s['tin']) if 'tin' in s else ''}{' x%.2f' % s['speed'] if abs(s.get('speed', 1) - 1) > .01 else ''} | " + ' '.join(w for t, w in W if s['t0'] - .02 <= t < s['t1'] - .02))
