# Video 12 look, the part that lies on the film: printed strips of guest-check paper with place and date, and torn slips with blue pen
# handwriting. Everything else happens on the diner counter (counter12.py). None of the earlier videos used this paper, this pen or these fonts.
# The small maths helpers and the film finish are the ones of the earlier videos.
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W, H = 1920, 1080; FT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'); PEN, PRINT, HEAD = (os.path.join(FT, f) for f in ('Pen.ttf', 'Print.ttf', 'Head.ttf'))
BLUE, RED, GREEN, PAPER = (22, 44, 138), (190, 26, 30), (52, 98, 74), (206, 225, 199)
_fc = {}
def font(path, size):
    k = (path, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(path, int(size))
    return _fc[k]
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def lerp(a, b, u): return a + (b - a) * u

# ---------- finish: a little contrast, darker corners, light grain ----------
_LUT = [int(clamp((i - 128) * 1.05 + 128, 0, 255)) for i in range(256)] * 3; _vig = None; _grain = {}
def vignette():
    global _vig
    if _vig is None: y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2); v = Image.fromarray((255 * (1 - .34 * np.clip(d - .55, 0, 1) ** 1.5)).astype(np.uint8)); _vig = Image.merge('RGB', (v, v, v))
    return _vig
def grain(amount):
    if amount not in _grain:
        r = np.random.default_rng(11); out = []
        for _ in range(9): g = np.asarray(Image.fromarray(r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)).resize((W, H), Image.BICUBIC)); v = Image.fromarray(np.clip(np.round(128 + g * amount), 0, 255).astype(np.uint8)); out.append(Image.merge('RGB', (v, v, v)))
        _grain[amount] = out
    return _grain[amount]
def finish(img, fi, amount=2.2): return ImageChops.add(ImageChops.multiply(img.point(_LUT), vignette()), grain(amount)[(fi * 5) % 9], 1.0, -128)
def dim(img, a): return img if a <= .004 else img.point([int(i * (1 - a)) for i in range(256)] * 3)
def noise(w, h, cell, seed):
    """soft random field 0..1, blobs of about `cell` pixels"""
    r = np.random.default_rng(seed).random((max(2, h // cell + 2), max(2, w // cell + 2))).astype(np.float32); return np.asarray(Image.fromarray(r).resize((w, h), Image.BICUBIC)).clip(0, 1)

# ---------- the pen ----------
_ink = {}
def ink_mask(txt, size, bold=0, face=PEN):
    """the written words as a mask, with a pen that presses a little harder here and there"""
    k = (txt, size, bold, face)
    if k not in _ink:
        f = font(face, size); b = f.getbbox(txt, stroke_width=bold); m = Image.new('L', (b[2] - b[0] + 24, int(size * 1.75)), 0); ImageDraw.Draw(m).text((12 - b[0], int(size * .22)), txt, font=f, fill=255, stroke_width=bold); n = noise(m.width, m.height, max(6, size // 7), len(txt) + size); _ink[k] = Image.fromarray((np.asarray(m, np.float32) * (.80 + .20 * n)).astype(np.uint8))
    return _ink[k]
def reveal(m, u):
    """the part of the words that is written at u (0..1)"""
    if u >= 1: return m
    w = max(1, int(m.width * u)); s = max(6, m.height // 5); g = Image.new('L', m.size, 0); g.paste(255, (0, 0, max(0, w - s), m.height)); r = Image.linear_gradient('L').rotate(-90, expand=True).resize((s, m.height)).transpose(Image.FLIP_LEFT_RIGHT); g.paste(r, (w - s, 0)); return ImageChops.multiply(m, g)
def stroke(d, pts, u, col, w):
    """a line that is being drawn: the first u of it (0..1)"""
    if u <= 0: return
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    end = L[-1] * min(1, u); p = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= end: p.append(pts[i])
        else: k = (end - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); p.append((lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k))); break
    if len(p) > 1: d.line(p, fill=col, width=int(w), joint='curve')
    for q in (p[0], p[-1]): d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=col)
def ring_pts(cx, cy, rx, ry, seed=1, turns=1.12, tilt=-.06):
    """a ring as a hand draws it: not quite round, a little past its start"""
    r = np.random.default_rng(seed); a0 = r.uniform(3.6, 4.4); k = r.uniform(-.05, .05, 4); out = []
    for i in range(90): u = i / 89; a = a0 + u * turns * 2 * math.pi; q = 1 + k[0] * math.sin(a * 2 + 1) + k[1] * math.cos(a * 3) + .05 * (u - .5); x, y = rx * q * math.cos(a), ry * q * math.sin(a); out.append((cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)))
    return out
TICK = [(-60, 4), (-38, 28), (-16, 58), (10, 12), (40, -40), (82, -92)]; CROSS = ([(-56, -56), (-10, -8), (58, 60)], [(58, -58), (6, 2), (-60, 58)])

# ---------- paper that lies on the film ----------
_paper = {}
def scrap(w, h, seed, lines=0, col=PAPER, torn=(0, 1, 0, 1)):
    """a piece of guest-check paper; torn: which sides are torn (left, right, top, bottom)"""
    k = (w, h, seed, lines, col, torn)
    if k in _paper: return _paper[k]
    q = 14; a = np.zeros((h, w, 3), np.float32) + np.array(col, np.float32); a += ((noise(w, h, 90, seed) - .5) * 12 + (noise(w, h, 3, seed + 1) - .5) * 9)[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for i in range(1, lines + 1): y = int(h * i / (lines + 1)) + 8; d.line([0, y, w, y], fill=tuple(int(c * .5 + g * .5) for c, g in zip(col, (120, 160, 132))), width=2)
    r = np.random.default_rng(seed); jag = lambda n: (6 * np.interp(np.arange(n), np.arange(0, n + 40, 40), r.uniform(-1, 1, n // 40 + 2)[:len(np.arange(0, n + 40, 40))]) + r.normal(0, .8, n)); y, x = np.mgrid[0:h, 0:w]; m = np.ones((h, w), bool)
    if torn[0]: m &= x > q + jag(h)[:, None]
    if torn[1]: m &= x < w - q + jag(h)[:, None]
    if torn[2]: m &= y > q + jag(w)[None]
    if torn[3]: m &= y < h - q + jag(w)[None]
    im.putalpha(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))); _paper[k] = im; return im
def lay(img, pic, cx, cy, rot=0.0, s=1.0, a=1.0, lift=1.0):
    """puts a piece of paper on the picture with its shadow"""
    p = pic if s == 1 else pic.resize((max(1, int(pic.width * s)), max(1, int(pic.height * s))), Image.BICUBIC); pad = 40; q = Image.new('RGBA', (p.width + 2 * pad, p.height + 2 * pad), (0, 0, 0, 0)); q.paste(p, (pad, pad)); q = q.rotate(rot, Image.BICUBIC, expand=True); al = q.getchannel('A'); x, y = int(cx - q.width / 2), int(cy - q.height / 2)
    if a < 1: al = al.point([int(i * a) for i in range(256)])
    sh = al.filter(ImageFilter.GaussianBlur(5 + 7 * lift)).point([int(i * .55) for i in range(256)]); o = int(5 + 7 * lift); img.paste((6, 9, 8), (x + o, y + o), sh); img.paste(q.convert('RGB'), (x, y), al); return img
def label(img, t, t0, t1, lines, right=False, y=None):
    """place and date of the film, printed on a strip of check paper"""
    k = ('label', *lines)
    if k not in _paper:
        f1, f2 = font(PRINT, 46), font(PRINT, 32); sp = lambda s, f, n: sum(f.getlength(c) + n for c in s) - n; w = int(max(sp(lines[0], f1, 2), sp(lines[1], f2, 3)) + 92); p = scrap(w, 138, len(lines[0]) * 7 + len(lines[1])).copy(); d = ImageDraw.Draw(p)
        for s, f, n, yy, c in ((lines[0], f1, 2, 16, (30, 62, 46)), (lines[1], f2, 3, 78, (58, 100, 76))):
            x = 34
            for ch in s: d.text((x, yy), ch, font=f, fill=c + (255,)); x += f.getlength(ch) + n
        _paper[k] = p
    p = _paper[k]; u = ease_out((t - t0) / .28) if t0 > .01 else 1; v = 1 - ease((t - t1 + .16) / .16) * 0; x = 64 + p.width / 2; x = W - x if right else x; return lay(img, p, x + (1 - u) * (120 if right else -120), y or H - 128, -1.1 if not right else 1.0, 1, min(u * 1.6, 1) * v, .5)
def slip(img, t, t0, t1, lines, x, y, size=88, rot=-2.0, cps=24, seed=3, bold=2, w=None, tail=True):
    """a torn slip with handwriting. lines: (words, time[, colour]); x, y: its middle"""
    ms = [ink_mask(l[0], size, bold) for l in lines]; gap = int(size * 1.22); pw = int((w or max(m.width for m in ms) + size * 1.1)); ph = int(gap * len(lines) + size * .95); p = scrap(pw, ph, seed + len(lines[0][0]), lines=len(lines), torn=(1, 1, 1, 1)).copy()
    for i, (l, m) in enumerate(zip(lines, ms)):
        u = (t - l[1]) * cps / max(3, len(l[0]))
        if u > 0: r = reveal(m, u); p.paste(l[2] if len(l) > 2 and l[2] else BLUE, (int((pw - m.width) / 2), int(size * .30 + gap * i)), r)
    u = ease_out((t - t0) / .26); v = ease((t - t1 + .20) / .20) if tail else 0; return lay(img, p, x, y + (1 - u) * 46 - v * 30, rot + (1 - u) * 5, 1, min(1, u * 1.7) * (1 - v), 1.2)

def end_card(img, t, t0, t1):
    """the last seconds: a photo with a white edge where YouTube puts the next video, a word at your cup, one question. Nothing that moves lies under YouTube's boxes"""
    x0, y0, x1, y1 = 905, 118, 1799, 621; k = ('endphoto',)
    if k not in _paper: p = Image.new('RGBA', (x1 - x0 + 72, y1 - y0 + 150), (232, 230, 222, 255)); d = ImageDraw.Draw(p); d.rectangle([36, 36, 36 + x1 - x0, 36 + y1 - y0], fill=(18, 22, 24, 255)); m = ink_mask('7 worst places the Navy could send you', 74, 2); p.paste(BLUE, (int(p.width / 2 - m.width / 2), y1 - y0 + 36), m); _paper[k] = p
    p = _paper[k]; u = ease_out((t - t0) / .5); img = lay(img, p, x0 - 36 + p.width / 2, y0 - 36 + p.height / 2 + (1 - u) * 60, (1 - u) * 6, 1, min(1, u * 1.6), 1.4)
    img = slip(img, t, t0 + .5, t1, [('Subscribe', t0 + .65, RED)], 480, 930, 104, -2, 20, tail=False); return slip(img, t, t0 + 1.5, t1, [('Was yours one of them?', t0 + 1.65)], 1352, 862, 104, 1.5, 20, tail=False)
