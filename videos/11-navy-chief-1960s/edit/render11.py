# Renders video 11 from timeline11.py: every shot becomes its own small MP4 (kept until its picture or texts change), then all are
# joined. Film is streamed frame by frame from the archive reels, graded, cropped to 16:9 and gets its texts on top.
# Usage: python3 render11.py BUILD_DIR [--stills 12.5,80] [--jobs 4] [--only 3,7]
import os, sys, json, subprocess, argparse, hashlib, inspect
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); sys.path.insert(0, HERE)
import look11 as L, gfx11 as G, timeline11 as T
ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--stills', default=''); ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--out', default='stills'); ap.add_argument('--only', default='', help='comma list of shot numbers')
A = ap.parse_args(); B = A.build; W, H, FPS = 1920, 1080, T.FPS
FILM = os.environ.get('FILM_DIR', '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad/v11/reels')
TL = T.build(); SH, OV, END = TL['shots'], TL['over'], TL['end']
HD = T.HD      # 1920x1080 at 24 pictures a second with a 4:3 picture inside; all others are 720x480 at 60
BAL = json.load(open(os.path.join(HERE, 'data', 'balance.json')))      # per reel: black, white, middle per colour and saturation, measured by data/balance.py
SW, SHH = 1440, 1080
def path(reel): return os.path.join(FILM, T.REELS[reel][0] + '.mp4')
def crop(q): return 'crop=1440:1080:240:0' if q['reel'] in HD else 'crop=686:468:17:6,scale=1440:1080:flags=lanczos'

def cadence(q, dur):
    """The small reels hold every film picture for two or three sixtieths of a second. Picks the sixtieths that show one new film picture each,
    so that movement stays smooth at 24 pictures a second. Returns frame numbers counted from the start of the shot."""
    if q['reel'] in HD: return None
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
    sp = q['speed']; vf = 'setpts=PTS-STARTPTS,fps=24' if q['reel'] in HD else "select='" + '+'.join(f'eq(n,{i})' for i in picks) + "',setpts=N/24/TB"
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
def film_look(sh, img, u, t):
    e = L.ease(u) if sh['kind'] == 'still' else u; im = view(img, L.lerp(*sh['z'], e), L.lerp(*sh['x'], e), L.lerp(*sh['y'], e))
    if sh.get('night'): im = G.night(im, sh['night'])
    if sh.get('fog'): im = G.fog(im, t, sh['fog'])
    return L.dim(im, sh['dim'])
_still = {}
def still_img(q):
    if q['pic'] not in _still: _still[q['pic']] = Image.open(os.path.join(VID, 'media', 'stills', q['pic'])).convert('RGB')
    return _still[q['pic']]

FN = {'painted': L.painted, 'written': L.written, 'ring': G.ring, 'art': G.art, 'point': G.point, 'flags': G.flags, 'lamp': G.lamp, 'spoken': G.spoken, 'wave': G.wave, 'card': G.card, 'outline': G.outline, 'box': G.box, 'tally': G.tally, 'hammers': G.hammers,
      'heights': G.heights, 'total': G.total, 'form': G.form, 'water': G.water, 'blindfold': G.blindfold, 'through': G.through, 'subscribe': G.subscribe, 'end_card': G.end_card}
ORDER = {'through': 0, 'water': 1, 'plate': 2, 'blindfold': 3, 'flags': 9}
def overlays(img, t, evs, door=None):
    for o in evs:
        if not (o['t0'] - 1e-6 <= t + .5 / FPS < o['t1']): continue        # counted like the cuts, so a drawing starts on the first picture of its shot
        n, kw = o['name'], o['kw']
        if n == 'plate': img = L.plate(img, t, o['t0'], o['t1'], kw['lines'][0], kw['lines'][1], right=kw['right'], y=kw.get('y'))
        elif n == 'through': img = G.through(img, t, o['t0'], o['t1'], door=door, **kw)
        else: img = FN[n](img, t, o['t0'], o['t1'], **kw)
    return img
def events(a): return sorted((o for o in OV if o['t0'] < a['t1'] and o['t1'] > a['t0']), key=lambda o: (ORDER.get(o['name'], 4), o['t0']))
def door_for(i, evs):
    """the open door in front of the chiefs' room: one film picture, in the colours of the shot before"""
    if not any(o['name'] == 'through' for o in evs): return None
    r = Reel(dict(reel='DO', tin=331.6, speed=1.0), 1, [0]); im = graded(r.read(), dict(reel='DO'), looks(SH[i - 1])[0]); r.close(); return im

def base(sh, t, src, u):
    k = sh['kind']
    if k == 'film': return film_look(sh, graded(src[0].read(), sh, sh['_lv'][0]), u, t)
    if k == 'still': return film_look(sh, graded(still_img(sh), sh, sh['_lv'][0]), u, t)
    if k == 'screen': im = view(graded(src[0].read(), sh, sh['_lv'][0]), L.lerp(*sh['z'], u), L.lerp(*sh['x'], u), L.lerp(*sh['y'], u), SW, SHH); return G.screen(im, t, sh['t0'] if sh['first'] else -9, int(t * FPS))
    raise SystemExit(k)
def pieces(sh): return [sh] if sh['kind'] in ('film', 'screen') else []
def looks(sh): return [levels(q, sh['t1'] - sh['t0']) for q in (pieces(sh) or [dict(sh, speed=1.0)])]

# a finished shot is kept until its own spec, its texts, or the code that draws exactly those things changes
COMMON = (L.finish, L.grain, L.vignette, L.dim, L.noise, L.put, L.shade)
DEPS = {'film': (film_look, graded, view, levels, crop, cadence, chain, flashes, Reel, G.night, G.fog), 'screen': (graded, view, levels, crop, cadence, chain, flashes, Reel, G.screen), 'still': (film_look, graded, view, levels, still_img)}
WAXED = (L.stroke, L.draw, L.line_pts, L.ring_pts, G.sketch, G.at, G.smooth, G.arc, L.written, L.word, L.wipe); PAINTED = (L.painted, L.word, L.wipe)
MORE = {'plate': (L.plate, L.plate_img), 'painted': PAINTED, 'written': WAXED[-3:], 'ring': WAXED, 'point': (*WAXED, G.arrow), 'flags': (G.flutter, G.flag_art), 'card': (*WAXED, G.lay_card, G.card_img), 'outline': WAXED, 'box': (*WAXED, G.lay_card, G.card_img), 'tally': WAXED, 'hammers': (*WAXED, *PAINTED, G.hammer),
        'heights': WAXED, 'total': (*WAXED, *PAINTED), 'form': (*WAXED, *PAINTED), 'water': WAXED, 'through': (G.door_mask,), 'subscribe': WAXED, 'end_card': (*WAXED, *PAINTED, G.arrow)}
def key_of(sh, evs, before=()):
    fs = list(COMMON) + list(DEPS[sh['kind']])
    for o in evs: fs.extend(((FN[o['name']],) if o['name'] in FN else ()) + MORE.get(o['name'], ()) + ((*WAXED, G.ART[o['kw']['what']], G.dashed) if o['name'] == 'art' else ()))
    return hashlib.md5((json.dumps([sh, evs, BAL[sh['reel']], *before], sort_keys=True, default=str) + ''.join(inspect.getsource(f) for f in dict.fromkeys(fs))).encode()).hexdigest()[:12]
def before(i): return [SH[i - 1], G.OPENING] if any(o['name'] == 'through' for o in events(SH[i])) else []
def frames_of(sh): return int(round(sh['t0'] * FPS)), int(round(sh['t1'] * FPS))
def picture(i, t, evs=None):
    """one finished picture of shot i, without the grain"""
    sh = dict(SH[i]); dur = sh['t1'] - sh['t0']; u = (t - sh['t0']) / dur; sh['_lv'] = looks(sh); src = []; evs = events(sh) if evs is None else evs
    for q in pieces(sh):
        k = int((t - sh['t0']) * q['speed'] * 24); c = cadence(q, dur); src.append(Reel(dict(q, tin=q['tin'] + (k / 24 if c is None else c[min(k, len(c) - 1)] / 60), speed=1.0), 1, [0]))
    img = overlays(base(sh, t, src, u), t, evs, door_for(i, evs)); [x.close() for x in src]; return img
def render_shot(i):
    sh = dict(SH[i]); f0, f1 = frames_of(sh); n = f1 - f0; evs = events(sh); key = key_of(sh, evs, before(i)); out = os.path.join(B, 'shots', f'{i:03d}.mp4')
    if os.path.exists(out + '.ok') and open(out + '.ok').read() == key: return i, 0
    dur = sh['t1'] - sh['t0']; sh['_lv'] = looks(sh); src = []
    for q in pieces(sh): c = cadence(q, dur); src.append(Reel(q, n, c, flashes(q, n, c)))
    door = door_for(i, evs)
    enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-threads', '2', out], stdin=subprocess.PIPE)
    for k in range(n):
        t = (f0 + k) / FPS; img = base(sh, t, src, k / max(1, n - 1)); enc.stdin.write(L.finish(overlays(img, t, evs, door), f0 + k, 2.4).tobytes())
    enc.stdin.close(); enc.wait(); [s.close() for s in src]
    if enc.returncode: raise SystemExit(f'encoder failed on shot {i}')
    open(out + '.ok', 'w').write(key); return i, n
def still(t):
    i = next(k for k, a in enumerate(SH) if a['t0'] <= t < a['t1']); img = L.finish(picture(i, t), int(t * FPS), 2.4)
    p = os.path.join(B, A.out, f'{t:07.2f}.jpg'); img.save(p, quality=90); return p, i

if __name__ == '__main__':
    os.makedirs(os.path.join(B, 'shots'), exist_ok=True)
    if A.stills:
        os.makedirs(os.path.join(B, A.out), exist_ok=True)
        with Pool(A.jobs) as pool: print('\n'.join(f'{p} shot {i}' for p, i in pool.map(still, [float(x) for x in A.stills.split(',')], chunksize=1)))
        sys.exit()
    todo = sorted([int(x) for x in A.only.split(',')] if A.only else range(len(SH)), key=lambda i: -(SH[i]['t1'] - SH[i]['t0'])); done = 0
    with Pool(A.jobs) as pool:
        for i, n in pool.imap_unordered(render_shot, todo, chunksize=1):
            done += 1
            if n and done % 10 == 0: print(f'{done}/{len(SH)}', flush=True)
    if A.only: sys.exit()
    with open(os.path.join(B, 'list.txt'), 'w') as f: f.writelines(f"file '{os.path.abspath(os.path.join(B, 'shots', f'{i:03d}.mp4'))}'\n" for i in range(len(SH)))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'list.txt'), '-c', 'copy', os.path.join(B, 'video11_silent.mp4')], check=True); print('joined', os.path.join(B, 'video11_silent.mp4'))
