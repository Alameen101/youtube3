# The diner counter of Video 12 as a moving picture. The set was modelled and lit in Blender (set/diner.py), one picture per lamp. Here the lamps
# are faded, the camera moves, papers lie on the counter in the same light, a pen writes on them, the third cup slides in, and film can appear in
# the coffee until it fills the screen. Coordinates are metres on the counter: x to the right, y away from us, (0, 0) is the middle of the set.
# All times are absolute seconds. STATE comes from timeline12: lamp tracks, coffee levels, papers with their marks.
import os, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import look12 as L
W, H = L.W, L.H; SETD = os.environ.get('SET_DIR', '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad/v12/set/plates'); D, WIDE, SC = 1.55, 1.02, 1.5
LX, RX, CY, TY, CKY = -.272, .272, -.030, -.142, .058; DEC = ((np.arange(256) / 255) ** 2 * SC).astype(np.float32); s_ = np.arange(256) / 255; SRGB = np.where(s_ <= .04045, s_ / 12.92, ((s_ + .055) / 1.055) ** 2.4).astype(np.float32)
x_ = np.arange(16384) / 1024 * 1.12; y_ = np.clip(x_ * (2.51 * x_ + .03) / (x_ * (2.43 * x_ + .59) + .14), 0, 1); TONE = (np.where(y_ <= .0031308, 12.92 * y_, 1.055 * y_ ** (1 / 2.4) - .055) * 255 + .5).clip(0, 255).astype(np.uint8)
def tone(x): return TONE[np.minimum(x * 1024, 16383).astype(np.int32)]
def encode(a, seed=0): r = np.random.default_rng(seed); return Image.fromarray((np.sqrt(np.clip(a / SC, 0, 1)) * 255 + r.uniform(0, 1, a.shape[:2])[..., None]).clip(0, 255).astype(np.uint8))
def rect(cx, cy, w): h = w * 9 / 16; return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
REGION = {'master': rect(0, 0, WIDE), 'white': rect(0, 0, WIDE), 'third': rect(0, TY, .30), 'buttons': rect(0, 0, .29), 'nobuttons': rect(0, 0, .29), 'L': rect(LX, CY, .20), 'R': rect(RX, CY, .20)}
_pl = {}
def plate(name, lamp):
    k = (name, lamp)
    if k not in _pl: p = os.path.join(SETD, f'{name}_{lamp}'); p = p + '.png' if os.path.exists(p + '.png') else p + '.webp'; _pl[k] = Image.open(p).convert('RGB') if os.path.exists(p) else None
    return _pl[k]

# ---------- what is on at time t ----------
STATE = dict(lamps={}, level={'L': [(0, 1.0)], 'R': [(0, 1.0)]}, props={}, third=None, buttons=None)
def track(tr, t, start=0.0):
    """value of a list of (time, value, seconds it takes)"""
    v = start
    for a, b, d in tr:
        if t < a: break
        v = L.lerp(v, b, L.ease((t - a) / d) if d else 1)
    return v
def lamp(n, t): return track(STATE['lamps'].get(n, []), t, 0.0)
def level(side, t): return [v for a, v in STATE['level'][side] if a <= t + 1e-6][-1]
def path(keys, t):
    """camera: list of (time, x, y, width); eases from one to the next"""
    k = [q for q in keys if q[0] <= t]; n = [q for q in keys if q[0] > t]
    if not k: return n[0][1:]
    if not n: return k[-1][1:]
    a, b = k[-1], n[0]; u = L.ease((t - a[0]) / (b[0] - a[0])); w = math.exp(L.lerp(math.log(a[3]), math.log(b[3]), u)); q = u if abs(a[3] - b[3]) < 1e-4 else (w - a[3]) / (b[3] - a[3]); return L.lerp(a[1], b[1], q), L.lerp(a[2], b[2], q), w
def drift(v, t): x, y, w = v; return x + w * .0022 * math.sin(t * .9 + 1) + w * .0012 * math.sin(t * 2.3), y + w * .0020 * math.sin(t * .7) + w * .0010 * math.cos(t * 1.9), w
EDGE = -.2365          # here the metal edge of the counter begins; its ribs would look like a fault in the picture
def hold(v):
    """keeps the picture inside the set"""
    x, y, w = v; x0, y0, x1, y1 = REGION['master']; y0 = EDGE; w = min(w, .925); h = w * 9 / 16; return min(max(x, x0 + w / 2), x1 - w / 2), min(max(y, y0 + h / 2), y1 - h / 2), w
def cut(im, reg, v):
    """the piece of a set picture that is in view: (picture, left, top) in screen pixels"""
    x0, y0, x1, y1 = reg; cx, cy, w = v; k = W / w; h = w * 9 / 16; X = lambda x: (x - cx + w / 2) * k; Y = lambda y: (cy + h / 2 - y) * k; a, b, c, d = X(x0), Y(y1), X(x1), Y(y0); A, B, C, E = max(0, math.ceil(a)), max(0, math.ceil(b)), min(W, math.floor(c)), min(H, math.floor(d))
    if C - A < 2 or E - B < 2: return None
    fx, fy = im.width / (c - a), im.height / (d - b); box = (max(0, (A - a) * fx), max(0, (B - b) * fy), min(im.width, (C - a) * fx), min(im.height, (E - b) * fy)); return im.resize((C - A, E - B), Image.BICUBIC, box=box), A, B
def disc(v, cx, cy, r, soft=1.0):
    """a round mask on the screen (circle on the counter), soft in millimetres"""
    x, y, w = v; k = W / w; h = w * 9 / 16; px, py, pr = (cx - x + w / 2) * k, (y + h / 2 - cy) * k, r * k; s = max(1.0, soft / 1000 * k); yy, xx = np.ogrid[0:H, 0:W]; return np.clip((pr - np.sqrt((xx - px) ** 2 + (yy - py) ** 2)) / s + .5, 0, 1).astype(np.float32)
def up(z): return D / (D - z)          # things that stand higher look bigger and further out
_cup_in = [(.0074, 0), (.0080, .0180), (.0128, .0292), (.0280, .0337), (.0520, .0356), (.0790, .0367), (.0862, .0374)]
def coffee(cx, cy, lv): z = .0072 + .0105 + lv * .0665; m = up(z); return cx * m, cy * m, float(np.interp(z - .0072, [a for a, _ in _cup_in], [b for _, b in _cup_in])) * m
LEVELS = (1.0, .72, .46, .20, 0)
def near(l): return min(LEVELS, key=lambda q: abs(q - l))
_feather = {}
def feather(w, h, f=.05):
    if (w, h) not in _feather: x = np.minimum(np.arange(w), np.arange(w)[::-1]) / (f * w); y = np.minimum(np.arange(h), np.arange(h)[::-1]) / (f * w); _feather[(w, h)] = Image.fromarray((np.minimum.outer(y, x).clip(0, 1) * 255).astype(np.uint8)); [_feather.pop(k) for k in list(_feather)[:-6]]
    return _feather[(w, h)]

# ---------- light on paper ----------
_E = {}
def field(v, wts):
    """how much light falls on a flat white sheet, for the whole view"""
    for n in wts:
        if n not in _E: im = plate('white', n); _E[n] = None if im is None else DEC[np.asarray(im.resize((320, 180), Image.BOX))] / .8
    e = sum(_E[n] * w for n, w in wts.items() if _E.get(n) is not None); x, y, w = v; x0, y0, x1, y1 = REGION['white']; k = 320 / (x1 - x0); h = w * 9 / 16; box = (max(0, (x - w / 2 - x0) * k), max(0, (y1 - y - h / 2) * k), min(320, (x + w / 2 - x0) * k), min(180, (y1 - y + h / 2) * k)); return np.stack([np.asarray(Image.fromarray(e[..., c]).resize((W, H), Image.BILINEAR, box=box)) for c in range(3)], -1)

# ---------- papers ----------
_base, _state = {}, {}
def paper_img(p, t):
    """the sheet with everything that is written on it at time t"""
    if p['img'] not in _base: _base[p['img']] = ART[p['img']]().convert('RGBA')
    ms = [m for m in p['marks'] if m['t'] <= t]; key = (p['name'], tuple(round(min(1.0, (t - m['t']) / m['dur']), 3) for m in ms))
    if _state.get(p['name'], (0,))[0] == key: return _state[p['name']][1]
    im = _base[p['img']].copy(); d = ImageDraw.Draw(im)
    for m in ms:
        u = (t - m['t']) / m['dur']
        if m['kind'] == 'text':
            q = L.ink_mask(m['txt'], m['size'], m['bold'], m.get('face', L.PEN)); r = L.reveal(q, u)
            if m.get('rot'): r = r.rotate(m['rot'], Image.BICUBIC, expand=True)
            x = m['x'] - (r.width / 2 if m['mid'] else 12); im.paste(m['col'] + (255,), (int(x), int(m['y'] - r.height * .55)), r.point(lambda a: int(a * .92)))
        elif m['kind'] == 'line': L.stroke(d, [(m['x'] + a, m['y'] + b) for a, b in m['pts']], u, m['col'] + (235,), m['w'])
        elif m['kind'] == 'dot': d.ellipse([m['x'] - m['r'], m['y'] - m['r'], m['x'] + m['r'], m['y'] + m['r']], fill=m['col'] + (240,))
        elif m['kind'] == 'sheet': im = ART[m['img']]().convert('RGBA')
    _state[p['name']] = (key, im); return im
def place(p, t):
    """where the sheet lies: (x, y, turn in degrees, height above the counter 0..1) or None"""
    tr = p['track']
    if t < tr[0][0] or (p.get('out') and t >= p['out']): return None
    x, y, r = tr[0][2:5]; up_ = 0.0
    for a, d, x1, y1, r1 in tr[1:]:
        if t < a: break
        u = L.ease((t - a) / d) if d else 1; x, y, r = L.lerp(x, x1, u), L.lerp(y, y1, u), L.lerp(r, r1, u); up_ = max(up_ if u < 1 else 0, math.sin(math.pi * u) * .5 if u < 1 else 0)
    if tr[0][1]: q = L.clamp((t - tr[0][0]) / tr[0][1]); up_ = max(up_, 1 - L.ease_out(q))
    return x, y, r, up_
def lay(lin, v, p, t, light, hide=None):
    at = place(p, t)
    if at is None: return
    x, y, r, hi = at; cx, cy, w = v; h = w * 9 / 16; k = W / w; wm, hm = p['size']; g = 1 + .16 * hi; R = math.hypot(wm, hm) / 2 * g + .004; px, py = (x - cx + w / 2) * k, (cy + h / 2 - y) * k; x0, y0, x1, y1 = int(max(0, px - R * k)), int(max(0, py - R * k)), int(min(W, px + R * k)), int(min(H, py + R * k))
    if x1 - x0 < 3 or y1 - y0 < 3: return
    im = paper_img(p, t); ratio = im.width / (wm * g * k); f = max(1, int(ratio)) if ratio >= 1.6 else 1; im = im.reduce(f) if f > 1 else im; a = math.radians(r); c, s = math.cos(a), math.sin(a); sx, sy = im.width / (wm * g * k), im.height / (hm * g * k)
    # screen -> sheet: turn back around the middle, then scale
    A, B_, C_, D_ = c * sx, -s * sx, s * sy, c * sy; ox, oy = x0 - px, y0 - py; co = (A, B_, A * ox + B_ * oy + im.width / 2, C_, D_, C_ * ox + D_ * oy + im.height / 2); q = np.asarray(im.transform((x1 - x0, y1 - y0), Image.AFFINE, co, Image.BICUBIC), np.float32); al = q[..., 3] / 255 * (1 if hi < .02 else min(1, (1 - hi) * 2.5)); col = SRGB[np.clip(q[..., :3] / np.maximum(q[..., 3:] / 255, .02), 0, 255).astype(np.uint8)]
    if hide is not None: al = al * (1 - hide[y0:y1, x0:x1])
    b = max(1.2, (.0011 + .012 * hi) * k); sh = Image.fromarray((al * 255).astype(np.uint8)); sh = sh.reduce(4).filter(ImageFilter.GaussianBlur(b / 4)).resize(sh.size, Image.BILINEAR) if min(sh.size) > 24 else sh; o = int(round((.0007 + .010 * hi) * k)); sh = np.pad(np.asarray(sh, np.float32) / 255, ((o, 0), (o, 0)))[:sh.height, :sh.width]; z = lin[y0:y1, x0:x1]; z *= (1 - (.55 - .2 * hi) * sh * (1 if hide is None else 1 - hide[y0:y1, x0:x1]))[..., None]; al = al[..., None]; z *= 1 - al
    z += (SRGB[(q[..., :3]).clip(0, 255).astype(np.uint8)] if False else col) * light[y0:y1, x0:x1] * (al * (p.get('tint', 1.0)))

# ---------- steam ----------
_fog = None
def fog_tex():
    global _fog
    if _fog is None:
        r = np.random.default_rng(6); out = []
        for cell in (46, 22): n = r.normal(0, 1, (384, 192)); f = np.fft.rfft2(n); ky, kx = np.meshgrid(np.fft.fftfreq(384), np.fft.rfftfreq(192), indexing='ij'); f *= np.exp(-((kx * cell) ** 2 + (ky * cell * .62) ** 2) * 1.6); q = np.fft.irfft2(f, (384, 192)); out.append(((q - q.mean()) / q.std()).astype(np.float32))
        _fog = out
    return _fog
def steam(t, seed=0, rise=1.0):
    """a wisp, 192 x 256 values 0..1; starts narrow at the bottom, gets wide and thin"""
    a, b = fog_tex(); T = t + seed * 7.3; v = 46 * rise; f = lambda q, s, dx: (lambda k, m: (np.roll(q, (-k, dx), (0, 1)) * (1 - m) + np.roll(q, (-k - 1, dx), (0, 1)) * m))(int(math.floor(T * s)), (T * s) % 1); n = f(a, v, seed * 31) + .55 * f(b, v * 1.7, seed * 57 + int(T * 3)); n = n[:256]; y, x = np.mgrid[0:256, 0:192].astype(np.float32); u = 1 - y / 255; mid = 96 + 16 * np.sin(T * .55 + u * 3.1) * u + 9 * np.sin(T * 1.1 + u * 6) * u; wd = 15 + 46 * u; g = np.exp(-((x - mid) / wd) ** 2) * np.clip(u / .06, 0, 1) * (1 - u) ** 1.25; return (g * np.clip(n * .24 + .42, 0, 1) ** 1.4).astype(np.float32)
def add_steam(lin, dens, box, col):
    """adds the wisp to the picture; box in screen pixels (may hang over the edge)"""
    x0, y0, x1, y1 = (int(q) for q in box); a, b, c, d = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if c - a < 4 or d - b < 4: return
    m = Image.fromarray(dens).resize((x1 - x0, y1 - y0), Image.BICUBIC) if (x1 - x0) < 4000 else None
    if m is None: return
    q = np.asarray(m)[b - y0:d - y0, a - x0:c - x0].clip(0, 1)[..., None]; z = lin[b:d, a:c]; z *= 1 - .35 * q; z += q * np.float32(col)

# ---------- film in the coffee ----------
def ripple(im, cx, cy, r, age):
    """rings run over the coffee when the film comes up: the picture is pushed a little along the radius"""
    amp = r * .050 * math.exp(-age / .75)
    if amp < .6 or min(im.size) < 24: return im          # nothing to see in a sliver at the edge of the picture
    n, m = max(8, im.width // 34), max(6, im.height // 34); xs = np.linspace(0, im.width, n + 1); ys = np.linspace(0, im.height, m + 1); X, Y = np.meshgrid(xs, ys); d = np.hypot(X - cx, Y - cy) + 1e-3; q = amp * np.sin(d / r * 17 - age * 13) * np.clip(d / r * 3, 0, 1); U, V = X - (X - cx) / d * q, Y - (Y - cy) / d * q; U = U.clip(0, im.width - 1); V = V.clip(0, im.height - 1)
    mesh = [((int(xs[i]), int(ys[j]), int(xs[i + 1]), int(ys[j + 1])), (U[j, i], V[j, i], U[j + 1, i], V[j + 1, i], U[j + 1, i + 1], V[j + 1, i + 1], U[j, i + 1], V[j, i + 1])) for j in range(m) for i in range(n)]; return im.transform(im.size, Image.MESH, mesh, Image.BILINEAR)
def in_coffee(img, v, film, fa, c, age=9.0):
    """the film as big as the piece of coffee that is in view: it lies in the cup from far away, stands still as soon as it has its full height, and is the whole picture at the end"""
    cx, cy, w = v; k = W / w; x, y, r = coffee(*c); px, py, pr = (x - cx + w / 2) * k, (cy + w * 9 / 32 - y) * k, r * k * .97; x0, y0, x1, y1 = max(0, int(px - pr) - 1), max(0, int(py - pr) - 1), min(W, int(px + pr) + 2), min(H, int(py + pr) + 2); far = max(math.hypot(a - px, b - py) for a in (0, W) for b in (0, H))
    if x1 - x0 < 4 or y1 - y0 < 4: return img
    s = max((x1 - x0) / W, (y1 - y0) / H); mx, my = (x0 + x1) / 2 - W * s / 2, (y0 + y1) / 2 - H * s / 2; full = L.clamp((pr / H - .42) / .5)
    q = film if s == 1 and (x0, y0, x1, y1) == (0, 0, W, H) else film.resize((x1 - x0, y1 - y0), Image.BICUBIC, box=(max(0, (x0 - mx) / s), max(0, (y0 - my) / s), min(W, (x1 - mx) / s), min(H, (y1 - my) / s))); q = ripple(q, px - x0, py - y0, pr, age)
    if far <= pr and fa >= 1: return q
    yy, xx = np.ogrid[y0:y1, x0:x1]; d = np.sqrt((xx - px) ** 2 + (yy - py) ** 2); m = np.clip((pr - d) / max(1.5, .0024 * k) + .5, 0, 1) * fa
    if full < 1: g = 1 - (1 - full) * (.10 + .55 * np.clip(d / pr, 0, 1) ** 4); a = np.asarray(q, np.float32) * (g[..., None] * (1 - (1 - full) * np.float32((0, .03, .10)))); q = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    img.paste(q, (x0, y0), Image.fromarray((m * 255).astype(np.uint8))); return img

# ---------- the table from above ----------
def top(v, t, stage=False, film=None, fa=0.0, age=9.0):
    """one picture of the counter. stage: the plain piece of counter for a single paper. film: the film picture that shows in the coffee, fa: how strong, age: seconds since it came"""
    v = v if stage else hold(v); wts = {n: lamp(n, t) for n in (('amb', 'mid') if stage else ('amb', 'left', 'right', 'mid', 'alarm'))}; wts = {n: w for n, w in wts.items() if w > .004 and plate('nobuttons' if stage else 'master', n)} or {'amb': .01}; lin = np.zeros((H, W, 3), np.float32); th = STATE['third']; dy = None if th is None or stage or t < th[0] else -.27 * (1 - L.ease_out((t - th[0]) / th[1])); cx, cy, w = v; k = W / w
    for n, g in wts.items():
        if stage:
            im = plate('nobuttons', n).resize((W, H), Image.BICUBIC, box=stage_box(v)); bt = STATE['buttons']
            if bt and bt[0] <= t < bt[2]:
                m = np.zeros((H, W), np.float32); [np.maximum(m, disc(v, bx, by, .0150, 3.0) * L.clamp((t - bt[0] - i * bt[1]) / .05), out=m) for i, (bx, by) in enumerate(BUTTONS) if t >= bt[0] + i * bt[1]]; im = Image.composite(plate('buttons', n).resize((W, H), Image.BICUBIC, box=stage_box(v)), im, Image.fromarray((m * 255).astype(np.uint8)))
        else:
            im = cut(plate('master', n), REGION['master'], v)[0]
            for side in 'LR':
                tl = plate(f'cup{side}{int(near(level(side, t)) * 100):03d}', n); q = None if tl is None else cut(tl, REGION[side], v)
                if q: im.paste(q[0], q[1:], feather(*q[0].size) if q[0].size[0] < W * .995 or q[0].size[1] < H * .995 else None)
            if dy is not None: im = third_in(im, n, v, dy)
        lin += DEC[np.asarray(im)] * np.float32(g)
    ps = [p for p in STATE['props'].values() if p['stage'] == stage and place(p, t)]
    if ps:
        e = field(v, wts); hide = None if stage else np.maximum(disc(v, LX * up(.0195), CY * up(.0195), .0776), disc(v, RX * up(.0195), CY * up(.0195), .0776))
        if dy is not None: hide = np.maximum(hide, disc(v, 0, TY * up(.0195) + dy, .0776))
        for p in sorted(ps, key=lambda p: p.get('z', 0)): lay(lin, v, p, t, e, hide)
    if not stage:
        for i, (sx, sy, g, on) in enumerate(((LX, CY, wts.get('left', 0), level('L', t) > .4), (RX, CY, wts.get('right', 0), level('R', t) > .4), (0, TY + (dy or 0), wts.get('mid', 0), dy is not None))):
            if on and g > .05: ax, ay = (sx * 1.06 - cx + w / 2) * k, (cy + w * 9 / 32 - sy * 1.06) * k; add_steam(lin, steam(t, i, .5), (ax - .042 * k, ay - .085 * k, ax + .052 * k, ay + .020 * k), np.array((.125, .113, .094)) * min(1.2, g) * (1 - fa))
    img = Image.fromarray(tone(lin))
    if film is not None and fa > 0: img = in_coffee(img, v, film, fa, min(((LX, CY, level('L', t)), (RX, CY, level('R', t)), (0, TY, 1.0)), key=lambda q: (q[0] - cx) ** 2 + (q[1] - cy) ** 2), age)
    return img
def stage_box(v): im = plate('nobuttons', 'amb'); x0, y0, x1, y1 = REGION['nobuttons']; x, y, w = v; w = min(w, .2899); h = w * 9 / 16; x = min(max(x, x0 + w / 2), x1 - w / 2); y = min(max(y, y0 + h / 2), y1 - h / 2); k = im.width / (x1 - x0); return ((x - w / 2 - x0) * k, (y1 - y - h / 2) * k, (x + w / 2 - x0) * k, (y1 - y + h / 2) * k)
_third = {}
def third_in(im, n, v, dy):
    """the cup for the viewer: outside its saucer only its shadow, inside the cup itself"""
    if n not in _third:
        a = plate('third', n); m = plate('master', n); reg = REGION['third']; k = m.width / WIDE; x0, y0, x1, y1 = REGION['master']; back = m.resize(plate('third', 'amb').size, Image.BICUBIC, box=((reg[0] - x0) * k, (y1 - reg[3]) * k, (reg[2] - x0) * k, (y1 - reg[1]) * k))
        if a is None: g = np.asarray(plate('third', 'amb').convert('L'), np.float32); a = Image.fromarray(np.stack([(g * c).clip(0, 255) for c in (2.2, .42, .32)], -1).astype(np.uint8)); r = Image.new('L', a.size, 255)
        else: r = (np.asarray(a, np.float32).sum(-1) + 6) / (np.asarray(back, np.float32).sum(-1) + 6); r = Image.fromarray((r.clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)); f = feather(*a.size, .07); r = Image.composite(r, Image.new('L', a.size, 255), f)
        _third[n] = (a, Image.merge('RGB', (r, r, r)))
    a, r = _third[n]; reg = tuple(q + (dy if i % 2 else 0) for i, q in enumerate(REGION['third'])); q = cut(r, reg, v)
    if not q: return im
    A, X, Y = q; box = (X, Y, X + A.width, Y + A.height); im.paste(ImageChops.multiply(im.crop(box), A), (X, Y)); q = cut(a, reg, v); m = (disc(v, 0, TY * up(.0195) + dy, .0780, .6)[Y:Y + A.height, X:X + A.width] * 255).astype(np.uint8); im.paste(q[0], (X, Y), Image.fromarray(m)); return im

# ---------- the counter from the front ----------
MOUTH = {'open': ((.143, .528, .115), (.857, .528, .115)), 'end': ((.403, .523, .125),), 'lowleft': (), 'lowright': ()}
_CAM = {q['name']: q['cam'] for q in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'set', 'jobs.json'))) if q.get('cam')}
def spot(name, x, y, z=0.0):
    """where a point of the counter stands in the picture of that camera (0..1 of its width and height)"""
    c = _CAM[name]; at = np.array(c['at'], float); f = np.array(c['to'], float) - at; f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); d = np.array((x, y, z)) - at; q = c['lens'] / 36 / d.dot(f); return .5 + d.dot(r) * q, .5 - d.dot(u) * q * 16 / 9
def lay_front(lin, name, p, t, box, wts):
    """a sheet with its handwriting in the picture of the front camera, in the right perspective and in the light of its place"""
    at = place(p, t)
    if at is None or at[3] > .02: return
    x, y, r, _ = at; w, h = p['size']; a = math.radians(r); c, s = math.cos(a), math.sin(a); p0 = plate(name, 'amb'); x0, y0, k = box; ps = [spot(name, x + u * w / 2 * c - v * h / 2 * s, y + u * w / 2 * s + v * h / 2 * c) for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; ps = [((q[0] * p0.width - x0) * k, (q[1] * p0.height - y0) * k) for q in ps]
    X0, Y0, X1, Y1 = int(max(0, min(q[0] for q in ps) - 14)), int(max(0, min(q[1] for q in ps) - 14)), int(min(W, max(q[0] for q in ps) + 14)), int(min(H, max(q[1] for q in ps) + 14))
    if X1 - X0 < 8 or Y1 - Y0 < 8: return
    im = paper_img(p, t); f = max(1, int(im.width / max(1, ps[2][0] - ps[3][0]) * .8)); im = im.reduce(f) if f > 1 else im; A, B = [], []
    for (px, py), (u, v) in zip(ps, ((0, 0), (im.width, 0), (im.width, im.height), (0, im.height))): px -= X0; py -= Y0; A += [[px, py, 1, 0, 0, 0, -u * px, -u * py], [0, 0, 0, px, py, 1, -v * px, -v * py]]; B += [u, v]
    q = np.asarray(im.transform((X1 - X0, Y1 - Y0), Image.PERSPECTIVE, tuple(np.linalg.solve(np.array(A), np.array(B))), Image.BICUBIC).filter(ImageFilter.GaussianBlur(.7 * k * p0.width / 2560)), np.float32); al = (q[..., 3] / 255)[..., None]; col = SRGB[np.clip(q[..., :3] / np.maximum(q[..., 3:] / 255, .05), 0, 255).astype(np.uint8)]
    hd = Image.new('L', (X1 - X0, Y1 - Y0), 255); dr = ImageDraw.Draw(hd)          # the saucers stand on top of a sheet
    for cx in (LX, RX): dr.polygon([((u * p0.width - x0) * k - X0, (v * p0.height - y0) * k - Y0) for u, v in (spot(name, cx + .0776 * math.cos(g_ / 48 * math.pi), CY + .0776 * math.sin(g_ / 48 * math.pi), .0195) for g_ in range(96))], fill=0)
    al = al * (np.asarray(hd, np.float32) / 255)[..., None]
    for n in wts:
        if n not in _E: im_ = plate('white', n); _E[n] = None if im_ is None else DEC[np.asarray(im_.resize((320, 180), Image.BOX))] / .8
    g = [0, 0]; X, Y, X2, Y2 = REGION['white']
    for i, (a_, b_) in enumerate(((x, y), (0, CKY))): ix, iy = int(np.clip((a_ - X) / (X2 - X) * 320, 2, 317)), int(np.clip((Y2 - b_) / (Y2 - Y) * 180, 2, 177)); g[i] = sum(_E[n][iy - 2:iy + 3, ix - 2:ix + 3].mean((0, 1)) * wts[n] for n in wts if _E.get(n) is not None)
    e = g[0] * CHECK_LIGHT; z = lin[Y0:Y1, X0:X1]; sh = np.asarray(Image.fromarray((al[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), np.float32) / 255; sh = np.pad(sh, ((4, 0), (0, 0)))[:sh.shape[0]]; z *= 1 - .45 * sh[..., None]; z *= 1 - al; z += col * np.float32(e) * al
CHECK_LIGHT = np.array((.76, .77, .78))          # the front camera sees the sheets from a low angle: a little darker than from above
FRONT = {'open': ('check', 'napL', 'napR'), 'lowleft': ('napL',), 'lowright': ('napR',)}
def low(name, t, z, x, y, wts):
    """a camera at the counter: z zoom, x and y (0..1) where the piece sits"""
    lin = np.zeros((H, W, 3), np.float32); p0 = plate(name, 'amb'); cw, ch = p0.width / z, p0.height / z; x0, y0 = (p0.width - cw) * L.clamp(x), (p0.height - ch) * L.clamp(y)
    for n, g in wts.items():
        im = plate(name, n)
        if im is not None and g > .004: lin += DEC[np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)))] * np.float32(g)
    k = W / cw; [lay_front(lin, name, STATE['props'][n], t, (x0, y0, k), wts) for n in FRONT.get(name, ()) if n in STATE['props']]
    for i, (mx, my, mw) in enumerate(MOUTH[name]): g = max(wts.get(n, 0) for n in (('left',), ('right',))[i]) if name == 'open' else wts.get('mid', 0); X, Y, B = (mx * p0.width - x0) * k, (my * p0.height - y0) * k, mw * p0.width * k; add_steam(lin, steam(t, i + 3), (X - B * .8, Y - B * 2.5, X + B * .8, Y + B * .10), np.array((.24, .20, .155)) * min(1.0, .25 + .30 * g))
    return Image.fromarray(tone(lin))
def buttons_at():
    r = np.random.default_rng(4); out = []
    for i in range(13): k = i // 7; out.append(((i % 7 - (3 if k == 0 else 2.5)) * .0345 + r.uniform(-.0022, .0022), .018 - k * .037 + r.uniform(-.0030, .0030))); r.uniform(-.5, .5)
    return out
BUTTONS = buttons_at(); ART = {}
