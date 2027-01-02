# The kinds of pictures in Video 14. Every class gets one shot of the timeline and gives back finished pictures, one after the other (RGB, 1920 x 1080).
# film: archive film (also with fog, rain, white ink) · card: the table with the postcards · note: the back of a card over running film · box: the mailbox · lawn · forest ·
# shoe: the shoebox · map · poles · crater · mount · year · rule · small: the magnifying glass · ring · book · end
import json, math, os, subprocess
import numpy as np, cv2
import look14 as L, table14 as T, film14 as F
from look14 import W, H, clamp, ease, ease_in, ease_out, ease_io, lerp, track
FPS = 24; BOOK = os.environ.get('BOOK14', '')
# ---------- weather of our own ----------
_n = {}
def field(seed, soft):
    """a soft random pattern that can run around in a circle (960 wide, 300 high)"""
    if (seed, soft) not in _n: r = np.random.default_rng(seed).normal(0, 1, (300, 960)).astype(np.float32); q = np.concatenate([r[:, -200:], r, r[:, :200]], 1); q = sum(cv2.GaussianBlur(q, (0, 0), soft / 2 ** i) * (soft / 2 ** i) * .62 ** i for i in range(4))[:, 200:-200]; q = (q - q.min()) / np.ptp(q); _n[seed, soft] = np.clip((q - .5) * 1.5 + .5, 0, 1)
    return _n[seed, soft]
def fog(img, t, d, col=(222, 226, 229)):
    """our fog: d = 0 nothing, 1 = nothing to see any more"""
    if d <= .003: return img
    a, b = np.roll(field(1, 46), int(-t * 17), 1), np.roll(field(2, 24), int(t * 11), 1); n = .62 * a + .38 * b; n = n * (1 - .25 * np.linspace(1, 0, 300)[:, None].astype(np.float32)); al = np.clip((n + 1.72 * d - 1.0) / .62, 0, 1); al = al * al * (3 - 2 * al); c = cv2.resize(.90 + .10 * n, (W, H), interpolation=cv2.INTER_LINEAR); al = cv2.resize((al * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_CUBIC); f = cv2.merge([cv2.convertScaleAbs(c, alpha=v) for v in col]); return L.mix(img, f, al)
class Rain:
    """drops on the lens, some of them run down; every drop shows the picture small and upside down"""
    def __init__(s, n=150, seed=5, run=26):
        r = np.random.default_rng(seed); s.d = [(r.uniform(0, W), r.uniform(-60, H), r.uniform(7, 30) * (1 if i > n // 8 else 1.6), r.uniform(0, 9), r.uniform(.8, 1.3)) for i in range(n)]; s.run = [(r.uniform(0, W), r.uniform(0, 2.4), r.uniform(330, 760), r.uniform(13, 24), r.uniform(0, 7)) for _ in range(run)]; s.gx, s.gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    def draw(s, img, t, lv=1.0):
        if lv <= .01: return img
        mx, my = s.gx.copy(), s.gy.copy(); sh = np.zeros((H, W), np.float32); li = np.zeros((H, W), np.float32); D = [(x, y, q * clamp((t * 3 - b) * 1.2 if b > 0 else 1), k) for x, y, q, b, k in s.d]
        for x, t0, v, q, w in s.run:
            u = (t - t0) % 2.9; y = -60 + v * u + 26 * math.sin(u * 5 + w); D.append((x + 7 * math.sin(y / 70 + w), y, q, 1.35)); D += [(x + 7 * math.sin((y - g) / 70 + w), y - g, q * .46 * (1 - j / 9), 1.1) for j, g in enumerate(range(46, 400, 48)) if y - g > 0]
        for x, y, q, k in D:
            if q < 3: continue
            rx, ry = q, q * k; x0, x1, y0, y1 = int(max(0, x - rx - 2)), int(min(W, x + rx + 3)), int(max(0, y - ry - 2)), int(min(H, y + ry + 3))
            if x1 - x0 < 3 or y1 - y0 < 3: continue
            dx, dy = (s.gx[y0:y1, x0:x1] - x) / rx, (s.gy[y0:y1, x0:x1] - y) / ry; rr = dx * dx + dy * dy; m = np.clip((1 - rr) * 4, 0, 1) * min(1, lv); mx[y0:y1, x0:x1] -= dx * rx * m * (3.2 + 5 * rr); my[y0:y1, x0:x1] -= dy * ry * m * (3.2 + 5 * rr); sh[y0:y1, x0:x1] = np.maximum(sh[y0:y1, x0:x1], m * np.clip(rr * 1.1 - .30 + .30 * dy, 0, 1)); li[y0:y1, x0:x1] = np.maximum(li[y0:y1, x0:x1], m * np.clip(1 - ((dx + .34) ** 2 + (dy + .42) ** 2) * 13, 0, 1))
        base = cv2.GaussianBlur(cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 1 + 2.2 * lv); base = cv2.resize(base, (W, H), interpolation=cv2.INTER_LINEAR); drops = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); q = (np.abs(mx - s.gx) + np.abs(my - s.gy) > .2).astype(np.uint8) * 255; out = L.mix(base, drops, cv2.GaussianBlur(q, (3, 3), 0)); k = 1 - .55 * sh; return cv2.add(cv2.multiply(out, cv2.merge([(k * 255).astype(np.uint8)] * 3), scale=1 / 255), cv2.merge([(li * 210).astype(np.uint8)] * 3))
# ---------- archive film ----------
class FilmShot:
    """sh: q = the film; fog = [(time, strength)], rain = [(time, strength)], white = (from, to) comes out of white, pen = white ink on the picture"""
    def __init__(s, sh, n, dur, at=None): s.sh, s.r = sh, F.Reel(sh['q'], n, dur, at); s.rain = Rain() if sh.get('rain') else None; s.pen = L.Pen(**sh['pen']) if sh.get('pen') else None
    def frame(s, k, t, u):
        sh = s.sh; i = F.framed(sh['q'], s.r.read(), u)
        if sh.get('blur'): i = cv2.GaussianBlur(i, (0, 0), sh['blur'])
        if sh.get('fog'): i = fog(i, t, track(sh['fog'], t)[0])
        if s.rain: i = s.rain.draw(i, t - sh['t0'] + 1.2, track(sh['rain'], t)[0])
        if sh.get('white'): a, b = sh['white']; i = fog(cv2.addWeighted(i, q := ease((t - a) / (b - a)), np.full_like(i, 243), 1 - q, 0), t, .95 * (1 - ease((t - a) / (b - a))))
        if s.pen: i = s.pen.draw(i, t, scale=1)
        return i
    def close(s): s.r.close()
# ---------- the table ----------
def still_front(name):
    """finished front of a card (art/fronts.py): NAME = plain, NAME+ = with the number on it"""
    f = f"cards/{name.rstrip('+')}_{'seal' if name.endswith('+') else 'front'}.jpg"; return L.load(f)[..., :3] if os.path.exists(os.path.join(L.SETS, f)) else T.front(name.rstrip('+')).picture(None, 1)
class CardShot:
    """sh: cam = [(time, x, y, width, turn)], pile = [(name, x, y, rot, back)], others = [dict(name, style, at, x, y, rot)], baro = [(time, degrees)],
    name, style, at, x, y, rot, q = film in its letters, open = (from, to): the film fills the picture, seal = (number, time), marks = [(file, x, y, size, turn, on, off)],
    turn = time it starts to turn over, bare = back without stamp, stamp = time the stamp falls on it, pen = the handwriting, dry = (from, to), rip = (time, time), back = name of its back,
    come = it falls on the table face down first, lift = (from, to) the wind plays with the end of the paper tape, bmarks = marks on the back, strokes = pen lines on the front [(x0, y0, x1, y1, from, to)],
    fpen = handwriting on the front"""
    def __init__(s, sh, n, dur, at=None):
        s.sh = sh; s.r = F.Reel(sh['q'], n, dur, at) if sh.get('q') else None; s.tb = T.Table([tuple(p) for p in sh.get('pile', ())], still_front); s.pen = L.Pen(**sh['pen']) if sh.get('pen') else None; s.fpen = L.Pen(**sh['fpen']) if sh.get('fpen') else None; s.name = sh.get('name'); s.fr = T.front(s.name) if s.name else None; s.bk = None
        if s.name: b = f"cards/{sh.get('back', s.name + ('_bare' if sh.get('bare') else '_back'))}.png"; s.bk = L.load(b if os.path.exists(os.path.join(L.SETS, b)) else 'cards/HAWAII_back.png')[..., :3]
    def frame(s, k, t, u):
        sh = s.sh; o = sh.get('open'); v = ease_io((t - o[0]) / (o[1] - o[0])) if o else 0; film = F.framed(sh['q'], s.r.read(), u) if s.r else None
        if v >= .9995: return film
        cam = track(sh['cam'], t); V, img = s.tb.frame(t, cam, track(sh['baro'], t)[0] if sh.get('baro') else None); lit = s.tb.lit(V)
        for q in sh.get('others', ()):
            p = moved(q, t) if q['style'] == 'move' else T.enter(q['style'], t, q['at'], q['x'], q['y'], q['rot'])
            if p: img = T.put_card(img, V, lit, p, s.dressed(still_front(q['name']), q, t) if q.get('seal') or q.get('tape') else still_front(q['name']), L.load(f"cards/{q['name'].replace('FOTO', '')}_back.png")[..., :3])
        if not s.name: return img
        co = sh.get('come'); p = T.enter('drop' if (down := co is not None and t < sh['at'] - .5) else sh.get('style', 'there'), t, co if down else sh.get('at', 0), sh.get('x', 0), sh.get('y', 0), sh.get('rot', -3)); tr = sh.get('turn')
        if down and p: p = dict(p, fy=180 + p['fy'])
        if p is None: return img
        if tr is not None and t > tr:
            w = ease((t - tr) / .62)
            if w < 1: p = dict(p, z=.050 * math.sin(math.pi * w) + .0005, fy=180 * w, bend=.10 * math.sin(math.pi * w))
            else: p = dict(p, fy=180)
        front = T.front_up(p); tex = bk = None
        if front:
            g = 1 if cam[2] < .30 or v > 0 else 2; tex = s.fr.picture(film, 1 if sh.get('dry') or sh.get('marks') or sh.get('rip') or g == 1 else 2, 700 * ease_in(v * 1.25) if v > 0 else 0)
            if sh.get('dry'): a, b = sh['dry']; tex = dried(tex, T.front('DRYLAKE').picture(film, 1), (t - a) / (b - a), t)
            tex = s.dressed(tex, sh, t)
        else:
            bk = s.bk.copy()
            if sh.get('stamp') is not None: bk = T.stamped(bk, L.load('cards/stamp.png'), 1586, 214, t - sh['stamp'], 250, 2); bk = T.stamped(bk, L.load('cards/postmark.png'), 1452, 226, t - sh['stamp'] - .42, 560, -6)
            if s.pen: bk = s.pen.draw(bk, t)
            for f, x, y, size, d, on in sh.get('bmarks', ()): bk = T.stamped(bk, L.load(f), x, y, t - on, size, d)
        if v <= 0: img = T.put_card(img, V, lit, p, tex, bk); return s.ripped(img, V, p, t)
        q0 = T.to_screen(s.name, V, p, v); l = lit * (1 - v) + v if v < 1 else None; img = L.dim(img, .5 * v); img = T.paste(img, tex, [(0, 1, q0)], l)
        if v > .45:                                     # the film itself in full size on top of the film in the card
            x, y, w, h = s.fr.rect; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (T.TW, 0), (T.TW, T.TH), (0, T.TH)]), np.float32(q0)); c = cv2.perspectiveTransform(np.float32([[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]), M)[0]; img = T.paste(img, film, [(0, 1, c)], None, ease((v - .45) / .4))
        return img
    def dressed(s, tex, q, t):
        """stickers, holes, patches, paper strips on the front"""
        tex = tex.copy()
        if q.get('tape') or q.get('rip'):
            a, b = q.get('rip') or (1e9, 1e9)
            for f, cx, cy, w, d, off in (('cards/tape.png', 880, 618, 1330, -1.6, a), ('cards/tape2.png', 885, 986, 800, 1.3, b)):
                if t < off: tex = T.stamped(tex, curled(f, q['lift'], t) if q.get('lift') and f.endswith('tape.png') else taped(f), cx, cy, 9, w, d)
        for f, x, y, size, d, on, *off in q.get('marks', ()):
            if t > on - .1 and not (off and t > off[0]): tex = T.stamped(tex, L.load(f), x, y, t - on, size, d)
        for x0, y0, x1, y1, a, b in q.get('strokes', ()): tex = stroke(tex, x0, y0, x1, y1, (t - a) / (b - a))
        if s.fpen and q is s.sh: tex = s.fpen.draw(tex, t)
        if q.get('seal'): n, on = q['seal']; x, y = T.seal_at(s.name if q is s.sh else q['name']); tex = T.stamped(tex, L.load(f'cards/seal{n}.png'), x, y, t - on, 330, 9)
        return tex
    def ripped(s, img, V, p, t):
        """a paper strip that somebody has just pulled off flies out of the picture"""
        for f, cx, cy, w, on, d in ((('cards/tape.png', 880, 618, 1330, s.sh['rip'][0], 1), ('cards/tape2.png', 885, 986, 800, s.sh['rip'][1], -1)) if s.sh.get('rip') else ()):
            u = (t - on) / .55
            if not 0 <= u < 1: continue
            _, q = T.quads_of(p, V); c = np.float64(q[0][2]); g = c[0] + (c[1] - c[0]) * cx / T.TW + (c[3] - c[0]) * cy / T.TH; k = np.hypot(*(c[1] - c[0])) / T.TW * w / L.load(f).shape[1]; e = ease_in(u) * .6 + u * .4; im = L.turned(taped(f), k * (1 + .9 * e), -p['rot'] - 26 * d * e); img = L.lay(img, im, g[0] + d * 1500 * e - im.shape[1] / 2, g[1] - 780 * e - im.shape[0] / 2, 1, .45 * (1 - .6 * u), (18 + 60 * e, 26 + 80 * e), 10 + 30 * e)
        return img
    def close(s): s.r and s.r.close()
def taped(f):
    if ('tape', f) not in _n: a = L.load(f).copy(); a[..., :3] = L.tint(a[..., :3].copy(), (.86, .71, .50)); _n['tape', f] = a
    return _n['tape', f]
def curled(f, lift, t):
    """the right end of the paper tape comes loose in the wind and folds back a little, again and again"""
    a = taped(f); h, w = a.shape[:2]; x, y = lift; e = ease((t - x) / .35) * (1 - .0 * ease((t - y) / .3)); g = (.135 + .050 * math.sin(t * 9.1) + .030 * math.sin(t * 15.7 + 1)) * w * e
    if g < 8: return a
    n = np.float64((.965, .262)); n /= np.hypot(*n); p = np.float64((w - g, h * .5)); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); d = (X - p[0]) * n[0] + (Y - p[1]) * n[1]; out = a.copy(); out[..., 3] = (out[..., 3] * np.clip(.5 - d, 0, 1)).astype(np.uint8)
    A = np.eye(2) - 2 * np.outer(n, n); M = np.float64([[A[0, 0], A[0, 1], 2 * p.dot(n) * n[0]], [A[1, 0], A[1, 1], 2 * p.dot(n) * n[1]]]); fl = cv2.warpAffine(np.dstack([a[..., :3], (a[..., 3] * np.clip(d + .5, 0, 1)).astype(np.uint8)]), M, (w, h)); al = fl[..., 3]; sh = np.clip(1 + d / (g * 1.02), 0, 1); c = np.clip(np.float32((226, 200, 160)) * (.62 + .46 * sh ** .7)[..., None], 0, 255).astype(np.uint8)      # the pale side with the glue, darker at the fold
    s = cv2.GaussianBlur(cv2.warpAffine(al, np.float32([[1, 0, -10], [0, 1, 16]]), (w, h)), (0, 0), 9); rgb = L.mix(np.ascontiguousarray(out[..., :3]), np.zeros((h, w, 3), np.uint8), cv2.convertScaleAbs(s, alpha=.5)); rgb = L.mix(rgb, c, np.ascontiguousarray(al)); return np.dstack([rgb, np.maximum(out[..., 3], al)])
def stroke(tex, x0, y0, x1, y1, u, col=(38, 66, 140), w=15):
    """a pen line through a word, a little shaky"""
    if u <= 0: return tex
    n = max(2, int(40 * clamp(u))); p = [(lerp(x0, x1, j / 40), lerp(y0, y1, j / 40) + 5 * math.sin(j * .55) + 3 * math.sin(j * 1.7)) for j in range(n + 1)]; m = np.zeros(tex.shape[:2], np.uint8); [cv2.line(m, tuple(int(v * 8) for v in a), tuple(int(v * 8) for v in b), 255, w, cv2.LINE_AA, 3) for a, b in zip(p, p[1:])]; return L.mix(tex, np.full_like(tex, col), cv2.convertScaleAbs(m, alpha=.95))
def moved(q, t):
    """a card that somebody picks up and puts down in another place"""
    v = ease((t - q['at']) / .55); x, y, r = q['to']; return T.pose(lerp(q['x'], x, v), lerp(q['y'], y, v), lerp(q['rot'], r, v), .030 * math.sin(math.pi * v) * (1 if q['x'] < x else .35) + .0004, 7 * math.sin(math.pi * v))
def dried(a, b, u, t):
    """the water of the painted lake runs out: the line goes down with small waves"""
    if u <= 0: return a
    if u >= 1: return b
    h, w = a.shape[:2]; x = np.arange(w, dtype=np.float32); ln = 540 + (1120 - 540) * ease(u) + 8 * np.sin(x / 46 + t * 5) + 5 * np.sin(x / 19 - t * 7); y = np.arange(h, dtype=np.float32)[:, None]; m = np.clip((ln[None] - y) / 5 + .5, 0, 1); m[:540] = ease(u * 1.6); out = L.mix(a, b, (m * 255).astype(np.uint8)); e = np.clip(1 - np.abs(y - ln[None] - 4) / 6, 0, 1); e[:545] = 0; return cv2.add(out, cv2.merge([(e * 130).astype(np.uint8)] * 3))
class NoteShot:
    """the back of a card slides over the running film. sh: q, name, at = when it lies there, pen, rot, size (share of the width), x, y, side ('r' | 'l' | 'b' | 't'), veil = how far the film steps back behind the card"""
    def __init__(s, sh, n, dur, at=None): s.sh, s.r, s.pen = sh, F.Reel(sh['q'], n, dur, at), L.Pen(**sh['pen']); s.bk = L.load(f"cards/{sh['name']}_back.png")[..., :3]
    def frame(s, k, t, u):
        sh = s.sh; i = F.framed(sh['q'], s.r.read(), u); v = clamp((t - sh['at'] + .55) / .55)
        if v <= 0: return i
        e = ease_out(v); b = cv2.GaussianBlur(cv2.resize(i, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3.2); ve = sh.get('veil', .8) * e; i = cv2.addWeighted(i, 1 - ve, L.dim(cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR), .34), ve, 0); tex = s.pen.draw(s.bk.copy(), t); z = sh.get('size', .76) * W / T.TW * (1 + .018 * (t - sh['at'])); a = math.radians(sh.get('rot', -2.5) + 11 * (1 - e)); d = {'r': (1, .1), 'l': (-1, .1), 'b': (.1, 1), 't': (.1, -1)}[sh.get('side', 'b')]; cx, cy = sh.get('x', 960) + d[0] * 1750 * (1 - e), sh.get('y', 560) + d[1] * 1200 * (1 - e); co, si = math.cos(a) * z, math.sin(a) * z; c = [(cx + co * x - si * y, cy + si * x + co * y) for x, y in ((-880, -560), (880, -560), (880, 560), (-880, 560))]
        m = np.zeros((H // 4, W // 4), np.uint8); cv2.fillConvexPoly(m, np.int32([(x / 4 + 5, y / 4 + 8) for x, y in c]), 150, cv2.LINE_AA); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 7), (W, H), interpolation=cv2.INTER_LINEAR); i = cv2.multiply(i, 255 - cv2.merge([m] * 3), scale=1 / 255); return T.paste(i, tex, [(0, 1, c)])
    def close(s): s.r.close()
# ---------- pictures with a moving camera ----------
def look_at(img, x, y, w, turn=0.0):
    """the part of a big picture around x, y that is w pixels wide"""
    k = W / w; f = 1
    while k * f < .5 and ('half', id(img), f * 2) is not None:
        key = ('half', img.shape, int(img[7, 7].sum()), int(img[-9, -9].sum()), f * 2)
        if key not in _n: src = img if f == 1 else _n[key[:4] + (f,)]; _n[key] = cv2.resize(src, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        f *= 2
    src = img if f == 1 else _n[('half', img.shape, int(img[7, 7].sum()), int(img[-9, -9].sum()), f)]; a = math.radians(turn); co, si = math.cos(a) * k * f, math.sin(a) * k * f; cx, cy = x / f, y / f; return cv2.warpAffine(src, np.float64([[co, -si, W / 2 - co * cx + si * cy], [si, co, H / 2 - si * cx - co * cy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
YARD = None
def yard():
    global YARD
    if YARD is None: YARD = json.load(open(os.path.join(L.SETS, 'yard', 'yard.json')))
    return YARD
DOOR = (0, .16, .36, .56, .73, .87, .96, 1.0); FLAG = (0, .18, .42, .68, .90, 1.05, 1.0)
def state(base, kind, vals, v):
    """mailbox with the door or the flag at v, mixed from the two nearest pictures"""
    img = L.load(f'yard/{base}.png')[..., :3].copy()
    if v <= .001: return img
    if kind == 'f': q = min(range(len(vals)), key=lambda j: (abs(vals[j] - v), -j)); y0_ = L.load(f'yard/{base}_f{q}.png')[..., :3] if q else None; r = [int(round(z)) for z in yard()[f'{base}_f{max(q, 1)}']['region']]; q and img.__setitem__((slice(r[1], r[3]), slice(r[0], r[2])), y0_[:r[3] - r[1], :r[2] - r[0]]); return img        # the flag is quick: always one clean picture
    n = len(vals) - 1; i = max((j for j in range(n) if vals[j] <= v + 1e-6 and (kind == 'd' or j < 5)), default=0); w = clamp((v - vals[i]) / max(1e-6, vals[i + 1] - vals[i])); j = i + 1
    def part(q): return None if q == 0 else (L.load(f'yard/{base}_{kind}{q}.png')[..., :3], yard()[f'{base}_{kind}{q}']['region'])
    b = part(j); x0, y0, x1, y1 = (int(round(q)) for q in b[1]); a = part(i); pb = b[0][:y1 - y0, :x1 - x0]; pa = a[0][:y1 - y0, :x1 - x0] if a else img[y0:y0 + pb.shape[0], x0:x0 + pb.shape[1]]; img[y0:y0 + pb.shape[0], x0:x0 + pb.shape[1]] = cv2.addWeighted(pa.copy(), 1 - w, pb.copy(), w, 0); return img
class BoxShot:
    """the mailbox. sh: pic, cam = [(time, x, y, width)], door or flag = [(time, value)], paint = [(text, from, to)] on its side, leaves, snow"""
    def __init__(s, sh, n, dur, at=None): s.sh = sh
    def frame(s, k, t, u):
        sh = s.sh; i = state(sh['pic'], 'd', DOOR, track(sh['door'], t)[0]) if sh.get('door') else state(sh['pic'], 'f', FLAG, clamp(track(sh['flag'], t)[0], 0, 1.05)) if sh.get('flag') else L.load(f"yard/{sh['pic']}.png")[..., :3].copy()
        if sh.get('paint'): i = painted(i, yard()[sh['pic']]['side'], sh['paint'], t)
        i = look_at(i, *track(sh['cam'], t))
        if sh.get('fall'): i = falling(i, t, sh['fall'])
        return i
    def close(s): pass
def painted(i, side, lines, t):
    """red letters somebody paints on the side of the mailbox: they appear from left to right and take the light of the metal"""
    w, h = 1500, 560; m = np.zeros((h, w), np.uint8)
    for txt, a, b, y, size, font, *o in lines:                      # o = (middle, widest): the words keep clear of the flag
        cx, mw = o or (w / 2, w * .96)
        if t <= a: continue
        im, base = L.text(txt, font, size, sp=size * .03)
        if im.shape[1] > mw: size = int(size * mw / im.shape[1]); im, base = L.text(txt, font, size, sp=size * .03)
        al = im[..., 3].astype(np.float32); q = np.arange(al.shape[1], dtype=np.float32); al = al * np.clip((clamp((t - a) / (b - a)) * (al.shape[1] + 60) - q) / 40, 0, 1)[None]; x = max(0, int(cx - al.shape[1] / 2)); y0 = y - base; y1, y2 = max(0, y0), min(h, y0 + al.shape[0]); m[y1:y2, x:x + al.shape[1]] = np.maximum(m[y1:y2, x:x + al.shape[1]], al[y1 - y0:y2 - y0].astype(np.uint8))
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(side)); m = cv2.warpPerspective(m, M, (i.shape[1], i.shape[0]), flags=cv2.INTER_AREA); g = i.astype(np.float32).mean(2, keepdims=True) / 205; c = np.clip(np.float32((186, 30, 34)) * np.clip(g, .35, 1.25), 0, 255).astype(np.uint8); return L.mix(i, c, cv2.convertScaleAbs(m, alpha=.93))
def falling(i, t, what):
    """leaves or snow in front of the picture"""
    r = np.random.default_rng(9)
    for _ in range(16 if what == 'leaves' else 190):
        x0, y0, v, s, p = r.uniform(-100, W + 100), r.uniform(0, H + 120), r.uniform(.7, 1.3), r.uniform(.6, 1.5), r.uniform(0, 6.3)
        if what == 'snow': y = (y0 + t * 150 * v * s) % (H + 60) - 30; x = x0 + 26 * math.sin(t * 1.3 * v + p) - 30 * t * v % 40; cv2.circle(i, (int(x * 8), int(y * 8)), int(3.0 * s * 8), (248, 250, 252), -1, cv2.LINE_AA, 3)
        else: y = (y0 + t * 210 * v) % (H + 160) - 80; x = (x0 + t * 130 * v) % (W + 240) - 120 + 46 * math.sin(t * 2 * v + p); a = t * 2.4 * v + p; w, h = 19 * s, (4 + 9 * abs(math.sin(t * 3.1 * v + p))) * s; cv2.ellipse(i, ((x, y), (w * 2, h * 2), math.degrees(a)), ((196, 92, 28), (214, 138, 36), (160, 60, 26))[int(p * 3) % 3], -1, cv2.LINE_AA)
    return i
class StillShot:
    """one of our own pictures with a camera. sh: pic (file below sets), cam = [(time, x, y, width, turn)], mix = [(file, from, to)] the next picture comes through, pen = handwriting on it"""
    def __init__(s, sh, n, dur, at=None): s.sh = sh; s.pen = L.Pen(**sh['pen']) if sh.get('pen') else None
    def frame(s, k, t, u):
        sh = s.sh; i = L.load(sh['pic'])[..., :3]
        for f, a, b in sh.get('mix', ()):
            if t > a: j = L.load(f)[..., :3]; j = cv2.resize(j, (i.shape[1], i.shape[0]), interpolation=cv2.INTER_AREA) if j.shape != i.shape else j; q = ease((t - a) / (b - a)); i = j if q >= 1 else cv2.addWeighted(i, 1 - q, j, q, 0)
        if s.pen: i = s.pen.draw(i.copy(), t, scale=1)
        i = look_at(i.copy() if not i.flags['C_CONTIGUOUS'] else i, *track(sh['cam'], t))
        if sh.get('fog'): i = fog(i, t, track(sh['fog'], t)[0])
        return i
    def close(s): pass
class ForestShot:
    """sixteen small trees. sh: pic 'day' or 'dark', cam, beam = [(time, tree or (x, y))] where the flashlight points, r = its size"""
    def __init__(s, sh, n, dur, at=None):
        s.sh = sh; J = json.load(open(os.path.join(L.SETS, 'wood', 'wood.json'))); s.day = sorted(J['forest_day']['trees'], key=lambda q: q[1][0])
    def frame(s, k, t, u):
        sh = s.sh
        if sh['pic'] == 'day':
            cam = track(sh['cam'], t); i = look_at(L.load('wood/forest_day.png')[..., :3], *cam); z = W / cam[2]
            for k_, on in enumerate(sh.get('count', ())):
                if t < on: break
                if k_ == 15: u_ = (t - on) / .14; g, _ = L.text('16 TREES', 'bowlby-one', 235, (120, 30, 24)); q, _ = L.text('16 TREES', 'bowlby-one', 235, (255, 246, 214)); g, q = (L.turned(a, 1 + .3 * (1 - ease_out(u_)), -2) for a in (g, q)); [L.lay(i, g, W / 2 - g.shape[1] / 2 + ax, 190 - g.shape[0] / 2 + ay, clamp(u_ * 3)) for ax, ay in ((8, 9), (-4, 0), (4, 0), (0, -4), (0, 4))]; L.lay(i, q, W / 2 - q.shape[1] / 2, 190 - q.shape[0] / 2, clamp(u_ * 3))
                (fx, fy), (hx, hy) = s.day[k_]; x, y = min(((fx + hx) / 2 - cam[0]) * z + W / 2, W - 88), ((fy * .42 + hy * .58) - cam[1]) * z + H / 2 - (70 if k_ == 15 else -30 if k_ == 14 else 0); im, _ = L.text(str(k_ + 1), 'bowlby-one', 150, (255, 246, 214)); g, _ = L.text(str(k_ + 1), 'bowlby-one', 150, (120, 30, 24)); w = .62 * (1 + .5 * (1 - ease_out((t - on) / .12))); q, g = (L.turned(a, w, -6 + 12 * (k_ % 2)) for a in (im, g)); [L.lay(i, g, x - g.shape[1] / 2 + ax, y - g.shape[0] / 2 + ay) for ax, ay in ((5, 6), (-3, 0), (3, 0), (0, -3), (0, 3))]; L.lay(i, q, x - q.shape[1] / 2, y - q.shape[0] / 2)
            return i
        up = lambda f, g, k: cv2.LUT(L.load(f'wood/{f}.png')[..., :3], np.uint8(np.clip(255 * (np.arange(256) / 255) ** g * k, 0, 255)))          # brighter than the eye would see it: many watch on a phone by day
        if not hasattr(s, 'nf'): a = up('forest_night', .80, 1.25); s.nf = a, cv2.max(a, up('forest_flash', .62, 1.35))
        n, f = s.nf; x, y = track(sh['beam'], t); r = sh.get('r', 250); x += 7 * math.sin(t * 5.1); y += 6 * math.sin(t * 6.7); h, w = n.shape[:2]; m = np.zeros((h // 4, w // 4), np.uint8); cv2.circle(m, (int(x / 4 * 8), int(y / 4 * 8)), int(r / 4 * 8), 255, -1, cv2.LINE_AA, 3); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 9), (w, h), interpolation=cv2.INTER_LINEAR); i = L.mix(n, f, m); return look_at(i, *track(sh['cam'], t))
    def close(s): pass
class ShoeShot:
    """the shoebox on the shelf. sh: cam, lift = (from, to) the lid goes up"""
    def __init__(s, sh, n, dur, at=None): s.sh = sh
    def frame(s, k, t, u):
        sh = s.sh; i = L.load('wood/shoe_open.png')[..., :3]; a, b = sh['lift']; v = (t - a) / (b - a)
        if v < 1:
            lid = L.load('wood/shoe_lid.png'); i = i.copy(); sc = i.shape[1] / 1920; e = ease_in(clamp(v)) * .75 + .25 * clamp(v)
            if v <= 0: i = L.mix(i, lid[..., :3].copy(), lid[..., 3].copy())
            else: h, w = lid.shape[:2]; M = cv2.getRotationMatrix2D((w * .7, h * .5), 17 * e, 1 + .16 * e); M[0, 2] += 260 * sc * e; M[1, 2] -= 1050 * sc * e; q = cv2.warpAffine(lid, M, (w, h)); m = cv2.GaussianBlur(cv2.warpAffine(lid[..., 3], np.float32([[1, 0, 16 * sc], [0, 1, 30 * sc * (1 - e)]]), (w, h)), (0, 0), 24 * sc); i = cv2.multiply(i, 255 - cv2.merge([cv2.convertScaleAbs(m, alpha=.5 * (1 - e))] * 3), scale=1 / 255); i = L.mix(i, q[..., :3].copy(), q[..., 3].copy())
        x, y, w = track(sh['cam'], t)[:3]; k_ = i.shape[1] / 1920; return look_at(i, x * k_, y * k_, w * k_)
    def close(s): pass
