# Our own drawings that move (Video 14): the crater, the mountain that is cut in half, two flagpoles, the map with the birds, the year of fog, the rule book,
# the magnifying glass over the small print, the rings of the bird, the book, the end card. The pictures themselves come from art/draw.py.
import json, math, os, subprocess
import numpy as np, cv2
import look14 as L, scenes14 as S
from look14 import W, H, clamp, ease, ease_in, ease_out, ease_io, lerp, track
from scenes14 import look_at
def rgb(f): a = L.load(f); return a[..., :3] if a.flags['C_CONTIGUOUS'] and a.shape[2] == 3 else np.ascontiguousarray(a[..., :3])
def onto(img, im, x, y, op=1.0):
    """an RGBA picture on a picture of any size, middle at x, y"""
    h, w = im.shape[:2]; x, y = int(round(x - w / 2)), int(round(y - h / 2)); a0, b0, a1, b1 = max(0, x), max(0, y), min(img.shape[1], x + w), min(img.shape[0], y + h)
    if a1 <= a0 or b1 <= b0: return img
    c = im[b0 - y:b1 - y, a0 - x:a1 - x]; m = np.ascontiguousarray(c[..., 3]); m = m if op >= 1 else cv2.convertScaleAbs(m, alpha=op); img[b0:b1, a0:a1] = L.mix(np.ascontiguousarray(img[b0:b1, a0:a1]), np.ascontiguousarray(c[..., :3]), m); return img
def puff(size, soft=.55, col=(250, 250, 250)):
    k = ('puff', size, soft, col)
    if k not in L._im: y, x = np.mgrid[-1:1:size * 1j, -1:1:size * 1j]; m = np.clip((1 - np.hypot(x, y)) / soft, 0, 1); L._im[k] = np.dstack([np.full((size, size), c, np.uint8) for c in col] + [(m * m * (3 - 2 * m) * 255).astype(np.uint8)])
    return L._im[k]
class Toy:
    def __init__(s, sh, n, dur, at=None): s.sh = sh
    def close(s): pass
class Crater(Toy):
    """sh: cam, steam = when a little steam comes up at the edge"""
    def frame(s, k, t, u):
        i = look_at(rgb('draw/crater.png'), *track(s.sh['cam'], t)); x, y, w = track(s.sh['cam'], t)[:3]; z = W / w
        for j, (px, py, rate, gain, t0) in enumerate(((3852, 352, .75, .55, -99), (3385, 1120, .55, .95, s.sh.get('steam', 1e9)), (3330, 1138, .62, .7, s.sh.get('steam', 1e9) + .2))):
            for q in range(9):
                a = (t * rate + q / 9 * 1.0 + j * .37) % 1.0; b = t - a / rate
                if b < t0: continue
                r = (46 + 190 * a) * (1 if j else .8); sx, sy = (px + 90 * a + 26 * math.sin(6 * a + q) - x) * z + W / 2, (py - 430 * a - y) * z + H / 2; d = int(r * 2 * z)
                if 6 < d < 2200: i = onto(i, puff(max(8, d // 6 * 6)), sx, sy, gain * .62 * math.sin(math.pi * min(1, a * 1.15 + .04)) ** .8)
        return i
class Mount(Toy):
    """the mountain at Cubi Point. sh: cam, plan = the dotted line, cut = time of the cut, push = (from, to), strip = (from, to)"""
    def frame(s, k, t, u):
        sh = s.sh; i = rgb('draw/mt_back.png').copy(); a, b = sh['push']; v = ease_io((t - a) / (b - a)); c, d = sh['strip']; w = ease((t - c) / (d - c)); h_ = 1350
        if w > 0: st = L.load('draw/mt_strip.png'); m = st[..., 3].copy(); e = int(560 + 1860 * w); m[:, e:] = 0; i = L.mix(i, np.ascontiguousarray(st[..., :3]), m)
        if t < sh['cut']: m = L.load('draw/mt_whole.png'); i = L.mix(i, np.ascontiguousarray(m[..., :3]), np.ascontiguousarray(m[..., 3]))
        else:
            sk = 5 * math.exp(-(t - sh['cut']) / .2) * math.sin((t - sh['cut']) * 60); l = L.load('draw/mt_left.png'); r = L.load('draw/mt_right.png'); i = L.mix(i, np.ascontiguousarray(l[..., :3]), np.ascontiguousarray(l[..., 3])); dx, dy = 26 * ease_out((t - sh['cut']) / .25) + 900 * v, 760 * ease_in(v) + 10 * math.sin(t * 31) * (0 < v < 1) * (1 - v); q = cv2.warpAffine(r, np.float32([[1, 0, dx + sk], [0, 1, dy]]), (2400, h_)); m = q[..., 3].copy(); line = 1000 + 40 * v; m[int(line):] = 0; i = L.mix(i, np.ascontiguousarray(q[..., :3]), m)
            if .04 < v < .995:                          # foam where it goes into the water
                r_ = np.random.default_rng(int(t * 12)); x0, x1 = 1120 + dx, min(2395, 2010 + dx)
                for _ in range(46): x = r_.uniform(x0 - 30, x1 + 40); g = r_.uniform(14, 60) * math.sin(math.pi * v) ** .6; i = onto(i, puff(int(g) * 2 + 8, .7), x, line - r_.uniform(-14, 90) * math.sin(math.pi * v), .8)
        pl = sh.get('plan')
        if pl is not None and t > pl and w < .02:
            for j in range(24):
                if t > pl + j * .035: x = 620 + 72 * j; cv2.line(i, (x, int(938 + .6 * j)), (x + 40, int(938 + .6 * (j + .55))), (206, 40, 34), 9, cv2.LINE_AA)
        dz = L.load('draw/dozer.png'); g = clamp((t - sh['cut'] + .6) / .6)
        for j in range(2): x = (760 if j else 560) + 1050 * v * (.9 if j else 1) + 3 * math.sin(t * 40 + j); i = onto(i, L.turned(dz, .55, 0), x, 978 + 20 * j + 2 * math.sin(t * 47 + j), g) if g > 0 else i
        return look_at(i, *track(sh['cam'], t))
def wave(flag, w, h, t, amp=.10, sp=7.5):
    """a flag in the wind: the cloth bends, folds are darker"""
    k = ('fl', flag, w, h)
    if k not in L._im: L._im[k] = cv2.resize(rgb(flag), (w, h), interpolation=cv2.INTER_AREA)
    p = int(h * .22); gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h + 2 * p, dtype=np.float32)); q = gx / w; ph = 2 * np.pi * (1.35 * q) - t * sp; d = amp * h * q ** .8 * np.sin(ph) + .03 * h * q * np.sin(2.3 * ph + 1); mx = gx * (1 + .035 * np.abs(np.sin(t * 1.7))) + .010 * w * np.sin(ph * 1.4 + gy / h); my = gy - p - d; mx, my = mx.astype(np.float32), my.astype(np.float32); c = cv2.remap(L._im[k], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); al = np.clip(np.minimum(my + 1, h - my), 0, 1) * np.clip(w - mx, 0, 1); sh = 1 - .24 * np.cos(ph + .5) * q ** .5 - .05; return np.dstack([np.clip(c * sh[..., None], 0, 255).astype(np.uint8), (al * 255).astype(np.uint8)]), p
class Poles(Toy):
    """two poles. sh: cam, up = (from, to) the second flag goes up"""
    def frame(s, k, t, u):
        sh = s.sh; i = rgb('draw/poles.png').copy(); f, p = wave('draw/flag_es.png', 330, 220, t); i = onto(i, f, 571 + 165, 118 + 110); a, b = sh.get('up') or (1e9, 2e9); v = clamp((t - a) / (b - a))
        if v > 0: f, p = wave('draw/flag_us.png', 400, 211, t + 1.3, .10 + .05 * (1 - v)); i = onto(i, f, 1241 + 200, lerp(690, 118, ease(v)) + 105)
        return look_at(i, *track(sh['cam'], t))
# ---------- the map ----------
LON0, LON1, MW = 118.0, 248.0, 2400
def mer(a): return math.log(math.tan(math.pi / 4 + math.radians(a) / 2))
def xy(lon, lat): k = MW / math.radians(LON1 - LON0); return np.array((math.radians(lon - LON0) * k, 1235 - (mer(lat) - mer(4)) * k))
MID = xy(182.65, 28.2)
class Map(Toy):
    """eighteen birds go away from Midway and fourteen come home. sh: cam, out = (from, to), home = (from, to), names = {text: time}, fast = time of the one that flew 3,200 miles"""
    ENDS = [xy(140.9, 38.5)] * 1 + [xy(235.9, 47.2)] * 1
    def __init__(s, sh, n, dur, at=None):
        s.sh = sh; r = np.random.default_rng(3); s.b = []
        for j in range(18):
            if j % 3 == 0: e = Map.ENDS[0] + r.normal(0, 26, 2)
            elif j % 3 == 1: e = Map.ENDS[1] + r.normal(0, 26, 2)
            else: a = math.radians((75, 118, 250, 285, 20, 205)[j // 3] + r.uniform(-14, 14)); e = MID + np.array((math.cos(a), -math.sin(a))) * r.uniform(1150, 1400)
            s.b.append((e, r.uniform(0, .25), r.uniform(-190, 190), j in (4, 8, 11, 15), r.uniform(0, 9)))
    def frame(s, k, t, u):
        sh = s.sh; i = rgb('draw/map_.png').copy(); a, b = sh['out']; c, d = sh['home']; x, y = MID
        if t < sh.get('ring', 1e9) + 4: r = 70 + 16 * math.sin(t * 3); cv2.ellipse(i, ((float(x), float(y)), (2 * r, 1.5 * r), 0), (250, 246, 230), 5, cv2.LINE_AA)
        draw = []
        for j, (e, lag, bow, lost, ph) in enumerate(s.b):
            if sh.get('one'):                                     # only the one bird that came back again, in sight all the way
                if j != 2: continue
                e, lag, bow = MID + np.array((420., -590.)), 0, 120
            v = ease(clamp((t - a) / (b - a) * 1.25 - lag)); back = 0 if lost else ease(clamp((t - c) / (d - c) * 1.3 - lag * 1.15)); q = v * (1 - back)
            if q <= .002 and t < a: continue
            m = e - MID; nrm = np.array((-m[1], m[0])) / (np.hypot(*m) + 1e-6); f = lambda g: MID + m * g + nrm * bow * math.sin(math.pi * g); p = f(q); p2 = f(min(1, q + .02)) if back == 0 else f(max(0, q - .02)); fl = np.sin(t * 9 + ph); draw.append((p[1], p, (p2 - p)[0] < 0, fl, q, lost, back))
            if back > 0 and not lost:
                pts = np.array([f(g) for g in np.linspace(1, q, 40)]); [cv2.line(i, tuple(int(z) for z in pts[h]), tuple(int(z) for z in pts[h + 1]), (255, 250, 232), 4, cv2.LINE_AA) for h in range(0, 39, 2)]
        for _, p, left, fl, q, lost, back in sorted(draw, key=lambda z: z[0]):
            if back >= .999: continue
            im = L.load(f"draw/bird_{'u' if fl > .35 else 'd' if fl < -.35 else 'm'}.png"); im = im[:, ::-1] if left else im; im = cv2.resize(np.ascontiguousarray(im), None, fx=.50, fy=.50, interpolation=cv2.INTER_AREA); op = 1 - .55 * ease(clamp((t - c) / 1.0)) if lost else 1; i = onto(i, im, p[0], p[1] - 14, op)
        i = look_at(i, *track(sh['cam'], t)); cx, cy, cw = track(sh['cam'], t)[:3]; z = W / cw
        for txt, (lon, lat, dx, dy, on) in sh.get('names', {}).items():
            if t > on: p = (xy(lon, lat) - (cx, cy)) * z + (W / 2, H / 2); im, _ = L.text(txt, 'league-gothic', 88, (255, 250, 236), sp=5); g, _ = L.text(txt, 'league-gothic', 88, (18, 50, 68), sp=5); o = ease((t - on) / .18); [L.lay(i, g, p[0] + dx - im.shape[1] / 2 + ax, p[1] + dy + ay, o * .9) for ax, ay in ((4, 4), (-2, 3), (3, -2), (-3, -2))]; L.lay(i, im, p[0] + dx - im.shape[1] / 2, p[1] + dy, o)
        n = sh.get('count')
        if n:
            tx = next((w for w, on in reversed(n) if t >= on), None)
            if tx: on = dict(n)[tx]; im, _ = L.text(tx, 'league-gothic', 250, (255, 214, 92), sp=6); g, _ = L.text(tx, 'league-gothic', 250, (18, 50, 68), sp=6); w = 1 + .25 * (1 - ease_out((t - on) / .16)); im, g = (L.turned(q, w, -3) for q in (im, g)); L.lay(i, g, 92, 742, 1); L.lay(i, im, 84, 732, 1)
        return i
# ---------- the year of fog ----------
class Year(Toy):
    """206 of the 365 days go white, one after the other. sh: cam, run = (from, to), say = time of the number"""
    def frame(s, k, t, u):
        sh = s.sh; i = rgb('draw/year.png').copy(); dd = L.load_json('draw/days.json'); a, b = sh['run']; n = 206 * clamp((t - a) / (b - a)) ** .8; r = np.random.default_rng(2)
        for j, (x, y, m, d) in enumerate(dd[:206]):
            g = clamp((n - j) / 5); o, e = r.uniform(-5, 5), r.uniform(.85, 1.25)
            if g > 0: i = onto(i, puff(int(54 * e) * 2, .8, (214, 221, 226)), x + 8 + o, y + o * .5, g * .97); 
        q = (t - sh['say'] + .05) / .16
        if q > 0: im, _ = L.text('206 DAYS OF FOG', 'league-gothic', 210, (176, 46, 38), sp=6); w, _ = L.text('206 DAYS OF FOG', 'league-gothic', 210, (250, 246, 236), sp=6); z = 1 + .35 * (1 - ease_out(q)); im, w = L.turned(im, z, -4), L.turned(w, z, -4); [L.lay(i, w, 960 - w.shape[1] / 2 + ax, 450 - w.shape[0] / 2 + ay, clamp(q)) for ax, ay in ((9, 0), (-9, 0), (0, 9), (0, -9), (7, 7), (-7, -7), (7, -7), (-7, 7))]; L.lay(i, im, 960 - im.shape[1] / 2, 450 - im.shape[0] / 2, clamp(q))
        return look_at(i, *track(sh['cam'], t))
def _json(f):
    if f not in L._im: L._im[f] = json.load(open(os.path.join(L.SETS, f)))
    return L._im[f]
L.load_json = _json
# ---------- the rule book ----------
class Rule(Toy):
    """sh: cam, mark = (from, to) the red pencil goes around one word"""
    def frame(s, k, t, u):
        sh = s.sh; i = rgb('draw/rule.png').copy(); a, b = sh['mark']; v = clamp((t - a) / (b - a))
        if v > 0:
            F = L.font('special-elite', 104); x0 = 210 + F.getlength('due to the relative '); x1 = x0 + F.getlength('undesirability'); cx, cy, rx, ry = (x0 + x1) / 2, 868, (x1 - x0) / 2 + 46, 78; m = np.zeros(i.shape[:2], np.uint8); n = int(150 * v); p = []
            for j in range(n + 1): q = -2.5 + 7.1 * j / 150; g = 1 + .05 * math.sin(3 * q) + .045 * j / 150; p.append((cx + rx * g * math.cos(q) + 4 * math.sin(7 * q), cy + ry * g * (1 + .08 * (q > 3.8)) * math.sin(q)))
            for j in range(len(p) - 1): cv2.line(m, tuple(int(z * 8) for z in p[j]), tuple(int(z * 8) for z in p[j + 1]), 255, int(10 + 3 * math.sin(j * .21)), cv2.LINE_AA, 3)
            g = S.field(11, 5); g = cv2.resize(g, (i.shape[1], i.shape[0])); m = (m * np.clip(.55 + .9 * g, 0, 1)).astype(np.uint8); i = L.mix(i, np.full_like(i, (200, 34, 36)), m)
        return look_at(i, *track(sh['cam'], t))
# ---------- the magnifying glass ----------
class Small(Toy):
    """sh: cam, path = [(time, x, y)] of the glass on the picture (2880 x 1620), power"""
    def frame(s, k, t, u):
        sh = s.sh; x, y, w = track(sh['cam'], t)[:3]; src = rgb('draw/small.png'); i = look_at(src, x, y, w); gx, gy = track(sh['path'], t); z = W / w; sx, sy = (gx - x) * z + W / 2, (gy - y) * z + H / 2; R = sh.get('r', 300); pw = sh.get('power', 1.75); lens = L.load('draw/lens.png'); k_ = R / 421
        x0, x1, y0, y1 = int(max(0, sx - R)), int(min(W, sx + R)), int(max(0, sy - R)), int(min(H, sy + R))
        if x1 > x0 and y1 > y0:
            X, Y = np.meshgrid(np.arange(x0, x1, dtype=np.float32), np.arange(y0, y1, dtype=np.float32)); dx, dy = X - sx, Y - sy; rr = np.hypot(dx, dy) / R; q = 1 / (pw * (1 - .16 * rr ** 4)); mx, my = (sx + dx * q - W / 2) / z + x, (sy + dy * q - H / 2) / z + y; c = cv2.remap(src, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); sh_ = 1 - .30 * np.clip(rr - .72, 0, 1) / .28; c = np.clip(c * sh_[..., None] * 1.04, 0, 255).astype(np.uint8); m = (np.clip((1 - rr) * R / 2, 0, 1) * 255).astype(np.uint8)
            s_ = cv2.resize(lens[..., 3], None, fx=k_, fy=k_, interpolation=cv2.INTER_AREA); i = L.lay(i, np.dstack([np.zeros(s_.shape + (3,), np.uint8), cv2.GaussianBlur(s_, (0, 0), 16)]), sx - 560 * k_ + 26, sy - 560 * k_ + 40, .5); i[y0:y1, x0:x1] = L.mix(i[y0:y1, x0:x1], c, m)
        return L.lay(i, cv2.resize(lens, None, fx=k_, fy=k_, interpolation=cv2.INTER_AREA), sx - 560 * k_, sy - 560 * k_)
# ---------- the book, the end ----------
class Book(Toy):
    """our own animation of the book. sh: from = second where it starts"""
    def __init__(s, sh, n, dur, at=None): s.sh = sh; s.last = None; a = sh.get('from', 0) + (at or 0); s.p = subprocess.Popen(['ffmpeg', '-nostdin', '-loglevel', 'error', '-ss', f'{a:.3f}', '-i', S.BOOK, '-vf', f'scale={W}:{H}', '-r', '24', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=1 << 22)
    def frame(s, k, t, u):
        raw = s.p.stdout.read(W * H * 3)
        if len(raw) == W * H * 3: s.last = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        return s.last.copy()
    def close(s): s.p.stdout.close(); s.p.kill(); s.p.wait()
class End(Toy):
    """the back of a card: a big stamp for the next video, a postmark around the subscribe circle. sh: mark = the postmark falls, hand1, hand2, arrow = (from, to) somebody writes"""
    def frame(s, k, t, u):
        sh = s.sh; i = rgb('draw/end.png').copy(); on = sh.get('mark', 0); q = (t - on + .10) / .10
        if q > 0:
            m = L.load('draw/end_mark.png'); w = 1 + .5 * (1 - ease_out(q)); a = m if w < 1.001 else cv2.warpAffine(m, np.float32([[w, 0, 481 * (1 - w)], [0, w, 702 * (1 - w)]]), (W, H)); i = L.mix(i, np.ascontiguousarray(a[..., :3]), cv2.convertScaleAbs(np.ascontiguousarray(a[..., 3]), alpha=clamp(q)))
        for f, x0, x1 in (('hand1', 110, 800), ('hand2', 130, 800), ('arrow', 590, 870)):
            a, b = sh.get(f, (0, .1)); v = clamp((t - a) / (b - a))
            if v > 0: p = L.load(f'draw/end_{f}.png'); m = (p[..., 3] * np.clip((x0 + (x1 - x0 + 40) * v - np.arange(W, dtype=np.float32)) / 30, 0, 1)[None]).astype(np.uint8); i = L.mix(i, np.ascontiguousarray(p[..., :3]), m)
        return i
