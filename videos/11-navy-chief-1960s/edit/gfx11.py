# Video 11 graphics: everything here is new for the channel. Wax-pencil drawings (a potato sack, hammers that sink, a cobra, a globe, a goat, a
# man's outline), a hoist of signal flags between the parts, a projector screen for the admiral's real voice, a liberty card with its box,
# a rising sea, a blindfold, a door that opens, a form for the comment question, a subscribe plate and the end screen.
# Drawing is Pillow + numpy at 1920x1080; times are absolute seconds.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from look11 import *
import look11 as L

# ---------- wax drawings: lists of strokes in small units, placed with a size and a turn ----------
def length(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
def smooth(p, n=60, closed=False):
    """a round line through the points (Catmull-Rom)"""
    p = [tuple(map(float, q)) for q in p]; q = [p[-1]] + p + [p[0], p[1]] if closed else [p[0]] + p + [p[-1]]; m = len(p) if closed else len(p) - 1; out = []
    for i in range(m):
        a, b, c, d = q[i:i + 4]
        for k in range(max(2, n // m)):
            t = k / max(2, n // m); out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [p[0] if closed else p[-1]]
def fine(p, step=14):
    """more points on the straight parts, so that the wax is as thick there as on the curves"""
    out = [p[0]]
    for a, b in zip(p, p[1:]): n = max(1, int(math.dist(a, b) / step)); out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return out
def at(strokes, x, y, s=1.0, rot=0.0):
    strokes = [fine(p) if len(p) < 10 else p for p in strokes]; c, d = math.cos(math.radians(rot)), math.sin(math.radians(rot)); return [[(x + s * (px * c - py * d), y + s * (px * d + py * c)) for px, py in p] for p in strokes]
def arc(cx, cy, rx, ry, a0, a1, n=40): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def sketch(img, t, t0, t1, key, strokes, width=9, speed=2400, col=WAX, gap=.05, dx=0, dy=0, a=1.0, under=0):
    """draws the strokes one after the other, as fast as a hand would; under: a wider dark line below, for bright skies"""
    out = clamp((t1 - t) / .18) * a; s = t0
    if out <= 0: return img
    for i, p in enumerate(strokes):
        d = max(.07, length(p) / speed); u = (t - s) / d
        if u <= 0: break
        if under: draw(img, stroke((key, i, width, 'u'), p, width + under, seed=3 + i), clamp(u), (14, 22, 34), .72 * out, dx, dy)
        draw(img, stroke((key, i, width), p, width, seed=3 + i), clamp(u), col, out, dx, dy); s += d + gap
    return img
def ends(t0, strokes, speed=2400, gap=.05): return t0 + sum(max(.07, length(p) / speed) + gap for p in strokes)

def sack(empty=False):
    """a potato sack on a rope, with a young officer looking out of it; empty: without him"""
    slings = [[(0, -560), (2, -480), (0, -420)], [(0, -420), (-46, -262), (-94, -118)], [(0, -420), (48, -262), (96, -118)]]; cap = [smooth([(-34, -196), (-50, -216), (-30, -236), (2, -240), (32, -234), (50, -214), (34, -196)], 60), smooth([(-34, -196), (0, -188), (34, -196)], 20), smooth([(-26, -190), (0, -176), (28, -190)], 20)]
    head = [smooth([(-29, -188), (-32, -160), (-24, -130)], 20), smooth([(29, -188), (32, -160), (24, -130)], 20), arc(-11, -163, 3, 4, 0, 360, 10), arc(11, -163, 3, 4, 0, 360, 10), [(-9, -145), (11, -146)]]
    bag = [arc(0, -116, 96, 18, 0, 362, 50), smooth([(-96, -114), (-132, -20), (-140, 70), (-116, 160), (-40, 184), (44, 182), (118, 158), (140, 68), (130, -22), (96, -114)], 100)]; return [*bag, *slings] if empty else [*slings, *bag, *head, *cap]
def bag(): return sack(True)
def hammer():
    """a chipping hammer"""
    return [[(-11, -8), (-9, 160), (11, 162), (12, -8)], [(-74, -34), (52, -40), (58, -10), (56, 8), (-70, 2), (-98, -16), (-74, -34)]]
def cobra():
    """a cobra standing up from its coils, hood open"""
    side = [(18, 62), (24, 26), (44, -14), (68, -56), (74, -96), (56, -130), (30, -150), (28, -176), (16, -198), (0, -204)]; hood = smooth([(-x, y) for x, y in side] + [(x, y) for x, y in side[-2::-1]], 110); stripes = [smooth([(-w, y), (0, y + 9), (w, y)], 16) for w, y in ((44, -92), (46, -66), (36, -40), (25, -14), (17, 12))]
    return [hood, arc(-12, -176, 4, 5, 0, 360, 10), arc(12, -176, 4, 5, 0, 360, 10), [(0, -152), (0, -128), (-10, -112)], [(0, -128), (10, -112)], *stripes, arc(0, 92, 92, 30, -70, 262, 50), arc(4, 134, 128, 36, -52, 236, 60), smooth([(84, 164), (150, 176), (206, 150), (224, 118)], 40)]
def goat():
    """head of an old goat, looking left"""
    return [smooth([(60, 70), (64, 0), (40, -52), (-2, -70), (-46, -44), (-96, 10), (-112, 34), (-96, 54), (-58, 50), (-30, 62), (-14, 96)], 90), smooth([(-6, -70), (6, -130), (54, -168), (104, -160)], 40), smooth([(18, -66), (36, -116), (76, -140), (112, -130)], 40), smooth([(46, -44), (92, -52), (110, -32), (62, -20)], 30), arc(-34, -14, 6, 7, 0, 360, 12), smooth([(-62, 52), (-60, 96), (-48, 134), (-34, 98), (-30, 62)], 40)]
def bottle(): return [smooth([(-26, -120), (-26, -76), (-50, -40), (-52, 90), (-44, 104), (44, 104), (52, 90), (50, -40), (26, -76), (26, -120)], 90) + [(-26, -120)], [(-50, 0), (50, -2)]]
def football(): return [smooth([(-110, 0), (-60, -52), (0, -66), (60, -52), (110, 0), (60, 52), (0, 66), (-60, 52)], 90, True), [(-44, -14), (44, -14)], [(-28, -30), (-28, 2)], [(0, -32), (0, 4)], [(28, -30), (28, 2)]]
def globe():
    """the earth with one line all the way around it"""
    return [arc(0, 0, 170, 170, -90, 275, 90), arc(0, 0, 72, 170, -90, 90, 40), arc(0, 0, 72, 170, 90, 270, 40), arc(0, 0, 170, 52, 0, 180, 40)]
def around(): return [smooth([(-214, -46), (-168, 18), (-70, 62), (50, 66), (160, 24), (214, -40), (150, -96), (120, -104)], 90), [(150, -132), (118, -104), (152, -78)]]
def man(shoulder=1.0): return [arc(0, -250, 62, 78, 100, 460, 50), smooth([(-24, -172), (-60, -150), (-150 * shoulder, -118), (-178 * shoulder, -40), (-184 * shoulder, 210)], 60), smooth([(24, -172), (60, -150), (150 * shoulder, -118), (178 * shoulder, -40), (184 * shoulder, 210)], 60)]
def arrow(x0, y0, x1, y1, seed=2, bend=.10, head=34):
    p = line_pts(x0, y0, x1, y1, seed, bend, 40); a = math.atan2(p[-1][1] - p[-6][1], p[-1][0] - p[-6][0]); return [p, [(x1 - head * math.cos(a - .55), y1 - head * math.sin(a - .55)), (x1, y1), (x1 - head * math.cos(a + .55), y1 - head * math.sin(a + .55))]]
def dashed(strokes, on=26, off=18):
    out = []
    for p in strokes:
        run, d, pen = [p[0]], 0.0, True
        for a, b in zip(p, p[1:]):
            d += math.dist(a, b)
            if pen: run.append(b)
            if d > (on if pen else off):
                if pen and len(run) > 1: out.append(run)
                run, d, pen = [b], 0.0, not pen
        if pen and len(run) > 1: out.append(run)
    return out
def tether():
    """a lookout on deck, hooked to a rail with a short line"""
    return [arc(0, -232, 30, 36, 90, 450, 40), smooth([(-46, -178), (-22, -192), (22, -192), (46, -178)], 20), [(-46, -178), (-42, -60)], [(46, -178), (42, -60)], [(-46, -176), (-74, -110), (-56, -56)], [(46, -176), (76, -118), (34, -150)], [(-42, -60), (-38, 118), (-62, 124)], [(42, -60), (40, 118), (66, 122)], [(-3, -40), (-8, 116)], [(3, -40), (8, 116)],
            smooth([(-44, -66), (0, -58), (44, -66)], 20), smooth([(44, -64), (96, -46), (112, 30), (104, 136)], 40), arc(104, 140, 9, 9, 0, 360, 14), line_pts(-230, 142, 250, 138, 5, .01, 40), [(-190, 142), (-190, 172)], [(-30, 141), (-30, 172)], [(190, 139), (190, 170)]]
def oldgoat():
    """the old goat, with a chief's cap on"""
    g = goat(); return [*g, smooth([(-40, -62), (-62, -96), (-30, -128), (30, -128), (70, -98), (46, -56)], 60), smooth([(-42, -62), (0, -74), (48, -56)], 20), smooth([(-46, -58), (-66, -44), (-30, -46), (2, -62)], 24), [(2, -112), (2, -88)], smooth([(-9, -95), (2, -86), (13, -95)], 12), [(-6, -106), (10, -106)]]
ART = dict(sack=sack, bag=bag, hammer=hammer, cobra=cobra, goat=goat, bottle=bottle, football=football, globe=globe, around=around, man=man, tether=tether, oldgoat=oldgoat)
def art(img, t, t0, t1, what, x=0, y=0, s=1.0, rot=0, width=9, speed=2400, col=WAX, dash=False, dark=0.0, r=230, sway=0.0, gap=.05, under=0, track=None, label=None):
    """one of the wax drawings; sway: hangs and swings a little (pixels); track: [(time, x, y, size), ...] it stays on something that moves in the film; label: (word, size, height, time) written on it"""
    if t < t0 or t > t1: return img
    if track:
        i = next((i for i in range(len(track) - 1) if track[i][0] <= t < track[i + 1][0]), 0 if t < track[0][0] else len(track) - 2); a, b = track[i], track[i + 1]; u = clamp((t - a[0]) / (b[0] - a[0])); X, Y, s = (lerp(a[k], b[k], u) for k in (1, 2, 3)); q = round(s / .02) * .02; k = (what, 'tr', round(q, 2), rot)
        if k not in _art: _art[k] = at(ART[what](), 0, 0, q, rot)
        img = sketch(img, t, t0, t1, k, _art[k], width, speed, col, gap, int(X), int(Y), under=under)
        return written(img, t, label[3], t1, [(label[0], None, None)], X, Y + label[2] * s, int(label[1] * s), align='c', dark=0, cps=26) if label else img
    k = (what, x, y, s, rot, dash); q = _art.get(k)
    if q is None: q = at(ART[what](), x, y, s, rot); q = _art[k] = dashed(q) if dash else q
    if dark: img = shade(img, (x - r * s, y - r * s, x + r * s, y + r * s), dark * ease_out((t - t0) / .3) * clamp((t1 - t) / .18), 60)
    img = sketch(img, t, t0, t1, k, q, width, speed, col, gap, int(sway * math.sin(2.1 * (t - t0))), int(.3 * sway * math.sin(4.2 * (t - t0))), under=under)
    return written(img, t, label[3], t1, [(label[0], None, None)], x, y + label[2] * s, int(label[1] * s), align='c', dark=0, cps=26) if label else img
_art = {}
def ring(img, t, t0, t1, cx, cy, rx, ry, seed=1, width=11, dur=.55, col=WAX, to=None, note=None, nx=0, ny=0, size=64, tn=None, align='l'):
    """the hand-drawn ring around the chief; to: (dx, dy) it travels with the picture until t1; note: a word written beside it"""
    if t < t0 or t > t1: return img
    u = (t - t0) / max(.01, t1 - t0); dx, dy = (int(to[0] * u), int(to[1] * u)) if to else (0, 0); draw(img, stroke(('ring', cx, cy, rx, ry, seed, width), ring_pts(cx, cy, rx, ry, seed), width, seed), clamp((t - t0) / dur), col, clamp((t1 - t) / .15), dx, dy)
    if note: img = written(img, t, tn or t0 + dur, t1, [(note, None, col)], nx + dx, ny + dy, size, align=align, cps=22, dark=.35)
    return img
def point(img, t, t0, t1, x0, y0, x1, y1, note=None, size=64, nx=None, ny=None, align='l', seed=2, bend=.10, width=9, col=WAX):
    """an arrow, and the word it belongs to"""
    if t < t0 or t > t1: return img
    k = ('arrow', x0, y0, x1, y1, seed)
    if note: img = written(img, t, t0, t1, [(note, None, col)], x0 if nx is None else nx, y0 if ny is None else ny, size, align=align, cps=24, dark=.4)
    return sketch(img, t, t0 + (len(note) / 24 if note else 0), t1, k, arrow(x0, y0, x1, y1, seed, bend), width, 2200, col)

# ---------- signal flags on a halyard, between the parts ----------
WH, BL, RE, YE, BK = (238, 236, 228), (30, 66, 150), (200, 38, 44), (246, 200, 44), (28, 28, 30)
def flag_art(c):
    w, h = 300, 216; im = Image.new('RGB', (w, h), WH); d = ImageDraw.Draw(im); R = lambda a, b, e, f, k: d.rectangle([a * w, b * h, e * w - 1, f * h - 1], fill=k)
    if c == 'W': R(0, 0, 1, 1, BL); R(1 / 6, 1 / 5, 5 / 6, 4 / 5, WH); R(1 / 3, 2 / 5, 2 / 3, 3 / 5, RE)
    elif c == 'O': d.polygon([(0, 0), (w, 0), (w, h)], fill=RE); d.polygon([(0, 0), (0, h), (w, h)], fill=YE)
    elif c == 'R': R(0, 0, 1, 1, RE); R(.41, 0, .59, 1, YE); R(0, .38, 1, .62, YE)
    elif c == 'K': R(0, 0, .5, 1, YE); R(.5, 0, 1, 1, BL)
    elif c == 'C': [R(0, i / 5, 1, (i + 1) / 5, k) for i, k in enumerate((BL, WH, RE, WH, BL))]
    elif c == 'A': R(.45, 0, 1, 1, BL)
    elif c == 'D': R(0, 0, 1, 1, YE); R(0, .25, 1, .75, BL)
    elif c == 'G': [R(i / 6, 0, (i + 1) / 6, 1, (YE, BL)[i % 2]) for i in range(6)]
    elif c == 'T': [R(i / 3, 0, (i + 1) / 3, 1, k) for i, k in enumerate((RE, WH, BL))]
    elif c == 'F': d.polygon([(w / 2, 0), (w, h / 2), (w / 2, h), (0, h / 2)], fill=RE)
    elif c == 'E': R(0, 0, 1, .5, BL); R(0, .5, 1, 1, RE)
    elif c == 'L': R(0, 0, .5, .5, YE); R(.5, 0, 1, .5, BK); R(0, .5, .5, 1, BK); R(.5, .5, 1, 1, YE)
    elif c == 'M': R(0, 0, 1, 1, BL); d.line([(0, 0), (w, h)], fill=WH, width=44); d.line([(0, h), (w, 0)], fill=WH, width=44)
    m = Image.new('L', (w, h), 255)
    if c == 'A': ImageDraw.Draw(m).polygon([(w, 0), (w * .74, h / 2), (w, h)], fill=0)
    n = (noise(w, h, 3, 21) - .5) * 14; a = (np.asarray(im, np.float32) + n[..., None]).clip(0, 255); return np.dstack([a, np.asarray(m, np.float32)])
_fl = {}
def flutter(c, t, ph, w=188, h=135):
    """the flag in the wind: every column moves up and down, more towards the free end, and the folds are lighter and darker"""
    if c not in _fl: _fl[c] = flag_art(c)
    a = _fl[c]; H0, W0 = a.shape[:2]; x = np.arange(w); f = x / w; amp = 15 * f ** .8; wv = 2 * np.pi * (1.15 * f - 1.75 * t) + ph; off = amp * np.sin(wv) + 5 * f * np.sin(2.3 * t + ph); sh = 1 + .20 * f ** .5 * np.cos(wv); pad = 24
    yy = (np.arange(h + 2 * pad)[:, None] - pad - off[None]) / h; ok = (yy >= 0) & (yy < 1); xs = np.clip((f * W0).astype(int), 0, W0 - 1)[None].repeat(h + 2 * pad, 0); ys = np.clip((yy * H0).astype(int), 0, H0 - 1); q = a[ys, xs]; e = np.clip(np.minimum(yy, 1 - yy) * h / 1.5, 0, 1); return (q[..., :3] * sh[None, :, None]).clip(0, 255).astype(np.uint8), q[..., 3] / 255 * ok * e, pad
def flags(img, t, t0, t1, word, x=1560, top=120):
    """four flags go up on a line at the right, wave, and are hauled up out of the picture"""
    if t < t0 or t > t1: return img
    n = len(word); step = 172; rise = ease_out((t - t0) / .55); go = ease_in((t - t1 + .45) / .45); y0 = lerp(H + 40, top, rise) - go * (H + 200); img = shade(img, (x - 10, 60, x + 200, H - 60), .34 * rise * (1 - go), 90); d = ImageDraw.Draw(img); d.line([(x - 8, 0), (x - 8, H)], fill=(196, 190, 172), width=5); d.line([(x - 5, 0), (x - 5, H)], fill=(96, 92, 82), width=2)
    for i, c in enumerate(word):
        y = int(y0 + i * step)
        if y > H + 60 or y < -240: continue
        rgb, m, pad = flutter(c, t, i * .9); im = Image.fromarray(rgb); k = Image.fromarray((m * 255).astype(np.uint8)); img.paste((0, 0, 0), (x + 5, y - pad + 9), k.point(lambda v: int(v * .4))); img.paste(im, (x, y - pad), k)
    return img

# ---------- the projector screen: the admiral's real voice ----------
SX, SY, SWI, SHE = 384, 34, 1152, 864
_scr = {}
def screen(pic, t, t0, fi):
    """the 4:3 film picture on a small screen in a dark room, with the lamp's flicker"""
    if 'mask' not in _scr:
        q = 3; m = Image.new('L', (SWI * q, SHE * q)); ImageDraw.Draw(m).rounded_rectangle([0, 0, SWI * q - 1, SHE * q - 1], 46 * q, fill=255); m = m.resize((SWI, SHE), Image.LANCZOS); y, x = np.mgrid[0:SHE, 0:SWI].astype(np.float32); d = np.sqrt(((x - SWI / 2) / (SWI / 2)) ** 2 + ((y - SHE / 2) / (SHE / 2)) ** 2); _scr['mask'] = m; _scr['fall'] = Image.merge('RGB', [Image.fromarray((255 * (1 - .30 * np.clip(d - .45, 0, 1) ** 1.6)).astype(np.uint8))] * 3)
        g = Image.new('L', (W // 8, H // 8)); ImageDraw.Draw(g).rounded_rectangle([(SX - 30) // 8, (SY - 20) // 8, (SX + SWI + 30) // 8, (SY + SHE + 40) // 8], 8, fill=150); g = np.asarray(g.filter(ImageFilter.GaussianBlur(17)).resize((W, H), Image.BICUBIC), np.float32) / 255; _scr['glow'] = g
    r = np.random.default_rng(fi); f = 1 + .018 * r.normal() + .016 * math.sin(t * 21); u = ease_out((t - t0) / .5) if t - t0 < .5 else 1.0; b = np.asarray(pic.resize((16, 12), Image.BOX), np.float32).mean((0, 1)); wall = np.float32([15, 14, 14])[None, None] + _scr['glow'][..., None] * b[None, None] * .30 * f * u; out = Image.fromarray(wall.clip(0, 255).astype(np.uint8))
    p = ImageChops.multiply(pic.resize((SWI, SHE), Image.BICUBIC), _scr['fall']).point([int(clamp(i * f * (.25 + .75 * u), 0, 255)) for i in range(256)] * 3); jy = int(round(1.2 * r.normal() * .5)); out.paste(p, (SX, SY + jy), _scr['mask']); return out
def lamp(img, t, t0, t1, head=('HIS REAL', 'VOICE'), sub='1972'):
    """the painted words left of the screen"""
    if t < t0: return img
    a = [(h, t0 + .25 + .22 * i, None) for i, h in enumerate(head)] + [(sub, t0 + .25 + .22 * len(head), WAX)]; return painted(img, t, t0, t1, a, x=358, y=70, size=62, gap=1.12, align='r', maxw=310, dark=0, sweep=.25)
def wave(img, t, t0, t1, env, fps=48):
    """the sound of the voice as a row of bars; the middle is now. env: loudness 0..1, 48 times a second from t0"""
    if t < t0 or t > t1: return img
    a = ease_out((t - t0) / .4) * clamp((t1 - t) / .2); d = ImageDraw.Draw(img, 'RGBA'); k = int((t - t0) * fps); cx, cy, n = W // 2, 914, 78
    for i in range(-n, n + 1):
        j = k + i; v = env[j] if 0 <= j < len(env) else 0; h = 2 + 20 * v; x = cx + i * 7; past = i <= 0; col = (WAX if past else (150, 148, 140)) + (int(255 * a * (1 - abs(i) / (n + 14)) ** .8),); d.rectangle([x - 2, cy - h, x + 1, cy + h], fill=col)
    return img
def spoken(img, t, t0, t1, lines, full_pic=None):
    """what he says, big; every word lights up when he says it. lines: [(start, end, [(word, time), ...]), ...]"""
    full_pic = any(a <= t < b for a, b in full_pic or ())
    for a, b, ws in lines:
        if not a - .12 <= t < b: continue
        f = font(PLAIN, 54); sp = f.getlength(' '); rows, run, w = [], [], 0
        full = sum(f.getlength(x) + sp for x, _ in ws); lim = 1500 if full < 1500 else full / 2 + 130
        for x, tt in ws:
            q = f.getlength(x)
            if run and w + q > lim: rows.append((run, w - sp)); run, w = [], 0
            run.append((x, tt, w)); w += q + sp
        rows.append((run, w - sp)); y = 940 if len(rows) > 1 else 972; al = clamp((t - a + .12) / .12) * clamp((b - t) / .10); lay = Image.new('RGBA', (W, 150)); d = ImageDraw.Draw(lay)
        for r, (run, w) in enumerate(rows):
            for x, tt, xx in run:
                on = clamp((t - tt + .04) / .10); c = tuple(int(lerp(p, q, on)) for p, q in zip((132, 130, 124), (250, 247, 238))); X, Y = (W - w) / 2 + xx, r * 66 + (y - 940); d.text((X + 2, Y + 3), x, font=f, fill=(0, 0, 0, int(200 * al))); d.text((X, Y), x, font=f, fill=c + (int(255 * al),))
        if full_pic: img = shade(img, (W / 2 - max(w for _, w in rows) / 2, y, W / 2 + max(w for _, w in rows) / 2, y + 66 * len(rows)), .72 * al, 46)
        img.paste(lay, (0, 938), lay)
    return img

# ---------- the liberty card (a drawing, and labelled as one) ----------
CARD_W, CARD_H = 700, 400
_cd = {}
def card_img():
    if 'card' not in _cd:
        w, h = CARD_W, CARD_H; im = Image.new('RGB', (w, h), (222, 214, 184)); d = ImageDraw.Draw(im); ink = (44, 50, 66); d.rectangle([16, 16, w - 17, h - 17], outline=ink, width=3); d.rectangle([23, 23, w - 24, h - 24], outline=ink, width=1); d.text((w / 2, 38), 'LIBERTY CARD', font=font(SIGN, 62), fill=ink, anchor='ma')
        for y, a, b in ((150, 'NAME', 'You'), (212, 'RATE', 'Seaman'), (274, 'SHIP', 'U.S.S.')): d.text((44, y), a, font=font(SIGN, 26), fill=ink); d.line([(190, y + 34), (w - 44, y + 34)], fill=ink, width=2); d.text((204, y - 14), b, font=font(PEN, 46), fill=(30, 44, 110))
        d.text((w / 2, 338), 'RETURN THIS CARD WHEN YOU COME BACK', font=font(SIGN, 22), fill=ink, anchor='ma'); n = (noise(w, h, 30, 5) - .5) * 24 + (noise(w, h, 2, 6) - .5) * 12; im = Image.fromarray((np.asarray(im, np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)); m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 16, fill=255); _cd['card'] = im.convert('RGBA'); _cd['card'].putalpha(m)
    return _cd['card']
def lay_card(img, cx, cy, rot, s=1.0, a=1.0, clip=None):
    """clip: the card is only seen above this line (it goes into the box)"""
    k = ('lay', round(rot, 1), round(s, 3))
    if k not in _cd: _cd[k] = card_img().resize((int(CARD_W * s), int(CARD_H * s)), Image.LANCZOS).rotate(rot, Image.BICUBIC, expand=True)
    c = _cd[k]; m = c.getchannel('A'); x, y = int(cx - c.width / 2), int(cy - c.height / 2)
    if clip is not None: q = max(0, min(c.height, int(clip - y))); m = m.copy(); m.paste(0, (0, q, c.width, c.height))
    if a < 1: m = m.point(lambda v: int(v * a))
    sh = m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .55)); img.paste((0, 0, 0), (x + 10, y + 16), sh); img.paste(c, (x, y), m); return img
def card(img, t, t0, t1, x=1330, y=440, rot=-6.0, s=1.0, come='down', go=None, cross=None, dark=.35, note=True):
    """the card comes in from above and lies there; go='away': it slides off to the right; cross: time at which the wax pencil crosses it out"""
    if t < t0 or t > t1: return img
    u = ease_out((t - t0) / .34); img = shade(img, (x - 330 * s, y - 190 * s, x + 330 * s, y + 190 * s), dark * u * clamp((t1 - t) / .2), 80); g = ease_in((t - t1 + .4) / .4) if go else 0; X, Y = x + g * 1100, lerp(y - 760, y, u) if come == 'down' else y; r = round(lerp(rot - 14, rot, u) + 16 * g, 1); img = lay_card(img, X, Y, r, s, 1.0 if go else clamp((t1 - t) / .12))
    if note and t > t0 + .3: img = written(img, t, t0 + .3, t1, [('(our drawing)', None, None)], x - 40 * s, y + 236 * s, 46, align='c', dark=.55, cps=30, path=PEN)
    if cross: k = ('cross', x, y, s); q = [line_pts(x - 330 * s, y - 170 * s, x + 330 * s, y + 175 * s, 4, .015), line_pts(x + 320 * s, y - 185 * s, x - 325 * s, y + 165 * s, 7, .015)]; img = sketch(img, t, cross, t1, k, q, 17, 3000, LEAD_)
    return img
LEAD_ = (226, 62, 40)
def outline(img, t, t0, t1, x=1330, y=440, rot=-6.0, s=1.0, mark='?'):
    """only the outline of the card, in wax: how big it was, or where it should be"""
    if t < t0 or t > t1: return img
    w, h = CARD_W * s / 2, CARD_H * s / 2; q = at([smooth([(-w, -h + 18), (-w + 16, -h), (0, -h - 4), (w - 14, -h + 2), (w, -h + 20), (w + 3, 0), (w - 2, h - 16), (w - 18, h), (0, h + 4), (-w + 18, h - 2), (-w - 2, h - 20), (-w, 0)], 120, True)], x, y, 1, rot); img = shade(img, (x - w, y - h, x + w, y + h), .35 * ease_out((t - t0) / .3) * clamp((t1 - t) / .2), 60); img = sketch(img, t, t0, t1, ('outl', x, y, s, rot), q, 10, 3000)
    return written(img, t, t0 + .7, t1, [(mark, None, None)], x, y - 150 * s, int(240 * s), align='c', dark=0, cps=8) if mark else img
BOX = (980, 640, 1700, 1010)
def box(img, t, t0, t1, gone=None, drop=None):
    """a gray steel box with a slot; drop: a card falls in; gone: the box is pulled away and leaves only its outline"""
    if t < t0 or t > t1: return img
    x0, y0, x1, y1 = BOX; u = ease_out((t - t0) / .3); a = clamp((t1 - t) / .15); g = ease_in((t - gone) / .30) if gone and t > gone else 0; img = shade(img, (x0, y0 - 60, x1, y1), .45 * u * a, 70); slot = y0 + 58
    if 'box' not in _cd:
        w, h = x1 - x0, y1 - y0; b = Image.new('RGB', (w, h), (104, 114, 120)); n = (noise(w, h, 34, 12) - .5) * 26 + (noise(w, h, 2, 13) - .5) * 12; b = Image.fromarray((np.asarray(b, np.float32) + n[..., None] + np.linspace(16, -18, h)[:, None, None]).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(b); d.rectangle([0, 0, w - 1, h - 1], outline=(52, 58, 62), width=5); d.rounded_rectangle([90, 44, w - 90, 70], 12, fill=(12, 13, 14)); d.line([(94, 71), (w - 94, 71)], fill=(168, 176, 180), width=2); [d.ellipse([q - 9, r - 9, q + 9, r + 9], fill=(74, 82, 88), outline=(44, 48, 52)) for q in (26, w - 27) for r in (26, h - 27)]; d.text((w / 2, 120), 'LIBERTY', font=font(STENCIL, 108), fill=(28, 30, 30), anchor='ma'); d.text((w / 2, 226), 'CARDS', font=font(STENCIL, 108), fill=(28, 30, 30), anchor='ma'); _cd['box'] = b
    dx = int(g * 1100); m = Image.new('L', _cd['box'].size, int(255 * u * a))
    if g < 1: img.paste((0, 0, 0), (x0 + 12 + dx, y0 + 18), m.point(lambda v: int(v * .45))); img.paste(_cd['box'], (x0 + dx, y0 + int((1 - u) * 60)), m)
    if drop and drop <= t: v = ease_in((t - drop) / .42); img = lay_card(img, (x0 + x1) / 2, lerp(-240, slot + 190, v), round(lerp(-9, 0, clamp(v * 1.3)), 1), .72, 1.0, slot) if v < 1 else img
    if gone and t > gone + .12: img = sketch(img, t, gone + .14, t1, 'boxline', [smooth([(x0, y0 + 20), (x0 + 20, y0), ((x0 + x1) / 2, y0 - 5), (x1 - 20, y0), (x1, y0 + 20), (x1 + 4, (y0 + y1) / 2), (x1, y1 - 20), (x1 - 20, y1), ((x0 + x1) / 2, y1 + 4), (x0 + 20, y1), (x0, y1 - 20), (x0 - 4, (y0 + y1) / 2)], 120, True)], 12, 7600)
    return img

# ---------- counting in wax ----------
def tally(img, t, t0, t1, n, x=150, y=360, s=1.0, dur=1.4, col=WAX, dark=.5):
    """n strokes, every fifth one across the four before it"""
    if t < t0 or t > t1: return img
    q = []
    for i in range(n):
        g, k = divmod(i, 5); X = x + g * 300 * s
        q.append(line_pts(X + k * 46 * s, y, X + k * 46 * s - 8 * s, y + 190 * s, 5 + i, .02, 20) if k < 4 else line_pts(X - 34 * s, y + 150 * s, X + 176 * s, y + 36 * s, 5 + i, .02, 20))
    w = ((n + 4) // 5) * 300 * s; img = shade(img, (x - 30, y - 10, x + w - 60, y + 200 * s), dark * ease_out((t - t0) / .3) * clamp((t1 - t) / .18), 60)
    for i, p in enumerate(q):
        a = t0 + dur * i / n
        if t >= a: draw(img, stroke(('tally', x, y, s, i), p, 13 * s, 5 + i), clamp((t - a) / .09), col, clamp((t1 - t) / .18))
    return img
def hammers(img, t, t0, t1, times, tl=None, head='HAMMERS THAT FLOATED:', count='0', xs=(560, 1090, 1480), deep=.0, tc=None):
    """wax hammers fall into the water and sink, turning slowly; tl: time of the painted score"""
    if t < t0 or t > t1: return img
    a = clamp((t1 - t) / .2)
    for i, tt in enumerate(times):
        if t < tt: continue
        e = t - tt; fall = .32; y = lerp(-160, 330, ease_in(e / fall)) if e < fall else 330 + 118 * (e - fall) ** .92 * (1 + .12 * i); r = int(round((-30 + 46 * i + (70 * (1 if i % 2 else -1)) * (1 - math.exp(-e / 2.2)) + 5 * math.sin(e * 2)) / 4)) * 4; x = xs[i % len(xs)] + 26 * math.sin(e * 1.4 + i) * min(1, e); k = ('ham', r); q = _art.get(k)
        if q is None: q = _art[k] = [(stroke(('hamu', r, j), p, 27, 3 + j), stroke(('ham', r, j), p, 15, 3 + j)) for j, p in enumerate(at(hammer(), 0, 0, 1.30, r))]
        v = a * (1 if y < 330 else clamp(1 - (y - 330) / 1050)); [draw(img, s_, 1, c_, v * w_, int(x), int(y)) for i_, (c_, w_) in enumerate((((10, 20, 40), .62), (WAX, 1))) for s_ in (z_[i_] for z_ in q)]
        if e > fall:
            d = ImageDraw.Draw(img, 'RGBA')
            for b in range(7):          # bubbles
                ph = (e - fall) * (.9 + .13 * b) - .22 * b
                if 0 < ph < 1.6: bx, by = x + 22 * math.sin(3 * ph + b) + 9 * (b - 3), y - 30 - 190 * ph; rr = 4 + (b * 5) % 7; d.ellipse([bx - rr, by - rr, bx + rr, by + rr], outline=PAINT + (int(230 * a * (1 - ph / 1.6)),), width=4)
    if tl and t >= tl: img = painted(img, t, tl, t1, [(head, tl, None)], x=110, y=70, size=84, dark=.72); img = written(img, t, tc or tl + .5, t1, [(count, None, None)], 118 + font(STENCIL, 84).getlength(head) + 28, 30, 150, dark=0, cps=6)
    return img
def heights(img, t, t0, t1, marks, x=168, y0=1010, foot=560, low=5.0):
    """a ruler on the wall, from five feet up; marks: (feet as a number, label, time)"""
    if t < t0 or t > t1: return img
    Y = lambda f: y0 - (f - low) * foot; top = Y(6.62); img = shade(img, (x - 60, top, x + 420, y0), .45 * ease_out((t - t0) / .3) * clamp((t1 - t) / .18), 80); img = sketch(img, t, t0, t1, ('ruler', x, y0), [line_pts(x, y0 + 40, x, top, 3, .004)], 10, 4200)
    for k in range(0, 20):
        f = low + k / 12; tt = t0 + .3 * k / 20
        if t > tt and f <= 6.6: big = k % 12 == 0; draw(img, stroke(('tick', x, k, y0), line_pts(x, Y(f), x + (110 if big else 60 if k % 6 == 0 else 34), Y(f), k, .02, 12), 10 if big else 6, k), 1, WAX, clamp((t1 - t) / .18))
    for n in (5, 6): img = written(img, t, t0 + .3, t1, [(str(n) + "'", None, None)], x - 104, Y(n) - 56, 76, dark=0, cps=30)
    for f, lab, tt in marks:
        if t >= tt: img = sketch(img, t, tt, t1, ('mark', x, f, y0), [line_pts(x, Y(f), x + 150, Y(f) - 2, 4, .02)], 16, 2600); img = written(img, t, tt + .1, t1, [(lab, None, None)], x + 170, Y(f) - 80, 116, dark=0, cps=18)
    return img
def total(img, t, t0, t1, ta, tb, tc, td=None, x=200, y=190):
    """1960 - 20 = 1940, written out; td: Pearl Harbor comes in below"""
    if t < t0 or t > t1: return img
    img = shade(img, (x - 20, y, x + 520, y + 470), .50 * ease_out((t - t0) / .3) * clamp((t1 - t) / .18), 90); r = lambda s, a, yy: written(img, t, a, t1, [(s, None, None)], x + 480, yy, 170, align='r', dark=0, cps=14)
    img = r('1960', ta, y - 30)
    if t >= tb: img = r('- 20', tb, y + 120)
    if t >= tc - .25: img = sketch(img, t, tc - .25, t1, ('sumline', x, y), [line_pts(x + 20, y + 318, x + 500, y + 312, 5, .012)], 12, 2600)
    if t >= tc: img = r('1940', tc, y + 306)
    return painted(img, t, td, t1, [('PEARL HARBOR:', td, None), ('DECEMBER 1941', td + .3, WAX)], x=1000, y=500, size=92, dark=.5) if td and t >= td else img
def form(img, t, t0, t1, rows, x=130, y=600, size=84, gap=1.42, w=760, dark=.55):
    """painted questions with empty lines to fill in. rows: (text, time)"""
    if t < t0 or t > t1: return img
    img = painted(img, t, t0, t1, [(a, b, None) for a, b in rows], x=x, y=y, size=size, gap=gap, dark=dark, sweep=.28)
    f = font(STENCIL, size); X = x + max(f.getlength(a) for a, _ in rows) + 34
    for i, (a, b) in enumerate(rows):
        yy = y + i * int(size * gap) + size * .93
        if t > b + .2: draw(img, stroke(('fill', x, y, i), line_pts(X, yy, X + w, yy + (-1) ** i * 4, 3 + i, .006, 60), 9, 3 + i), clamp((t - b - .2) / .35), WAX, clamp((t1 - t) / .18))
    return img

# ---------- the sea comes up, and the blindfold ----------
_sea = {}
def water(img, t, t0, t1, steps, marks=()):
    """dark water rises into the picture. steps: (time, height 0..1 of the frame); marks: (height, word, time)"""
    if t < t0: return img
    lv = 0.0
    for (a, h0), (b, h1) in zip([(t0, 0.0)] + list(steps), list(steps) + [(1e9, steps[-1][1])]):
        if t >= a: lv = lerp(h0, h1, ease((t - a) / max(.05, min(1.3, b - a)))) if b < 1e8 else h0
    lv = 0.0; prev = 0.0
    for a, h in steps:
        if t >= a: lv = lerp(prev, h, ease((t - a) / 1.15)); prev = h
    y = H * (1 - lv) + 10 * math.sin(1.3 * t); x = np.arange(W, dtype=np.float32); edge = y + 13 * np.sin(x / 170 + 1.9 * t) + 7 * np.sin(x / 63 - 2.7 * t) + 4 * np.sin(x / 27 + 4.1 * t); top = max(0, int(edge.min()) - 6)
    if top >= H: return img
    yy = np.arange(top, H, dtype=np.float32)[:, None]; m = np.clip((yy - edge[None]) / 2.5, 0, 1); a = np.asarray(img.crop((0, top, W, H)), np.float32); depth = np.clip((yy - edge[None]) / 520, 0, 1); k = (.62 + .30 * depth) * m; col = np.float32([10, 30, 38]) * (1 - .55 * depth[..., None]); out = a * (1 - k[..., None]) + col * k[..., None]
    foam = np.exp(-((yy - edge[None] - 3) / 5.0) ** 2) * (.45 + .55 * np.clip((noise(W, H, 14, 31)[top:H] - .35) * 3, 0, 1)); out += foam[..., None] * np.float32([150, 168, 170]) * .75; img.paste(Image.fromarray(out.clip(0, 255).astype(np.uint8)), (0, top))
    for h, w, tt in marks:
        if t >= tt: Y = int(H * (1 - h)); img = sketch(img, t, tt, t1, ('lvl', h), [line_pts(1120, Y, 1250, Y - 2, 4, .02)], 12, 2400); img = written(img, t, tt + .06, t1, [(w, None, None)], 1274, Y - 58, 78, dark=0, cps=22)
    return img
def blindfold(img, t, t0, t1):
    """a cloth over the eyes: folds and weave, and only a thin strip of light is left at the bottom"""
    u = ease((t - t0) / .28) * ease((t1 - t) / .22)
    if u <= 0: return img
    if 'cloth' not in _sea:
        x = np.arange(-24, W + 24, dtype=np.float32)[None]; y = np.arange(-24, H + 24, dtype=np.float32)[:, None]; Q, R = W + 48, H + 48; low = noise(Q, R, 420, 42); ph = y / 74 + 1.15 * np.sin(x / 430 + .8) + 2.6 * low; fold = .5 + .5 * np.sin(ph); fold = fold ** 1.7 * (.55 + .45 * noise(Q, R, 260, 44)); weave = .5 * np.sin(x * 1.25) * np.sin(y * 1.25) + (noise(Q, R, 2, 41) - .5)
        c = (17 + 35 * fold + 6 * weave) * (1 - .45 * np.clip(np.hypot((x - W / 2) / W, (y - H * .55) / H) * 1.5 - .25, 0, 1)); e = H - 96 + 30 * np.sin(x / 260 + .6); rim = np.exp(-np.clip((e - y) / 30, 0, 9)); _sea['cloth'] = (np.dstack([c * .96 + 34 * rim, c * .93 + 28 * rim, c * 1.10 + 22 * rim]).clip(0, 255).astype(np.uint8), np.clip((e - y) / 20, 0, 1))
    c, m = _sea['cloth']; b = img.resize((W // 10, H // 10), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC) if u > .5 else img; b = b.copy(); b.paste(Image.fromarray(c), (int(5 * math.sin(1.7 * t)) - 24, int((1 - u) * -H + 6 * math.sin(2.6 * t)) - 24), Image.fromarray((m * 255).astype(np.uint8))); return b
def night(img, a):
    """day film as night (always said in the notes): dark, little colour, cold"""
    if a <= 0: return img
    g = img.convert('L'); q = Image.merge('RGB', (g, g, g)); m = Image.blend(img, q, .62 * a); r = 1 - a; return Image.merge('RGB', [c.point([int(255 * (i / 255) ** (1 + .75 * a) * (r + a * k)) for i in range(256)]) for c, k in zip(m.split(), (.40, .52, .68))])
def fog(img, t, a, seed=51):
    """drifting fog in front of the picture"""
    if a <= 0: return img
    if seed not in _sea: _sea[seed] = np.asarray(Image.fromarray(((.6 * noise(W * 2, H, 520, seed) + .4 * noise(W * 2, H, 190, seed + 1)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24)), np.float32) / 255
    f = _sea[seed]; x = int(t * 34) % W; q = f[:, x:x + W]; m = np.clip((q - .28) * 1.7, 0, 1) * a; img = img.copy(); img.paste((70, 80, 88), (0, 0), Image.fromarray((m * 215).astype(np.uint8))); return img

# ---------- through the door ----------
# the opening of the steel door in the film of USS Braine at 5:31.6, in pixels of the 1440x1080 picture
OPENING = [(581, 22), (640, 12), (688, 36), (711, 96), (716, 200), (712, 420), (706, 640), (704, 860), (692, 922), (650, 962), (590, 978), (584, 900), (579, 600), (579, 300)]
_door = {}
def door_mask(w=1440, h=1080):
    if 'm' not in _door: q = Image.new('L', (w * 2, h * 2), 255); ImageDraw.Draw(q).polygon([(2 * x, 2 * y) for x, y in OPENING], fill=0); _door['m'] = q.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
    return _door['m']
def through(img, t, t0, t1, door=None, z0=1.10, x=.35, y=.40, hold=.42):
    """the steel door stands open, the room behind it shows in the opening, then we walk in. door: the graded film picture (1440x1080)"""
    if door is None or t >= t1: return img
    u = clamp((t - t0 - hold) / (t1 - t0 - hold)); k = u * u * (1.6 - .6 * u); z = z0 * math.exp(k * math.log(14 / z0)); cw = 1440 / z; ch = cw * 9 / 16; w0 = 1440 / z0; h0 = w0 * 9 / 16; q = ease(min(1, u * 1.7)); cx = lerp((1440 - w0) * x + w0 / 2, 646, q); cy = lerp((1080 - h0) * y + h0 / 2, 520, q); bx = (clamp(cx - cw / 2, 0, 1440 - cw), clamp(cy - ch / 2, 0, 1080 - ch)); box = (*bx, bx[0] + cw, bx[1] + ch)
    d = door.resize((W, H), Image.BICUBIC, box=box); m = door_mask().resize((W, H), Image.BICUBIC, box=box)
    if u > 0: d = dim(d, .55 * k)
    inner = dim(img, .30 * (1 - k)); inner.paste(d, (0, 0), m); return inner

# ---------- subscribe, and the end screen ----------
def subscribe(img, t, t0, t1, tr=None):
    """a big yellow ship's plate, and the wax pencil goes around it"""
    if t < t0 or t > t1: return img
    if 'sub' not in _cd:
        w, h = 760, 176; q = Image.new('RGB', (w, h), PLATE); n = (noise(w, h, 40, 8) - .5) * 28 + (noise(w, h, 2, 9) - .5) * 10; q = Image.fromarray((np.asarray(q, np.float32) + n[..., None]).clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(q); d.rounded_rectangle([9, 9, w - 10, h - 10], 12, outline=INK, width=4); d.text((w / 2, h / 2 + 4), 'SUBSCRIBE', font=font(SIGN, 118), fill=INK, anchor='mm'); m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=255); [ImageDraw.Draw(q).ellipse([a - 8, b - 8, a + 8, b + 8], fill=(120, 98, 30), outline=INK) for a in (28, w - 29) for b in (28, h - 29)]; _cd['sub'] = (q, m)
    q, m = _cd['sub']; u = ease_out((t - t0) / .32); g = ease_in((t - t1 + .3) / .3); x, y = 580, int(lerp(H + 30, 470, u) + g * 680); img = shade(img, (x, y, x + q.width, y + q.height), .4 * u * (1 - g), 80); img.paste((0, 0, 0), (x + 8, y + 12), m.point(lambda v: int(v * .5))); img.paste(q, (x, y), m)
    if tr and t > tr and g <= 0: draw(img, stroke('subring', ring_pts(960, 558, 470, 142, 5), 13, 5), clamp((t - tr) / .55), PAINT)
    return img
def end_card(img, t, t0, t1, lines=('7 WORST PLACES', 'THE NAVY', 'SENT YOU')):
    """left: what comes next, painted; right: an empty frame for the video; below: a circle for the subscribe button"""
    img = dim(img, .58 * ease_out((t - t0) / .5)); img = written(img, t, t0 + .1, t1 + 9, [('Next:', None, None)], 120, 150, 92, dark=0, cps=16); img = painted(img, t, t0 + .3, t1 + 9, [(l, t0 + .35 + .28 * i, None) for i, l in enumerate(lines)], x=120, y=270, size=104, gap=1.1, maxw=800, dark=0)
    x0, y0, x1, y1 = 1010, 236, 1810, 686; q = [smooth([(x0 - 14, y0 + 6), (x0 + 30, y0 - 14), ((x0 + x1) / 2, y0 - 16), (x1 - 20, y0 - 12), (x1 + 14, y0 + 14), (x1 + 16, (y0 + y1) / 2), (x1 + 12, y1 - 10), (x1 - 24, y1 + 14), ((x0 + x1) / 2, y1 + 16), (x0 + 24, y1 + 12), (x0 - 14, y1 - 16), (x0 - 16, (y0 + y1) / 2)], 160, True)]; img = sketch(img, t, t0 + .7, t1 + 9, 'endbox', q, 12, 3600)
    img = sketch(img, t, t0 + 1.5, t1 + 9, 'endarrow', arrow(760, 560, 968, 470, 3, -.16, 44), 12, 1900); return sketch(img, t, t0 + 1.9, t1 + 9, 'endring', [ring_pts(330, 830, 128, 128, 6)], 12, 2600)
