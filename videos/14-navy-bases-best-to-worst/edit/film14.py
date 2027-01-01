# The archive film of Video 14: streams one scene picture by picture, takes the color cast out, sets the levels, repairs flashes, cuts 16:9 out of 4:3.
# Everything is kept as numpy arrays (RGB). Settings per reel: data/balance.json (made by data/balance.py).
import hashlib, json, os, subprocess
import numpy as np, cv2
import look14 as L
from look14 import W, H, clamp, lerp
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24
FILM = os.environ.get('FILM_DIR', '/tmp/film14'); B = os.environ.get('BUILD14', '/tmp/build14')
REELS = {'AD': '2954', 'AC': '2955', 'AM': '78850', 'HU': '85523', 'HO': '32670', 'RO': '84630', 'NA': '84497', 'VE': '85769', 'SY': '84406', 'KW': '83701', 'NO': '86825', 'SU': '83987', 'CU': '85387', 'CM': '84469', 'CL': '87961', 'MB': '80066', 'MN': '87299', 'AR': '83263', 'SD': '86353', 'YO': '85272', 'VN': '86672', 'OR': '85461'}
HD = {'AD', 'AC'}                        # AC: the second part of record 2954 (18-CS-53), called 2955 here only. 1920x1080 at 24 pictures a second with a 4:3 picture inside; the others are 720x480 at 60
BAL = json.load(open(os.path.join(HERE, 'data', 'balance.json'))) if os.path.exists(os.path.join(HERE, 'data', 'balance.json')) else {}
SW, SHH = 1440, 1080
def path(r): return os.path.join(FILM, REELS[r] + '.mp4')
def cut(r): return 'crop=1440:1080:240:0' if r in HD else 'crop=656:448:48:16' if r == 'AM' else 'crop=686:468:17:6'
def keep(p, make):
    """result of make(), kept on disk as JSON"""
    if os.path.exists(p): return json.load(open(p))
    v = make(); os.makedirs(os.path.dirname(p), exist_ok=True); q = p + f'.{os.getpid()}'; json.dump(v, open(q, 'w')); os.replace(q, p); return v
def run(*a): return subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', *a], capture_output=True, check=True).stdout
def cadence(q, dur):
    """The small reels hold every film picture for two or three sixtieths of a second. Picks the sixtieths that show one new film picture each, so that movement stays smooth at 24 pictures a second."""
    if q['reel'] in HD: return None
    n = int(np.ceil(dur * q['speed'] * 24)) + 6
    def make():
        raw = run('-ss', f"{q['tin']:.3f}", '-t', f'{n / 24 + .3:.3f}', '-i', path(q['reel']), '-vf', f"{cut(q['reel'])},scale=240:180:flags=area,format=gray", '-fps_mode', 'passthrough', '-f', 'rawvideo', '-')
        v = np.frombuffer(raw, np.uint8).reshape(-1, 180, 240).astype(np.float32); m = len(v); k_ = min(n, int((m - 3) / 2.5)); D = {}; sharp = np.abs(np.diff(v, axis=2)).mean((1, 2)); sharp = sharp / (np.median(sharp) + 1e-6)
        d = lambda i, j: D.setdefault((i, j), float(np.abs(v[i] - v[j]).mean())); ref = np.median([d(i, i + 2) for i in range(0, m - 2, 3)]) + 1e-3; best = {i: (0.6 * float(sharp[i]), [i]) for i in range(min(5, m))}
        for k in range(1, k_):
            nx = {}
            for i, (s, seq) in best.items():
                for st in (2, 3):
                    j = i + st
                    if j >= m or abs(j - 2.5 * k - 2) > 2.6: continue
                    val = s + min(1.0, d(i, j) / ref) + 0.6 * float(sharp[j])
                    if j not in nx or val > nx[j][0]: nx[j] = (val, seq + [j])
            best = nx or best
        return max(best.values(), key=lambda b: b[0])[1]
    return keep(os.path.join(B, 'levels', f"cad_{q['reel']}_{q['tin']:.3f}_{n}.json"), make)
def levels(q, dur):
    """automatic levels from a few small samples of the shot, on top of the balance of its reel, with a soft S-curve: a table with 3 x 256 numbers"""
    bal = BAL.get(q['reel']) or [[0, 0, 0], [255, 255, 255], [1, 1, 1], 1.0]; floor, lift = q.get('floor', 40), q.get('lift', 74)
    def make():
        secs = max(.3, dur * q['speed']); raw = run('-ss', f"{q['tin']:.3f}", '-t', f'{secs:.3f}', '-i', path(q['reel']), '-vf', f"{cut(q['reel'])},scale=240:180:flags=area,fps={max(4, 9 / secs):.3f}", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-')
        a = np.frombuffer(raw, np.uint8).reshape(-1, 180, 240, 3)[:, 8:-8, 8:-8].astype(np.float32); x = np.arange(256, dtype=np.float32); src = [a[..., c] for c in range(3)]; md = (1, 1, 1)
        if q.get('own'): ends = [(lo := float(np.percentile(v, .5)), max(float(np.percentile(v, 99.5)), lo + floor)) for v in src]
        else: black, white, md, _ = bal; sp = np.subtract(white, black); v = ((a - np.float32(black)) / np.float32(sp)) @ np.float32((.30, .59, .11)); lo, hi = np.percentile(v, .5), np.percentile(v, 99.5); hi = max(hi, lo + floor / sp.mean()); ends = [(k + lo * w, k + hi * w) for k, w in zip(black, sp)]
        if q.get('gain'): ends = [(lo, lo + (hi - lo) / g) for (lo, hi), g in zip(ends, q['gain'])]
        def curve(lo, hi, g): y = np.clip((x - lo) / (hi - lo), 0, 1) ** g; y = y + .16 * np.sin(np.pi * y) * (y - .5); return 6 + y * 243
        for g in np.arange(1.0, .54, -.03):
            cv = [curve(lo, hi, g * m) for (lo, hi), m in zip(ends, md)]
            if float(np.mean([np.interp(v, x, k).mean() for v, k in zip(src, cv)])) >= lift: break
        if q.get('shade'): cv = [k * (1 + q['shade'] * (1 - np.clip(k, 0, 255) / 255) ** 2) for k in cv]          # men against a bright sky: more light in the dark parts
        if q.get('soft'): cv = [k * (1 - q['soft']) + x * q['soft'] for k in cv]
        return [[int(v) for v in np.clip(k, 0, 255)] for k in cv]
    k = [q['reel'], round(q['tin'], 2), round(dur, 2), floor, lift, q.get('soft'), q.get('gain'), q.get('own'), q.get('shade'), bal]; return np.uint8(keep(os.path.join(B, 'levels', 'lv_' + hashlib.md5(json.dumps(k).encode()).hexdigest()[:14] + '.json'), make)).T[None]
def chain(q, picks):
    sp = q['speed']; vf = 'setpts=PTS-STARTPTS,fps=24' if q['reel'] in HD else "select='" + '+'.join(f'eq(n,{i})' for i in picks) + "',setpts=N/24/TB"; return vf + ('' if abs(sp - 1) < 1e-3 else f",setpts=PTS/{sp:.5f}," + (f'minterpolate=fps={FPS}:mi_mode=blend' if sp < .93 else f'fps={FPS}'))
def flashes(q, n, picks):
    """pictures that are spoiled for a moment (light at a splice, a lab mark): they jump away from the picture before and come back within a quarter of a second. The picture before is shown instead."""
    def make():
        raw = run('-ss', f"{q['tin']:.3f}", '-t', f"{n / FPS * q['speed'] + .6:.3f}", '-i', path(q['reel']), '-vf', f"{chain(q, picks)},{cut(q['reel'])},scale=64:48:flags=area", '-r', str(FPS), '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-')
        v = np.frombuffer(raw, np.uint8).reshape(-1, 48, 64, 3).astype(np.float32); m = len(v); g = v.reshape(m, 4, 12, 8, 8, 3).mean((2, 4)); bad, i = [], 1; far = lambda a, b: float(np.sort(np.abs(g[a] - g[b]).max(-1).ravel())[-8:].mean()); d = [0] + [far(k, k - 1) for k in range(1, m)]
        while i < m - 1:
            calm = max(.5, float(np.median(d[max(1, i - 8):i + 9]))); back = next((k for k in range(1, 9) if i + k < m and far(i + k, i - 1) < .45 * d[i]), 0) if d[i] > max(9, 3 * calm) else 0
            if back:
                while back < 9 and i + back + 1 < m and d[i + back + 1] > 3 * calm: back += 1
                bad += range(i, i + back); i += back
            i += 1
        if bad: print(f"  repaired {q['reel']} {q['tin']:.2f}: pictures {bad}", flush=True)
        return bad
    return set(keep(os.path.join(B, 'levels', f"flash_{q['reel']}_{q['tin']:.3f}_{q['speed']:.4f}_{n}.json"), make))
def matrix(sat, tone=(1.01, 1.0, .985)): k = (1 - sat) / 3; return np.float32([[v * g for v in row] for g, row in zip(tone, ((sat + k, k, k), (k, sat + k, k), (k, k, sat + k)))])
def sky(a, k=.8):
    """old color film turns blue into violet: where blue is the strongest and red stands above green, the red goes back; from .9 on, deep blue also gets some green, so that a sky looks like a sky"""
    r, g, b = cv2.split(a); r = cv2.subtract(r, cv2.convertScaleAbs(cv2.min(cv2.subtract(r, g), cv2.subtract(b, r)), alpha=k))
    if k > .9: g = cv2.add(g, cv2.convertScaleAbs(cv2.subtract(b, cv2.max(r, g)), alpha=.24))
    return cv2.merge([r, g, b])
class Reel:
    """streams the finished (balanced) 4:3 pictures of one scene"""
    def __init__(s, q, n, dur, at=None):
        q = dict(speed=1.0, **{k: v for k, v in q.items() if k != 'speed'}) if not q.get('speed') else q; s.lut = levels(q, dur); s.m = matrix((BAL.get(q['reel']) or [0, 0, 0, 1.0])[3] * q.get('sat', 1.0)); picks = cadence(q, dur); s.bad = set() if at is not None else flashes(q, n, picks); s.last, s.k, s.sky = None, 0, q.get('sky', .8) if q['reel'] not in HD else 0
        if at is not None: k = int(at * q['speed'] * 24); q = dict(q, tin=q['tin'] + (k / 24 if picks is None else picks[min(k, len(picks) - 1)] / 60), speed=1.0); picks, n = [0], 1
        hd = q['reel'] in HD; secs = n / FPS * q['speed'] + (.4 if hd else .6); dn = 'hqdn3d=0.8:0.8:2:2' if hd else 'hqdn3d=1.4:1.4:3:3'; sc = '' if hd else ',scale=1440:1080:flags=lanczos'
        s.p = subprocess.Popen(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', f"{q['tin']:.3f}", '-t', f'{secs:.3f}', '-i', path(q['reel']), '-vf', f"{chain(q, picks)},{dn},{cut(q['reel'])}{sc},unsharp=5:5:{.45 if hd else .7}:5:5:0", '-r', str(FPS), '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=1 << 22)
    def read(s):
        raw = s.p.stdout.read(SW * SHH * 3); k = s.k; s.k += 1
        if len(raw) == SW * SHH * 3 and not (k in s.bad and s.last is not None): s.last = cv2.transform(cv2.LUT(np.frombuffer(raw, np.uint8).reshape(SHH, SW, 3), s.lut), s.m); s.last = sky(s.last, s.sky) if s.sky else s.last
        if s.last is None: raise SystemExit('no film pictures')
        return s.last
    def close(s): s.p.stdout.close(); s.p.wait()
def view(img, z=1.0, x=.5, y=.4, w=W, h=H, turn=0.0):
    """16:9 piece of the 4:3 picture: x and y (0..1) say where the piece sits, z is the zoom"""
    ih, iw = img.shape[:2]; cw = iw / z; ch = cw * h / w
    if ch > ih: ch = ih; cw = ch * w / h
    x0, y0 = (iw - cw) * clamp(x), (ih - ch) * clamp(y); k = w / cw; M = np.float64([[k, 0, -x0 * k + .5 * k - .5], [0, k, -y0 * k + .5 * k - .5]])
    if turn: R = cv2.getRotationMatrix2D((w / 2, h / 2), turn, 1.0); M = R @ np.vstack([M, [0, 0, 1]])
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC if k > .9 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
def framed(sh, img, u, w=W, h=H):
    f = lambda k, d: (lambda v: lerp(*v, u) if isinstance(v, (tuple, list)) else v)(sh.get(k, d)); return L.dim(view(img, f('z', 1.0), f('x', .5), f('y', .4), w, h, f('turn', 0.0)), sh.get('dim', 0))
def still(reel, tin, z=1.0, x=.5, y=.4, w=W, h=H, **kw):
    """one finished picture out of a reel"""
    q = dict(reel=reel, tin=tin, speed=1.0, **kw); r = Reel(q, 1, .6, 0.0); i = view(r.read(), z, x, y, w, h); r.close(); return i
