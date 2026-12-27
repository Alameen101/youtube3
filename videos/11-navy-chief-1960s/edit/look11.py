# Video 11 look: everything looks like it was made on board. Words are painted on with a stencil, notes and rings are drawn on the film with a
# wax pencil, places and dates stand on a yellow plate like the ones on a ship's bulkhead. None of the earlier videos used any of this
# (they had typewriter captions, black boxes, red bars, counters and maps), so nothing here is copied from their look files except the
# small maths helpers and the film finish. Drawing is Pillow + numpy at 1920x1080. Text functions take absolute times.
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H = 1920, 1080
FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
STENCIL, SIGN, HAND, PEN, PLAIN = (os.path.join(FT, f) for f in ('StardosStencil-Bold.ttf', 'AllertaStencil-Regular.ttf', 'PermanentMarker-Regular.ttf', 'CaveatBrush-Regular.ttf', 'LibreFranklin-Bold.ttf'))
PAINT, WAX, PLATE, INK, HAZE, LEAD = (240, 238, 230), (255, 212, 48), (226, 186, 54), (24, 24, 22), (128, 141, 148), (214, 78, 44)
_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]
def fit(txt, path, size, maxw):
    while size > 20 and font(path, size).getlength(txt) > maxw: size -= 2
    return font(path, size)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def ease_in(u): u = clamp(u); return u ** 3
def lerp(a, b, u): return a + (b - a) * u

# ---------- finish: a little contrast, darker corners, light grain ----------
_LUT = [int(clamp((i - 128) * 1.05 + 128, 0, 255)) for i in range(256)] * 3
_vig = None; _grain = {}
def vignette():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        v = Image.fromarray((255 * (1 - 0.34 * np.clip(d - 0.55, 0, 1) ** 1.5)).astype(np.uint8)); _vig = Image.merge('RGB', (v, v, v))
    return _vig
def grain(amount):
    if amount not in _grain:
        rng = np.random.default_rng(11); out = []
        for _ in range(9):
            g = np.asarray(Image.fromarray(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)).resize((W, H), Image.BICUBIC)); v = Image.fromarray(np.clip(np.round(128 + g * amount), 0, 255).astype(np.uint8)); out.append(Image.merge('RGB', (v, v, v)))
        _grain[amount] = out
    return _grain[amount]
def finish(img, fi, amount=2.2): return ImageChops.add(ImageChops.multiply(img.point(_LUT), vignette()), grain(amount)[(fi * 5) % 9], 1.0, -128)
def dim(img, a): return img if a <= 0.004 else img.point([int(i * (1 - a)) for i in range(256)] * 3)

# ---------- textures ----------
_noise = {}
def noise(w, h, cell, seed):
    """soft random field 0..1, blobs of about `cell` pixels"""
    k = (w, h, cell, seed)
    if k not in _noise:
        r = np.random.default_rng(seed).random((max(2, h // cell + 2), max(2, w // cell + 2))).astype(np.float32); _noise[k] = np.asarray(Image.fromarray(r).resize((w, h), Image.BICUBIC)).clip(0, 1)
    return _noise[k]
def put(img, box, mask, col):
    """colour through a mask (numpy 0..1), clipped to the picture"""
    x, y = int(box[0]), int(box[1]); h, w = mask.shape; x0, y0, x1, y1 = max(0, x), max(0, y), min(img.width, x + w), min(img.height, y + h)
    if x1 <= x0 or y1 <= y0: return img
    img.paste(col, (x0, y0, x1, y1), Image.fromarray((mask[y0 - y:y1 - y, x0 - x:x1 - x].clip(0, 1) * 255).astype(np.uint8))); return img
_soft = {}
def shade(img, box, a, blur=70):
    """darkens the film softly behind words: no boxes, no bars"""
    if a <= 0.01: return img
    x0, y0, x1, y1 = (int(v) for v in box); k = (x1 - x0, y1 - y0, blur)
    if k not in _soft:
        q = 8; m = Image.new('L', ((k[0] + 4 * blur) // q, (k[1] + 4 * blur) // q)); ImageDraw.Draw(m).rounded_rectangle([2 * blur // q, 2 * blur // q, (2 * blur + k[0]) // q, (2 * blur + k[1]) // q], 30 // q, fill=255)
        _soft[k] = np.asarray(m.filter(ImageFilter.GaussianBlur(blur / q)).resize((k[0] + 4 * blur, k[1] + 4 * blur), Image.BICUBIC), np.float32) / 255
    return put(img, (x0 - 2 * blur, y0 - 2 * blur), _soft[k] * a, (4, 7, 10))

# ---------- wax pencil: a line drawn by hand, stroke by stroke ----------
_st = {}
def stroke(key, pts, width, seed=3):
    """pts: list of (x, y). Returns (mask, order, x, y): how strong the wax is, and when (0..1) the pencil reaches each pixel. Kept by key."""
    if key in _st: return _st[key]
    p = np.array(pts, np.float32); pad = int(width * 1.5) + 4; x0, y0 = np.floor(p.min(0)).astype(int) - pad; x1, y1 = np.ceil(p.max(0)).astype(int) + pad; w, h = int(x1 - x0), int(y1 - y0); q = 2
    ink, order = Image.new('L', (w * q, h * q)), Image.new('F', (w, h), 2.0); d, o = ImageDraw.Draw(ink), ImageDraw.Draw(order); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s /= s[-1]; rng = np.random.default_rng(seed); wob = np.interp(s, np.linspace(0, 1, 14), rng.uniform(.72, 1.12, 14))
    for i in range(len(p) - 1, 0, -1):          # backwards, so that where the line crosses itself the first pass counts
        a, b = p[i - 1] - (x0, y0), p[i] - (x0, y0); r = width * wob[i] / 2; end = min(1, 4 * s[i] + .25, 6 * (1 - s[i]) + .18); r *= end
        d.line([*(a * q), *(b * q)], fill=255, width=max(1, int(2 * r * q))); d.ellipse([*((b - r) * q), *((b + r) * q)], fill=255); o.line([*a, *b], fill=float(s[i]), width=int(width * 1.5) + 2); o.ellipse([*(b - width * .8), *(b + width * .8)], fill=float(s[i]))
    m = np.asarray(ink.resize((w, h), Image.BOX), np.float32) / 255; t = .62 * noise(w, h, 2, seed) + .38 * noise(w, h, 9, seed + 1); m = m * (.34 + .66 * np.clip((t - .30) * 5.5, 0, 1)); _st[key] = (m, np.asarray(order, np.float32), x0, y0); return _st[key]
def draw(img, st, u, col=WAX, a=1.0, dx=0, dy=0):
    """the stroke as far as the pencil has come (u 0..1), with a thin dark edge so that it also reads on bright film"""
    if u <= 0 or a <= 0: return img
    m, order, x, y = st; v = m if u >= 1 else m * (order <= u); k = ('edge', id(m))
    if k not in _st: _st[k] = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    e = _st[k] if u >= 1 else _st[k] * (order <= u); put(img, (x + dx + 2, y + dy + 4), e * .55 * a, (0, 0, 0)); return put(img, (x + dx, y + dy), v * a, col)
def ring_pts(cx, cy, rx, ry, seed=1, turns=1.16, start=-2.5):
    """a hand-made ring: starts at the upper left, does not close exactly"""
    r = np.random.default_rng(seed); a = np.linspace(start, start + 2 * np.pi * turns, 150); g = np.linspace(0, 1, 150); k = 1 + .055 * (g - .5) + .018 * np.sin(2 * a + r.uniform(0, 6)) + .012 * np.sin(3 * a + r.uniform(0, 6)); return list(zip(cx + rx * k * np.cos(a), cy + ry * k * np.sin(a)))
def line_pts(x0, y0, x1, y1, seed=1, bend=.02, n=60):
    r = np.random.default_rng(seed); g = np.linspace(0, 1, n); L = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / L, (x1 - x0) / L; b = L * bend * (np.sin(np.pi * g) * r.choice([-1, 1]) + .25 * np.sin(5 * g + r.uniform(0, 6))); return list(zip(x0 + (x1 - x0) * g + nx * b, y0 + (y1 - y0) * g + ny * b))

# ---------- words: painted through a stencil, or written with the wax pencil ----------
_wd = {}
def word(txt, path, size, kind, seed=5):
    """(mask, blurred mask, width, ascent) of one line of text; kind 'paint' or 'wax'"""
    k = (txt, path, int(size), kind)
    if k not in _wd:
        f = font(path, size); pad = int(size * .35) + 12; w, h = int(f.getlength(txt)) + 2 * pad, int(size * 1.45) + 2 * pad; im = Image.new('L', (w, h)); ImageDraw.Draw(im).text((pad, pad), txt, font=f, fill=255); m = np.asarray(im, np.float32) / 255
        if kind == 'paint': t = .5 * noise(w, h, 3, seed) + .5 * noise(w, h, 22, seed + 1); m = m * (.80 + .20 * np.clip((t - .32) * 6, 0, 1))
        else: t = .62 * noise(w, h, 2, seed) + .38 * noise(w, h, 9, seed + 1); m = m * (.46 + .54 * np.clip((t - .28) * 5.5, 0, 1))
        _wd[k] = (m, np.asarray(im.filter(ImageFilter.GaussianBlur(max(5, size * .10))), np.float32) / 255, w - 2 * pad, pad)
    return _wd[k]
def wipe(w, u, soft):
    """0..1 across the width: what the brush has passed"""
    x = np.arange(w, dtype=np.float32); e = u * (w + soft); return np.clip((e - x) / soft, 0, 1)
def painted(img, t, t0, t1, lines, x=110, y=640, size=130, gap=1.06, align='l', maxw=1700, dark=.55, sweep=.32, blur=70):
    """lines: (text, time, colour or None). Each line is sprayed on from left to right at its own time."""
    out = clamp((t1 - t) / .18); on = [l for l in lines if t >= l[1]]
    if not on or out <= 0: return img
    fs = [fit(l[0], STENCIL, size, maxw) for l in lines]; ws = [f.getlength(l[0]) for f, l in zip(fs, lines)]; tw = max(ws); X = lambda w: x if align == 'l' else x - w / 2 if align == 'c' else x - w; ys = [y + sum(int(f.size * gap) for f in fs[:i]) for i in range(len(fs))]
    img = shade(img, (X(tw), y + .1 * fs[0].size, X(tw) + tw, ys[-1] + fs[-1].size * 1.0), dark * out * ease_out((t - lines[0][1]) / .3), blur)
    for (txt, tt, col), f, w, yy in zip(lines, fs, ws, ys):
        if t < tt: continue
        m, b, _, pad = word(txt, STENCIL, f.size, 'paint'); u = (t - tt) / sweep; v = wipe(m.shape[1], ease(u), 160) if u < 1 else 1.0; mist = .42 * (1 - clamp((t - tt - sweep) / .5)); px, py = X(w) - pad, yy - pad
        put(img, (px + 3, py + 6), b * .75 * out * v, (0, 0, 0))
        if mist > .01: put(img, (px, py), b * mist * out * v, col or PAINT)
        put(img, (px, py), m * out * v, col or PAINT)
    return img
def written(img, t, t0, t1, lines, x=110, y=780, size=76, gap=1.12, cps=20, col=WAX, align='l', path=None, maxw=1640, dark=.5, tilt=0, blur=60):
    """lines: (text, time or None, colour or None). Handwriting that runs on from line to line; time None: right after the line before."""
    out = clamp((t1 - t) / .18); path = path or HAND
    if t < t0 or out <= 0: return img
    fs = [fit(l[0], path, size, maxw) for l in lines]; ws = [f.getlength(l[0]) for f, l in zip(fs, lines)]; tw = max(ws); X = lambda w: x if align == 'l' else x - w / 2 if align == 'c' else x - w; ys = [y + sum(int(f.size * gap) for f in fs[:i]) for i in range(len(fs))]; at, run = [], t0
    for l in lines: run = l[1] if l[1] is not None else run; at.append(run); run += len(l[0]) / cps
    img = shade(img, (X(tw), y + .1 * size, X(tw) + tw, ys[-1] + size * 1.05), dark * out * ease_out((t - t0) / .3), blur)
    for (txt, _, c), f, w, yy, tt in zip(lines, fs, ws, ys, at):
        u = (t - tt) * cps / len(txt)
        if u <= 0: continue
        m, b, _, pad = word(txt, path, f.size, 'wax'); v = wipe(m.shape[1], u, 30) if u < 1.2 else 1.0; px, py = X(w) - pad, yy - pad; put(img, (px + 2, py + 5), b * .7 * out * v, (0, 0, 0)); put(img, (px, py), m * out * v, c or col)
    return img

# ---------- the yellow plate: where and when the film was shot ----------
_pl = {}
def plate_img(l1, l2):
    if (l1, l2) not in _pl:
        f1, f2 = font(SIGN, 31), font(SIGN, 25); w = int(max(f1.getlength(l1), f2.getlength(l2) if l2 else 0)) + 44; h = 88 if l2 else 54; q = Image.new('RGB', (w, h), PLATE); n = (noise(w, h, 26, 8) - .5) * 26 + (noise(w, h, 2, 9) - .5) * 10
        a = np.asarray(q, np.float32) + n[..., None]; q = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(q); d.rounded_rectangle([5, 5, w - 6, h - 6], 7, outline=INK, width=2); d.text((22, 13 if l2 else 11), l1, font=f1, fill=INK)
        if l2: d.text((22, 50), l2, font=f2, fill=INK)
        m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 10, fill=238); _pl[(l1, l2)] = (q, m)
    return _pl[(l1, l2)]
def plate(img, t, t0, t1, l1, l2='', x=54, right=False, y=None):
    u = ease_out((t - t0) / .22) * clamp((t1 - t) / .12)
    if u <= 0: return img
    q, m = plate_img(l1, l2); X = W - x - q.width if right else x; Y = (H - 50 - q.height) if y is None else y; X += int((1 - u) * (30 if right else -30)); img.paste((0, 0, 0), (X + 4, Y + 6), m.point(lambda v: int(v * .4 * u))); img.paste(q, (X, Y), m.point(lambda v: int(v * u))); return img
