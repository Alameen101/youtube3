# Renders video 9 from timeline9.py: every shot becomes its own small MP4 (kept until its picture or texts change), then all are
# joined. Film is streamed frame by frame from the archive reels, graded, cropped to 16:9 and gets its texts on top.
# Usage: python3 render9.py BUILD_DIR [--stills 12.5,80] [--sheet name] [--jobs 4]
import os, sys, json, subprocess, argparse, hashlib, inspect
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); sys.path.insert(0, HERE)
import look9 as L, gfx9 as G, timeline9 as T
ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--stills', default=''); ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--out', default='stills'); ap.add_argument('--only', default='', help='comma list of shot numbers')
A = ap.parse_args(); B = A.build; W, H, FPS = 1920, 1080, T.FPS
SCR = os.environ.get('FILM_ROOT', '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad')
CARDDIR = os.path.join(VID, 'media', 'cards'); TL = T.build(); SH, OV, END = TL['shots'], TL['over'], TL['end']
SRC = {'A': 'v7film', 'B': 'v7film', 'P1': 'v7film', 'P2': 'v7film', 'I1': 'v9film_itr', 'I2': 'v9film_itr', 'VN': 'v9film_vn', 'LC': 'v9film_vn'}
CROP = {'VN': 'crop=704:468:8:6,scale=1440:1080:flags=lanczos', 'LC': 'crop=660:440:30:20,scale=1440:1080:flags=lanczos', 'I1': 'crop=1440:1080:240:0,deflicker=s=15:m=am', 'I2': 'crop=1440:1080:240:0,deflicker=s=15:m=am'}
# Colour film fades the same way over a whole reel, so every reel has one fixed balance, measured over all shots we use: its black, white
# and middle per colour, and the saturation. A shot only decides how far its brightness is stretched (own=True: balance from the shot itself).
BAL = {'B': ((48, 39, 33), (97, 98, 102.5), (1, 1, 1), 1.12), 'VN': ((20, 19, 12), (232, 246, 222), (1, .87, 1.05), .90), 'P1': ((25, 30, 21), (228, 218, 218), (1, 1, 1), 1.05),
       'P2': ((43, 27, 29), (221, 228, 228), (1, 1, 1), 1.05), 'I1': ((18, 33, 34), (172, 177, 173), (1, 1, 1), 1.0), 'I2': ((18, 25, 23), (154, 162, 166), (1, 1, 1), 1.0)}
SW, SHH = 1440, 1080

def reel_args(q, secs):
    """input options and picture filter for one reel"""
    reel = q['reel']; vf = CROP.get(reel, 'crop=1440:1080:240:0')
    if q.get('night'): vf += ',hqdn3d=7:6:12:12'
    elif reel == 'B': vf += ',hqdn3d=1.2:1.2:3:3'
    return ['-ss', f"{q['tin']:.3f}", '-t', f'{secs:.3f}', '-i', os.path.join(SCR, SRC[reel], T.REELS[reel][0] + '.mp4')], vf

def levels(q, dur):
    """automatic levels from a few small samples of the shot, on top of the balance of its reel (removes the faded-print cast), soft S-curve"""
    key = f"{q['reel']}_{q['tin']:.2f}_{dur:.2f}_{q['floor']}_{q['lift']}_{'n4' if q['night'] else 'd' if q['reel'] in T.MONO or q.get('own') else 'r1'}"; p = os.path.join(B, 'levels', key + '.json')
    if os.path.exists(p): return json.load(open(p))
    secs = max(0.3, dur * q['speed']); inp, vf = reel_args(q, secs)
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', *inp, '-vf', f'{vf},scale=240:180:flags=area,fps={max(4, 9 / secs):.3f}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 180, 240, 3)[:, 8:-8, 8:-8].astype(np.float32); x = np.arange(256, dtype=np.float32); fl = q['floor']
    if q['night']:           # night scenes: neutral black for every colour, bright lamps may clip
        los = [np.percentile(a[..., c], 22) for c in range(3)]; lum = np.mean([a[..., c] - los[c] for c in range(3)], axis=0); span = max(np.percentile(lum, 97.5), 26); lut = [int(v) for lo in los for v in np.clip(5 + np.clip((x - lo) / span, 0, 1.04) ** 0.72 * 205, 0, 236)]
        os.makedirs(os.path.join(B, 'levels'), exist_ok=True); json.dump(lut, open(p + f'.{os.getpid()}', 'w')); os.replace(p + f'.{os.getpid()}', p); return lut
    mono = q['reel'] in T.MONO; src = [a.mean(axis=3)] if mono else [a[..., c] for c in range(3)]; ends, mid = [], (1, 1, 1)
    if mono or q.get('own'):
        for v in src: lo, hi = np.percentile(v, 0.7 if mono else 0.5), np.percentile(v, 99.6 if mono else 99.5); ends.append((lo, max(hi, lo + fl)))
    else:
        black, white, mid, _ = BAL[q['reel']]; sp = np.subtract(white, black); v = ((a - np.float32(black)) / np.float32(sp)) @ np.float32((.30, .59, .11)); lo, hi = np.percentile(v, 0.5), np.percentile(v, 99.5); hi = max(hi, lo + fl / sp.mean())
        ends = [(k + lo * w, k + hi * w) for k, w in zip(black, sp)]
    def curve(lo, hi, g): y = np.clip((x - lo) / (hi - lo), 0, 1) ** g; y = y + (0.2 if mono else 0.16) * np.sin(np.pi * y) * (y - 0.5); return (8 + y * 240) if mono else (6 + y * 243)
    for g in np.arange(1.0, 0.54, -0.03):
        cv = [curve(lo, hi, g * m) for (lo, hi), m in zip(ends, mid)]; mean = float(np.mean([np.interp(v, x, k).mean() for v, k in zip(src, cv)]))
        if mean >= q['lift']: break
    lut = [int(v) for k in (1.02, 1.0, 0.96) for v in np.clip(cv[0] * k, 0, 255)] if mono else [int(v) for k in cv for v in np.clip(k, 0, 255)]
    os.makedirs(os.path.join(B, 'levels'), exist_ok=True); json.dump(lut, open(p + f'.{os.getpid()}', 'w')); os.replace(p + f'.{os.getpid()}', p); return lut

def matrix(sat, tone): k = (1 - sat) / 3; return tuple(v * g for g, row in zip(tone, ((sat + k, k, k, 0), (k, sat + k, k, 0), (k, k, sat + k, 0))) for v in row)
MAT, NIGHT = matrix(1.12, (1.02, 1.0, 0.97)), matrix(0.72, (0.98, 1.0, 1.0)); MATS = {r: matrix(b[3], (1.02, 1.0, 0.97) if r != 'VN' else (1, 1, 1)) for r, b in BAL.items()}
def graded(img, q, lut):
    reel = q['reel']
    if q['night']: return img.point(lut).convert('RGB', NIGHT)
    if reel in T.MONO: g = img.convert('L', (1 / 3, 1 / 3, 1 / 3, 0)); return Image.merge('RGB', (g, g, g)).point(lut)
    return img.point(lut).convert('RGB', MAT if q.get('own') else MATS[reel])

class Reel:
    """streams the frames of one film shot"""
    def __init__(s, q, n):
        sp = q['speed']; inp, vf = reel_args(q, n / FPS * sp + 0.6); slow = f"setpts=(PTS-STARTPTS)/{sp:.5f}," if abs(sp - 1) > 1e-3 else 'setpts=PTS-STARTPTS,'
        rate = f'minterpolate=fps={FPS}:mi_mode=blend' if sp < 0.93 else f'fps={FPS}'
        s.p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', *inp, '-vf', f'{slow}{rate},{vf},unsharp=5:5:0.55:5:5:0', '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=SW * SHH * 3); s.last = None
    def read(s):
        raw = s.p.stdout.read(SW * SHH * 3)
        if len(raw) == SW * SHH * 3: s.last = Image.frombytes('RGB', (SW, SHH), raw)
        if s.last is None: raise SystemExit('no film frames')
        return s.last
    def close(s): s.p.stdout.close(); s.p.wait()

def view(img, z, x, y, w=W, h=H):
    """16:9 piece of the 4:3 picture: x and y (0..1) say where the piece sits, z is the zoom"""
    cw = SW / z; ch = cw * h / w
    if ch > SHH: ch = SHH; cw = ch * w / h
    x0, y0 = (SW - cw) * L.clamp(x), (SHH - ch) * L.clamp(y); return img.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
def half(img, q, right, u):
    """one half of the split screen, almost at the film's own size"""
    z = q['z'] + 0.05 * u; ch = SHH / z; cw = 1040 / z; x0 = min(max(q['x'] * SW - cw / 2, 0), SW - cw); y0 = (SHH - ch) * 0.35; part = img.resize((1040, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)); out = Image.new('RGB', (W, H)); out.paste(part, (W - 1040 if right else 0, 0)); return out

def film_look(sh, img, u):
    e = L.ease(u); im = view(img, L.lerp(*sh['z'], e), L.lerp(*sh['x'], e), L.lerp(*sh['y'], e))
    if sh['blur']: im = im.resize((W // 8, H // 8), Image.BOX).filter(ImageFilter.GaussianBlur(sh['blur'] / 6)).resize((W, H), Image.BICUBIC)
    return L.dim(im, sh['dim'])

FN = {'typed': L.typed, 'big': L.big, 'change': L.change, 'stack': L.stack, 'side_label': G.side_label, 'round_title': G.round_title, 'score_pop': G.score_pop, 'bug': G.bug, 'subscribe': G.subscribe, 'counter': G.counter, 'tents': G.tents,
      'slogan': G.slogan, 'weeks': G.weeks, 'seven': G.seven, 'months': G.months, 'full_board': G.full_board}
ORDER = {'bug': 1, 'typed': 2, 'big': 3, 'tag': 9}
def overlays(img, t, evs):
    for o in evs:
        if not (o['t0'] - 1e-6 <= t < o['t1'] + (0.3 if o['name'] == 'subscribe' else 0)): continue
        n, kw = o['name'], o['kw']
        if n == 'tag': img = L.tag(img, t, o['t0'], **kw)
        elif n == 'end_card': img = G.end_card(img, t, o['t0'], **kw)
        else: img = FN[n](img, t, o['t0'], o['t1'], **kw)
    return img
def events(a): return sorted((o for o in OV if o['t0'] < a['t1'] and o['t1'] + 0.3 > a['t0']), key=lambda o: (o['name'] != 'score_pop' and o['name'] != 'tents' and o['name'] != 'seven' and o['name'] != 'full_board', ORDER.get(o['name'], 4), o['t0']))

def base(sh, t, src, u):
    k = sh['kind']
    if k == 'film': return film_look(sh, graded(src[0].read(), sh, sh['_lv'][0]), u)
    if k == 'split':
        a, b = [half(graded(s.read(), q, lv), q, i == 1, u) for i, (s, q, lv) in enumerate(zip(src, (sh['left'], sh['right']), sh['_lv']))]; return G.split_compose(a, b, t, sh['t0'], sh['slide'], sh.get('_under'))
    if k == 'card': return G.card_frame(t, sh['t0'], sh['t1'], os.path.join(CARDDIR, T.CARDS[sh['name']]), sh['cam'], sh['hl'])
    if k == 'records': return G.records(t, sh['t0'], sh['t1'], sh['cards'], sh['title'], sh['own'])
    raise SystemExit(k)
def pieces(sh): return [sh] if sh['kind'] == 'film' else [sh['left'], sh['right']] if sh['kind'] == 'split' else []

# a finished shot is kept until its own spec, its texts, or the code that draws exactly those things changes
COMMON = (L.finish, L.grain, L.vignette, L.layer, L.words, L.dim, L.band)
DEPS = {'film': (film_look, graded, view, levels, reel_args, Reel), 'split': (half, G.split_compose, graded, levels, reel_args, Reel), 'card': (G.card_frame, G.page_canvas, G._view), 'records': (G.records, G._rcard, G.on_desk, L.desk, L.paper)}
MORE = {'score_pop': (G.board,), 'bug': (G.board,), 'full_board': (G.board,), 'tag': (L.tag,), 'end_card': (G.end_card,), 'tents': (G.tent_icon,), 'seven': (G.helmet,)}
def key_of(sh, evs, before=()):
    fs = list(COMMON) + list(DEPS[sh['kind']]); [fs.extend(((FN[o['name']],) if o['name'] in FN else ()) + MORE.get(o['name'], ())) for o in evs]
    return hashlib.md5((json.dumps([sh, evs, *before], sort_keys=True, default=str) + ''.join(inspect.getsource(f) for f in dict.fromkeys(fs))).encode()).hexdigest()[:12]
def before(i): return [SH[i - 1], events(SH[i - 1])] if i and SH[i]['kind'] == 'split' and SH[i]['slide'] else []
def frames_of(sh): return int(round(sh['t0'] * FPS)), int(round(sh['t1'] * FPS))
def picture(i, t, evs=None):
    """one finished picture of shot i, without the grain"""
    sh = dict(SH[i]); u = (t - sh['t0']) / (sh['t1'] - sh['t0']); sh['_lv'] = [levels(q, sh['t1'] - sh['t0']) for q in pieces(sh)]
    if before(i) and t < sh['t0'] + .4: sh['_under'] = under(i)
    src = [Reel(dict(q, tin=q['tin'] + (t - sh['t0']) * q['speed'], speed=1.0), 1) for q in pieces(sh)]; img = overlays(base(sh, t, src, u), t, events(sh) if evs is None else evs); [x.close() for x in src]; return img
def under(i): return picture(i - 1, SH[i]['t0'] - 1 / FPS, [o for o in events(SH[i - 1]) if o['t1'] < SH[i]['t0'] + .01])      # texts that run on are drawn on top
def render_shot(i):
    sh = dict(SH[i]); f0, f1 = frames_of(sh); n = f1 - f0; evs = events(sh); key = key_of(sh, evs, before(i)); out = os.path.join(B, 'shots', f'{i:03d}.mp4')
    if os.path.exists(out + '.ok') and open(out + '.ok').read() == key: return i, 0
    sh['_lv'] = [levels(q, sh['t1'] - sh['t0']) for q in pieces(sh)]; src = [Reel(q, n) for q in pieces(sh)]; gr = 2.4 if src else 3.4
    if before(i): sh['_under'] = under(i)
    enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-threads', '2', out], stdin=subprocess.PIPE)
    for k in range(n):
        t = (f0 + k) / FPS; img = base(sh, t, src, k / max(1, n - 1)); enc.stdin.write(L.finish(overlays(img, t, evs), f0 + k, gr).tobytes())
    enc.stdin.close(); enc.wait(); [s.close() for s in src]
    if enc.returncode: raise SystemExit(f'encoder failed on shot {i}')
    open(out + '.ok', 'w').write(key); return i, n
def still(t):
    i = next(k for k, a in enumerate(SH) if a['t0'] <= t < a['t1']); img = L.finish(picture(i, t), int(t * FPS), 2.4 if pieces(SH[i]) else 3.4)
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
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'list.txt'), '-c', 'copy', os.path.join(B, 'video9_silent.mp4')], check=True); print('joined', os.path.join(B, 'video9_silent.mp4'))
