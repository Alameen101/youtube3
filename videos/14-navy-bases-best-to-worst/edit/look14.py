# Video 14 look, the small things: maths, the film finish, handwriting, the paper strip with place and year (edges like a postage stamp).
# All pictures are numpy arrays (RGB, 8 bit). None of the earlier videos used postcards, handwriting on cards, stamps or these fonts.
import math, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080; FT = os.environ.get('TTF14', os.path.join(HERE, 'fonts')); SETS = os.environ.get('SETS14', os.path.join(HERE, 'sets'))
_fc = {}
def font(name, size):
    k = (name, int(size))
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FT, name + '.ttf'), int(size))
    return _fc[k]
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_in(u): u = clamp(u); return u * u * u
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def ease_io(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (2 - 2 * u) ** 3 / 2
def lerp(a, b, u): return a + (b - a) * u
def track(keys, t, e=ease):
    """value of a list of (time, value, value ...) at t, with soft ends"""
    if t <= keys[0][0]: return tuple(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if t < b[0]: u = e((t - a[0]) / max(1e-6, b[0] - a[0])); return tuple(lerp(p, q, u) for p, q in zip(a[1:], b[1:]))
    return tuple(keys[-1][1:])
# ---------- finish: a little contrast, darker corners, light grain ----------
_LUT = np.clip((np.arange(256) - 128) * 1.05 + 128, 0, 255).astype(np.uint8); _f = {}
def finish(img, fi, amount=2.2):
    if 'v' not in _f: y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2); _f['v'] = cv2.merge([(255 * (1 - .30 * np.clip(d - .58, 0, 1) ** 1.5)).astype(np.uint8)] * 3)
    if amount not in _f:
        r = np.random.default_rng(14); out = []
        for _ in range(9): g = cv2.resize(r.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * amount; out.append((cv2.merge([np.clip(np.round(g), 0, 255).astype(np.uint8)] * 3), cv2.merge([np.clip(np.round(-g), 0, 255).astype(np.uint8)] * 3)))
        _f[amount] = out
    p, n = _f[amount][(fi * 5) % 9]; return cv2.subtract(cv2.add(cv2.multiply(cv2.LUT(img, _LUT), _f['v'], scale=1 / 255), p), n)
def dim(img, a): return img if a <= .004 else cv2.convertScaleAbs(img, alpha=1 - a)
def tint(img, k): return cv2.LUT(img, np.stack([np.clip(np.arange(256) * c, 0, 255) for c in k], 1).astype(np.uint8)[None])
_im = {}
def load(f):
    """picture from disk: RGB or RGBA, kept in memory"""
    if f not in _im: a = np.asarray(Image.open(f if os.path.isabs(f) else os.path.join(SETS, f))); _im[f] = a if a.ndim == 3 else np.dstack([a] * 3)
    return _im[f]
def mix(dst, src, m):
    """dst * (1 - m) + src * m, m is an 8 bit mask with one layer"""
    m3 = cv2.merge([m, m, m]); return cv2.add(cv2.multiply(dst, 255 - m3, scale=1 / 255), cv2.multiply(src, m3, scale=1 / 255))
def lay(img, im, x, y, op=1.0, shadow=0.0, off=(5, 9), blur=9):
    """an RGBA picture on top of the picture, top left corner at x, y (half pixels allowed)"""
    h, w = im.shape[:2]; p = int(blur * 3 + max(map(abs, off))) if shadow else 2; x0, y0 = int(math.floor(x)) - p, int(math.floor(y)) - p; ww, hh = w + 2 * p, h + 2 * p; M = np.float32([[1, 0, x - x0], [0, 1, y - y0]]); q = cv2.warpAffine(im, M, (ww, hh), flags=cv2.INTER_LINEAR)
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + ww), min(H, y0 + hh)
    if a1 <= a0 or b1 <= b0: return img
    c = q[b0 - y0:b1 - y0, a0 - x0:a1 - x0]; d = img[b0:b1, a0:a1]; al = c[..., 3]
    if op < .999: al = cv2.convertScaleAbs(al, alpha=op)
    if shadow: s = cv2.GaussianBlur(cv2.warpAffine(q[..., 3], np.float32([[1, 0, off[0]], [0, 1, off[1]]]), (ww, hh)), (0, 0), blur)[b0 - y0:b1 - y0, a0 - x0:a1 - x0]; d = mix(d, np.zeros_like(d), cv2.convertScaleAbs(s, alpha=shadow * op))
    img[b0:b1, a0:a1] = mix(d, c[..., :3].copy(), al); return img
def turned(im, scale, deg):
    """an RGBA picture, bigger or smaller and turned around its middle"""
    h, w = im.shape[:2]; a = math.radians(deg); c, s = abs(math.cos(a)) * scale, abs(math.sin(a)) * scale; ww, hh = int(w * c + h * s) + 4, int(w * s + h * c) + 4; M = cv2.getRotationMatrix2D((w / 2, h / 2), -deg, scale); M[0, 2] += ww / 2 - w / 2; M[1, 2] += hh / 2 - h / 2; q = im.copy(); q[..., :3] = im[..., :3]; return cv2.warpAffine(q, M, (ww, hh), flags=cv2.INTER_AREA if scale < .6 else cv2.INTER_LINEAR)
# ---------- letters ----------
def text(txt, name, size, col=(20, 22, 28), sp=0.0, pad=6):
    """one line of text as an RGBA picture; returns it with the height of the base line"""
    k = ('t', txt, name, size, col, sp, pad)
    if k not in _im:
        F = font(name, size); a, d = F.getmetrics(); w = int(sum(F.getlength(c) + sp for c in txt) if sp else F.getlength(txt)) + 2 * pad; m = Image.new('L', (w, a + d + 2 * pad), 0); D = ImageDraw.Draw(m); x = pad
        if sp:
            for c in txt: D.text((x, pad + a), c, font=F, fill=255, anchor='ls'); x += F.getlength(c) + sp
        else: D.text((pad, pad + a), txt, font=F, fill=255, anchor='ls')
        m = np.asarray(m); _im[k] = (np.dstack([np.full_like(m, c) for c in col] + [m]), pad + a)
    return _im[k]
class Pen:
    """handwriting on a card: lines = [(x, y of the base line, size, [(word, start, end), ...]), ...]; a word appears from left to right while the voice says it.
    bold = thicker line in pixels, halo = soft dark air around the words (for white ink on film)"""
    def __init__(s, name, ink, lines, seed=1, bold=0, halo=0.0):
        s.ink, s.w, s.halo = ink, [], halo; r = np.random.default_rng(seed)
        for x, y, size, ws in lines:
            F = font(name, size); sp = F.getlength(' ') * 1.05; asc, des = F.getmetrics()
            for w, a, b in ws:
                l = F.getlength(w); p = int(size * .30); box = F.getbbox(w, anchor='ls'); m = Image.new('L', (int(box[2] - min(0, box[0])) + 2 * p, asc + des + 2 * p), 0); ImageDraw.Draw(m).text((p - min(0, box[0]), p + asc), w, font=F, fill=255, anchor='ls'); m = np.asarray(m); m = (cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * bold + 1,) * 2)) if bold else m).astype(np.float32); g = cv2.resize(r.random((m.shape[0] // 26 + 2, m.shape[1] // 40 + 2)).astype(np.float32), (m.shape[1], m.shape[0]), interpolation=cv2.INTER_CUBIC)
                s.w.append((int(x) - p + int(min(0, box[0])), int(y) - p - asc, (m * (.80 + .20 * g)).clip(0, 255), a, b)); x += l + sp
                y += r.normal(0, size * .012)
    def draw(s, tex, t, scale=None):
        hh, ww = tex.shape[:2]; k = scale or ww / 1760
        for x, y, m, a, b in s.w:
            if t < a: continue
            if k != 1: m = cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); x, y = int(x * k), int(y * k)
            h, w = m.shape; u = clamp((t - a) / max(.05, b - a)); n = m if u >= 1 else m * np.clip((u * (w + 40) - np.arange(w, dtype=np.float32)) / 24, 0, 1)[None]; x0, y0, x1, y1 = max(0, x), max(0, y), min(ww, x + w), min(hh, y + h)
            if x1 <= x0 or y1 <= y0: continue
            q = tex[y0:y1, x0:x1].astype(np.float32); a_ = np.float32(n)[y0 - y:y1 - y, x0 - x:x1 - x]
            if s.halo: z = h * .055; q *= (1 - s.halo * np.minimum(1, cv2.GaussianBlur(np.float32(n), (0, 0), z)[y0 - y:y1 - y, x0 - x:x1 - x] / 255 * 2.4))[..., None]
            n = (a_ / 255 * .94)[..., None]; tex[y0:y1, x0:x1] = (q * (1 - n) + np.float32(s.ink) * n).astype(np.uint8)
        return tex
# ---------- the strip with place and year ----------
def strip(lines, col=(176, 58, 46)):
    """off-white paper with the small round bites of a stamp; place in big letters, the year on a colored field with postmark waves"""
    k = ('s', tuple(lines), col)
    if k in _im: return _im[k]
    Q = 2; place, year = lines[0], lines[1] if len(lines) > 1 else ''; F = font('josefin-sans', 42 * Q); sp = 2.2 * Q; lw = lambda s: sum(F.getlength(c) + sp for c in s); h = 84 * Q; r = 6.4 * Q; a = int(lw(place)) + 66 * Q; b = int(lw(year)) + 54 * Q if year else 0; n = round((a + b) / (17.5 * Q)); w = int(n * 17.5 * Q); m = Image.new('L', (w, h), 255); D = ImageDraw.Draw(m)
    for i in range(n + 1): x = i * 17.5 * Q; [D.ellipse([x - r, y - r, x + r, y + r], fill=0) for y in (0, h)]
    ny = round(h / (17.5 * Q)); [D.ellipse([x - r, i * h / ny - r, x + r, i * h / ny + r], fill=0) for i in range(ny + 1) for x in (0, w)]
    c = Image.new('RGB', (w, h), (247, 240, 222)); d = ImageDraw.Draw(c); rg = np.random.default_rng(len(place) + 3); x = 32 * Q; y = h / 2 + 15.5 * Q
    for ch in place: d.text((x, y), ch, font=F, fill=(28, 32, 40), anchor='ls'); x += F.getlength(ch) + sp
    if year:
        x0 = w - b - 4 * Q; d.rectangle([x0, 12 * Q, w - 13 * Q, h - 12 * Q], fill=col); d.rectangle([x0 + 4 * Q, 16 * Q, w - 17 * Q, h - 16 * Q], outline=(250, 244, 230), width=Q); x = (x0 + w - 13 * Q) / 2 - lw(year) / 2 + sp / 2
        for ch in year: d.text((x, y), ch, font=F, fill=(253, 248, 236), anchor='ls'); x += F.getlength(ch) + sp
    p = np.asarray(c).astype(np.float32); g = cv2.resize(rg.normal(0, 1, (h // 3, w // 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 2.6; p = np.clip(p + g[..., None], 0, 255); out = np.dstack([p.astype(np.uint8), np.asarray(m)]); _im[k] = cv2.resize(out, (w // Q, h // Q), interpolation=cv2.INTER_AREA); return _im[k]
def label(img, t, t0, t1, lines=(), x=58, y=960, right=False, col=(176, 58, 46), deg=-1.4, size=1.0):
    """pressed on like a stamp: it comes down a little too big and sits at once"""
    u = (t - t0 - .12) / .13
    if u <= 0: return img
    im = strip(lines, col); im = cv2.resize(im, None, fx=size, fy=size, interpolation=cv2.INTER_AREA) if size < 1 else im; k = 1 + .34 * (1 - ease_out(u)); op = clamp(u * 1.6)
    if t1 - t0 > 1.4: op *= 1 - ease((t - t1 + .16) / .16)
    q = turned(im, k, deg); cx = (W - x - im.shape[1] / 2) if right else x + im.shape[1] / 2; return lay(img, q, cx - q.shape[1] / 2, y - q.shape[0] / 2, op, .55, (3, 6), 6)
