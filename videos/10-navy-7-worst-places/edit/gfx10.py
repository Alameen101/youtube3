# Video 10 graphics: the countdown number with its place (big, then small in the corner), the row of seven numbers, a map of Vietnam that
# collects the places, rows of figures ("1 in 3"), counters, thermometer, the 24-hour day, 61 days, dream sheet, comment card, split screen,
# subscribe and end card. Everything lies on top of moving film; nothing stops the story.
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from look10 import *
HERE = os.path.dirname(os.path.abspath(__file__)); DARK, MUTE = (9, 12, 15), (150, 156, 162)

def mid(d, cx, cy, s, f, fill):
    """text whose own ink sits exactly around (cx, cy)"""
    x0, y0, x1, y1 = f.getbbox(s, anchor='ls'); d.text((cx - (x0 + x1) / 2, cy - (y0 + y1) / 2), s, font=f, fill=fill, anchor='ls')
def paste_a(img, ic, x, y, a=1.0):
    if a > 0.004: img.paste(ic, (int(round(x)), int(round(y))), ic if a >= 0.996 else ic.getchannel('A').point(lambda v: int(v * a)))
    return img

# ---------- the countdown: number and place, big over the film, then small in the corner until the next one ----------
def rank(img, t, t0, t1, n, name, tn, tk):
    """number n comes in at t0, the name of the place at tn; at tk both shrink into the corner and stay there until t1"""
    if t < t0 or t >= t1: return img
    u = ease_out((t - t0) / 0.32); k = ease((t - tk) / 0.55); out = clamp((t1 - t) / 0.2); a = 255 * out; v = (ease_out((t - tn) / 0.3) if t >= tn else 0.0) if name else 0.0
    if k < 1: img = band(img, u * (1 - k) * out, 640, 215)
    side = lerp(290, 74, k); x = lerp(110, 60, k) - (1 - u) * 460; y = lerp(588, 44, k); S = fit(name, BLACK, 178, 1290).size if name else 40; f = font(BLACK, lerp(S, 38, k)); nx = x + side + lerp(50, 20, k); cy = y + side / 2 - lerp(26, 0, k); w = f.getlength(name) if name else 0; col = RANK[n]
    def fn(d, ox, oy):
        if name and k > 0 and v > 0.02: d.rectangle([x + side + ox, y + oy, nx + w * v + 20 + ox, y + side + oy], fill=DARK + (int(200 * k * out * min(1, v * 3)),))
        d.rectangle([x + ox, y + oy, x + side + ox, y + side + oy], fill=col + (int(a),)); mid(d, x + side / 2 + ox, y + side / 2 + oy, str(n), font(BLACK, side * 0.86), (14, 16, 18, int(a)))
        if v > 0: x0, y0, x1, y1 = f.getbbox('H', anchor='ls'); yy = cy - (y0 + y1) / 2; [d.text((nx + q + ox - (1 - v) * 130, yy + q + oy), name, font=f, fill=c_, anchor='ls') for q, c_ in ((lerp(6, 2, k), (0, 0, 0, int(a * v * 0.6))), (0, WHITE + (int(a * v),)))]
        if k < 1:                 # seven small markers: done, here, still to come
            m = 255 * (1 - k) ** 2 * u * out; yy = y + side - 40
            for i in range(7):
                q, xx = 7 - i, nx + 4 + i * 58 + ox; on = q >= n
                d.rectangle([xx, yy + oy, xx + 46, yy + 40 + oy], fill=(RANK[q] + (int(m),)) if on else (12, 15, 18, int(m * 0.55)), outline=None if on else (165, 170, 174, int(m * 0.6)), width=2); mid(d, xx + 23, yy + 20 + oy, str(q), font(BLACK, 28), (14, 16, 18, int(m)) if on else (175, 180, 184, int(m * 0.8)))
    return layer(img, (0, y - 12, W, y + side + 16), fn)

# ---------- the seven numbers in a row ----------
def ladder(img, t, t0, t1, lit, y=742, s=176, gap=26, dark=0.0):
    """lit: {number: time}; numbers without a time stay dark"""
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.18); img = band(img, ease_out((t - t0) / 0.3) * out, 560, 205); x0 = (W - 7 * s - 6 * gap) / 2
    def fn(d, ox, oy):
        for i in range(7):
            n = 7 - i; u = ease_out((t - t0 - i * 0.035) / 0.26)
            if u <= 0: continue
            x, yy, a = x0 + i * (s + gap) + ox, y + (1 - u) * 70 + oy, 255 * u * out; tl = lit.get(str(n), lit.get(n)); on = tl is not None and t >= tl; v = ease_out((t - tl) / 0.25) if on else 0.0
            g = 9 * math.sin(math.pi * clamp((t - tl) / 0.35)) if on else 0
            d.rectangle([x - g, yy - g, x + s + g, yy + s + g], fill=(RANK[n] + (int(a),)) if on else DARK + (int(a * 0.74),), outline=None if on else (168, 172, 176, int(a * 0.55)), width=3)
            mid(d, x + s / 2, yy + s / 2, str(n), font(BLACK, s * 0.80), (14, 16, 18, int(a)) if on else (172, 176, 180, int(a * 0.75)))
    return layer(img, (0, y - 14, W, y + s + 84), fn)

# ---------- people: a sailor in a white hat, a man in a helmet, a man in a parka ----------
_icon = {}
def person(kind, col, s=1.0):
    k = (kind, col, round(s, 3))
    if k in _icon: return _icon[k]
    q = 4 * s; w, h = int(190 * s), int(236 * s); im = Image.new('RGBA', (w * 4, h * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); dk = tuple(int(c * 0.60) for c in col); lt = tuple(min(255, int(c * 1.10) + 14) for c in col); B = lambda *b: [v * q for v in b]
    d.pieslice(B(12, 140, 178, 356), 180, 360, fill=col + (255,)); d.rectangle(B(76, 112, 114, 158), fill=dk + (255,))
    if kind == 'parka':
        d.ellipse(B(42, 22, 148, 150), fill=dk + (255,)); d.ellipse(B(52, 30, 138, 142), fill=col + (255,)); d.ellipse(B(66, 48, 124, 126), fill=(24, 28, 32, 255)); d.line([(95 * q, 152 * q), (95 * q, 236 * q)], fill=dk + (255,), width=int(5 * q))
    else:
        d.ellipse(B(57, 44, 133, 136), fill=col + (255,))
        if kind == 'hat':         # the white cap with its turned-up brim, and the dark neckerchief
            d.polygon([(64 * q, 156 * q), (95 * q, 206 * q), (126 * q, 156 * q), (112 * q, 146 * q), (95 * q, 176 * q), (78 * q, 146 * q)], fill=dk + (255,))
            d.pieslice(B(58, 6, 132, 60), 180, 360, fill=lt + (255,)); d.polygon([(38 * q, 26 * q), (152 * q, 26 * q), (138 * q, 70 * q), (52 * q, 70 * q)], fill=lt + (255,)); d.line([(39 * q, 27 * q), (151 * q, 27 * q)], fill=dk + (255,), width=int(3.4 * q)); d.line([(52 * q, 71 * q), (138 * q, 71 * q)], fill=dk + (255,), width=int(4 * q))
        else: d.pieslice(B(44, 14, 146, 124), 180, 360, fill=lt + (255,)); d.rounded_rectangle(B(38, 64, 152, 78), radius=6 * q, fill=dk + (255,))
    _icon[k] = im.resize((w, h), Image.LANCZOS); return _icon[k]

def figures(img, t, t0, t1, men, text=None, tt=None, col=GOLD, sub=None, labels=(), y=300, dark=0.60, size=120, one=None, src=None, hold=(0, 0)):
    """men: [(kind, time it lights up or None, colour)]; text appears at tt; labels: [(text, first man, last man, time, colour)]; one: size of one man"""
    if t < t0 or t >= t1: return img
    out = 1.0 if hold[1] else clamp((t1 - t) / 0.2); img = dim(img, dark * (1.0 if hold[0] else ease_out((t - t0) / 0.3)) * out); n = len(men); gap = 34 if n < 6 else 18; s = one or min(1.5, (1640 - gap * (n - 1)) / n / 190); w = 190 * s; x0 = (W - n * w - (n - 1) * gap) / 2; h = 236 * s
    for i, (kind, tl, c_) in enumerate(men):
        u = ease_out((t - t0 - min(0.05, 0.7 / n) * i) / 0.3)
        if u <= 0: continue
        on = tl is not None and t >= tl; v = ease_out((t - tl) / 0.35) if on else 0.0; x, yy = x0 + i * (w + gap), y + (1 - u) * 50; off = tl is not None and not on
        img = paste_a(img, person(kind, (176, 182, 188), s), x, yy, u * out * (1 - v) * (1.0 if off or tl is None else 1.0) * (0.62 if tl is None and any(m[1] is not None and t >= m[1] for m in men) else 1.0))
        if v > 0: img = paste_a(img, person(kind, tuple(c_), s), x, yy, v * out)
    def fn(d, ox, oy):
        for tx, a_, b_, tl, c_ in labels:
            if t >= tl: d.text((x0 + (a_ + b_) / 2 * (w + gap) + w / 2 + ox, y + h + 46 + oy), tx, font=font(BLACK, 58), fill=tuple(c_) + (int(255 * ease_out((t - tl) / 0.25) * out),), anchor='mm')
        if text and t >= tt:
            a = 255 * ease_out((t - tt) / 0.25) * out; f = fit(text, BLACK, size, 1660); words(d, W / 2 + ox, y + h + 92 + oy, text, f, tuple(col), a, 5, 'mm')
            if sub: d.text((W / 2 + ox, y + h + 92 + size * 0.86 + oy), sub, font=font(MONO, 38), fill=CREAM + (int(a),), anchor='mm')
    return layer(img, (0, y + h - 10, W, min(H, y + h + 300)), fn)

# ---------- a row of many, one lit: "one in twenty-three" ----------
def crowd(img, t, t0, t1, n, tl, text, col=GOLD, per=12, dark=0.66, kind='helmet', lit='hat', top=None, tt=None, also=None, tx=None, hold=(0, 0)):
    """one man lights up at tl; also: time when a second one does; tx: time of the text"""
    if t < t0 or t >= t1: return img
    out = 1.0 if hold[1] else clamp((t1 - t) / 0.2); img = dim(img, dark * (1.0 if hold[0] else ease_out((t - t0) / 0.3)) * out); gap = 20; s = min(0.62, (1640 - gap * (per - 1)) / per / 190); w, h = 190 * s, 236 * s; tx = tl if tx is None else tx; rows = [min(per, n - per * r) for r in range(math.ceil(n / per))]; y0 = 290; which = per + rows[-1] // 2 if len(rows) > 1 else n // 2
    for i in range(n):
        r, c_ = divmod(i, per); u = ease_out((t - t0 - 0.018 * i) / 0.25)
        if u <= 0: continue
        x = (W - rows[r] * w - (rows[r] - 1) * gap) / 2 + c_ * (w + gap); y = y0 + r * (h + 26) + (1 - u) * 30; ti = tl if i == which else also if also is not None and i == which + 3 else None; v = ease_out((t - ti) / 0.3) if ti is not None and t >= ti else 0
        img = paste_a(img, person(kind, (168, 174, 180), s), x, y, u * out * (1 - v) * (0.6 if t >= tl and ti is None else 1))
        if v > 0: img = paste_a(img, person(lit, col, s), x, y, v * out)
    def fn(d, ox, oy):
        if top and tt is not None and t >= tt: words(d, W / 2 + ox, 206 + oy, top, fit(top, BLACK, 86, 1660), WHITE, 255 * ease_out((t - tt) / 0.25) * out, 5, 'mm')
        if t >= tx: words(d, W / 2 + ox, y0 + len(rows) * (h + 26) + 84 + oy, text, fit(text, BLACK, 120, 1660), col, 255 * ease_out((t - tx) / 0.25) * out, 5, 'mm')
    return layer(img, (0, 130, W, min(H, int(y0 + len(rows) * (h + 26) + 190))), fn)

# ---------- a number that counts up (or down) with the voice; a second number may follow ----------
def counter(img, t, t0, t1, n, tdone, text, t2, n2=None, text2=None, t3=None, size=200, col=WHITE, y=650):
    if t < t0 or t >= t1: return img
    u = ease_out((t - t0) / 0.3); out = clamp((t1 - t) / 0.2); img = band(img, u * out, 560); f, g = font(BLACK, size), font(XBOLD, 70); sec = t3 is not None and t >= t3; a = 255 * u * out
    v = n2 if sec else int(round(n * ease_out((t - t0) / max(0.1, tdone - t0)))) if t < tdone else n; s, tx, tw = f'{v:,}'.replace('-', '−'), text2 if sec else text, t3 if sec else t2; q = ease_out((t - t3) / 0.25) if sec else 1.0; w2 = ease_out((t - tw) / 0.3) if t >= tw else 0
    def fn(d, ox, oy):
        d.rectangle([110 + ox, y - 18 + oy, 110 + 760 * u + ox, y - 5 + oy], fill=RED + (int(a),)); words(d, 104 + ox, y + (1 - q) * 40 + oy, s, f, GOLD if sec else col, a * q, 6)
        if w2 > 0: words(d, 110 + ox - (1 - w2) * 60, y + size * 1.11 + oy, tx, g, GOLD if not sec else WHITE, a * w2, 4)
    return layer(img, (0, y - 30, W, min(H, y + size * 1.11 + 110)), fn)

# ---------- thermometer ----------
def thermo(img, t, t0, t1, tdone, tl, cap):
    """runs from zero down to -123 F; cap is the place and the date"""
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.2); u = ease_out((t - t0) / 0.3) * out; img = band(img, u, 620, 220); p = ease((t - t0 - 0.2) / max(0.3, tdone - t0 - 0.2)); val = -123 * p; ice = RANK[7]; a = int(255 * u); f = font(BLACK, 210); x0, x1, y = 110, 1640, 962
    X = lambda q: lerp(x1, x0, -q / 130)
    def fn(d, ox, oy):
        words(d, 100 + ox, 600 + oy, f'{int(round(val))}°F'.replace('-', '−'), f, ice, a, 6)
        d.rectangle([x0 + ox, y - 7 + oy, x1 + ox, y + 7 + oy], fill=(24, 30, 36, int(a * 0.9))); d.rectangle([X(val) + ox, y - 7 + oy, x1 + ox, y + 7 + oy], fill=ice + (a,)); d.ellipse([X(val) - 17 + ox, y - 17 + oy, X(val) + 17 + ox, y + 17 + oy], fill=ice + (a,), outline=(12, 14, 16, a), width=4)
        for q in range(0, -131, -10): big_ = q % 50 == 0; d.line([(X(q) + ox, y - (40 if big_ else 24) + oy), (X(q) + ox, y - 14 + oy)], fill=CREAM + (int(a * (0.9 if big_ else 0.5)),), width=3)
        for q in (0, -50, -100): d.text((X(q) + ox, y - 62 + oy), f'{q}'.replace('-', '−'), font=font(MONO, 28), fill=CREAM + (int(a * 0.9),), anchor='mm')
        if t >= tl: q = ease_out((t - tl) / 0.25); g = font(MONO, 36); d.rectangle([100 + ox, 556 + oy, 100 + (g.getlength(cap) + 34) * q + ox, 604 + oy], fill=DARK + (int(a * 0.8),)); d.text((117 + ox, 580 + oy), cap, font=g, fill=CREAM + (int(a * q),), anchor='lm')
    return layer(img, (60, 540, W, 1000), fn)

# ---------- one day on the flight deck: twelve hours flying, twelve hours fixing ----------
def daybar(img, t, t0, t1, ta, tb, te, col=RANK[6]):
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.2); u = ease_out((t - t0) / 0.3) * out; img = band(img, u, 470, 215); a = int(255 * u); x0, cw, gp, y, ch = 110, 64, 6, 860, 78; na = clamp((t - ta) / 1.5) * 12 if t >= ta else 0; nb = clamp((t - tb) / max(0.4, te - tb)) * 12 if t >= tb else 0
    def fn(d, ox, oy):
        for i in range(24):
            x = x0 + i * (cw + gp) + (16 if i > 11 else 0) + ox; on = (na > i) if i < 12 else (nb > i - 12); c_ = WHITE if i < 12 else GOLD
            d.rectangle([x, y + oy, x + cw, y + ch + oy], fill=(c_ + (a,)) if on else (12, 15, 18, int(a * 0.8)), outline=None if on else (160, 165, 170, int(a * 0.45)), width=2)
        f = font(BLACK, 62)
        if t >= ta: words(d, x0 + ox, y - 92 + oy, '12 HOURS FLYING', f, WHITE, a * ease_out((t - ta) / 0.25), 4)
        if t >= tb: words(d, x0 + 12 * (cw + gp) + 16 + ox, y - 92 + oy, '12 HOURS FIXING', f, GOLD, a * ease_out((t - tb) / 0.25), 4)
    return layer(img, (90, y - 110, W, y + ch + 10), fn)

# ---------- sixty-one days in a row ----------
def days(img, t, t0, t1, n, ta, tb, text, tx):
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.2); u = ease_out((t - t0) / 0.3) * out; img = band(img, u, 560, 220); a = int(255 * u); k = int(round(clamp((t - ta) / max(0.3, tb - ta)) * n)) if t >= ta else 0; cw, gp, per = 44, 8, 31; x0, y = 110, 880
    def fn(d, ox, oy):
        for i in range(n):
            r, c_ = divmod(i, per); x, yy = x0 + c_ * (cw + gp) + ox, y + r * (cw + gp) + oy; on = i < k
            d.rectangle([x, yy, x + cw, yy + cw], fill=(RANK[6] + (a,)) if on else (12, 15, 18, int(a * 0.8)), outline=None if on else (160, 165, 170, int(a * 0.4)), width=2)
        f = font(BLACK, 176); s = str(k); words(d, 104 + ox, y - 204 + oy, s, f, WHITE, a, 6)
        if t >= tx: words(d, 104 + max(f.getlength(s), f.getlength('61')) + 36 + ox, y - 120 + oy, text, font(BLACK, 84), GOLD, a * ease_out((t - tx) / 0.25), 5)
    return layer(img, (90, y - 216, W, y + 2 * (cw + gp) + 10), fn)

# ---------- map of Vietnam ----------
LON, LAT, PX = (101.6, 111.9), (7.9, 23.7), 57.0; KX = math.cos(math.radians(16)); MW, MH = int((LON[1] - LON[0]) * PX * KX), int((LAT[1] - LAT[0]) * PX)
def xy(lon, lat, s=1.0): return ((lon - LON[0]) * PX * KX * s, (LAT[1] - lat) * PX * s)
GUNLINE = ((107.35, 9.95), (108.35, 10.55), (109.3, 11.2), (109.62, 12.0), (109.68, 13.1), (109.62, 13.9), (109.42, 14.8), (109.05, 15.6), (108.62, 16.42), (108.05, 16.88), (107.55, 17.15))
_map = None
def base_map():
    global _map
    if _map is None:
        q = 3; im = Image.new('RGB', (MW * q, MH * q), (17, 33, 48)); d = ImageDraw.Draw(im); g = json.load(open(os.path.join(HERE, 'data', 'map_vietnam.json')))
        def cut(r, keep):       # the part of a ring north or south of the 17th parallel
            o = []
            for p, z in zip(r, r[1:] + r[:1]):
                a, b = (p[1] - 17.0) * keep >= 0, (z[1] - 17.0) * keep >= 0
                if a: o.append(p)
                if a != b: k = (17.0 - p[1]) / (z[1] - p[1]); o.append((p[0] + k * (z[0] - p[0]), 17.0))
            return o
        def fill(r, c_, line=None):
            if len(r) > 2: pts = [xy(x, y, q) for x, y in r]; d.polygon(pts, fill=c_); line and d.line(pts + pts[:1], fill=line, width=int(1.4 * q), joint='curve')
        for nm in ('China', 'Hong Kong', 'Macao', 'Myanmar', 'Malaysia', 'Thailand', 'Laos', 'Cambodia'): [fill(r, (62, 74, 78), (38, 48, 54)) for r in g.get(nm, [])]
        for r in g['Vietnam']:
            if min(p[0] for p in r) > 110.5: continue
            fill(cut(r, 1), (150, 118, 100)); fill(cut(r, -1), (216, 205, 170))
        x, y = xy(106.55, 17.0, q)
        while x < xy(107.75, 17, q)[0]: d.line([(x, y), (x + 9 * q, y)], fill=(206, 40, 34), width=3 * q); x += 15 * q
        im = im.resize((MW, MH), Image.LANCZOS); d = ImageDraw.Draw(im); f = font(XBOLD, 22)
        for tx, lo, la, c_ in (('NORTH', 105.3, 21.62, (36, 28, 24)), ('VIETNAM', 105.3, 21.17, (36, 28, 24)), ('LAOS', 103.0, 19.55, (146, 158, 162)), ('THAILAND', 103.0, 15.6, (146, 158, 162)), ('CAMBODIA', 104.75, 12.75, (146, 158, 162)), ('SOUTH', 108.4, 13.1, (52, 46, 34)), ('VIETNAM', 108.4, 12.70, (52, 46, 34))): d.text(xy(lo, la), tx, font=font(XBOLD, 19) if lo == 108.4 else f, fill=c_, anchor='mm')
        _map = im
    return _map.copy()
def vmap(img, t, t0, t1, pts, x=1300, arrow=None, line=None, region=None):
    """pts: [(number, lon, lat, label, time, side)], the newest one pulses; line: time when the gun line is drawn; arrow: time of the arrow to Antarctica"""
    if t < t0 or t >= t1: return img
    u = ease_out((t - t0) / 0.42) * ease_out((t1 - t) / 0.32); m = base_map(); d = ImageDraw.Draw(m, 'RGBA'); now = [p for p in pts if t >= p[4]]; new = [p for p in now if p[4] > 0]; last = max(new, key=lambda p: p[4]) if new else (None, None); f = font(BLACK, 27)
    if region and t >= region[4]:      # a soft patch of colour on an area
        lo, la, rx, ry, tr, col = region; a = ease_out((t - tr) / 0.4); gl = Image.new('L', m.size, 0); X, Y = xy(lo, la); ImageDraw.Draw(gl).ellipse([X - rx * PX, Y - ry * PX, X + rx * PX, Y + ry * PX], fill=int(200 * a)); m.paste(tuple(col), (0, 0), gl.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(m, 'RGBA')
    if line is not None and t >= line:
        k = ease((t - line) / 0.9) * (len(GUNLINE) - 1); q = [xy(*p) for p in GUNLINE]; i = int(k); path = q[:i + 1] + ([(lerp(q[i][0], q[i + 1][0], k - i), lerp(q[i][1], q[i + 1][1], k - i))] if i < len(q) - 1 else []); hot = last[0] == 5
        if len(path) > 1: d.line(path, fill=RANK[5] + (235 if hot else 130,), width=9 if hot else 6, joint='curve')
    for n, lo, la, lab, tp, side in now:
        X, Y = xy(lo, la); v = back_out((t - tp) / 0.3) if t < tp + 0.3 else 1.0; hot = (n, lo) == (last[0], last[1]); r = 19 * v; col = RANK[n]
        if hot: p = ((t - tp) % 1.1) / 1.1; R = 19 + 34 * p; d.ellipse([X - R, Y - R, X + R, Y + R], outline=col + (int(230 * (1 - p)),), width=5)
        d.ellipse([X - r, Y - r, X + r, Y + r], fill=col + (255,), outline=(12, 14, 16, 255), width=3); mid(d, X, Y, str(n), font(BLACK, 25), (14, 16, 18, 255))
        if lab and v > 0.6:
            w = f.getlength(lab); bx = X + 28 if side == 'r' else X - 28 - w - 20; by = Y - 20
            if side == 'd': bx, by = X - w / 2 - 10, Y + 26
            bx = min(max(6, bx), MW - w - 26); d.rectangle([bx, by, bx + w + 20, by + 40], fill=(9, 12, 15, 225)); d.text((bx + 10, by + 20), lab, font=f, fill=(WHITE if hot else (188, 192, 196)) + (255,), anchor='lm')
    if arrow is not None and t >= arrow:
        X, Y = MW - 74, MH - 150; b = 8 * math.sin((t - arrow) * 5); col = RANK[7]; d.rectangle([X - 128, MH - 236, X + 62, MH - 158], fill=(9, 12, 15, 225)); d.text((X - 33, MH - 212), 'ANTARCTICA', font=font(BLACK, 25), fill=WHITE + (255,), anchor='mm'); d.text((X - 33, MH - 180), '6,900 MILES', font=font(MONO, 23), fill=col + (255,), anchor='mm'); X -= 33; d.line([(X, Y + b), (X, Y + 84 + b)], fill=col + (255,), width=13); d.polygon([(X - 28, Y + 72 + b), (X + 28, Y + 72 + b), (X, Y + 116 + b)], fill=col + (255,))
    X = int(lerp(W + 40, x, u)); Y = (H - MH) // 2; sh = Image.new('L', (MW + 80, MH + 80), 0); ImageDraw.Draw(sh).rectangle([40, 40, MW + 40, MH + 40], fill=170); img.paste((0, 0, 0), (X - 40 + 8, Y - 40 + 14), _shadow(sh)); img.paste(m, (X, Y)); ImageDraw.Draw(img).rectangle([X - 3, Y - 3, X + MW + 2, Y + MH + 2], outline=(236, 230, 214), width=4); return img
_sh = {}
def _shadow(sh):
    if sh.size not in _sh: _sh[sh.size] = sh.resize((sh.width // 6, sh.height // 6), Image.BOX).filter(ImageFilter.GaussianBlur(4)).resize(sh.size, Image.BILINEAR)
    return _sh[sh.size]

# ---------- the dream sheet: a drawn form, three empty lines ----------
def dream(img, t, t0, t1, times, tn, hold=(0, 0)):
    """times: when each line is looked at; tn: when its name is given"""
    if t < t0 or t >= t1: return img
    out = 1.0 if hold[1] else clamp((t1 - t) / 0.2); u = ease_out((t - t0) / 0.4); img = dim(img, 0.45 * (1.0 if hold[0] else u) * out); pw, ph = 900, 640; im = paper(pw, ph, 44); d = ImageDraw.Draw(im); d.rectangle([0, 0, pw - 1, ph - 1], outline=(150, 138, 108), width=3); ink = (60, 58, 54); f = font(TYPE, 50)
    for i in range(3):
        y = 262 + i * 130; d.text((56, y), f'{i + 1}{("ST", "ND", "RD")[i]} CHOICE', font=f, fill=ink, anchor='ls'); d.line([(420, y + 6), (pw - 56, y + 6)], fill=(96, 92, 84), width=4)
        last = max([j for j, q in enumerate(times) if t >= q] or [0])
        if i == last and int(t * 2.6) % 2 == 0: d.rectangle([430, y - 46, 458, y - 2], fill=ink)
    if t >= tn:
        v = clamp((t - tn) / 0.16); z = 1.35 - 0.35 * v; f2 = font(BLACK, 96 * z); d.text((pw / 2, 104), 'DREAM SHEET', font=f2, fill=(178, 36, 30), anchor='mm')
    d.line([(56, 168), (pw - 56, 168)], fill=(178, 60, 52), width=4); return on_desk(img, im, 960, 545, -2.0, (t - t0) / 0.45, out)
def on_desk(img, im, cx, cy, ang, u, a=1.0):
    """puts a sheet on the picture with a soft shadow; u slides it in from below"""
    r = im.convert('RGBA').rotate(ang, expand=True, resample=Image.BICUBIC); x, y = int(cx - r.width / 2), int(cy - r.height / 2 + (1 - ease_out(u)) * 900)
    s = Image.new('RGBA', r.size, (0, 0, 0, 0)); s.putalpha(r.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.6 * a))); img.paste(s, (x + 14, y + 20), s)
    if a < 1: r.putalpha(r.getchannel('A').point(lambda v: int(v * a)))
    img.paste(r, (x, y), r); return img

# ---------- a comment from a viewer, word for word, without the name ----------
def comment(img, t, t0, t1, lines, tq, head, ty=None, reply=None, hold=(0, 0)):
    if t < t0 or t >= t1: return img
    out = 1.0 if hold[1] else clamp((t1 - t) / 0.2); u = ease_out((t - t0) / 0.35) * out; img = dim(img, 0.50 * (out if hold[0] else u)); x, y, w, h = 250, 330 + (1 - u) * 60, 1420, 330; f = font(FD + 'InterDisplay-Bold.otf', 58); n = int(max(0, t - tq) * 30); a = int(255 * u); v = ease_out((t - ty) / 0.25) if ty is not None and t >= ty else 0.0
    def fn(d, ox, oy):
        d.rounded_rectangle([x + ox, y + oy, x + w + ox, y + h + oy], radius=26, fill=(20, 22, 26, int(a * 0.95))); d.ellipse([x + 44 + ox, y + 44 + oy, x + 132 + ox, y + 132 + oy], fill=(92, 104, 118, a)); d.ellipse([x + 72 + ox, y + 60 + oy, x + 104 + ox, y + 92 + oy], fill=(206, 212, 218, a)); d.pieslice([x + 58 + ox, y + 96 + oy, x + 118 + ox, y + 160 + oy], 180, 360, fill=(206, 212, 218, a))
        d.text((x + 168 + ox, y + 66 + oy), head, font=font(MONO, 32), fill=(164, 170, 178, a), anchor='lm'); left = n
        for i, ln in enumerate(lines): s = ln[:max(0, left)]; left -= len(ln); d.text((x + 168 + ox, y + 104 + i * 84 + oy), s, font=f, fill=WHITE + (a,))
        if v > 0: q = 255 * v * u; yy = y + h + 30 + (1 - v) * 40 + oy; fr = font(BLACK, 92); wr = fr.getlength(reply); d.rounded_rectangle([x + 168 + ox, yy, x + 168 + wr + 84 + ox, yy + 142], radius=26, fill=GOLD + (int(q),)); mid(d, x + 168 + (wr + 84) / 2 + ox, yy + 71, reply, fr, (16, 18, 20, int(q)))
    return layer(img, (x - 10, y - 10, x + w + 10, y + h + 230), fn)

# ---------- split screen: two films, one slanted line ----------
_smask = None
def split_compose(left, right, t, t0, slide=True, under=None):
    """left and right are 1920x1080 pictures whose own half is already in place; they close like two doors over the picture before (under)"""
    global _smask
    if _smask is None:
        m = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(m).polygon([(1016 * 2, 0), (W * 2, 0), (W * 2, H * 2), (904 * 2, H * 2)], fill=255); _smask = m.resize((W, H), Image.LANCZOS)
    d = int((1 - ease_out((t - t0 + 1 / 24) / 0.36)) * 1010) if slide else 0
    if d <= 0: d = 0; img = left.copy(); img.paste(right, (0, 0), _smask)
    else: img = under.copy() if under else Image.new('RGB', (W, H), (10, 12, 14)); img.paste(left, (-d, 0), ImageChops.invert(_smask)); img.paste(right, (d, 0), _smask)
    dr = ImageDraw.Draw(img); [dr.polygon([(a + s, 0), (a + 8 + s, 0), (a - 104 + s, H), (a - 112 + s, H)], fill=(245, 242, 236)) for a, s in ((1008, -d), (1016, d))]; return img
def side_label(img, t, t0, t1, txt, col, half, y=800, size=112):
    """big label at the foot of one half of the split screen"""
    if t < t0 or t >= t1: return img
    u = ease_out((t - t0) / 0.3); f = fit(txt, BLACK, size, 780); w = f.getlength(txt); cx = 470 if half == 0 else 1440; a = 255 * u * clamp((t1 - t) / 0.15); x = cx - w / 2; yy = y + (1 - u) * 60; col = tuple(col); h = f.size
    def fn(d, ox, oy):
        d.rectangle([x - 30 + ox, yy - 4 + oy, x + w + 30 + ox, yy + h * 1.24 + oy], fill=DARK + (int(a * 0.78),)); d.rectangle([x - 30 + ox, yy - 4 + oy, x + w + 30 + ox, yy + 8 + oy], fill=col + (int(a),)); d.text((x + ox, yy + 6 + oy), txt, font=f, fill=col + (int(a),))
    return layer(img, (x - 60, y - 20, x + w + 60, y + h * 1.24 + 70), fn)

# ---------- subscribe button ----------
def subscribe(img, t, t0, t1):
    if t < t0 or t > t1 + 0.3: return img
    u = ease_out((t - t0) / 0.35); a = u * clamp((t1 + 0.3 - t) / 0.3); pressed = t > t0 + 1.1; f = font(BLACK, 64); bw, bh = f.getlength('SUBSCRIBE') + 120, 120; y = 760 + (1 - u) * 80; s = 0.94 if t0 + 1.0 < t < t0 + 1.2 else 1.0
    cx, cy, hw, hh = W / 2, y + bh / 2, bw * s / 2, bh * s / 2; col = (120, 120, 120) if pressed else (204, 30, 30)
    def fn(d, ox, oy):
        X, Y = cx + ox, cy + oy; d.rounded_rectangle([X - hw + 6, Y - hh + 8, X + hw + 6, Y + hh + 8], radius=22, fill=(0, 0, 0, int(120 * a))); d.rounded_rectangle([X - hw, Y - hh, X + hw, Y + hh], radius=22, fill=col + (int(255 * a),))
        d.text((X, Y), 'SUBSCRIBED' if pressed else 'SUBSCRIBE', font=font(BLACK, 56) if pressed else f, fill=(255, 255, 255, int(255 * a)), anchor='mm')
        if t > t0 + 0.6:
            v = ease_out((t - t0 - 0.6) / 0.45); px, py = lerp(X + 420, X + 60, v), lerp(Y + 220, Y + 30, v)
            d.polygon([(px, py), (px, py + 60), (px + 16, py + 46), (px + 30, py + 74), (px + 42, py + 68), (px + 28, py + 42), (px + 48, py + 42)], fill=(255, 255, 255, int(255 * a)), outline=(0, 0, 0, int(255 * a)))
    return layer(img, (500, 730, 1460, 1075), fn)

# ---------- end card: places for the next video and the subscribe button ----------
def end_card(img, t, t0, text='NEXT: WHY SAILORS CALLED THEM TIN CANS'):
    img = dim(img, 0.60 * ease_out((t - t0) / 0.5)); u = ease_out((t - t0) / 0.6); n = int(max(0, t - t0 - 0.3) * 26); m = int(max(0, t - t0 - 1.0) * 26)
    def fn(d, ox, oy):
        d.rectangle([150 + ox, 300 + oy, 1046 + ox, 804 + oy], outline=CREAM + (int(190 * u),), width=3); d.ellipse([1300 + ox, 382 + oy, 1640 + ox, 722 + oy], outline=CREAM + (int(190 * u),), width=3)
        d.text((150 + ox, 236 + oy), text[:n], font=font(MONO, 38), fill=GOLD + (255,)); d.text((1470 + ox, 762 + oy), 'SUBSCRIBE'[:m], font=font(MONO, 42), fill=CREAM + (255,), anchor='ma')
    return layer(img, (100, 200, 1800, 860), fn)
