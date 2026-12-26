# Video 9 graphics: the archive card on a desk with a moving camera and highlighter, split screen, scoreboard (big and as a
# small counter), round titles, tents, week tracker, one in seven, months, record cards, your own card, subscribe, end card.
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from look9 import *

SIDE = {12: SILVER, 8: GOLD}

# ---------- archive card on the desk, seen by a moving camera ----------
_canvas = {}
def page_canvas(path):
    """returns (canvas, page x, page y, page w, page h); the type is made darker, the paper stays cream"""
    if path not in _canvas:
        im = Image.open(path).convert('RGB'); pw, ph = im.size
        a = np.asarray(im.resize((pw // 8, ph // 8), Image.BOX), np.float32); top = [np.percentile(a[..., c], 80) for c in range(3)]
        lut = []
        for c, target in enumerate((240, 230, 206)):
            x = np.clip(np.arange(256) / max(60.0, top[c]), 0, 1.08); lut += list(np.clip(target * x ** 1.75, 0, 255).astype(int))
        im = im.point(lut); mx, my = int(pw * 0.30), int(ph * 0.34); cv = desk(pw + 2 * mx, ph + 2 * my)
        sh = Image.new('L', cv.size, 0); ImageDraw.Draw(sh).rectangle([mx + 26, my + 34, mx + pw + 26, my + ph + 34], fill=190)
        sh = sh.resize((cv.width // 8, cv.height // 8), Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize(cv.size, Image.BILINEAR)
        cv.paste((0, 0, 0), (0, 0), sh); cv.paste(im, (mx, my)); _canvas[path] = (cv, mx, my, pw, ph)
    return _canvas[path]

def _view(box, fill, cvw, cvh, mx, my, pw, ph):
    x0, y0, x1, y1 = box; bw, bh = (x1 - x0) * pw / fill, (y1 - y0) * ph / fill; w = max(bw, bh * 16 / 9); h = w * 9 / 16
    if w > cvw: w = cvw; h = w * 9 / 16
    if h > cvh: h = cvh; w = h * 16 / 9
    cx, cy = mx + (x0 + x1) / 2 * pw, my + (y0 + y1) / 2 * ph
    return [min(max(cx, w / 2), cvw - w / 2), min(max(cy, h / 2), cvh - h / 2), math.log(w)]

PAGE = (0.0, 0.0, 1.0, 1.0)
def card_frame(t, t0, t1, path, cam, hl=()):
    """cam: [(start of move, seconds, box, fill)], the first one is where the shot begins; hl: [(box, start, seconds)]"""
    cv, mx, my, pw, ph = page_canvas(path); v = _view(cam[0][2], cam[0][3], cv.width, cv.height, mx, my, pw, ph)
    for tm, dur, box, fill in cam[1:]:
        u = ease((t - tm) / dur); w = _view(box, fill, cv.width, cv.height, mx, my, pw, ph); v = [lerp(a, b, u) for a, b in zip(v, w)]
    w = math.exp(v[2] - 0.045 * (t - t0) / max(1.0, t1 - t0)); h = w * 9 / 16
    cx, cy = min(max(v[0], w / 2), cv.width - w / 2), min(max(v[1], h / 2), cv.height - h / 2); X, Y, s = cx - w / 2, cy - h / 2, W / w
    img = cv.resize((W, H), Image.BICUBIC if s > 0.75 else Image.LANCZOS, box=(X, Y, X + w, Y + h), reducing_gap=2.0)
    rs = []
    for box, th, dur in hl:
        u = clamp((t - th) / dur)
        if u <= 0: continue
        x0, y0, x1, y1 = [(mx + box[0] * pw - X) * s - 5, (my + box[1] * ph - Y) * s - 2, (mx + box[2] * pw - X) * s + 5, (my + box[3] * ph - Y) * s + 2]
        r = [max(-20, x0), max(-20, y0), min(W + 20, lerp(x0, x1, ease(u))), min(H + 20, y1)]
        if r[2] - r[0] > 3 and r[3] - r[1] > 3: rs.append(r)
    if rs:                      # all marks are laid down in one go, so touching marks leave no seam
        q = [int(max(0, min(r[0] for r in rs))), int(max(0, min(r[1] for r in rs))), int(min(W, max(r[2] for r in rs) + 1)), int(min(H, max(r[3] for r in rs) + 1))]
        if q[2] > q[0] and q[3] > q[1]:
            col = Image.new('RGB', (q[2] - q[0], q[3] - q[1]), (255, 255, 255)); d = ImageDraw.Draw(col)
            for r in rs: d.rounded_rectangle([r[0] - q[0], r[1] - q[1], r[2] - q[0], r[3] - q[1]], radius=min(7, int((r[3] - r[1]) // 3)), fill=(255, 220, 74))
            img.paste(ImageChops.multiply(img.crop(q), col), q[:2])
    return img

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

def side_label(img, t, t0, t1, txt, side, half, strike=None, sub=None, y=800, size=118):
    """big label at the foot of one half of the split screen; strike = time when it is crossed out"""
    if t < t0 or t >= t1: return img
    u = ease_out((t - t0) / 0.3); f = fit(txt, BLACK, size, 800); w = f.getlength(txt); cx = 470 if half == 0 else 1440; a = 255 * u * clamp((t1 - t) / 0.15)
    col = SIDE.get(side, WHITE); x = cx - w / 2; yy = y + (1 - u) * 60; s = clamp((t - strike) / 0.22) if strike and t >= strike else 0
    def fn(d, ox, oy):
        d.rectangle([x - 30 + ox, yy - 4 + oy, x + w + 30 + ox, yy + size * 1.24 + oy], fill=(8, 10, 12, int(a * 0.74))); d.rectangle([x - 30 + ox, yy - 4 + oy, x + w + 30 + ox, yy + 8 + oy], fill=col + (int(a),))
        d.text((x + ox, yy + 6 + oy), txt, font=f, fill=col + (int(a * (1 - 0.5 * s)),))
        if s > 0: ym = yy + size * 0.66; d.line([(x - 40 + ox, ym + 26 + oy), (x - 40 + (w + 80) * s + ox, ym + 26 - 52 * s + oy)], fill=RED + (255,), width=20)
    return layer(img, (x - 60, y - 20, x + w + 60, y + size * 1.24 + 70), fn)

# ---------- scoreboard, any size ----------
BW, BH = 1080, 330
def board(img, cx, cy, s, a, b, new=None, u=1.0, alpha=1.0, flash=0.0, crown=None):
    """two boxes: 12 WEEKS a, 8 WEEKS b. new=(side, new value): the digit rolls over with u. flash lights the winner"""
    x0, y0 = cx - BW * s / 2, cy - BH * s / 2; bw = 525 * s; A = int(255 * alpha)
    def fn(d, ox, oy):
        for i, (side, val) in enumerate(((12, a), (8, b))):
            x = x0 + i * (bw + 30 * s) + ox; y = y0 + oy; col = SIDE[side]
            d.rectangle([x, y, x + bw, y + BH * s], fill=(9, 12, 15, int(232 * alpha))); d.rectangle([x, y, x + bw, y + max(3, 14 * s)], fill=col + (A,))
            d.text((x + bw * 0.30, y + BH * s * 0.36), str(side), font=font(BLACK, 120 * s), fill=col + (A,), anchor='mm'); d.text((x + bw * 0.30, y + BH * s * 0.70), 'WEEKS', font=font(BLACK, 66 * s), fill=col + (A,), anchor='mm')
            dx, dy, fd = x + bw * 0.755, y + BH * s * 0.54, font(BLACK, 250 * s)
            if new and new[0] == side and u < 1:
                e = back_out(u, 1.2); k = BH * s * 0.9
                if e < 1: d.text((dx, dy - e * k * 0.55), str(val), font=fd, fill=WHITE + (int(A * clamp(1 - 1.8 * u)),), anchor='mm')
                d.text((dx, dy + (1 - e) * k * 0.55), str(new[1]), font=fd, fill=WHITE + (int(A * clamp(u * 2.2)),), anchor='mm')
            else: d.text((dx, dy), str(new[1] if new and new[0] == side else val), font=fd, fill=WHITE + (A,), anchor='mm')
            if (flash > 0 and new and new[0] == side) or crown == side:
                d.rectangle([x, y, x + bw, y + BH * s], outline=col + (int(A * (1 if crown == side else flash)),), width=int(max(2, 16 * s)))
    return layer(img, (x0 - 10, y0 - 10, x0 + BW * s + 12, y0 + BH * s + 12), fn)

BUG = (1702, 108, 0.29)     # where the small counter sits
def score_pop(img, t, t0, t1, a, b, side, tf, note=None):
    """board comes in big at t0, the digit rolls at tf, then it shrinks into the corner before t1"""
    if t < t0 or t >= t1: return img
    new = (side, (a if side == 12 else b) + 1) if side else None; u = back_out((t - t0) / 0.35, 1.1) if t < t0 + 0.35 else 1.0; k = ease((t - (t1 - 0.55)) / 0.55)
    img = dim(img, 0.42 * ease_out((t - t0) / 0.3) * (1 - k)); cx, cy, s = lerp(960, BUG[0], k), lerp(560, BUG[1], k), lerp(0.55 + 0.45 * u, BUG[2], k)
    v = clamp((t - tf) / 0.38) if t >= tf else 0.0; fl = clamp(1 - (t - tf) / 1.3) if t >= tf else 0.0
    img = board(img, cx, cy, s, a, b, new, v, ease_out((t - t0) / 0.2), fl)
    if note and k < 0.05 and t >= tf + 0.1:
        f = font(MONO, 40); img = layer(img, (300, 760, 1620, 830), lambda d, ox, oy: d.text((960 + ox, 790 + oy), note, font=f, fill=CREAM + (int(255 * ease_out((t - tf - 0.1) / 0.3) * (1 - k * 20)),), anchor='mm'))
    return img

def bug(img, t, t0, t1, a, b):
    if t < t0 or t >= t1: return img
    return board(img, *BUG, a, b, alpha=min(1.0, (t1 - t) / 0.2))

# ---------- round title ----------
def round_title(img, t, t0, t1, n, name, tn, winners):
    """red ROUND n tag, the round's name on its own word (tn) and five markers showing who won the rounds before"""
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.22); u = ease_out((t - t0) / 0.3); v = ease_out((t - tn) / 0.3) if t >= tn else 0.0; img = band(img, u * out, 1500, 215, 'left')
    fr = font(BLACK, 74); fn_ = fit(name, BLACK, 210, 1640); tag_ = f'ROUND {n}'; wr = fr.getlength(tag_); y = 330; x = 110; yn = y + 128; yp = yn + fn_.size * 1.28 + 44; a = 255 * out
    def fn(d, ox, oy):
        xx = x - (1 - u) * 420 + ox; d.rectangle([xx, y + oy, xx + wr + 60, y + 100 + oy], fill=RED + (int(a),)); d.text((xx + 30, y + 50 + oy), tag_, font=fr, fill=(255, 255, 255, int(a)), anchor='lm')
        if v > 0: words(d, x - 6 + ox - (1 - v) * 130, yn + oy, name, fn_, WHITE, a * v, 6)
        for i in range(5):
            cx, cy, r = x + 24 + i * 66 + ox, yp + oy, 20
            if i < n - 1: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SIDE[winners[i]] + (int(a * u),))
            elif i == n - 1: p = 0.65 + 0.35 * math.sin((t - t0) * 7); d.ellipse([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], outline=RED + (int(a * u * p),), width=8)
            else: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(200, 200, 200, int(120 * u * out)), width=4)
    return layer(img, (0, y - 10, W, yp + 60), fn)

# ---------- 100 tents ----------
_tent = {}
def tent_icon(s):
    if s not in _tent:
        k = 4; im = Image.new('RGBA', (int(74 * s * k), int(60 * s * k)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = s * k
        d.polygon([(6 * q, 54 * q), (30 * q, 8 * q), (54 * q, 54 * q)], fill=(214, 204, 172, 255)); d.polygon([(30 * q, 8 * q), (48 * q, 4 * q), (70 * q, 46 * q), (54 * q, 54 * q)], fill=(160, 152, 124, 255))
        d.polygon([(22 * q, 54 * q), (30 * q, 22 * q), (38 * q, 54 * q)], fill=(38, 36, 30, 255)); d.line([(30 * q, 8 * q), (30 * q, 54 * q)], fill=(120, 112, 88, 255), width=int(1.6 * q)); _tent[s] = im.resize((int(74 * s), int(60 * s)), Image.LANCZOS)
    return _tent[s]
def tents(img, t, t0, t1, tn, tdone):
    """tents pop up row by row from t0; the count reaches 100 at tdone"""
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.2); img = dim(img, 0.62 * ease_out((t - t0) / 0.3) * out); k = clamp((t - tn) / max(0.1, tdone - tn)); shown = 6 + int(94 * ease(k)) if t >= tn else min(6, 1 + int((t - t0) / 0.16)); ic = tent_icon(1.08)
    for i in range(shown):
        r, c_ = divmod(i, 20); x, y = 116 + c_ * 85, 250 + r * 86; img.paste(ic, (x, y), ic if out >= 1 else ic.getchannel('A').point(lambda v: int(v * out)))
    if t >= tn:
        f, g = font(BLACK, 190), font(BLACK, 96); s = str(shown)
        def fn(d, ox, oy): words(d, 110 + ox, 700 + oy, s, f, GOLD, 255 * out, 6); words(d, 110 + f.getlength(s) + 40 + ox, 778 + oy, 'TENTS', g, WHITE, 255 * out, 5)
        img = layer(img, (100, 690, 1300, 950), fn)
    return img

# ---------- two rows of weeks: your platoon goes on, your own count stops ----------
def weeks(img, t, t0, t1, ev):
    """ev: go (platoon starts moving on), grad (platoon graduates), stop (your weeks stop), new (you join a new platoon), on (your weeks run again)"""
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.2); u = ease_out((t - t0) / 0.35) * out; img = band(img, u, 560, 220); x0, y0, cw, ch, gp = 470, 700, 148, 96, 12
    p = 3 + int(clamp((t - ev['go']) / max(0.1, ev['grad'] - ev['go'])) * 5 + 1e-6) if t >= ev['go'] else 3; y_ = 3
    if t >= ev['on']: y_ = min(8, 4 + int((t - ev['on']) / 0.33))
    f, fl = font(BLACK, 56), font(BLACK, 40); a = int(255 * u)
    def row(d, ox, oy, y, lab, col, n, cur=False):
        d.text((110 + ox, y + ch / 2 + oy), lab, font=fit(lab, BLACK, 42, 335), fill=col + (a,), anchor='lm')
        for i in range(8):
            x = x0 + i * (cw + gp) + ox; q = i < n
            d.rectangle([x, y + oy, x + cw, y + ch + oy], fill=(col + (a,)) if q else (14, 17, 20, int(a * 0.8)), outline=None if q else (150, 150, 150, int(a * 0.55)), width=3)
            d.text((x + cw / 2, y + ch / 2 + oy), str(i + 1), font=f, fill=(INKC + (a,)) if q else (150, 150, 150, int(a * 0.7)), anchor='mm')
        if cur and int(t * 2.6) % 2 == 0: x = x0 + 2 * (cw + gp) + ox; d.rectangle([x - 5, y - 5 + oy, x + cw + 5, y + ch + 5 + oy], outline=RED + (a,), width=9)
    def fn(d, ox, oy):
        d.text((x0 + ox, y0 - 46 + oy), 'WEEK', font=font(MONO, 34), fill=CREAM + (int(a * 0.85),))
        g = t >= ev['grad']; row(d, ox, oy, y0, 'GRADUATED' if g else 'YOUR PLATOON', GOLD, p); st = ev['stop'] <= t < ev['on']; row(d, ox, oy, y0 + ch + 34, 'NEW PLATOON' if t >= ev['new'] else 'YOU', SILVER, y_, st)
        if ev['stop'] <= t < ev['new']:
            v = ease_out((t - ev['stop']) / 0.25); x = x0 + 3 * (cw + gp) + ox; y = y0 + ch + 34 + oy; d.rectangle([x, y, x + (5 * (cw + gp) - gp) * v, y + ch], fill=RED + (int(a * 0.94),))
            if v > 0.85: d.text((x + (5 * (cw + gp) - gp) / 2, y + ch / 2), 'STOPPED COUNTING', font=font(BLACK, 54), fill=(255, 255, 255, a), anchor='mm')
    return layer(img, (60, y0 - 60, W - 20, y0 + 2 * ch + 60), fn)

# ---------- one in seven ----------
_helm = {}
def helmet(col, s=1.0):
    if (col, s) not in _helm:
        k = 3; w, h = int(200 * s), int(150 * s); im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); q = s * k; dark = tuple(int(c * 0.62) for c in col)
        d.pieslice([18 * q, 8 * q, 182 * q, 210 * q], 180, 360, fill=col + (255,)); d.polygon([(6 * q, 122 * q), (24 * q, 98 * q), (176 * q, 98 * q), (194 * q, 122 * q), (150 * q, 113 * q), (50 * q, 113 * q)], fill=dark + (255,))
        d.pieslice([52 * q, 24 * q, 96 * q, 150 * q], 190, 265, fill=tuple(min(255, int(c * 1.12) + 12) for c in col) + (255,)); _helm[(col, s)] = im.resize((w, h), Image.LANCZOS)
    return _helm[(col, s)]
def seven(img, t, t0, t1, tm, text='MORE THAN 1 IN 7'):
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.2); img = dim(img, 0.55 * ease_out((t - t0) / 0.25) * out)
    for i in range(7):
        u = ease_out((t - t0 - i * 0.05) / 0.3)
        if u <= 0: continue
        on = i == 3 and t >= tm; v = ease((t - tm) / 0.4) if on else 0; ic = helmet((255, 206, 38) if on else (206, 211, 216), 1.06); x, y = 118 + i * 244, int(440 + (1 - u) * 60 + v * 46); img.paste(ic, (x, y), ic.getchannel('A').point(lambda q, m=u * out: int(q * m)))
    if t >= tm:
        f = font(BLACK, 116); a = 255 * ease_out((t - tm) / 0.25) * out; img = layer(img, (0, 700, W, 900), lambda d, ox, oy: words(d, 960 + ox, 780 + oy, text, f, GOLD, a, 5, 'mm'))
    return img

# ---------- January to May ----------
def months(img, t, t0, t1, ta, tb, tc):
    """JAN lights at ta, the bar runs and MAY lights at tb; VIETNAM shows at tc"""
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.2); u = ease_out((t - t0) / 0.3) * out; img = band(img, u, 470, 215); a = int(255 * u); names = ['JAN', 'FEB', 'MAR', 'APR', 'MAY']; x0, y, cw, gp, ch = 110, 780, 324, 16, 118
    k = clamp((t - ta) / max(0.1, tb - ta)) * 4.0 if t >= ta else -1
    def fn(d, ox, oy):
        for i, m in enumerate(names):
            x = x0 + i * (cw + gp) + ox; on = k >= i - 0.02; d.rectangle([x, y + oy, x + cw, y + ch + oy], fill=(GOLD + (a,)) if on else (12, 15, 18, int(a * 0.82)), outline=None if on else (170, 170, 170, int(a * 0.5)), width=3)
            d.text((x + cw / 2, y + ch / 2 + oy), m, font=font(BLACK, 72), fill=(INKC + (a,)) if on else (165, 165, 165, int(a * 0.8)), anchor='mm')
        if t >= ta: d.text((x0 + 4 + ox, y - 54 + oy), 'YELLOW FOOTPRINTS', font=font(MONO, 40), fill=CREAM + (a,))
        if t >= tc: d.text((x0 + 5 * cw + 4 * gp + ox, y - 54 + oy), 'VIETNAM', font=font(MONO, 40), fill=CREAM + (int(a * ease_out((t - tc) / 0.25)),), anchor='ra')
    return layer(img, (90, y - 70, W - 40, y + ch + 10), fn)

# ---------- record cards that do not agree, then an empty one for the viewer ----------
def _rcard(kind, i, head, a, b, prog=1.0):
    w, h = (560, 372) if kind == 'rec' else (980, 560); im = paper(w, h, 31 + i); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=(150, 138, 108), width=3); d.line([(30, 92), (w - 30, 92)], fill=(178, 60, 52), width=4)
    if kind == 'rec':
        d.text((w / 2, 52), head, font=fit(head, TYPE, 40, w - 60), fill=INKC, anchor='mm'); f = font(BLACK, 170)
        wide = len(b) > 1        # a two-figure number needs a little more room next to the arrow
        if prog: d.text((134 if wide else 150, 210), a, font=f, fill=(70, 70, 74), anchor='mm'); d.text((430 if wide else 412, 210), b, font=f, fill=(170, 34, 28), anchor='mm')
        else: [d.line([(x - 78, 268), (x + 78, 268)], fill=(120, 112, 96), width=4) for x in (150, 412)]        # still empty: the numbers come with the voice
        ax = -12 if wide and prog else 0; d.line([(258 + ax, 212), (292 + ax, 212)], fill=INKC, width=12); d.polygon([(320 + ax, 212), (286 + ax, 188), (286 + ax, 236)], fill=INKC); d.text((w / 2, 330), 'WEEKS', font=font(TYPE, 40), fill=INKC, anchor='mm')
    return im
def on_desk(img, im, cx, cy, ang, u):
    """puts a card on the desk with a soft shadow; u slides it in from below"""
    r = im.convert('RGBA').rotate(ang, expand=True, resample=Image.BICUBIC); x, y = int(cx - r.width / 2), int(cy - r.height / 2 + (1 - ease_out(u)) * 900)
    s = Image.new('RGBA', r.size, (0, 0, 0, 0)); s.putalpha(r.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.6))); img.paste(s, (x + 14, y + 20), s); img.paste(r, (x, y), r); return img
_rc = {}
def records(t, t0, t1, cards, title, own=None):
    """cards: [(head, a, b, time)]; own = (time, [(label, time)], comment time): an empty card for the viewer"""
    img = desk(); z = 1.0
    f = font(MONO, 42); n = int(max(0, t - t0 - 0.1) * 30); k = ease((t - own[0]) / 0.5) if own else 0
    if k < 1: img = layer(img, (100, 100, 1820, 190), lambda d, ox, oy: d.text((960 + ox, 150 + oy), title[:n], font=f, fill=GOLD + (int(255 * (1 - k)),), anchor='mm'))
    for i, (head, a, b, tt) in enumerate(cards):
        ti = t0 + 0.12 + i * 0.22; full = t >= tt
        if t < ti: continue
        if (i, full) not in _rc: _rc[i, full] = _rcard('rec', i, head, a, b, 1.0 if full else 0.0)
        im = _rc[i, full]
        if full and t < tt + 0.22: q = 1.09 - 0.09 * ease_out((t - tt) / 0.22); im = im.resize((int(im.width * q), int(im.height * q)), Image.BICUBIC)
        img = on_desk(img, im, 340 + i * 620, 500 - 560 * k * 0.55, (-2.2, 1.4, -1.0)[i], (t - ti) / 0.42)
    if own and t >= own[0]:
        im = _rcard('own', 9, '', '', ''); d = ImageDraw.Draw(im); d.text((490, 50), 'YOUR RECORD', font=font(TYPE, 58), fill=INKC, anchor='mm')
        for i, (lab, tt) in enumerate(own[1]):
            y = 190 + i * 112; d.line([(330, y + 40), (930, y + 40)], fill=(96, 92, 84), width=4)
            if t >= tt: d.text((40, y + 30), lab[:1 + int((t - tt) * 22)], font=font(TYPE, 60), fill=(170, 34, 28), anchor='ls')
            last = max([j for j, (_, q) in enumerate(own[1]) if t >= q] or [0])
            if i == last and int(t * 2.4) % 2 == 0: d.rectangle([346, y - 22, 378, y + 30], fill=INKC)
        img = on_desk(img, im, 960, 640, -0.8, (t - own[0]) / 0.5)
        if t >= own[2]: img = layer(img, (300, 950, 1620, 1060), lambda d, ox, oy: words(d, 960 + ox, 1002 + oy, 'WRITE IT IN THE COMMENTS', font(BLACK, 66), GOLD, 255 * ease_out((t - own[2]) / 0.25), 4, 'mm'))
    return img

# ---------- all five rounds and the final score ----------
def full_board(img, t, t0, t1, rows, ts, tw):
    """rows: (name, winner); they light up from t0; ts = score shown, tw = winner marked"""
    img = dim(img, 0.72 * ease_out((t - t0) / 0.25)); y0, h = 140, 92; fa, fb = font(MONO, 34), font(BLACK, 52)
    def fn(d, ox, oy):
        for i, (nm, side) in enumerate(rows):
            u = ease_out((t - t0 - 0.12 - i * 0.26) / 0.28)
            if u <= 0: continue
            y = y0 + i * h + oy; a = int(255 * u); x = 250 + ox - (1 - u) * 160; col = SIDE[side]
            d.rectangle([x, y, x + 1420, y + h - 12], fill=(9, 12, 15, int(a * 0.86))); d.rectangle([x, y, x + 12, y + h - 12], fill=col + (a,)); d.text((x + 40, y + (h - 12) / 2), f'ROUND {i + 1}', font=fa, fill=(170, 174, 178, a), anchor='lm')
            d.text((x + 240, y + (h - 12) / 2), nm, font=fb, fill=WHITE + (a,), anchor='lm'); d.text((x + 1390, y + (h - 12) / 2), f'{side} WEEKS', font=fb, fill=col + (a,), anchor='rm')
    img = layer(img, (60, y0 - 8, W - 60, y0 + 5 * h + 10), fn)
    if t >= ts:
        v = back_out((t - ts) / 0.35, 1.3) if t < ts + 0.35 else 1.0; img = board(img, 960, 806, 0.5 + 0.42 * v, 2, 3, alpha=ease_out((t - ts) / 0.2), crown=8 if t >= tw and (t > tw + 1.0 or int((t - tw) * 6) % 2 == 0) else None)
    return img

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
def end_card(img, t, t0, text='NEXT: THE FIRST NIGHT OFF THE TRAIN'):
    img = dim(img, 0.62 * ease_out((t - t0) / 0.5)); u = ease_out((t - t0) / 0.6); n = int(max(0, t - t0 - 0.3) * 26); m = int(max(0, t - t0 - 1.0) * 26)
    def fn(d, ox, oy):
        d.rectangle([150 + ox, 300 + oy, 1046 + ox, 804 + oy], outline=CREAM + (int(190 * u),), width=3); d.ellipse([1300 + ox, 382 + oy, 1640 + ox, 722 + oy], outline=CREAM + (int(190 * u),), width=3)
        d.text((150 + ox, 232 + oy), text[:n], font=font(MONO, 42), fill=GOLD + (255,)); d.text((1470 + ox, 762 + oy), 'SUBSCRIBE'[:m], font=font(MONO, 42), fill=CREAM + (255,), anchor='ma')
    return layer(img, (100, 200, 1800, 860), fn)

# ---------- a number that counts up with the voice ----------
def counter(img, t, t0, t1, n, tdone, text, t2):
    if t < t0 or t >= t1: return img
    u = ease_out((t - t0) / 0.3); out = clamp((t1 - t) / 0.2); img = band(img, u * out, 520); v = int(n * ease_out((t - t0) / max(0.1, tdone - t0))) if t < tdone else n; s = f'{v:,}'; f, g = font(BLACK, 200), font(XBOLD, 72); a = 255 * u * out; w2 = ease_out((t - t2) / 0.3) if t >= t2 else 0
    def fn(d, ox, oy):
        d.rectangle([110 + ox, 632 + oy, 110 + 760 * u + ox, 645 + oy], fill=RED + (int(a),)); words(d, 104 + ox, 650 + oy, s, f, WHITE, a, 6)
        if w2 > 0: words(d, 110 + ox - (1 - w2) * 60, 872 + oy, text, g, GOLD, a * w2, 4)
    return layer(img, (0, 620, W, 970), fn)

# ---------- the poster's words, large and centred over darkened film ----------
def slogan(img, t, t0, t1, lines, t2):
    if t < t0 or t >= t1: return img
    out = clamp((t1 - t) / 0.2); img = dim(img, 0.68 * ease_out((t - t0) / 0.25) * out)
    def fn(d, ox, oy):
        for i, (ln, tt) in enumerate(zip(lines, (t0, t2))):
            if t < tt: continue
            v = ease_out((t - tt) / 0.25); words(d, 960 + ox, 460 + i * 170 + (1 - v) * 40 + oy, ln, fit(ln, BLACK, 128 if i == 0 else 158, 1640), CREAM if i == 0 else GOLD, 255 * v * out, 6, 'mm')
    return layer(img, (0, 340, W, 760), fn)
