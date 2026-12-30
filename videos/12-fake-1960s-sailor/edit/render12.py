# Renders video 12 from timeline12.py: every shot becomes its own small MP4 (kept until its picture or texts change), then all are joined.
# Four kinds of picture: film (streamed frame by frame from the archive reels, graded, cropped to 16:9), table (the counter from above, with film
# in the coffee where the shot list says so), low (a camera at the counter). Paper strips and slips lie on top of film.
# Usage: python3 render12.py BUILD_DIR [--stills 12.5,80] [--jobs 4] [--only 3,7]
import os, sys, json, subprocess, argparse, hashlib, inspect, math
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); sys.path.insert(0, HERE)
import look12 as L, counter12 as C, props12 as P, timeline12 as T
ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--stills', default=''); ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--out', default='stills'); ap.add_argument('--only', default='', help='comma list of shot numbers')
A = ap.parse_args(); B = A.build; W, H, FPS = 1920, 1080, T.FPS
FILM = os.environ.get('FILM_DIR', '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad/v12/reels')
TL = T.build(); SH, OV, END = TL['shots'], TL['over'], TL['end']
HD, TV = T.HD, T.TV      # HD: 1920x1080 at 24 pictures a second with a 4:3 picture inside; TV: a video tape with 30; all others are 720x480 at 60
BAL = json.load(open(os.path.join(HERE, 'data', 'balance.json')))      # per reel: black, white, middle per colour and saturation, measured by data/balance.py
SW, SHH = 1440, 1080
def path(reel): return os.path.join(FILM, T.REELS[reel][0] + '.mp4')
def crop(q): return 'crop=1440:1080:240:0' if q['reel'] in HD else 'crop=686:468:17:6,scale=1440:1080:flags=lanczos'

def cadence(q, dur):
    """The small reels hold every film picture for two or three sixtieths of a second. Picks the sixtieths that show one new film picture each,
    so that movement stays smooth at 24 pictures a second. Returns frame numbers counted from the start of the shot."""
    if q['reel'] in HD or q['reel'] in TV: return None
    n = int(np.ceil(dur * q['speed'] * 24)) + 6; p = os.path.join(B, 'levels', f"cad_{q['reel']}_{q['tin']:.3f}_{n}.json")
    if os.path.exists(p): return json.load(open(p))
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f"{q['tin']:.3f}", '-t', f'{n / 24 + .3:.3f}', '-i', path(q['reel']), '-vf', 'crop=686:468:17:6,scale=240:180:flags=area,format=gray', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 180, 240).astype(np.float32); m = len(v); n = min(n, int((m - 3) / 2.5)); D = {}; sharp = np.abs(np.diff(v, axis=2)).mean((1, 2)); sharp = sharp / (np.median(sharp) + 1e-6)
    d = lambda i, j: D.setdefault((i, j), float(np.abs(v[i] - v[j]).mean())); ref = np.median([d(i, i + 2) for i in range(0, m - 2, 3)]) + 1e-3
    best = {i: (0.6 * float(sharp[i]), [i]) for i in range(min(5, m))}
    for k in range(1, n):        # each step is two or three sixtieths, never further than two away from the even rhythm
        nx = {}
        for i, (s, seq) in best.items():
            for st in (2, 3):
                j = i + st
                if j >= m or abs(j - 2.5 * k - 2) > 2.6: continue
                val = s + min(1.0, d(i, j) / ref) + 0.6 * float(sharp[j])
                if j not in nx or val > nx[j][0]: nx[j] = (val, seq + [j])
        best = nx or best
    out = max(best.values(), key=lambda b: b[0])[1]; os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(out, open(p + f'.{os.getpid()}', 'w')); os.replace(p + f'.{os.getpid()}', p); return out

def levels(q, dur):
    """automatic levels from a few small samples of the shot, on top of the balance of its reel (removes the faded-print cast), soft S-curve"""
    key = f"{q['reel']}_{q['tin']:.2f}_{dur:.2f}_{q['floor']}_{q['lift']}_{q.get('soft', 0)}_{q.get('gain', '')}_{'o' if q.get('own') else 'r' + hashlib.md5(json.dumps(BAL[q['reel']]).encode()).hexdigest()[:6]}"; p = os.path.join(B, 'levels', key + '.json')
    if os.path.exists(p): return json.load(open(p))
    secs = max(0.3, dur * q['speed'])
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f"{q['tin']:.3f}", '-t', f'{secs:.3f}', '-i', path(q['reel']), '-vf', f"{'crop=1440:1080:240:0' if q['reel'] in HD else 'crop=686:468:17:6'},scale=240:180:flags=area,fps={max(4, 9 / secs):.3f}", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 180, 240, 3)[:, 8:-8, 8:-8].astype(np.float32); x = np.arange(256, dtype=np.float32); fl = q['floor']; src = [a[..., c] for c in range(3)]; ends, md = [], (1, 1, 1)
    if q.get('own'):
        for v in src: lo, hi = np.percentile(v, 0.5), np.percentile(v, 99.5); ends.append((lo, max(hi, lo + fl)))
    else:
        black, white, md, _ = BAL[q['reel']]; sp = np.subtract(white, black); v = ((a - np.float32(black)) / np.float32(sp)) @ np.float32((.30, .59, .11)); lo, hi = np.percentile(v, 0.5), np.percentile(v, 99.5); hi = max(hi, lo + fl / sp.mean())
        ends = [(k + lo * w, k + hi * w) for k, w in zip(black, sp)]
    if q.get('gain'): ends = [(lo, lo + (hi - lo) / g) for (lo, hi), g in zip(ends, q['gain'])]
    def curve(lo, hi, g): y = np.clip((x - lo) / (hi - lo), 0, 1) ** g; y = y + 0.16 * np.sin(np.pi * y) * (y - 0.5); return 6 + y * 243
    for g in np.arange(1.0, 0.54, -0.03):
        cv = [curve(lo, hi, g * m) for (lo, hi), m in zip(ends, md)]; mean = float(np.mean([np.interp(v, x, k).mean() for v, k in zip(src, cv)]))
        if mean >= q['lift']: break
    if q.get('soft'): cv = [k * (1 - q['soft']) + x * q['soft'] for k in cv]
    lut = [int(v) for k in cv for v in np.clip(k, 0, 255)]
    os.makedirs(os.path.join(B, 'levels'), exist_ok=True); json.dump(lut, open(p + f'.{os.getpid()}', 'w')); os.replace(p + f'.{os.getpid()}', p); return lut

def matrix(sat, tone): k = (1 - sat) / 3; return tuple(v * g for g, row in zip(tone, ((sat + k, k, k, 0), (k, sat + k, k, 0), (k, k, sat + k, 0))) for v in row)
MATS = {r: matrix(b[3], (1.01, 1.0, 0.985)) for r, b in BAL.items()}
def graded(img, q, lut): return img.point(lut).convert('RGB', MATS[q['reel']])

def chain(q, picks):
    """the ffmpeg filters that turn the reel into 24 film pictures a second at the speed of the shot"""
    sp = q['speed']
    if q['reel'] in TV: return f"setpts=(PTS-STARTPTS)/{sp:.5f}," + ('fps=24' if sp > .79 else 'minterpolate=fps=24:mi_mode=blend')
    vf = 'setpts=PTS-STARTPTS,fps=24' if q['reel'] in HD else "select='" + '+'.join(f'eq(n,{i})' for i in picks) + "',setpts=N/24/TB"
    return vf + ('' if abs(sp - 1) < 1e-3 else f",setpts=PTS/{sp:.5f}," + (f'minterpolate=fps={FPS}:mi_mode=blend' if sp < 0.93 else f'fps={FPS}'))
def flashes(q, n, picks):
    """pictures of the shot that are spoiled for a moment: light that got in at a splice, a lab mark, one white picture between two scenes.
    They jump away from the picture before and come back within a quarter of a second. The picture before is shown instead."""
    p = os.path.join(B, 'levels', f"flash_{q['reel']}_{q['tin']:.3f}_{q['speed']:.4f}_{n}.json")
    if os.path.exists(p): return set(json.load(open(p)))
    raw = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', f"{q['tin']:.3f}", '-t', f"{n / FPS * q['speed'] + .6:.3f}", '-i', path(q['reel']), '-vf', f"{chain(q, picks)},{'crop=1440:1080:240:0' if q['reel'] in HD else 'crop=686:468:17:6'},scale=64:48:flags=area", '-r', str(FPS), '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], check=True, capture_output=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 48, 64, 3).astype(np.float32); m = len(v); g = v.reshape(m, 4, 12, 8, 8, 3).mean((2, 4)); bad, i = [], 1      # 4 x 8 blocks: people who move hardly change them, light does
    far = lambda a, b: float(np.sort(np.abs(g[a] - g[b]).max(-1).ravel())[-8:].mean()); d = [0] + [far(k, k - 1) for k in range(1, m)]                         # the quarter of the picture that changes most
    while i < m - 1:
        calm = max(.5, float(np.median(d[max(1, i - 8):i + 9]))); back = next((k for k in range(1, 9) if i + k < m and far(i + k, i - 1) < .45 * d[i]), 0) if d[i] > max(9, 3 * calm) else 0
        if back:
            while back < 9 and i + back + 1 < m and d[i + back + 1] > 3 * calm: back += 1
            bad += range(i, i + back); i += back
        i += 1
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(bad, open(p + f'.{os.getpid()}', 'w')); os.replace(p + f'.{os.getpid()}', p)
    if bad: print(f"  repaired {q['reel']} {q['tin']:.2f}: pictures {bad}", flush=True)
    return set(bad)

class Reel:
    """streams the frames of one film shot"""
    def __init__(s, q, n, picks=None, bad=()):
        hd = q['reel'] in HD; secs = n / FPS * q['speed'] + (0.4 if hd else 0.6); dn = 'hqdn3d=0.8:0.8:2:2' if hd else 'hqdn3d=1.4:1.4:3:3'; s.last = None; s.k = 0; s.bad = bad
        s.p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', f"{q['tin']:.3f}", '-t', f'{secs:.3f}', '-i', path(q['reel']), '-vf', f'{chain(q, picks)},{dn},{crop(q)},unsharp=5:5:{0.45 if hd else 0.7}:5:5:0', '-r', str(FPS), '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=1 << 22)
    def read(s):
        raw = s.p.stdout.read(SW * SHH * 3); k = s.k; s.k += 1
        if len(raw) == SW * SHH * 3 and not (k in s.bad and s.last is not None): s.last = Image.frombytes('RGB', (SW, SHH), raw)
        if s.last is None: raise SystemExit('no film frames')
        return s.last
    def close(s): s.p.stdout.close(); s.p.wait()

def view(img, z, x, y, w=W, h=H):
    """16:9 piece of the 4:3 picture: x and y (0..1) say where the piece sits, z is the zoom"""
    iw, ih = img.size; cw = iw / z; ch = cw * h / w
    if ch > ih: ch = ih; cw = ch * w / h
    x0, y0 = (iw - cw) * L.clamp(x), (ih - ch) * L.clamp(y); return img.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
def film_look(sh, img, u): return L.dim(view(img, L.lerp(*sh['z'], u), L.lerp(*sh['x'], u), L.lerp(*sh['y'], u)), sh['dim'])

# ---------- film that shows in the coffee ----------
def pool_of(i):
    """which film lies in the coffee of shot i: (film shot, first second in the reel, time it starts, time it ends, colours measured over that many seconds, stands it still)"""
    p = SH[i].get('pool')
    if not p: return None
    a = SH[i]
    if p['k'] > 0: q = SH[i + 1]; pre = a['t1'] - p['t']; return dict(q, tin=round(q['tin'] - pre * q['speed'], 3)), p['t'], a['t1'], q, q['t1'] - q['t0']
    return dict(p['q']), p['t'], a['t1'], p['q'], a['t1'] - p['t']
def pool_frames(i):
    """number of the first frame that needs film, and how many there are"""
    f0, f1 = frames_of(SH[i]); a = max(f0, math.ceil(pool_of(i)[1] * FPS - 1e-6)); return a, f1 - a

FN = {'label': L.label, 'slip': L.slip, 'end_card': L.end_card}
def overlays(img, t, evs):
    for o in evs:
        if o['t0'] - 1e-6 <= t + .5 / FPS < o['t1']: img = FN[o['name']](img, t, o['t0'], o['t1'], **o['kw'])        # counted like the cuts, so a strip starts on the first picture of its shot
    return img
def events(a): return sorted((o for o in OV if o['t0'] < a['t1'] and o['t1'] > a['t0']), key=lambda o: ({'label': 0}.get(o['name'], 4), o['t0']))
LOWK = dict(amb=.95, bar=1.05, left=2.6, right=2.6, mid=2.6, alarm=1.0)
def low_view(cam, t):
    """camera at the counter: zoom, x, y from the list of (time, zoom, x, y)"""
    k = [q for q in cam if q[0] <= t] or [cam[0]]; n = [q for q in cam if q[0] > t]
    if not n: return k[-1][1:]
    a, b = k[-1], n[0]; u = L.ease((t - a[0]) / max(1e-6, b[0] - a[0])) if a is not b else 0; return tuple(L.lerp(p, q, u) for p, q in zip(a[1:], b[1:]))
def low_weights(t): return {n: C.lamp('amb' if n == 'bar' else n, t) * k for n, k in LOWK.items()}
def base(i, t, src, u):
    sh = SH[i]; k = sh['kind']
    if k == 'film': return film_look(sh, graded(src[0].read(), sh, sh['_lv']), u)
    if k == 'table':
        v = C.drift(C.path(sh['cam'], t), t); f, a, age = None, 0.0, 9.0
        if src and t >= src[1] - 1e-6: q = src[2]; f = L.dim(view(graded(src[0].read(), q, src[3]), q['z'][0], q['x'][0], q['y'][0]), q['dim']); age = t - src[1]; p = sh['pool']; a = L.ease(age / max(.04, p['d'])) * p.get('top', 1) * (1 - L.ease((t - p['out']) / p['od']) if 'out' in p else 1)
        return C.top(v, t, sh['stage'], f, a, age)
    if k == 'low': z, x, y = low_view(sh['cam'], t); s = .0016; return C.low(sh['name'], t, z * (1.004 + .0015 * math.sin(t * .8)), x + s * math.sin(t * .9) * 4, y + s * math.sin(t * .67 + 1) * 4, low_weights(t))
    raise SystemExit(k)

# a finished shot is kept until its own spec, its texts, the lamps and papers in it, or the code that draws exactly those things changes
COMMON = (L.finish, L.grain, L.vignette, L.dim, L.noise); FILMS = (film_look, graded, view, levels, crop, cadence, chain, flashes, Reel); PENS = (L.ink_mask, L.reveal, L.stroke, L.scrap)
COUNTER = open(os.path.join(HERE, 'counter12.py')).read().split('# ---------- the counter from the front ----------'); PAPERS = open(os.path.join(HERE, 'props12.py')).read() + open(os.path.join(HERE, 'set', 'check_art.py')).read()
MORE = {'label': (L.scrap, L.lay), 'slip': (*PENS, L.lay), 'end_card': (*PENS, L.lay, L.slip)}
def plate_sizes(sh): low, st = ('open', 'lowleft', 'lowright', 'end'), ('nobuttons', 'buttons'); use = (lambda n: n in (sh['name'], 'white')) if sh['kind'] == 'low' else (lambda n: n in (*st, 'white')) if sh['stage'] else (lambda n: n not in low + st); return sorted((f, os.path.getsize(os.path.join(C.SETD, f))) for f in os.listdir(C.SETD) if use(f.split('_')[0]))
def state_of(sh):
    """everything on the counter that this shot can show"""
    a, b = sh['t0'] - .1, sh['t1'] + .1; lamps = {n: [round(C.track(tr, a, 0.0), 3)] + [q for q in tr if a - 4 < q[0] < b] for n, tr in C.STATE['lamps'].items()}
    ps = {n: dict(p, marks=[m for m in p['marks'] if m['t'] < b]) for n, p in C.STATE['props'].items() if p['stage'] == sh.get('stage', False) and (sh['kind'] == 'table' or n in C.FRONT.get(sh['name'], ())) and p['track'][0][0] < b and not (p.get('out') and p['out'] <= a)}
    if sh['kind'] == 'low': return lamps, ps
    return lamps, {s: [C.level(s, a)] + [q for q in tr if a < q[0] < b] for s, tr in C.STATE['level'].items()}, ps, C.STATE['third'] if C.STATE['third'] and C.STATE['third'][0] < b else None, C.STATE['buttons'] if sh['stage'] else None
def key_of(i):
    sh = SH[i]; evs = events(sh); fs = list(COMMON); parts = [{k: v for k, v in sh.items() if k != '_lv'}, evs]
    for o in evs: fs += [FN[o['name']], *MORE[o['name']]]
    if sh['kind'] == 'film': fs += FILMS; parts.append(BAL[sh['reel']])
    else:
        parts += [state_of(sh), plate_sizes(sh), COUNTER[0] if sh['kind'] == 'table' else COUNTER[1], LOWK if sh['kind'] == 'low' else 0]; fs += [base]
        fs += PENS; parts.append(PAPERS)
        if sh.get('pool'): fs += FILMS; q = pool_of(i); parts += [{k: v for k, v in x.items() if k != '_lv'} if isinstance(x, dict) else x for x in q]; parts.append(BAL[q[0]['reel']])
    return hashlib.md5((json.dumps(parts, sort_keys=True, default=str) + ''.join(inspect.getsource(f) for f in dict.fromkeys(fs))).encode()).hexdigest()[:12]
def frames_of(sh): return int(round(sh['t0'] * FPS)), int(round(sh['t1'] * FPS))
def open_film(i, at=None):
    """the reels this shot needs; at: only for one still at that time"""
    sh = SH[i]; dur = sh['t1'] - sh['t0']
    if sh['kind'] == 'film':
        sh['_lv'] = levels(sh, dur); c = cadence(sh, dur)
        if at is None: n = frames_of(sh)[1] - frames_of(sh)[0]; return [Reel(sh, n, c, flashes(sh, n, c))]
        return [one(sh, c, at - sh['t0'])]
    if sh.get('pool'):
        q, t0, t1, whole, wd = pool_of(i); lut = levels(whole, wd); c = cadence(q, t1 - t0)
        if at is None: n = pool_frames(i)[1]; return [Reel(q, n, c, flashes(q, n, c)), pool_frames(i)[0] / FPS, q, lut]
        return [one(q, c, max(0, at - t0)), t0, q, lut]
    return []
def one(q, c, dt): k = int(dt * q['speed'] * 24); return Reel(dict(q, tin=q['tin'] + (dt * q['speed'] if q['reel'] in TV else k / 24 if c is None else c[min(k, len(c) - 1)] / 60), speed=1.0), 1, [0])
def picture(i, t, evs=None):
    """one finished picture of shot i, without the grain"""
    sh = SH[i]; src = open_film(i, t); img = overlays(base(i, t, src, (t - sh['t0']) / (sh['t1'] - sh['t0'])), t, events(sh) if evs is None else evs)
    if src: src[0].close()
    return img
def render_shot(i):
    sh = SH[i]; f0, f1 = frames_of(sh); n = f1 - f0; evs = events(sh); key = key_of(i); out = os.path.join(B, 'shots', f'{i:03d}.mp4')
    if os.path.exists(out + '.ok') and open(out + '.ok').read() == key: return i, 0
    src = open_film(i)
    enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-threads', '2', out], stdin=subprocess.PIPE)
    for k in range(n):
        t = (f0 + k) / FPS; enc.stdin.write(L.finish(overlays(base(i, t, src, k / max(1, n - 1)), t, evs), f0 + k, 2.4).tobytes())
    enc.stdin.close(); enc.wait()
    if src: src[0].close()
    if enc.returncode: raise SystemExit(f'encoder failed on shot {i}')
    open(out + '.ok', 'w').write(key); return i, n
def safe(i):
    """one bad shot must not stop the others"""
    try: return render_shot(i)
    except Exception as e: import traceback; return i, 'ERROR ' + repr(e) + ' ' + traceback.format_exc().splitlines()[-3].strip()
def still(t):
    i = next(k for k, a in enumerate(SH) if a['t0'] <= t < a['t1']); img = L.finish(picture(i, t), int(t * FPS), 2.4)
    p = os.path.join(B, A.out, f'{t:07.2f}.jpg'); img.save(p, quality=90); return p, i

if __name__ == '__main__':
    os.makedirs(os.path.join(B, 'shots'), exist_ok=True)
    if A.stills:
        os.makedirs(os.path.join(B, A.out), exist_ok=True)
        with Pool(A.jobs) as pool: print('\n'.join(f'{p} shot {i}' for p, i in pool.map(still, [float(x) for x in A.stills.split(',')], chunksize=1)))
        sys.exit()
    todo = sorted([int(x) for x in A.only.split(',')] if A.only else range(len(SH)), key=lambda i: -(SH[i]['t1'] - SH[i]['t0']) * (1 if SH[i]['kind'] == 'film' else 3)); done = 0
    with Pool(A.jobs) as pool:
        bad = 0
        for i, n in pool.imap_unordered(safe, todo, chunksize=1):
            done += 1
            if isinstance(n, str): bad += 1; print('shot', i, T.mmss(SH[i]['t0']), n, flush=True)
            elif n and done % 10 == 0: print(f'{done}/{len(SH)}', flush=True)
    if bad or A.only: sys.exit(bool(bad))
    with open(os.path.join(B, 'list.txt'), 'w') as f: f.writelines(f"file '{os.path.abspath(os.path.join(B, 'shots', f'{i:03d}.mp4'))}'\n" for i in range(len(SH)))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'list.txt'), '-c', 'copy', os.path.join(B, 'video12_silent.mp4')], check=True); print('joined', os.path.join(B, 'video12_silent.mp4'))
