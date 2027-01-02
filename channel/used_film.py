# used_film.py: which pieces of archive film have our videos shown already? Reads the shot lists of videos 6 and later (the first five were
# made from still pictures) and writes channel/used_film.json: {archive number: [[start, end, video], ...]} in seconds of the reel.
# Usage: PYTHONDONTWRITEBYTECODE=1 python3 channel/used_film.py          list per video and reel
#        ... used_film.py 83921 3:20-3:50                                 was this piece of this reel shown before?
import glob, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'channel', 'used_film.json')
CODE = r'''
import sys, json
sys.path.insert(0, sys.argv[1]); T = __import__(sys.argv[2]); r = T.build(); S = r['shots'] if isinstance(r, dict) else getattr(T, 'SHOTS'); R = getattr(T, 'REELS', None) or getattr(T, 'FILM', {}); out = []
for i, a in enumerate(S):
    t1 = a.get('t1') or (S[i + 1]['t0'] if i + 1 < len(S) else a['t0'] + 15)
    for q in (a, a.get('left'), a.get('right'), a.get('q')):
        if isinstance(q, dict) and 'reel' in q and 'tin' in q:       # a still made from the film counts as one second of it
            n = R.get(q['reel'], q['reel']); n = n[0] if isinstance(n, (tuple, list)) else n; tin = q['tin']
            if isinstance(tin, (int, float)): out.append([str(n), round(tin, 2), round(tin + (1.0 if a.get('kind') == 'still' else (t1 - a['t0']) * q.get('speed', 1.0)), 2)])
out += [[str(n), tin, tin + 1.0] for n, tin in getattr(T, 'STILLS', [])]; print('JSON' + json.dumps(out))
'''
def build():
    used = {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'videos', '*', 'edit', 'timeline*.py'))):
        v = int(os.path.basename(os.path.dirname(os.path.dirname(p)))[:2])
        if v < 6: continue
        r = subprocess.run([sys.executable, '-c', CODE, os.path.dirname(p), os.path.basename(p)[:-3]], capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'), cwd=os.path.dirname(p))
        m = re.search(r'JSON(\[.*\])', r.stdout)
        if not m: print('video', v, 'could not be read:', (r.stderr or r.stdout).strip().splitlines()[-1:]); continue
        for n, a, b in json.loads(m.group(1)): used.setdefault(n, []).append([a, b, v])
    for k in used: used[k].sort()
    json.dump(used, open(OUT, 'w'), indent=0); return used
def sec(x): return sum(float(q) * 60 ** i for i, q in enumerate(reversed(x.split(':'))))
def clash(used, reel, a, b, skip=None): return [u for u in used.get(str(reel), []) if min(b, u[1]) - max(a, u[0]) > 0.1 and u[2] != skip]
if __name__ == '__main__':
    if len(sys.argv) > 2:
        U = json.load(open(OUT)); a, b = (sec(x) for x in sys.argv[2].split('-')); print(clash(U, sys.argv[1], a, b) or 'not shown before')
    else:
        U = build(); mm = lambda x: f'{int(x // 60)}:{int(x % 60):02d}'
        for n, w in sorted(U.items()): print(n, 'video', sorted({q[2] for q in w}), len(w), 'scenes:', ' '.join(f'{mm(a)}-{mm(b)}' for a, b, _ in w)[:400])
