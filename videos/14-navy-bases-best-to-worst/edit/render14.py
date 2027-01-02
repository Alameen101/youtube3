# Renders the picture of Video 14: one small film per shot (kept as long as nothing in it changes), then all of them joined.
# Usage: python3 render14.py BUILD_DIR [--stills 12.5,80] [--jobs 4] [--only 3,7] [--out stills]   env FILM_DIR, SETS14, BOOK14, DRAFT=1 (word times of data/draft)
import argparse, hashlib, inspect, json, os, subprocess, sys
from multiprocessing import Pool
ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--stills'); ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--only'); ap.add_argument('--out', default='stills'); A = ap.parse_args(); B = os.path.abspath(A.build); os.environ['BUILD14'] = B
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import timeline14 as T, look14 as L, table14 as TB, film14 as F, scenes14 as S, toys14 as Y, tv14 as TV
W, H, FPS = 1920, 1080, 24; TL = T.build(); SH, OV = TL['shots'], TL['over']
KIND = {'film': S.FilmShot, 'card': S.CardShot, 'note': S.NoteShot, 'box': S.BoxShot, 'pic': S.StillShot, 'forest': S.ForestShot, 'shoe': S.ShoeShot, 'crater': Y.Crater, 'mount': Y.Mount, 'poles': Y.Poles, 'map': Y.Map, 'year': Y.Year, 'rule': Y.Rule, 'small': Y.Small, 'book': Y.Book, 'end': Y.End}
def ink(img, t, t0, t1, pen, fade=.15):
    """white ink on the picture"""
    k = json.dumps(pen, sort_keys=True)
    if k not in ink.p: ink.p[k] = L.Pen(**pen)
    return ink.p[k].draw(img, t, scale=1) if t < t1 - .02 else img
ink.p = {}
FN = {'label': L.label, 'ink': ink, 'tv': TV.hint}
def overlays(img, t, evs):
    for o in evs:
        if o['t0'] - 1e-6 <= t + .5 / FPS < o['t1']: img = FN[o['name']](img, t, o['t0'], o['t1'], **o['kw'])
    return img
def events(a): return sorted((o for o in OV if o['t0'] < a['t1'] and o['t1'] > a['t0']), key=lambda o: (o['name'] == 'label', o['t0']))
SRC = {m: open(m.__file__).read() for m in (L, TB, F, S, Y)}
def key_of(i):
    """a finished shot is used again until its own numbers, its pictures or the code of its kind change"""
    sh = SH[i]; c = KIND[sh['kind']]; txt = json.dumps([{k: v for k, v in sh.items()}, events(sh)], sort_keys=True, default=str); src = inspect.getsource(c) + inspect.getsource(L) + (SRC[TB] + ''.join(inspect.getsource(getattr(S, k)) for k in ('curled', 'stroke', 'moved')) if sh['kind'] == 'card' else '') + (SRC[F] + json.dumps(F.BAL.get(sh['q']['reel'])) if sh.get('q') else '') + (''.join(inspect.getsource(f) for f in (S.fog, S.Rain, S.field)) if sh.get('fog') or sh.get('rain') or sh.get('white') else '') + (''.join(inspect.getsource(f) for f in (S.state, S.painted, S.falling, S.look_at)) if sh['kind'] == 'box' else '') + (''.join(inspect.getsource(f) for f in (S.taped, S.dried)) if sh['kind'] == 'card' else '') + (open(TV.__file__).read() if any(o['name'] == 'tv' for o in events(sh)) else '')
    fs = sorted({v for v in json.loads(json.dumps(list(walk(sh)), default=str)) if isinstance(v, str)}); pics = []
    for d in ('cards', 'draw', 'yard', 'wood', 'ring', 'photo'):
        p = os.path.join(L.SETS, d)
        if os.path.isdir(p): pics += [(d, f, os.path.getsize(os.path.join(p, f))) for f in sorted(os.listdir(p)) if any(f.startswith(v.split('/')[-1].split('.')[0]) for v in fs if len(v) > 2)]
    return hashlib.md5((txt + src + json.dumps(pics)).encode()).hexdigest()[:12]
def walk(x):
    for v in (x.values() if isinstance(x, dict) else x if isinstance(x, (list, tuple)) else ()): yield from walk(v)
    if not isinstance(x, (dict, list, tuple)): yield x
def frames_of(sh): return int(round(sh['t0'] * FPS)), int(round(sh['t1'] * FPS))
def picture(i, t):
    sh = SH[i]; d = sh['t1'] - sh['t0']; o = KIND[sh['kind']](sh, 1, d, t - sh['t0']); img = overlays(o.frame(0, t, (t - sh['t0']) / d), t, events(sh)); o.close(); return img
def render_shot(i):
    sh = SH[i]; f0, f1 = frames_of(sh); n = f1 - f0; evs = events(sh); key = key_of(i); out = os.path.join(B, 'shots', f'{i:03d}.mp4')
    if os.path.exists(out + '.ok') and open(out + '.ok').read() == key: return i, 0
    o = KIND[sh['kind']](sh, n, sh['t1'] - sh['t0']); enc = subprocess.Popen(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-threads', '2', out], stdin=subprocess.PIPE)
    for k in range(n): t = (f0 + k) / FPS; enc.stdin.write(L.finish(overlays(np.ascontiguousarray(o.frame(k, t, k / max(1, n - 1))), t, evs), f0 + k, 2.2).tobytes())
    enc.stdin.close(); enc.wait(); o.close()
    if enc.returncode: raise SystemExit(f'encoder failed on shot {i}')
    open(out + '.ok', 'w').write(key); return i, n
def safe(i):
    try: return render_shot(i)
    except BaseException as e: import traceback; return i, 'ERROR ' + repr(e) + ' ' + ' | '.join(x.strip() for x in traceback.format_exc().splitlines()[-5:-1])
def still(t):
    i = next(k for k, a in enumerate(SH) if a['t0'] <= t < a['t1'])
    try: img = L.finish(np.ascontiguousarray(picture(i, t)), int(t * FPS), 2.2)
    except BaseException as e: import traceback; return f'{t} shot {i} ERROR {e!r} ' + ' | '.join(x.strip() for x in traceback.format_exc().splitlines()[-5:-1]), i
    p = os.path.join(B, A.out, f'{t:07.2f}.jpg'); Image.fromarray(img).save(p, quality=88); return p, i
if __name__ == '__main__':
    os.makedirs(os.path.join(B, 'shots'), exist_ok=True); os.makedirs(os.path.join(B, 'levels'), exist_ok=True)
    if A.stills:
        os.makedirs(os.path.join(B, A.out), exist_ok=True)
        with Pool(A.jobs) as pool: print('\n'.join(f'{p} shot {i}' for p, i in pool.map(still, [float(x) for x in A.stills.split(',')], chunksize=1)))
        sys.exit()
    todo = sorted([int(x) for x in A.only.split(',')] if A.only else range(len(SH)), key=lambda i: -(SH[i]['t1'] - SH[i]['t0'])); done = bad = 0
    with Pool(A.jobs) as pool:
        for i, n in pool.imap_unordered(safe, todo, chunksize=1):
            done += 1
            if isinstance(n, str): bad += 1; print('shot', i, T.mmss(SH[i]['t0']), n, flush=True)
            elif n and done % 10 == 0: print(f'{done}/{len(todo)}', flush=True)
    if bad or A.only: sys.exit(bool(bad))
    with open(os.path.join(B, 'list.txt'), 'w') as f: f.writelines(f"file '{os.path.join(B, 'shots', f'{i:03d}.mp4')}'\n" for i in range(len(SH)))
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'list.txt'), '-c', 'copy', os.path.join(B, 'video14_silent.mp4')], check=True); print('joined', os.path.join(B, 'video14_silent.mp4'))
