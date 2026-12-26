# Video 10 look (from video 9's look9.py): fonts, colours, easing, film finish (contrast, vignette, light grain) and the text styles
# used on film: typed captions, big words, "BARBER -> CORPSMAN", stacked lines, the small film label and dark bands under text.
# Every number of the ranking has its own colour (RANK), from ice blue at number seven to red at number one.
# Drawing is Pillow + numpy at 1920x1080. Every text function has absolute times and changes only the area it needs.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H = 1920, 1080
FD = '/usr/share/fonts/opentype/inter/'
BLACK, XBOLD = FD + 'InterDisplay-Black.otf', FD + 'InterDisplay-ExtraBold.otf'
TYPE = '/usr/share/fonts/X11/Type1/c0583bt_.pfb'      # Courier 10 Pitch Bold (typewriter)
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
WHITE, CREAM, GOLD, RED, SILVER, INKC = (245, 242, 236), (236, 230, 214), (255, 206, 38), (206, 40, 34), (224, 228, 232), (24, 24, 26)
RANK = {7: (150, 208, 238), 6: (182, 218, 214), 5: (228, 218, 160), 4: (255, 206, 38), 3: (255, 160, 44), 2: (244, 108, 44), 1: (226, 48, 40)}
_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def back_out(u, s=1.5): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1
def lerp(a, b, u): return a + (b - a) * u
def fade(t, t0, t1, a=0.25, b=0.25):
    """0..1 envelope: in over a seconds from t0, out over the last b seconds before t1"""
    return min(ease_out((t - t0) / a) if a else float(t >= t0), clamp((t1 - t) / b) if b else float(t < t1))

# ---------- global finish ----------
_LUT = [int(clamp((i - 128) * 1.04 + 128, 0, 255)) for i in range(256)] * 3
_vig = None; _grain = {}
def vignette():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        v = Image.fromarray((255 * (1 - 0.40 * np.clip(d - 0.5, 0, 1) ** 1.6)).astype(np.uint8)); _vig = Image.merge('RGB', (v, v, v))
    return _vig
def grain(amount):
    if amount not in _grain:
        rng = np.random.default_rng(7); out = []
        for _ in range(10):
            g = np.asarray(Image.fromarray(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)).resize((W, H), Image.BILINEAR))
            v = Image.fromarray(np.clip(np.round(128 + g * amount), 0, 255).astype(np.uint8)); out.append(Image.merge('RGB', (v, v, v)))
        _grain[amount] = out
    return _grain[amount]
def finish(img, fi, amount=2.4):
    img = ImageChops.multiply(img.point(_LUT), vignette())
    return ImageChops.add(img, grain(amount)[(fi * 7) % 10], 1.0, -128)

# ---------- drawing helpers ----------
def layer(img, box, fn):
    """draws fn(draw, ox, oy) on a transparent layer the size of box and blends only that area"""
    x0, y0, x1, y1 = max(0, int(box[0])), max(0, int(box[1])), min(img.width, int(math.ceil(box[2]))), min(img.height, int(math.ceil(box[3])))
    if x1 <= x0 or y1 <= y0: return img
    lay = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0)); fn(ImageDraw.Draw(lay), -x0, -y0)
    img.paste(lay, (x0, y0), lay); return img

def dim(img, a):
    """darkens the whole picture by a (0..1)"""
    if a <= 0.004: return img
    return img.point([int(i * (1 - a)) for i in range(256)] * 3)

_bands = {}
def band(img, u, h=430, amax=175, side='bottom'):
    q = int(round(clamp(u) * 24))
    if q == 0: return img
    k = (q, h, amax, side)
    if k not in _bands:
        if side == 'bottom': a = np.repeat((np.linspace(0, 1, h)[:, None] ** 1.25), W, 1)
        else: a = np.repeat((np.linspace(1, 0, h)[None, :] ** 1.1), H, 0)
        _bands[k] = Image.fromarray((a * amax * q / 24).astype(np.uint8))
    img.paste((0, 0, 0), (0, H - h) if side == 'bottom' else (0, 0), _bands[k]); return img

def fit(txt, path, size, maxw):
    f = font(path, size)
    while size > 20 and f.getlength(txt) > maxw: size -= 2; f = font(path, size)
    return f

def words(d, x, y, txt, f, fill, a=255, off=4, anchor='la'):
    d.text((x + off, y + off), txt, font=f, fill=(0, 0, 0, int(a * 0.6)), anchor=anchor); d.text((x, y), txt, font=f, fill=fill + (int(a),), anchor=anchor)

# ---------- typed caption ----------
def typed(img, t, t0, t1, lines, x=110, y=870, size=44, cps=24, fill=CREAM, cursor=True):
    n = int(max(0.0, t - t0) * cps)
    if n <= 0 or t >= t1: return img
    a = clamp((t1 - t) / 0.2); f = font(TYPE, size); lh = int(size * 1.32); tw = max(f.getlength(l) for l in lines)
    def fn(d, ox, oy):
        d.rectangle([x - 24 + ox, y - 18 + oy, x + tw + 36 + ox, y + lh * len(lines) + 4 + oy], fill=(8, 12, 14, int(182 * a)))
        d.rectangle([x - 24 + ox, y - 18 + oy, x - 16 + ox, y + lh * len(lines) + 4 + oy], fill=RED + (int(240 * a),))
        left = n
        for i, ln in enumerate(lines):
            if left <= 0: break
            s = ln[:left]; d.text((x + ox, y + i * lh + oy), s, font=f, fill=fill + (int(255 * a),)); last = (i, s); left -= len(ln)
        if cursor and int(t * 2.2) % 2 == 0:
            i, s = last; cx = x + f.getlength(s)
            d.rectangle([cx + 5 + ox, y + i * lh + 4 + oy, cx + 5 + size * 0.5 + ox, y + i * lh + size * 0.92 + oy], fill=fill + (int(255 * a),))
    return layer(img, (x - 26, y - 20, x + tw + 60, y + lh * len(lines) + 8), fn)

# ---------- small label that says where and when the film was shot ----------
def tag(img, t, t0, text, rank=0, typing=False, half=0):
    f = font(MONO, 27); n = int(max(0, t - t0) * 40) if typing else len(text); s = text[:n]
    if not s: return img
    w = f.getlength(s); x, y = 60 + 900 * half, 1004; col = RANK.get(rank, (170, 176, 182))
    def fn(d, ox, oy):
        d.rectangle([x + ox, y + oy, x + 38 + w + ox, y + 40 + oy], fill=(6, 8, 10, 165)); d.rectangle([x + ox, y + oy, x + 10 + ox, y + 40 + oy], fill=col + (255,))
        d.text((x + 24 + ox, y + 20 + oy), s, font=f, fill=(238, 236, 228, 255), anchor='lm')
    return layer(img, (x, y, x + w + 40, y + 42), fn)

# ---------- big words, sliding in with a red bar ----------
def big(img, t, t0, t1, l1, l2=None, t2=None, y=700, size=130, col=WHITE, col2=GOLD, x=110, maxw=1600, size2=None, panel=False):
    u = ease_out((t - t0) / 0.35); out = clamp((t1 - t) / 0.2)
    if t < t0 or out <= 0: return img
    img = img if panel else band(img, u * out); f1 = fit(l1, BLACK, size, maxw); f2 = fit(l2, XBOLD, size2 or int(size * 0.52), maxw) if l2 else None
    a = 255 * u * out; x0 = x - (1 - u) * 220; w1 = f1.getlength(l1); u2 = ease_out((t - (t2 if t2 is not None else t0 + 0.15)) / 0.3) if l2 else 0
    h1 = int(f1.size * 1.1)
    pw = max(w1, f2.getlength(l2) if f2 else 0); ph = y + h1 + (f2.size * 1.35 if f2 else 0) + 14
    def fn(d, ox, oy):
        if panel: d.rectangle([x0 - 44 + ox, y - 24 + oy, x0 + pw + 44 + ox, ph + oy], fill=(8, 10, 12, int(a * 0.93)))
        d.rectangle([x0 - (44 if panel else 0) + ox, y - 24 + oy, x0 + ((pw + 44) if panel else w1 * u) + ox, y - 11 + oy], fill=RED + (int(a),)); words(d, x0 + ox, y + oy, l1, f1, col, a, 5)
        if u2 > 0: words(d, x0 + ox - (1 - u2) * 60, y + h1 + oy, l2, f2, col2, a * u2, 4)
    return layer(img, (0, y - 30, W, y + h1 + (f2.size * 1.35 if f2 else 0) + 20), fn)

# ---------- "BARBER" crossed out, arrow, "CORPSMAN" ----------
def change(img, t, t0, t1, l1, tb, l2, sub=None, y=735, size=120, x=110, panel=False):
    u = ease_out((t - t0) / 0.35); out = clamp((t1 - t) / 0.2)
    if t < t0 or out <= 0: return img
    img = img if panel else band(img, u * out, 470); f = font(BLACK, size); fs = font(MONO, 38); w1, w2 = f.getlength(l1), f.getlength(l2); v = ease_out((t - tb) / 0.3) if t >= tb else 0.0
    s = clamp((t - tb) / 0.22) if t >= tb else 0.0; a = 255 * u * out; x0 = x - (1 - u) * 220; xa = x + w1 + 36; x2 = xa + 170
    def fn(d, ox, oy):
        if panel: d.rectangle([x0 - 44 + ox, y - 76 + oy, x0 + max(w1, fs.getlength(sub or '')) + (206 + w2 - max(0, fs.getlength(sub or '') - w1)) * v + 44 + ox, y + size * 1.32 + oy], fill=(8, 10, 12, int(a * 0.88)))
        if sub: d.rectangle([x0 + ox, y - 72 + oy, x0 + fs.getlength(sub) + 40 + ox, y - 18 + oy], fill=(8, 10, 12, int(a * 0.8))); d.rectangle([x0 + ox, y - 72 + oy, x0 + 9 + ox, y - 18 + oy], fill=RED + (int(a),)); d.text((x0 + ox + 24, y - 45 + oy), sub, font=fs, fill=GOLD + (int(a),), anchor='lm')
        words(d, x0 + ox, y + oy, l1, f, SILVER, a * (1 - 0.45 * v), 5)
        if s > 0: ym = y + size * 0.62; d.line([(x0 - 14 + ox, ym + 16 + oy), (x0 - 14 + (w1 + 28) * s + ox, ym + 16 - 32 * s + oy)], fill=RED + (int(a),), width=15)
        if v > 0:
            ym = y + size * 0.62; e = xa + 110 * v
            d.line([(xa + ox, ym + oy), (e + ox, ym + oy)], fill=WHITE + (int(a * v),), width=13); d.polygon([(e + 28 + ox, ym + oy), (e - 8 + ox, ym - 30 + oy), (e - 8 + ox, ym + 30 + oy)], fill=WHITE + (int(a * v),))
            words(d, x2 + (1 - v) * 90 + ox, y + oy, l2, f, GOLD, a * v, 5)
    return layer(img, (0, y - 76, W, y + size * 1.35), fn)

# ---------- lines that appear one under another, each on its own word ----------
def stack(img, t, t0, t1, items, x=110, y=330, size=84, gap=1.22, left=True):
    """items: (text, time, colour, mark) with mark None, 'x' (red cross) or '+'"""
    out = clamp((t1 - t) / 0.2)
    if t < items[0][1] or out <= 0: return img
    if left: img = band(img, ease_out((t - items[0][1]) / 0.35) * out, 1350, 205, 'left')
    f = font(BLACK, size); lh = int(size * gap)
    def fn(d, ox, oy):
        for i, (txt, tt, col, mark) in enumerate(items):
            if t < tt: continue
            v = ease_out((t - tt) / 0.28); a = 255 * v * out; yy = y + i * lh + oy; xx = x + ox - (1 - v) * 120; dx = 0
            if mark:
                dx = size * 1.05; c = (xx + size * 0.38, yy + size * 0.62); r = size * 0.30
                if mark == 'x':
                    for s in (1, -1): d.line([(c[0] - r, c[1] - r * s), (c[0] + r, c[1] + r * s)], fill=RED + (int(a),), width=int(size * 0.17))
                else:
                    d.line([(c[0] - r, c[1]), (c[0] + r, c[1])], fill=GOLD + (int(a),), width=int(size * 0.17)); d.line([(c[0], c[1] - r), (c[0], c[1] + r)], fill=GOLD + (int(a),), width=int(size * 0.17))
            words(d, xx + dx, yy, txt, f, col, a, 4)
    return layer(img, (0, y - 10, W, y + lh * len(items) + 30), fn)

# ---------- desk and paper ----------
_desk = {}
def desk(w=W, h=H):
    if (w, h) not in _desk:
        rng = np.random.default_rng(11)
        n = np.asarray(Image.fromarray((rng.random((h // 6, w // 6)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        st = np.asarray(Image.fromarray((rng.random((h // 40, w // 4)) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR), np.float32) / 255
        base = np.array([27, 30, 33], np.float32) + (n[..., None] - 0.5) * 9 + (st[..., None] - 0.5) * 9
        y, x = np.mgrid[0:h, 0:w].astype(np.float32); lamp = np.exp(-(((x - w * 0.46) / (w * 0.55)) ** 2 + ((y - h * 0.42) / (h * 0.6)) ** 2))[..., None]
        _desk[(w, h)] = Image.fromarray(np.clip(base * (0.55 + 0.75 * lamp) + lamp * 10, 0, 255).astype(np.uint8))
    return _desk[(w, h)].copy()

_paper = {}
def paper(w, h, seed=21):
    if (w, h, seed) not in _paper:
        rng = np.random.default_rng(seed)
        n = np.asarray(Image.fromarray((rng.random((h // 4, w // 4)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        a = np.array([226, 216, 190], np.float32) + (n[..., None] - 0.5) * 14; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        e = 1 - 0.14 * np.clip(np.maximum(abs(x - w / 2) / (w / 2), abs(y - h / 2) / (h / 2)) - 0.7, 0, 1) / 0.3
        _paper[(w, h, seed)] = Image.fromarray(np.clip(a * e[..., None], 0, 255).astype(np.uint8))
    return _paper[(w, h, seed)].copy()
