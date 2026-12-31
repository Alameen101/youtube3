# Video 13 look, everything that is flat: the black silk cap ribbon with woven gold letters (film labels, walls of ship names, the blank ribbon for
# your ship), the berth board with enamel plates on brass hooks, the roll gauge. None of the earlier videos used a ribbon, plates, a gauge or these fonts.
# The small maths helpers and the film finish are the ones of the earlier videos.
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080; FT = os.path.join(HERE, 'fonts'); SIGN, RIB, PLATE = (os.path.join(FT, f) for f in ('Sign.ttf', 'Ribbon.ttf', 'Plate.ttf')); PROPS = os.environ.get('PROPS_DIR', os.path.join(HERE, 'set', 'props')); ART = os.path.join(PROPS, '..', 'art')
_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def lerp(a, b, u): return a + (b - a) * u
def track(keys, t):
    """value of a list of (time, value, value ...) at t, with soft ends"""
    k = [q for q in keys if q[0] <= t] or [keys[0]]; n = [q for q in keys if q[0] > t]
    if not n: return k[-1][1:]
    a, b = k[-1], n[0]; u = ease((t - a[0]) / max(1e-6, b[0] - a[0])) if a is not b else 0; return tuple(lerp(p, q, u) for p, q in zip(a[1:], b[1:]))

# ---------- finish: a little contrast, darker corners, light grain ----------
_LUT = [int(clamp((i - 128) * 1.05 + 128, 0, 255)) for i in range(256)] * 3; _vig = None; _grain = {}
def vignette():
    global _vig
    if _vig is None: y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2); v = Image.fromarray((255 * (1 - .34 * np.clip(d - .55, 0, 1) ** 1.5)).astype(np.uint8)); _vig = Image.merge('RGB', (v, v, v))
    return _vig
def grain(amount):
    if amount not in _grain:
        r = np.random.default_rng(13); out = []
        for _ in range(9): g = np.asarray(Image.fromarray(r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)).resize((W, H), Image.BICUBIC)); v = Image.fromarray(np.clip(np.round(128 + g * amount), 0, 255).astype(np.uint8)); out.append(Image.merge('RGB', (v, v, v)))
        _grain[amount] = out
    return _grain[amount]
def finish(img, fi, amount=2.2): return ImageChops.add(ImageChops.multiply(img.point(_LUT), vignette()), grain(amount)[(fi * 5) % 9], 1.0, -128)
def dim(img, a): return img if a <= .004 else img.point([int(i * (1 - a)) for i in range(256)] * 3)
def noise(w, h, cx, cy, seed):
    """soft random field 0..1, blobs of about cx x cy pixels"""
    r = np.random.default_rng(seed).random((max(2, h // cy + 2), max(2, w // cx + 2))).astype(np.float32); return np.asarray(Image.fromarray(r).resize((w, h), Image.BICUBIC)).clip(0, 1)

# ---------- the ribbon ----------
GOLD = np.float32((232, 186, 84)); _rib = {}
def ribbon(txt, size=46, pad=44, width=None, tail=True, gold=1.0, seed=0, blank=0):
    """one flat piece of cap ribbon with woven letters (RGBA). '|' in the text: a small gold star between two parts. blank: dots for a name that is still missing"""
    k = (txt, size, pad, width, tail, round(gold, 2), blank)
    if k in _rib: return _rib[k]
    S = 2; F = font(RIB, size * S); sp = size * .10; h = int(size * 1.50); parts = txt.split('|'); gap = size * 1.10; tw = sum(sum((size * .54 if c == '_' else F.getlength(c) / S) + sp for c in p.strip()) for p in parts) + gap * (len(parts) - 1); tl = int(h * .42) if tail else 0; w = width or int(tw + 2 * pad + 2 * tl)
    m = Image.new('L', (w * S, h * S), 0); d = ImageDraw.Draw(m); x = (w * S - (tw - sp * (tail or width is not None)) * S) / 2; y = h * S * .515
    for i, p in enumerate(parts):
        if i:
            cx, cy, r = x + gap * S / 2, y, size * S * .19; d.polygon([(cx + r * (1 if q % 2 == 0 else .42) * math.sin(math.pi * q / 5), cy - r * (1 if q % 2 == 0 else .42) * math.cos(math.pi * q / 5)) for q in range(10)], fill=255); x += gap * S
        for c in p.strip():
            if c == '_': d.line([(x + size * S * .04, y + size * S * .33), (x + size * S * .50, y + size * S * .33)], fill=255, width=int(size * S * .055)); x += (size * .54 + sp) * S; continue
            d.text((x, y), c, font=F, fill=255, anchor='lm'); x += F.getlength(c) + sp * S
    m = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); u = yy / (h - 1)
    ribs = .5 + .5 * np.cos(2 * np.pi * xx / 3.0); cloth = (13 + 9 * ribs + 5 * noise(w, h, 90, h, 3)) * (.80 + .5 * np.clip(np.sin(np.pi * u), 0, 1) ** .5); sel = np.exp(-((yy - 3.0) / 1.5) ** 2) + np.exp(-((yy - h + 4.0) / 1.5) ** 2); cloth = cloth + 26 * sel; rgb = np.stack([cloth * .98, cloth * .99, cloth * 1.12], 2)
    thr = .80 + .20 * np.cos(2 * np.pi * yy / 2.6) * (.6 + .4 * np.cos(2 * np.pi * xx / 5.2)); hi = np.clip(m - np.roll(m, (1, 1), (0, 1)), 0, 1); lo = np.clip(np.roll(m, (-1, -1), (0, 1)) * -1 + m, 0, 1); g = GOLD * gold * (thr * (1.10 - .34 * u))[..., None]; g = g * (1 + .55 * hi - .45 * lo)[..., None]
    sh = np.roll(m, (2, 2), (0, 1)); rgb = rgb * (1 - .55 * np.clip(sh - m, 0, 1))[..., None]; rgb = rgb * (1 - m[..., None]) + g * m[..., None]; a = np.ones((h, w), np.float32)
    if tail: c = np.abs(u - .5) * 2; a = np.clip(xx - tl * (1 - c) + .5, 0, 1) * np.clip(w - 1 - xx - tl * (1 - c) + .5, 0, 1)
    _rib[k] = np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8); return _rib[k]
def waved(r, t, amp=2.6, long=430, phase=0.0, light=.34):
    """the ribbon moves a little in the wind: each column goes up and down, the light follows the slope"""
    h, w = r.shape[:2]; p = int(math.ceil(amp)) + 2; x = np.arange(w, dtype=np.float32); q = 2 * np.pi * x / long - 1.5 * t + phase; dy = amp * (np.sin(q) + .35 * np.sin(2.3 * q + 1)); out = np.zeros((h + 2 * p, w, 4), np.float32); y = np.arange(h + 2 * p, dtype=np.float32)[:, None] - p - dy[None]; y0 = np.floor(y).astype(int); f = (y - y0)[..., None]; xi = np.arange(w)[None]
    def at(yy): ok = (yy >= 0) & (yy < h); v = r[np.clip(yy, 0, h - 1), xi].astype(np.float32); v[..., 3] *= ok; return v
    out = at(y0) * (1 - f) + at(y0 + 1) * f; l = 1 + light * np.cos(q + .6) + .20 * np.exp(-((x - (t * 190 + phase * 300) % (w + 900) + 300) / 90) ** 2); out[..., :3] = np.clip(out[..., :3] * l[None, :, None], 0, 255); return Image.fromarray(out.astype(np.uint8), 'RGBA')
def shadow_of(im, blur=9, strength=.55): a = im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point([int(i * strength) for i in range(256)]); s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(a); return s
def lay(img, im, x, y, shadow=True, off=(4, 10), blur=9, strength=.55):
    if shadow: q = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); q.paste(im, (30, 30)); s = shadow_of(q, blur, strength); img.paste(s, (int(x) - 30 + off[0], int(y) - 30 + off[1]), s)
    img.paste(im, (int(x), int(y)), im); return img
def unrolled(im, u, back=False):
    """the part of a ribbon that is already unrolled (from the left), with the roll at its end"""
    if u >= 1: return im
    w, h = im.size; e = max(8, int(w * u)); r = max(5, int(h * (.34 * (1 - u) + .10))); out = Image.new('RGBA', (w + 60, h), (0, 0, 0, 0)); out.paste(im.crop((0, 0, e, h)), (0, 0)); x = np.linspace(-1, 1, 2 * r); s = np.sqrt(np.clip(1 - x ** 2, 0, 1)) * (.55 + .45 * np.cos((x + .35) * 2.2)); b = np.zeros((h, 2 * r, 4), np.uint8); b[..., 0] = b[..., 1] = 16 + 74 * s; b[..., 2] = 20 + 80 * s; b[..., 3] = 255; b[:3, :, 3] = 0; b[-3:, :, 3] = 0; out.paste(Image.fromarray(b, 'RGBA'), (e - r, 0)); return out
def label(img, t, t0, t1, lines=(), x=62, y=946, size=43, right=False):
    """place and date of the film, woven on a ribbon that unrolls at the lower left (or right) edge"""
    r = ribbon(' | '.join(q for q in lines if q), size); im = waved(r, t, 2.2, 520, t0); u = ease_out((t - t0 - .10) / .55) * (1 - ease((t - t1 + .22) / .22) if t1 - t0 > 1.4 else 1)
    if u <= .01: return img
    x = W - x - im.width if right else x; return lay(img, unrolled(im, u), x, y - im.height / 2)

# ---------- walls of names ----------
def silk(w, h, seed=0): n = noise(w, h, 420, 200, seed); a = 8 + 10 * n; return np.stack([a * .7, a * .85, a * 1.35], 2)
def persp(q, w=W, h=H):
    """numbers for Image.transform: q = the four corners (tl, tr, br, bl) in the source for the four corners of the picture"""
    d = ((0, 0), (w, 0), (w, h), (0, h)); A = []; [A.extend(([x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y])) for (x, y), (u, v) in zip(d, q)]; return np.linalg.solve(np.float64(A), np.float64([c for p in q for c in p]))
def names(img, t, t0, t1, rows=(), star=None, stars=(), foot=None, seed=1, speed=46, size=84):
    """rows of cap ribbons with ship names that pass; star or stars: (time, name) comes to rest in the middle and shines; foot: a small line of gold at the bottom"""
    stars = [star] if star else list(stars)
    n = len(rows); pw, ph = 2500, 1406; g = Image.new('RGB', (pw, ph), (7, 9, 16)); hh = int(size * 1.5); step = ph / n; rng = np.random.default_rng(seed); s = 0.0 if not stars else ease((t - stars[0][0] + .15) / .45)
    for i, row in enumerate(rows):
        row = [r if r.startswith('U.S.') else 'U.S.S. ' + r for r in row]; r = ribbon(' | '.join(row) + ' |', size, pad=0, tail=False, gold=1.0 if not stars else round(lerp(.80, .42, s), 1), width=None); w = r.shape[1]; k = -1 if i % 2 else 1; v = speed * (1 + .35 * rng.random()); off = (k * v * (t - t0) + rng.random() * w) % w; q = np.concatenate([r] * (int(math.ceil(pw / w)) + 1), 1); a = int(off); im = waved(q[:, a:a + pw], t, 3.4, 610, i * 1.7, .42); g.paste(im, (0, int(step * (i + .5) - im.height / 2)), im)
    a = 60 * math.sin(.35 * (t - t0)); img = g.transform((W, H), Image.PERSPECTIVE, persp(((230 + a, 60), (pw - 330 + a, 170), (pw - 60 + a, ph - 40), (90 + a, ph - 150))), Image.BICUBIC)
    if s > 0:
        img = dim(img, .30 * s); q = 150 if len(stars) == 1 else 128
        for i, (a, name) in enumerate(stars):
            u = ease_out((t - a) / .55)
            if u > .01: r = ribbon('U.S.S. ' + name, q, pad=int(q * .47), gold=1.12); im = waved(r, t, 4.2, 780, .4 + i, .30); lay(img, unrolled(im, u), (W - im.width) / 2, H / 2 + (i - (len(stars) - 1) / 2) * q * 1.92 - im.height / 2, off=(8, 22), blur=16, strength=.8)
    if foot: r = ribbon(foot, 40, gold=.95); im = waved(r, t, 2, 480, 0); u = ease_out((t - t0 - .15) / .5); lay(img, unrolled(im, u), (W - im.width) / 2, H - 118)
    return img
def wall(t, t0, t1, lists, foot=None, speed=9, room=100, top=232, low=1130):
    """a wall of cap ribbons that hardly moves: every name of every row stands completely in the picture (around them, the same names go on)"""
    n = len(lists); pw, ph = 2500, 1406; g = Image.new('RGB', (pw, ph), (7, 9, 16)); step = (low - top) / (n - 1); full = [[q if q.startswith('U.S.') else 'U.S.S. ' + q for q in row] for row in lists]; yy = lambda i: top + i * step
    if ('wall', n) not in _im: s = 90; _im['wall', n] = min(int(step / 1.56), *(int(s * (1960 + 410 * yy(i) / ph - 2 * room) / ribbon(' | '.join(q), s, pad=0, tail=False).shape[1]) for i, q in enumerate(full)))
    size = _im['wall', n]; u = t - (t0 + t1) / 2
    for i in range(-3, n + 4):
        r = ribbon(' | '.join(full[i % n]) + ' |', size, pad=0, tail=False); w = r.shape[1]; x0 = 1200 + 65 * yy(i) / ph - w / 2 + (1 if i % 2 else -1) * speed * u; k = int(math.ceil(x0 / w)); q = np.concatenate([r] * (k + 2 + int(math.ceil((pw - x0) / w))), 1); a = int(round(k * w - x0)); im = waved(q[:, a:a + pw], t, 2.6, 610, i * 1.7, .42); g.paste(im, (0, int(yy(i) - im.height / 2)), im)
    a = 30 * math.sin(.5 * u); img = g.transform((W, H), Image.PERSPECTIVE, persp(((230 + a, 60), (pw - 330 + a, 170), (pw - 60 + a, ph - 40), (90 + a, ph - 150))), Image.BICUBIC)
    if foot: r = ribbon(foot, 40, gold=.95); im = waved(r, t, 2, 480, 0); v = ease_out((t - t0 - .15) / .5); lay(img, unrolled(im, v), (W - im.width) / 2, H - 92)
    return img
def blank(img, t, t0, t1, lines=(), sizes=(150, 72), y=.46, t_line=()):
    """big ribbons in the middle of the picture, one below the other; each unrolls at its time. '_' is a place that is still empty"""
    tot = sum(s * 1.5 + 34 for s in sizes) - 34; yy = H * y - tot / 2
    for i, (txt, s) in enumerate(zip(lines, sizes)):
        r = ribbon(txt, s, pad=int(s * .8)); im = waved(r, t, 2 + s * .015, 700 + 60 * i, i * 1.3, .30); u = ease_out((t - (t_line[i] if i < len(t_line) else t0)) / .6)
        if u > .01: lay(img, unrolled(im, u), (W - im.width) / 2, yy + s * .75 - im.height / 2, off=(7, 18), blur=14, strength=.75)
        yy += s * 1.5 + 34
    return img

# ---------- the berth board ----------
PXU = 1200; ROWS = [.555 - .208 * k for k in range(7)]; LET = [-.86, -.66, -.46, -.26]; DIG = [.80, 1.08]; HOOKZ = .068; _im = {}
def prop(name):
    if name not in _im: _im[name] = Image.open(os.path.join(PROPS, name + '.png')); _im[name].load()
    return _im[name]
def enamel(ch):
    """one plate with its letter, 500 x 500 (the plate is 0.2 units high in that picture), its shadow, and a few chips where it was hung up a thousand times"""
    k = ('plate', ch)
    if k in _im: return _im[k]
    p = np.asarray(prop('plate').convert('RGBA'), np.float32); a = p[..., 3]; c = np.clip(p[..., :3] * np.float32((1.42, 1.44, 1.46)), 0, 246); m = Image.new('L', (1000, 1000), 0); ImageDraw.Draw(m).text((500, 570), ch, font=font(PLATE, 780), fill=255, anchor='mm'); m = np.asarray(m, np.float32) / 255; sd = sum(map(ord, ch)) * 7 + 1; n = noise(1000, 1000, 46, 46, sd) * .6 + noise(1000, 1000, 14, 14, sd + 1) * .4; far = np.asarray(Image.fromarray((a > 128).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(30)), np.float32) / 255
    c = c * (1 - m[..., None] * .93) + np.float32((16, 19, 26)) * m[..., None] * .93; r = np.clip((n - .60 - .34 * np.clip((far - .55) / .40, 0, 1)) / .03, 0, 1)[..., None]; c = c * (1 - r) + np.float32((62, 34, 22)) * r; im = Image.fromarray(np.dstack([c, a]).astype(np.uint8), 'RGBA').resize((500, 500), Image.LANCZOS); _im[k] = (im, shadow_of(im, 12, .62)); return _im[k]
_paint = {}
def painted(size, items, seed=4):
    """white sign paint on wood: items = (x, y, text, font size, anchor, strength). A mask that has worn thin here and there"""
    k = (size, tuple(items))
    if k not in _paint:
        m = Image.new('L', size, 0); d = ImageDraw.Draw(m)
        for x, y, txt, s, an, st in items: d.text((x, y), txt, font=font(SIGN, s), fill=int(255 * st), anchor=an)
        w, h = size; n = noise(w, h, 70, 5, seed) * .55 + noise(w, h, 9, 7, seed + 1) * .45; _paint[k] = Image.fromarray((np.asarray(m, np.float32) * np.clip(1.18 - 1.5 * np.clip(n - .55, 0, 1), .25, .95)).astype(np.uint8))
        if len(_paint) > 8: _paint.pop(next(iter(_paint)))
    return _paint[k]
def fall(t, on, off=None):
    """how a plate moves around the moment `on` when it reaches its hook: (is it there, how far above, angle in degrees)"""
    u = t - on
    if off is not None and t >= off: v = (t - off) / .16; return (v < 1, .42 * v * v, 0.0)
    if u < -.17: return (False, 0, 0)
    if u < 0: return (True, .40 * (1 - (1 + u / .17) ** 2), 0.0)
    return (True, .020 * abs(math.sin(u * 21)) * math.exp(-u / .10), 11 * math.exp(-u / .50) * math.sin(2 * math.pi * 2.15 * u))
def hang(img, ch, x, y, px, st, tw=0.0, hook=True):
    """a plate on the hook at picture place x, y; px: pixels per board unit"""
    ok, dz, ang = st
    if not ok: return
    im, sh = enamel(ch); s = max(8, int(.2 * px)); q = 500 / .2; piv = (250, 250 - HOOKZ * q)          # it swings around its hole
    for src, ox, oy in ((sh, .010 * px, .018 * px), (im, 0, 0)):
        r = src.rotate(ang + tw, Image.BICUBIC, center=piv) if abs(ang + tw) > .02 else src; r = r.resize((s, s), Image.LANCZOS if s < 420 else Image.BICUBIC); img.paste(r, (int(round(x - s / 2 + ox)), int(round(y + HOOKZ * px - s / 2 + oy - dz * px))), r)
    if hook: h = prop('hook'); k = max(6, int(.1 * px)); h = h.resize((k, k), Image.LANCZOS); img.paste(h, (int(round(x - k / 2)), int(round(y - k / 2))), h)
TYPES = ('OILER', 'ATTACK TRANSPORT', 'LANDING SHIP, TANK', 'AMMUNITION SHIP', 'MINESWEEPER', 'BARRACKS SHIP', '')
def view_of(img, box): return img.resize((W, H), Image.BICUBIC, box=box) if (box[2] - box[0]) < W * 1.25 else img.crop([int(q) for q in box]).resize((W, H), Image.BICUBIC, reducing_gap=2.0)
def board(t, cam, rows, light=1.0):
    """cam: list of (time, middle x, middle z, width) in board units; rows: {line 0..6: dict(kind=time the type is painted, let=[(text, time)], num=[(text such as 3.4, time, time it goes)])}"""
    x, z, w = track(cam, t); w = min(w, 3.2); x = clamp(x, -1.6 + w / 2, 1.6 - w / 2); hh = w * 9 / 16; z = clamp(z, -.9 + hh / 2, .9 - hh / 2); px = W / w; X = lambda q: (q - x + w / 2) * px; Z = lambda q: (z + hh / 2 - q) * px; it = [(int((-1.28 + 1.6) * PXU), int((.9 - .7600) * PXU), 'BERTH', 92, 'mm', .9), (int((-.56 + 1.6) * PXU), int((.9 - .7600) * PXU), 'SHIP', 92, 'mm', .9), (int((.94 + 1.6) * PXU), int((.9 - .7600) * PXU), 'MARK', 92, 'mm', .9)]
    it += [(int((-1.28 + 1.6) * PXU), int((.9 - q + .004) * PXU), str(7 - k), 218, 'mm', 1.0) for k, q in enumerate(ROWS)] + [(int((.94 + 1.6) * PXU), int((.9 - q + .058) * PXU), '.', 230, 'mb', 1.0) for q in ROWS] + [(int((-.12 + 1.6) * PXU), int((.9 - ROWS[k] + .004) * PXU), TYPES[k], 74, 'lm', .78) for k, r in rows.items() if TYPES[k] and r.get('kind') is not None and t >= r['kind']]
    b = prop('board').convert('RGB'); m = painted(b.size, tuple(it)); box = ((x - w / 2 + 1.6) * PXU, (.9 - z - hh / 2) * PXU, (x + w / 2 + 1.6) * PXU, (.9 - z + hh / 2) * PXU); img = view_of(b, box).point([min(255, int(i * 1.18 * light)) for i in range(256)] * 3); img.paste(Image.new('RGB', (W, H), tuple(int(c * light) for c in (226, 221, 204))), (0, 0), view_of(m, box))
    for k, r in sorted(rows.items()):
        zz = ROWS[k] + HOOKZ
        for txt, on in r.get('let', ()):
            for i, ch in enumerate(txt): hang(img, ch, X(LET[i]), Z(zz), px, fall(t, on[i] if isinstance(on, (list, tuple)) else on + .09 * i), 1.1 * math.sin(k * 5 + i * 2.3))
        for txt, on, off in r.get('num', ()):
            for i, ch in enumerate((txt[0], txt[2])): hang(img, ch, X(DIG[i]), Z(zz), px, fall(t, on[i], None if off is None else off + .05 * i), 1.3 * math.sin(k * 3 + i * 1.9 + 1))
    return img
GX = (-.60, -.20, .20, .60)
def goal(t, cam, on, txt='1000', head='SUBSCRIBERS', foot='BY JANUARY 31'):
    """a second, smaller board with four hooks, two units wide: 1 0 0 0, or another number (a space leaves a hook empty)"""
    x, z, w = track(cam, t); w = min(w, 2.0); hh = w * 9 / 16; px = W / w; b = prop('goal').convert('RGB'); K = b.width / 2; it = [(int(K), int(K * (.5625 - .425)), head, int(K * .115), 'mm', 1.0), (int(K), int(K * (.5625 + .430)), foot, int(K * .092), 'mm', .92)]; box = ((x - w / 2 + 1) * K, (.5625 - z - hh / 2) * K, (x + w / 2 + 1) * K, (.5625 - z + hh / 2) * K); box = (max(0, box[0]), max(0, box[1]), min(b.width, box[2]), min(b.height, box[3])); img = view_of(b, box).point([min(255, int(i * 1.2)) for i in range(256)] * 3); img.paste(Image.new('RGB', (W, H), (226, 221, 204)), (0, 0), view_of(painted(b.size, tuple(it), 9), box))
    for i, ch in enumerate(txt):
        if ch != ' ': hang(img, ch, (GX[i] - x + w / 2) * px, (z + hh / 2 - .130) * px, px * 2.1, fall(t, on[i]), 1.2 * math.sin(i * 2.7 + 1))
    return img

# ---------- the roll gauge ----------
def gauge(img, t, t0, t1, ang=(), x=1560, y=770, size=470):
    """ang: list of (time, degrees). The housing is screwed to the ship and leans with her, the pendulum hangs down"""
    a = lean(ang, t); k = ease_out((t - t0) / .35); g = prop('gauge').convert('RGBA').copy(); s = Image.open(os.path.join(ART, 'scale.png')).convert('RGBA') if 'scale' not in _im else _im['scale']; _im['scale'] = s; g.alpha_composite(s); g = g.rotate(-a, Image.BICUBIC); n = prop('needle').convert('RGBA').rotate(2.2 * math.sin(3.1 * t) * min(1, abs(a) / 12), Image.BICUBIC); sh = Image.new('RGBA', n.size, (0, 0, 0, 0)); sh.putalpha(n.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point([int(i * .5) for i in range(256)])); g.alpha_composite(sh, (12, 22)); g.alpha_composite(n); g = g.resize((size, size), Image.LANCZOS); return lay(img, g, x - size / 2, y - size / 2 + (1 - k) * 500, off=(10, 20), blur=18, strength=.7)
def lean(keys, t):
    """the roll of the ship in degrees: between the listed times she swings like a pendulum"""
    k = [q for q in keys if q[0] <= t] or [keys[0]]; n = [q for q in keys if q[0] > t]
    if not n: return k[-1][1]
    a, b = k[-1], n[0]
    if a is b: return a[1]
    u = (t - a[0]) / (b[0] - a[0]); return lerp(a[1], b[1], .5 - .5 * math.cos(math.pi * u))
def tilted(img, a, z=1.0, x=.5, y=.5):
    """the 4:3 picture turned by a degrees, as large as it must be to fill 16:9"""
    iw, ih = img.size; r = math.radians(a); c, s = abs(math.cos(r)), abs(math.sin(r)); w = min(iw / (c + s * 9 / 16), ih / (s + c * 9 / 16)) / z; k = w / W; bw, bh = w * (c + s * 9 / 16), w * (s + c * 9 / 16); cx, cy = bw / 2 + (iw - bw) * clamp(x), bh / 2 + (ih - bh) * clamp(y); C, S = math.cos(r) * k, math.sin(r) * k
    return img.transform((W, H), Image.AFFINE, (C, S, cx - C * W / 2 - S * H / 2, -S, C, cy + S * W / 2 - C * H / 2), Image.BICUBIC)
def spot(img, t, t0, t1, path=(), soft=26, dark=.80):
    """a searchlight: everything outside the circle goes dark. path: list of (time, x, y, radius)"""
    x, y, r = track(path, t); x += 5 * math.sin(2.3 * t); y += 4 * math.sin(1.7 * t + 1); u = ease_out((t - t0) / .25); yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); d = np.sqrt((xx * 4 - x) ** 2 + (yy * 4 - y) ** 2); m = np.clip((r + soft - d) / (2 * soft), 0, 1); f = 1 - dark * u * (1 - m); f = f + .10 * u * m * np.clip(1 - d / r, 0, 1); v = Image.fromarray(np.clip(f * 200, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC); return ImageChops.multiply(img, Image.merge('RGB', (v, v, v))).point([min(255, int(i * 255 / 200)) for i in range(256)] * 3)

# ---------- razor blade, real photos, end card ----------
def blade(t, t0, t1):
    """the blade lies still, a lamp passes over it: ten pictures with the lamp at ten places, neighbours blended"""
    u = clamp((t - t0) / max(.1, t1 - t0)) * 7.4 + .8; a = int(u); f = u - a; g = lambda k: prop(f'blade_{min(9, max(0, k))}').convert('RGB'); img = Image.blend(g(a), g(a + 1), f); k = 1 / (1.02 + .05 * (t - t0)); return img.resize((W, H), Image.BICUBIC, box=(W * (1 - k) * .5, H * (1 - k) * .5, W * (1 - (1 - k) * .5), H * (1 - (1 - k) * .5)))
PHOTOS = os.environ.get('PHOTO_DIR', os.path.join(HERE, '..', 'media', 'photos')); _ph = {}
def photo(t, name, cam):
    """a camera over a real photograph. cam: (time, middle x, middle y, width, turn in degrees), all in dots of the photograph"""
    x, y, w, a = track(cam, t); k = 1
    while w / W / k > 1.45: k *= 2
    if (name, k) not in _ph: im = Image.open(os.path.join(PHOTOS, name + '.jpg')).convert('RGB'); _ph[(name, k)] = im.reduce(k) if k > 1 else im
    im = _ph[(name, k)]; s = w / W / k; c, q = math.cos(math.radians(a)) * s, math.sin(math.radians(a)) * s; x, y = x / k, y / k; return im.transform((W, H), Image.AFFINE, (c, -q, x - c * W / 2 + q * H / 2, q, c, y - q * W / 2 - c * H / 2), Image.BICUBIC)
def end_card(back, t, t0, on=()):
    """the last seconds: the pier with all its lamps, a painted board where YouTube puts the next video, the gauge around the subscribe button. Nothing that moves lies under YouTube's boxes"""
    x0, y0, x1, y1 = 905, 118, 1799, 621; k = ('endboard',)
    if k not in _im:
        w, h = x1 - x0 + 96, y1 - y0 + 252; b = prop('goal').convert('RGB'); b = b.crop((200, 700, 200 + int(h * 1.6 * w / h), 700 + int(h * 1.0))).resize((w, h), Image.LANCZOS).point([min(255, int(i * 1.25)) for i in range(256)] * 3); d = ImageDraw.Draw(b); d.rectangle([0, 0, w - 1, h - 1], outline=(70, 40, 24), width=16); d.rectangle([16, 16, w - 17, h - 17], outline=(24, 14, 9), width=3); m = painted((w, h), ((w // 2, y1 - y0 + 112, '7 WORST PLACES', 78, 'mm', 1.0), (w // 2, y1 - y0 + 190, 'THE NAVY SENT YOU', 44, 'mm', .92)), 12); b.paste(Image.new('RGB', (w, h), (226, 221, 204)), (0, 0), m); d.rectangle([48, 48, 48 + x1 - x0, 48 + y1 - y0], fill=(9, 12, 18)); d.rectangle([44, 44, 52 + x1 - x0, 52 + y1 - y0], outline=(226, 221, 204), width=4); _im[k] = b.convert('RGBA')
    img = dim(back, .30); u = ease_out((t - t0) / .6); lay(img, _im[k], x0 - 48, y0 - 48 - (1 - u) * 760, off=(12, 26), blur=20, strength=.75); g = _im.get('endgauge')
    if g is None: g = prop('gauge').convert('RGBA').copy(); g.alpha_composite(Image.open(os.path.join(ART, 'scale.png')).convert('RGBA')); g.alpha_composite(prop('needle').convert('RGBA')); _im['endgauge'] = g = g.resize((560, 560), Image.LANCZOS)
    v = ease_out((t - t0 - .25) / .6); lay(img, g, 481 - 280, 702 - 280 + (1 - v) * 700, off=(10, 22), blur=18, strength=.7)
    for txt, a, s, x, y in (('SUBSCRIBE', .9, 84, 481, 1006 - 30), ('AND HEAR HER NAME', 1.5, 52, 1352, 1000 - 24)):
        z = ease_out((t - t0 - a) / .55)
        if z > .01: r = ribbon(txt, s); im = waved(r, t, 2.4, 620, a, .30); lay(img, unrolled(im, z), x - im.width / 2, y - im.height / 2, off=(6, 14), blur=12, strength=.7)
    return img
