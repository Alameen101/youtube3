# Video 5 look (copied from video 4's look4.py): "declassified file" style, plus a warm 1950s grade.
# Paintings with eased camera moves, punch-ins, flash cuts and shake; archive photos as prints on a desk;
# polar sonar maps with a sweep and pings; typewriter labels; kinetic titles; film grain and vignette.
# All drawing is Pillow + numpy. Sizes are for 1920x1080 output.
import math, os, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from shapely.geometry import Polygon, MultiPolygon, box

W, H = 1920, 1080
FD = '/usr/share/fonts/opentype/inter/'
TYPE = '/usr/share/fonts/X11/Type1/c0583bt_.pfb'      # Courier 10 Pitch Bold (typewriter)
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]
def inter(name, size): return font(FD + name, size)

def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def ease_out(u): u = clamp(u); return 1 - (1 - u) ** 3
def lerp(a, b, u): return a + (b - a) * u

# ---------- global finishing: grade, grain, vignette ----------
_vig = None
def vignette_mask():
    global _vig
    if _vig is None:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _vig = (1 - 0.42 * np.clip(d - 0.45, 0, 1) ** 1.6)[..., None]
    return _vig
_grain = None
def grain_frames():
    global _grain
    if _grain is None:
        rng = np.random.default_rng(7)
        _grain = [Image.fromarray(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)).resize((W, H), Image.BILINEAR) for _ in range(8)]
        _grain = [np.asarray(g, dtype=np.float32)[..., None] for g in _grain]
    return _grain

GRADES = {
    'cold': ((0.96, 1.0, 1.04), (2, 6, 10)),
    'teal': ((0.86, 1.0, 1.06), (0, 10, 14)),
    'warm': ((1.03, 1.0, 0.94), (8, 4, 0)),
    'none': ((1, 1, 1), (0, 0, 0)),
}
def finish(img, fi, grade='cold', grain=6.5):
    a = np.asarray(img, dtype=np.float32)
    mul, add = GRADES.get(grade, GRADES['none'])
    a = a * np.array(mul, np.float32) + np.array(add, np.float32)
    a = (a - 128) * 1.04 + 128                       # a touch more contrast
    a = a * vignette_mask()
    a = a + grain_frames()[fi % 8] * grain
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------- paintings ----------
_src = {}
def source(path):
    if path not in _src:
        if len(_src) > 10: _src.pop(next(iter(_src)))
        im = Image.open(path).convert('RGB')
        s = max(2304 / im.width, 1296 / im.height)
        _src[path] = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    return _src[path]

def camera(path, z, cx, cy, dx=0.0, dy=0.0, rot=0.0):
    """z >= 1.0 zoom of a 16:9 cover crop; cx, cy in 0..1 across the free space; dx, dy pixel shake."""
    im = source(path)
    s0 = max(W / im.width, H / im.height); k = 1 / (s0 * z)
    w, h = W * k, H * k
    left = cx * (im.width - w) + dx * k; top = cy * (im.height - h) + dy * k
    if rot:
        c, s = math.cos(rot), math.sin(rot)
        # rotate around the frame centre
        ox, oy = W / 2, H / 2
        a, b = k * c, -k * s; d, e = k * s, k * c
        cxs, cys = left + w / 2, top + h / 2
        return im.transform((W, H), Image.AFFINE, (a, b, cxs - a * ox - b * oy, d, e, cys - d * ox - e * oy), resample=Image.BICUBIC)
    return im.transform((W, H), Image.AFFINE, (k, 0, left, 0, k, top), resample=Image.BICUBIC)

def shake(t, t0, amp=18, decay=0.35, freq=23):
    if t < t0: return 0.0, 0.0
    e = math.exp(-(t - t0) / decay) * amp
    return e * math.sin((t - t0) * freq * 6.28), e * math.cos((t - t0) * freq * 4.9 + 1.3)

def flash(img, t, t0, dur=0.18, peak=0.85):
    if not (t0 <= t < t0 + dur): return img
    a = peak * (1 - (t - t0) / dur)
    return Image.blend(img, Image.new('RGB', img.size, (235, 242, 248)), a)

class Particles:
    """slow 'marine snow' drifting in under-ice scenes"""
    def __init__(s, n=140, seed=3):
        r = random.Random(seed)
        s.p = [(r.random() * W, r.random() * H, r.uniform(0.6, 2.6), r.uniform(4, 16), r.uniform(0.15, 0.55)) for _ in range(n)]
    def draw(s, img, t):
        lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for x, y, rad, sp, al in s.p:
            yy = (y - t * sp) % H; xx = (x + 6 * math.sin(t * 0.4 + y)) % W
            d.ellipse([xx - rad, yy - rad, xx + rad, yy + rad], fill=(200, 235, 240, int(255 * al)))
        return Image.alpha_composite(img.convert('RGBA'), lay.filter(ImageFilter.GaussianBlur(0.8))).convert('RGB')

# ---------- text ----------
def typewriter(img, x, y, lines, t, t0, cps=16, size=40, fill=(236, 230, 214), box_fill=(8, 12, 14, 165), cursor=True):
    """types lines character by character from t0; returns img. Box grows with the text."""
    n = int(max(0.0, t - t0) * cps)
    if n <= 0: return img
    f = font(TYPE, size); d0 = ImageDraw.Draw(img)
    shown = []; left = n
    for ln in lines:
        shown.append(ln[:left]); left -= len(ln)
        if left <= 0: break
    lh = int(size * 1.3); tw = max(d0.textlength(ln, font=f) for ln in lines)
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([x - 22, y - 16, x + tw + 34, y + lh * len(lines) + 4], fill=box_fill)
    d.rectangle([x - 22, y - 16, x - 16, y + lh * len(lines) + 4], fill=(178, 42, 36, 230))
    for i, ln in enumerate(shown):
        d.text((x, y + i * lh), ln, font=f, fill=fill)
    if cursor and int(t * 2.2) % 2 == 0:
        i = len(shown) - 1; cx = x + d.textlength(shown[-1], font=f)
        d.rectangle([cx + 4, y + i * lh + 4, cx + 4 + size * 0.55, y + i * lh + size * 0.95], fill=fill)
    return Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')

def typed_count(t, t0, lines, cps=16):
    return min(sum(len(l) for l in lines), int(max(0.0, t - t0) * cps))

def kinetic(img, t, t0, line1, line2=None, y=760, size=96):
    """big title sliding in from the left with a red bar"""
    u = ease_out((t - t0) / 0.45)
    if u <= 0: return img
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(0, 420, 6):  # dark band under the text so it reads on bright pictures
        d.rectangle([0, H - 420 + i, W, H - 414 + i], fill=(0, 0, 0, int(150 * u * (i / 420) ** 1.3)))
    f1 = inter('InterDisplay-Black.otf', size); f2 = inter('InterDisplay-ExtraBold.otf', int(size * 0.62))
    x = 110 - (1 - u) * 260; a = int(255 * u)
    w1 = d.textlength(line1, font=f1)
    d.rectangle([x - 6, y - 26, x + (w1 + 12) * u, y - 14], fill=(196, 44, 38, a))
    d.text((x + 4, y + 4), line1, font=f1, fill=(0, 0, 0, int(a * 0.55)))
    d.text((x, y), line1, font=f1, fill=(245, 242, 236, a))
    if line2:
        d.text((x + 3, y + size * 1.12 + 3), line2, font=f2, fill=(0, 0, 0, int(a * 0.5)))
        d.text((x, y + size * 1.12), line2, font=f2, fill=(236, 214, 150, a))
    return Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')

# ---------- desk with archive prints ----------
_desk = None
def desk():
    global _desk
    if _desk is None:
        rng = np.random.default_rng(11)
        n = Image.fromarray((rng.normal(0, 1, (H // 6, W // 6)) * 255).astype(np.int16).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        a = np.asarray(n, np.float32) / 255.0
        streak = np.asarray(Image.fromarray((rng.random((H // 40, W)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255
        base = np.array([22, 27, 31], np.float32) + (a[..., None] - 0.5) * 10 + (streak[..., None] - 0.5) * 8
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        lamp = np.exp(-(((x - W * 0.46) / (W * 0.55)) ** 2 + ((y - H * 0.42) / (H * 0.6)) ** 2))[..., None]
        _desk = Image.fromarray(np.clip(base * (0.55 + 0.75 * lamp) + lamp * 10, 0, 255).astype(np.uint8))
    return _desk.copy()

_prints = {}
def print_card(path, max_w=1300, max_h=780, border=26):
    k = (path, max_w, max_h)
    if k not in _prints:
        im = Image.open(path).convert('RGB')
        s = min(max_w / im.width, max_h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        card = Image.new('RGB', (im.width + border * 2, im.height + border * 2 + 18), (226, 221, 208))
        card.paste(im, (border, border))
        a = np.asarray(card, np.float32); rng = np.random.default_rng(len(path))
        a = a * (0.97 + 0.03 * rng.random(a.shape[:2])[..., None])
        _prints[k] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return _prints[k]

def desk_scene(t, t0, t1, path, label=None, credit=None, angle=-1.6, push=(1.0, 1.06), slide=0.55):
    """the print slides up onto the desk, then the whole desk pushes in slowly"""
    bg = desk(); card = print_card(path)
    u_in = ease_out((t - t0) / slide)
    rot = card.rotate(angle * (1 - 0.35 * u_in), resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0))
    mask = Image.new('L', card.size, 255).rotate(angle * (1 - 0.35 * u_in), resample=Image.BICUBIC, expand=True)
    x = (W - rot.width) // 2; y = int((H - rot.height) // 2 - 30 + (1 - u_in) * 520)
    sh = Image.new('L', bg.size, 0); sh.paste(mask, (x + 18, y + 26))
    bg.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.75)))
    bg.paste(rot, (x, y), mask)
    if credit:
        d = ImageDraw.Draw(bg); f = font(TYPE, 24)
        d.text((x + 40, y + rot.height - 40), credit, font=f, fill=(70, 66, 58))
    # slow push on the whole desk
    u = clamp((t - t0) / max(0.1, t1 - t0)); z = lerp(push[0], push[1], ease(u))
    if z != 1.0:
        k = 1 / z; w, h = W * k, H * k
        bg = bg.transform((W, H), Image.AFFINE, (k, 0, (W - w) / 2, 0, k, (H - h) / 2 - 10), resample=Image.BICUBIC)
    if label:
        bg = typewriter(bg, 120, 930, label, t, t0 + slide + 0.2, cps=22, size=34)
    return bg

# ---------- stamp ----------
def stamp(img, t, t0, text, x, y, size=150, angle=-9, color=(186, 38, 34)):
    if t < t0: return img
    u = clamp((t - t0) / 0.12); sc = lerp(1.35, 1.0, ease_out(u)); a = lerp(0.0, 0.88, u)
    f = inter('InterDisplay-Black.otf', int(size))
    d0 = ImageDraw.Draw(img); tw = d0.textlength(text, font=f)
    lay = Image.new('L', (int(tw + 120), int(size * 1.7)), 0); d = ImageDraw.Draw(lay)
    d.rectangle([10, 10, lay.width - 10, lay.height - 10], outline=255, width=12)
    d.text((60, size * 0.22), text, font=f, fill=255)
    rng = np.random.default_rng(5); rough = (rng.random((lay.height, lay.width)) > 0.18).astype(np.float32)
    m = np.asarray(lay, np.float32) * rough * a
    m = Image.fromarray(m.astype(np.uint8)).rotate(angle, expand=True, resample=Image.BICUBIC)
    m = m.resize((int(m.width * sc), int(m.height * sc)), Image.BICUBIC)
    col = Image.new('RGB', m.size, color)
    img = img.copy(); img.paste(col, (int(x - m.width / 2), int(y - m.height / 2)), m)
    return img

# ---------- paper file card ----------
_paper = None
def paper(w=1500, h=860):
    global _paper
    if not isinstance(_paper, dict): _paper = {}
    if (w, h) not in _paper:
        rng = np.random.default_rng(21)
        n = np.asarray(Image.fromarray((rng.random((h // 4, w // 4)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        a = np.array([214, 202, 172], np.float32) + (n[..., None] - 0.5) * 18
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        edge = 1 - 0.18 * np.clip(np.maximum(abs(x - w / 2) / (w / 2), abs(y - h / 2) / (h / 2)) - 0.7, 0, 1) / 0.3
        _paper[(w, h)] = Image.fromarray(np.clip(a * edge[..., None], 0, 255).astype(np.uint8))
    return _paper[(w, h)].copy()

def file_scene(t, t0, lines, stamp_text=None, stamp_t=None, sub=None):
    bg = desk(); p = paper(); d = ImageDraw.Draw(p)
    f = font(TYPE, 64); fs = font(TYPE, 34)
    n = typed_count(t, t0 + 0.4, lines, cps=12); left = n
    for i, ln in enumerate(lines):
        d.text((110, 150 + i * 96), ln[:max(0, left)], font=f, fill=(34, 32, 30)); left -= len(ln)
    d.line([(110, 120), (p.width - 110, 120)], fill=(120, 110, 90), width=3)
    if sub and stamp_t is not None and t >= stamp_t + 0.3:
        d.text((110, p.height - 150), sub, font=fs, fill=(70, 64, 54))
    u = ease_out((t - t0) / 0.5)
    pr = p.rotate(1.2, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0)); m = Image.new('L', p.size, 255).rotate(1.2, expand=True)
    x = (W - pr.width) // 2; y = int((H - pr.height) // 2 + (1 - u) * 600)
    sh = Image.new('L', bg.size, 0); sh.paste(m, (x + 20, y + 30))
    bg.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * 0.7)))
    bg.paste(pr, (x, y), m)
    if stamp_text and stamp_t is not None:
        bg = stamp(bg, t, stamp_t, stamp_text, W * 0.62, H * 0.6, size=170)
    return bg

# ---------- polar sonar map ----------
def topo(path):
    t = json.load(open(path)); (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']
    arcs = []
    for a in t['arcs']:
        x = y = 0; pts = []
        for dx, dy in a: x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    def ring(ids):
        out = []
        for i in ids:
            p = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += p if not out else p[1:]
        return out
    polys = []
    for g in t['objects']['land']['geometries']:
        parts = [g['arcs']] if g['type'] == 'Polygon' else g['arcs']
        for p in parts:
            r = ring(p[0])
            if len(r) >= 4: polys.append(r)
    return polys

class Sonar:
    BG = (5, 13, 15); LAND = (20, 54, 50); EDGE = (52, 150, 124); GRID = (22, 64, 58); INK = (150, 236, 206); HOT = (236, 196, 96)
    def __init__(s, land_json, cx=960, cy=380, k=12.0, lon0=-75.0, minlat=12):
        s.cx, s.cy, s.k, s.lon0 = cx, cy, k, lon0
        img = Image.new('RGB', (W, H), s.BG); d = ImageDraw.Draw(img)
        for lat in range(80, minlat - 1, -10):
            r = (90 - lat) * k; d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=s.GRID, width=1)
        for lon in range(0, 360, 30):
            x, y = s.P(lon, minlat); d.line([(cx, cy), (x, y)], fill=s.GRID, width=1)
        # project the outlines vertex by vertex: the polar projection is continuous across the 180th meridian,
        # and southern vertices simply land far outside the frame
        for ring in topo(land_json):
            if max(p[1] for p in ring) < minlat: continue
            dense = []
            for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
                n = max(1, int(max(abs(x1 - x0) if abs(x1 - x0) < 180 else 0, abs(y1 - y0)) / 0.8))
                if abs(x1 - x0) >= 180: n = 1
                dense += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
            pts = [s.P(lo, max(la, -60)) for lo, la in dense]
            d.polygon(pts, fill=s.LAND)
            d.line(pts + [pts[0]], fill=s.EDGE, width=2)
        s.base = img.filter(ImageFilter.GaussianBlur(0.6))
        # glow pass for the coastlines
        g = img.filter(ImageFilter.GaussianBlur(6)); s.base = ImageChops.add(s.base, g.point(lambda v: v // 3))
        # sweep wedge, drawn once
        R = int(1.5 * max(W, H)); s.R = R
        wedge = Image.new('L', (2 * R, 2 * R), 0); dw = ImageDraw.Draw(wedge)
        for i in range(60):
            dw.pieslice([0, 0, 2 * R, 2 * R], -i * 1.0 - 1.0, -i * 1.0, fill=int(120 * (1 - i / 60) ** 2))
        s.wedge = wedge
    def P(s, lon, lat):
        r = (90 - lat) * s.k; a = math.radians(lon - s.lon0)
        return s.cx + r * math.sin(a), s.cy + r * math.cos(a)
    def frame(s, t, sweep_period=6.0):
        img = s.base.copy()
        ang = (t / sweep_period) * 360 % 360
        w = s.wedge.rotate(-ang, resample=Image.BILINEAR)
        l, tp = int(s.cx - s.R), int(s.cy - s.R)
        col = Image.new('RGB', w.size, (60, 200, 160))
        img.paste(col, (l, tp), w)
        return img
    def blip(s, img, x, y, t, t0, label=None, hot=False, size=34):
        if t < t0: return img
        lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        c = s.HOT if hot else s.INK
        for k in range(2):
            u = ((t - t0) - k * 0.6) % 2.4 / 2.4
            if (t - t0) - k * 0.6 < 0: continue
            r = 10 + u * 70; d.ellipse([x - r, y - r, x + r, y + r], outline=c + (int(200 * (1 - u)),), width=3)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=c + (255,))
        img = Image.alpha_composite(img.convert('RGBA'), lay.filter(ImageFilter.GaussianBlur(1.2)))
        d = ImageDraw.Draw(img)
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 240, 255))
        if label:
            n = int(max(0, t - t0 - 0.2) * 24); f = font(MONO, size)
            d.text((x + 22, y - size * 0.6), label[:n], font=f, fill=c + (255,))
        return img.convert('RGB')
    def ring_km(s, img, lon, lat, km, color=(236, 196, 96), width=4, fill_alpha=26):
        pts = [s.P(*p) for p in geo_circle(lon, lat, km)]
        lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.polygon(pts, fill=color + (fill_alpha,)); d.line(pts + [pts[0]], fill=color + (230,), width=width)
        return Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
    def text(s, img, x, y, txt, t, t0, size=40, color=None, cps=26):
        if t < t0: return img
        n = int((t - t0) * cps); d = ImageDraw.Draw(img)
        d.text((x, y), txt[:n], font=font(MONO, size), fill=color or s.INK)
        return img

def geo_circle(lon, lat, km, n=240):
    R = 6371.0; d = km / R; la1, lo1 = math.radians(lat), math.radians(lon); out = []
    for i in range(n):
        b = 2 * math.pi * i / n
        la2 = math.asin(math.sin(la1) * math.cos(d) + math.cos(la1) * math.sin(d) * math.cos(b))
        lo2 = lo1 + math.atan2(math.sin(b) * math.sin(d) * math.cos(la1), math.cos(d) - math.sin(la1) * math.sin(la2))
        out.append((math.degrees(lo2), math.degrees(la2)))
    return out
