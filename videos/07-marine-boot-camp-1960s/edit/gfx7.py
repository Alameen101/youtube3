# Extra graphics for video 7 (copied from video 5's gfx5.py; title card text, two-column card titles and a 41-submarine grid card):
# document pages with a highlighter, the Ohio/Typhoon size card, the hull-count card, extra sonar maps,
# a desk with two prints, and the title, chapter and end cards.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import look7 as L
from look7 import W, H, font, inter, clamp, ease, ease_out, lerp

# ---------- document page on the desk, camera move to a passage, highlighter ----------
_doc = {}
def doc_canvas(path, page_h=1960):
    if path not in _doc:
        bg = L.desk().resize((2 * W, 2 * H), Image.BICUBIC)
        pg = Image.open(path).convert('RGB'); s = page_h / pg.height
        pg = pg.resize((round(pg.width * s), page_h), Image.LANCZOS)
        a = np.asarray(pg, np.float32) * np.array([0.94, 0.92, 0.86], np.float32)
        pg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        x = (2 * W - pg.width) // 2; y = (2 * H - pg.height) // 2
        sh = Image.new('L', bg.size, 0); sh.paste(255, (x + 30, y + 40, x + pg.width + 30, y + pg.height + 40))
        bg.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.75)))
        bg.paste(pg, (x, y))
        _doc[path] = (bg, x, y, pg.width, pg.height)
    return _doc[path]

def doc_scene(t, t0, t1, path, focus, hl=(), t_hl=None, hl_dur=2.0, label=None, fill=0.86, zoom_t=None):
    """focus and hl boxes are page fractions (x0, y0, x1, y1). The camera starts on the whole page,
    moves to the focus box from zoom_t, and the highlighter sweeps the hl boxes from t_hl."""
    bg, ox, oy, pw, ph = doc_canvas(path)
    fx0, fy0, fx1, fy1 = ox + focus[0] * pw, oy + focus[1] * ph, ox + focus[2] * pw, oy + focus[3] * ph
    kf = max((fx1 - fx0) / (fill * W), (fy1 - fy0) / (fill * H)); k0 = 2.05
    zt = t0 + 0.5 if zoom_t is None else zoom_t
    u = ease((t - zt) / 1.7)
    k = k0 * (kf / k0) ** u
    k *= 1 - 0.035 * clamp((t - t0) / max(0.1, t1 - t0))
    vx = lerp(W, (fx0 + fx1) / 2, u); vy = lerp(H, (fy0 + fy1) / 2, u)
    vy += (1 - ease_out((t - t0) / 0.45)) * 500          # page slides up at the start
    l, tp = vx - W * k / 2, vy - H * k / 2
    out = bg.transform((W, H), Image.AFFINE, (k, 0, l, 0, k, tp), resample=Image.BICUBIC)
    if hl and t_hl is not None and t > t_hl:
        widths = [b[2] - b[0] for b in hl]; tot = sum(widths); p = clamp((t - t_hl) / hl_dur) * tot
        ov = Image.new('RGB', out.size, (255, 255, 255)); d = ImageDraw.Draw(ov)
        for b, wdt in zip(hl, widths):
            if p <= 0: break
            part = min(1.0, p / wdt); p -= wdt
            X0 = (ox + b[0] * pw - l) / k; X1 = (ox + (b[0] + (b[2] - b[0]) * part) * pw - l) / k
            Y0 = (oy + b[1] * ph - tp) / k; Y1 = (oy + b[3] * ph - tp) / k
            d.rectangle([X0, Y0, X1, Y1], fill=(255, 222, 92))
        out = ImageChops.multiply(out, ov.filter(ImageFilter.GaussianBlur(1.5)))
    if label:
        out = L.typewriter(out, 120, 930, label, t, t0 + 0.7, cps=24, size=34)
    return out

# ---------- several prints on the desk ----------
def desk_multi(t, t0, t1, items, label=None, push=(1.0, 1.05)):
    """items: (path, centre_x, centre_y, angle, delay, caption)"""
    bg = L.desk()
    for path, cx, cy, ang, dl, cap in items:
        u = ease_out((t - t0 - dl) / 0.55)
        if u <= 0: continue
        card = L.print_card(path, max_w=640, max_h=700, border=22)
        rot = card.rotate(ang, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0))
        m = Image.new('L', card.size, 255).rotate(ang, resample=Image.BICUBIC, expand=True)
        x = int(cx - rot.width / 2); y = int(cy - rot.height / 2 + (1 - u) * 640)
        sh = Image.new('L', bg.size, 0); sh.paste(m, (x + 16, y + 24))
        bg.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(20)).point(lambda v: int(v * 0.75)))
        bg.paste(rot, (x, y), m)
    u = clamp((t - t0) / max(0.1, t1 - t0)); z = lerp(push[0], push[1], ease(u)); kk = 1 / z
    bg = bg.transform((W, H), Image.AFFINE, (kk, 0, (W - W * kk) / 2, 0, kk, (H - H * kk) / 2), resample=Image.BICUBIC)
    for path, cx, cy, ang, dl, cap in items:
        if cap: bg = L.typewriter(bg, int(cx - 260), 905, [cap], t, t0 + dl + 0.7, cps=22, size=32, cursor=False)
    if label: bg = L.typewriter(bg, 120, 80, label, t, t0 + 0.4, cps=22, size=34)
    return bg

# ---------- blueprint background (maps family) ----------
_bp = None
def blueprint():
    global _bp
    if _bp is None:
        img = Image.new('RGB', (W, H), L.Sonar.BG); d = ImageDraw.Draw(img)
        for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(12, 30, 30), width=1)
        for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(12, 30, 30), width=1)
        _bp = img
    return _bp.copy()

def mono(d, xy, txt, size, fill, t=None, t0=None, cps=26, anchor='la'):
    if t is not None:
        if t < t0: return
        txt = txt[:int((t - t0) * cps)]
    d.text(xy, txt, font=font(L.MONO, size), fill=fill, anchor=anchor)

# ---------- Ohio vs Typhoon, top view to scale ----------
def hull_top(d, x0, y, length_px, width_px, col, outline, part=1.0):
    """a top-view hull: rounded bow at the right, tapered stern at the left, drawn up to `part` of its length"""
    pts = []
    n = 60
    for i in range(n + 1):
        s = i / n                      # 0 stern .. 1 bow
        if s < 0.18: w = 0.25 + 0.75 * math.sin(s / 0.18 * math.pi / 2)
        elif s > 0.88: w = math.sqrt(max(0.0, 1 - ((s - 0.88) / 0.12) ** 2))
        else: w = 1.0
        pts.append((x0 + s * length_px, w * width_px / 2))
    top = [(x, y - hw) for x, hw in pts]; bot = [(x, y + hw) for x, hw in pts][::-1]
    poly = top + bot
    clip = x0 + length_px * part
    poly = [(min(x, clip), yy) for x, yy in poly]
    d.polygon(poly, fill=col, outline=outline)

def compare_card(t, t0, ev):
    """ev: dict of times: ty (Typhoon length), ohio, ohw (Ohio width), tyw (Typhoon width), twice"""
    img = blueprint(); lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    INK, HOT = L.Sonar.INK, L.Sonar.HOT
    PXM = 8.4; x0 = (W - 170 * PXM) / 2
    mono(d, (110, 80), 'TO SCALE  //  TOP VIEW', 34, INK, t, t0 + 0.2)
    # Typhoon, bottom
    yT = 690
    u = ease_out((t - ev['ty']) / 1.0)
    if u > 0:
        wv = lerp(12.8, 23.0, ease_out((t - ev['tyw']) / 0.9)) if t > ev['tyw'] else 12.8
        hull_top(d, x0, yT, 170 * PXM, wv * PXM, (40, 30, 26, 255), HOT + (255,), part=u)
        mono(d, (x0, yT - 180), 'TYPHOON (USSR)', 40, HOT, t, ev['ty'])
        if t > ev['ty'] + 0.6:
            d.line([(x0, yT + 160), (x0 + 170 * PXM * u, yT + 160)], fill=HOT + (200,), width=2)
            mono(d, (x0 + 170 * PXM / 2, yT + 172), '~170 M', 34, HOT, t, ev['ty'] + 0.8, anchor='ma')
        if t > ev['tyw'] + 0.2:
            xw = x0 + 170 * PXM + 50
            d.line([(xw, yT - wv * PXM / 2), (xw, yT + wv * PXM / 2)], fill=HOT + (255,), width=3)
            mono(d, (xw + 20, yT - 20), f'{wv:.0f} M', 40, HOT)
    # Ohio, top
    yO = 330
    u = ease_out((t - ev['ohio']) / 1.0)
    if u > 0:
        hull_top(d, x0, yO, 170.7 * PXM, 12.8 * PXM, (18, 40, 44, 255), INK + (255,), part=u)
        mono(d, (x0, yO - 120), 'OHIO CLASS (USA)', 40, INK, t, ev['ohio'])
        if t > ev['ohw']:
            xw = x0 + 170.7 * PXM + 50
            d.line([(xw, yO - 12.8 * PXM / 2), (xw, yO + 12.8 * PXM / 2)], fill=INK + (255,), width=3)
            mono(d, (xw + 20, yO - 20), '13 M', 40, INK)
    if t > ev['twice']:
        mono(d, (W / 2, 950), 'NEARLY TWICE AS WIDE', 58, HOT, t, ev['twice'], cps=30, anchor='ma')
    img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
    return img

# ---------- hull count: 8 expected, 6 built ----------
def side_icon(d, x, y, s, col):
    """small side view of a Typhoon-like hull, s = length in px"""
    h = s * 0.16
    d.rounded_rectangle([x, y - h / 2, x + s, y + h / 2], radius=h / 2, fill=col)
    d.rounded_rectangle([x + s * 0.50, y - h / 2 - s * 0.11, x + s * 0.66, y - h / 2 + 4], radius=6, fill=col)
    d.polygon([(x + 2, y - h * 0.15), (x - s * 0.06, y - h * 0.55), (x - s * 0.06, y + h * 0.55), (x + 2, y + h * 0.15)], fill=col)

def count_card(t, t0, mode, ev):
    """mode 'count5': hulls 1..5 appear one by one, the fifth marked.
       mode 'expect8': eight hulls appear; 'EXPECTED: 8'.
       mode 'eight6': eight hulls, two struck out at ev['strike']; 'EXPECTED 8 / BUILT 6'."""
    img = blueprint(); d = ImageDraw.Draw(img)
    INK, HOT, RED = L.Sonar.INK, L.Sonar.HOT, (214, 58, 48)
    if mode == 'count5':
        s = 270; gapx = 70; cols = 5; y0 = 520
    else:
        s = 300; gapx = 120; cols = 4; y0 = 430
    X0 = (W - (cols * s + (cols - 1) * gapx)) / 2
    pos = [(X0 + (i % cols) * (s + gapx), y0 + (i // cols) * 230) for i in range(8)]
    n = 5 if mode == 'count5' else 8
    step = 0.45 if mode == 'count5' else 0.16
    t_app = ev.get('appear', t0 + 0.3)
    for i in range(n):
        ta = t_app + i * step
        if t < ta: continue
        u = ease_out((t - ta) / 0.25); x, y = pos[i]
        col = HOT if (mode == 'count5' and i == 4) else INK
        side_icon(d, x + (1 - u) * 40, y, s, col)
        mono(d, (x + s / 2, y + 62), f'{i + 1}', 32, col, anchor='ma')
    if mode == 'count5':
        mono(d, (110, 80), 'TYPHOON HULLS SEEN AT SEVERODVINSK', 36, INK, t, t0 + 0.2)
        if t > t_app + 4 * step + 0.3:
            mono(d, (W / 2, 900), 'UNIT 5 = THE FIFTH BOAT', 54, HOT, t, t_app + 4 * step + 0.3, anchor='ma')
    elif mode == 'expect8':
        mono(d, (110, 80), ev.get('head', 'CIA ESTIMATE, 1987'), 36, INK, t, t0 + 0.2)
        if t > t_app + 8 * step: mono(d, (W / 2, 900), 'EXPECTED: 8 TYPHOONS', 58, HOT, t, t_app + 8 * step, anchor='ma')
    else:
        mono(d, (110, 80), ev.get('head', 'EXPECTED: 8'), 36, INK, t, t0 + 0.2)
        ts = ev['strike']
        for i in (6, 7):
            if t < ts + (i - 6) * 0.25: continue
            x, y = pos[i]; u = ease_out((t - ts - (i - 6) * 0.25) / 0.2)
            d.line([(x - 20, y - 70), (x - 20 + (s + 40) * u, y - 70 + 140 * u)], fill=RED, width=12)
            d.line([(x - 20, y + 70), (x - 20 + (s + 40) * u, y + 70 - 140 * u)], fill=RED, width=12)
        if t > ts + 0.6: mono(d, (W / 2, 900), ev.get('foot', 'EXPECTED 8  //  BUILT 6'), 58, HOT, t, ts + 0.5, cps=40, anchor='ma')
    return img

# ---------- extra sonar maps ----------
def poly_px(S, pts):
    return [S.P(lo, la) for lo, la in pts]

def dashed(d, pts, col, width=4, dash=22, gap=14, part=1.0):
    seg = list(zip(pts, pts[1:])); lens = [math.dist(a, b) for a, b in seg]; tot = sum(lens) * part; run = 0.0
    for (a, b), ln in zip(seg, lens):
        if run >= tot: break
        pos = 0.0
        while pos < ln and run + pos < tot:
            e = min(ln, pos + dash, tot - run)
            p0 = (a[0] + (b[0] - a[0]) * pos / ln, a[1] + (b[1] - a[1]) * pos / ln)
            p1 = (a[0] + (b[0] - a[0]) * e / ln, a[1] + (b[1] - a[1]) * e / ln)
            d.line([p0, p1], fill=col, width=width); pos += dash + gap
        run += ln

def densify(pts, n=12):
    out = []
    for (a, b), (c, e) in zip(pts, pts[1:]):
        out += [(a + (c - a) * i / n, b + (e - b) * i / n) for i in range(n)]
    return out + [pts[-1]]

def arrow_head(d, a, b, col, size=26):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    p1 = (b[0] - size * math.cos(ang - 0.45), b[1] - size * math.sin(ang - 0.45))
    p2 = (b[0] - size * math.cos(ang + 0.45), b[1] - size * math.sin(ang + 0.45))
    d.polygon([b, p1, p2], fill=col)

def gc(a, b, n=48):
    """points along the great circle from a to b (lon, lat in degrees)"""
    def v(p):
        lo, la = map(math.radians, p); return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    A, Bv = v(a), v(b); om = math.acos(max(-1.0, min(1.0, float(A @ Bv))))
    out = []
    for i in range(n + 1):
        f = i / n
        p = A if om < 1e-9 else (math.sin((1 - f) * om) * A + math.sin(f * om) * Bv) / math.sin(om)
        out.append((math.degrees(math.atan2(p[1], p[0])), math.degrees(math.asin(max(-1.0, min(1.0, p[2]))))))
    return out

def route(S, img, pts, t, ta, dur, col, width=5, great=False):
    u = ease((t - ta) / dur)
    if u <= 0: return img
    if great:
        dense = []
        for a, b in zip(pts, pts[1:]): dense += gc(a, b)[:-1]
        px = poly_px(S, dense + [pts[-1]])
    else:
        px = poly_px(S, densify(pts))
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    dashed(d, px, col + (235,), width=width, part=u)
    # head at the current end
    seg = list(zip(px, px[1:])); lens = [math.dist(a, b) for a, b in seg]; tot = sum(lens) * u; run = 0
    for (a, b), ln in zip(seg, lens):
        if run + ln >= tot:
            f = (tot - run) / ln if ln else 0; e = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            arrow_head(d, a, e, col + (255,)); break
        run += ln
    return Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')

def zone(S, img, pts, t, ta, col=(236, 196, 96)):
    if t < ta: return img
    u = ease_out((t - ta) / 0.5); pulse = 0.5 + 0.5 * math.sin((t - ta) * 3.0)
    px = poly_px(S, densify(pts + [pts[0]], 8))
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon(px, fill=col + (int((40 + 30 * pulse) * u),))
    d.line(px, fill=col + (int(230 * u),), width=4)
    return Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')

def label(S, img, lon, lat, txt, t, ta, size=32, col=None, dx=0, dy=0, anchor='ma'):
    if t < ta: return img
    x, y = S.P(lon, lat); d = ImageDraw.Draw(img)
    mono(d, (x + dx, y + dy), txt, size, col or S.INK, t, ta, anchor=anchor)
    return img

_ice = {}
def ice(S, img, t, ta, lat_edge=76):
    """soft translucent ice over the sea north of lat_edge (not over land)"""
    if t < ta: return img
    key = id(S)
    if key not in _ice:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt((x - S.cx) ** 2 + (y - S.cy) ** 2); R = (90 - lat_edge) * S.k
        ang = np.arctan2(y - S.cy, x - S.cx)
        wob = 1 + 0.10 * np.sin(3 * ang + 0.7) + 0.06 * np.sin(7 * ang + 2.1) + 0.04 * np.sin(13 * ang)
        a = np.clip((R * wob - r) / (0.25 * R), 0, 1) ** 0.7
        base = np.asarray(S.base, np.float32)
        land = (np.abs(base - np.array(S.LAND, np.float32)).sum(-1) < 60) | (np.abs(base - np.array(S.EDGE, np.float32)).sum(-1) < 90)
        sea = 1.0 - np.asarray(Image.fromarray((land * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)), np.float32) / 255
        rng = np.random.default_rng(9)
        tex = np.asarray(Image.fromarray((rng.random((H // 30, W // 30)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
        _ice[key] = (a * sea * (0.45 + 0.4 * tex))[..., None]
    m = _ice[key] * ease_out((t - ta) / 1.0)
    out = np.asarray(img, np.float32) * (1 - m * 0.7) + np.array([196, 222, 230], np.float32) * m * 0.7
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

# ---------- title, chapter, end cards ----------
def title_card(t, t0, t1, bgimg):
    img = Image.blend(Image.new('RGB', (W, H)), bgimg, 0.35)
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    u = ease_out((t - t0 - 0.1) / 0.5)
    f = inter('InterDisplay-Black.otf', 230); txt = 'POLARIS'
    tw = d.textlength(txt, font=f); x = (W - tw) / 2; y = 330
    a = int(255 * u)
    d.text((x + 6, y + 8), txt, font=f, fill=(0, 0, 0, int(a * 0.6)))
    d.text((x, y), txt, font=f, fill=(245, 242, 236, a))
    d.rectangle([x, y - 34, x + tw * u, y - 20], fill=(196, 44, 38, a))
    img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
    sub = '60 DAYS HIDDEN UNDER THE SEA'
    n = int(max(0, t - t0 - 0.5) * 40)
    if n > 0:
        d2 = ImageDraw.Draw(img); fs = font(L.TYPE, 58); sw = d2.textlength(sub, font=fs)
        d2.text(((W - sw) / 2, 640), sub[:n], font=fs, fill=(236, 214, 150))
    fade = clamp((t1 - t) / 0.35)
    if fade < 1: img = Image.blend(Image.new('RGB', img.size), img, fade)
    return img

def chapter_card(t, t0, t1, num, title):
    img = L.desk(); img = Image.blend(Image.new('RGB', img.size), img, 0.55)
    img = L.typewriter(img, 170, 380, [f'FILE {num:02d}'], t, t0 + 0.1, cps=20, size=52, box_fill=(0, 0, 0, 0), fill=(236, 196, 96))
    u = ease_out((t - t0 - 0.35) / 0.4)
    if u > 0:
        lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        fs = 120
        while fs > 60 and d.textlength(title, font=inter('InterDisplay-Black.otf', fs)) > 1580: fs -= 4
        f = inter('InterDisplay-Black.otf', fs); x = 170 - (1 - u) * 200; a = int(255 * u)
        d.text((x + 5, 470 + 6), title, font=f, fill=(0, 0, 0, int(a * 0.6)))
        d.text((x, 470), title, font=f, fill=(245, 242, 236, a))
        d.rectangle([170, 640, 170 + (d.textlength(title, font=f)) * u, 652], fill=(196, 44, 38, a))
        img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
    fade = min(clamp((t - t0) / 0.2), clamp((t1 - t) / 0.25))
    if fade < 1: img = Image.blend(Image.new('RGB', img.size), img, fade)
    return img

def end_card(t, t0, bg):
    img = Image.blend(Image.new('RGB', (W, H)), bg, 0.35)
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    u = ease_out((t - t0) / 0.6)
    # frames that line up with the end screen elements added in YouTube Studio
    d.rectangle([150, 300, 150 + 896, 300 + 504], outline=(236, 230, 214, int(170 * u)), width=3)
    d.ellipse([1300, 382, 1640, 722], outline=(236, 230, 214, int(170 * u)), width=3)
    img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB'); d = ImageDraw.Draw(img)
    mono(d, (150, 230), 'NEXT: 66 DAYS HIDDEN UNDER THE SEA', 40, (236, 196, 96), t, t0 + 0.3)
    mono(d, (1470, 760), 'SUBSCRIBE', 40, (236, 230, 214), t, t0 + 1.0, anchor='ma')
    return img

def quote_card(t, t0, t1, lines, header, credit, t_credit, size=46, cps=30):
    """a real quotation typed on paper, line by line on its own words; credit line under it"""
    return file2(t, t0, t1, lines, header=header, stamp_text=None, stamp_t=t_credit, size=size, cps=cps, sub=credit)

# ---------- paper card with lines typed on their own words ----------
def file2(t, t0, t1, lines, header=None, stamp_text=None, stamp_t=None, size=56, cps=18, sub=None):
    bg = L.desk(); p = L.paper(); d = ImageDraw.Draw(p)
    f = font(L.TYPE, size)
    if header:
        n = int(max(0, t - t0 - 0.4) * 24); d.text((110, 66), header[:n], font=font(L.TYPE, 34), fill=(96, 84, 64))
    d.line([(110, 120), (p.width - 110, 120)], fill=(120, 110, 90), width=3)
    for i, (txt, tl) in enumerate(lines):
        n = int(max(0.0, t - tl) * cps)
        if n > 0: d.text((110, 165 + i * int(size * 1.6)), txt[:n], font=f, fill=(34, 32, 30))
    if sub and stamp_t is not None and t >= stamp_t + 0.3:
        d.text((110, p.height - 150), sub, font=font(L.TYPE, 34), fill=(70, 64, 54))
    u = ease_out((t - t0) / 0.5)
    pr = p.rotate(1.2, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0)); m = Image.new('L', p.size, 255).rotate(1.2, expand=True)
    x = (W - pr.width) // 2; y = int((H - pr.height) // 2 + (1 - u) * 600)
    sh = Image.new('L', bg.size, 0); sh.paste(m, (x + 20, y + 30))
    bg.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * 0.7)))
    bg.paste(pr, (x, y), m)
    if stamp_text and stamp_t is not None:
        sz = 170 if len(stamp_text) <= 8 else 130
        bg = L.stamp(bg, t, stamp_t, stamp_text, W * 0.62, H * 0.66, size=sz)
    z = lerp(1.0, 1.05, ease(clamp((t - t0) / max(0.1, t1 - t0)))); k = 1 / z
    if z > 1.0005:
        bg = bg.transform((W, H), Image.AFFINE, (k, 0, (W - W * k) / 2, 0, k, (H - H * k) / 2), resample=Image.BICUBIC)
    return bg


# ---------- legend against record: two columns typed row by row ----------
def lr_card(t, t0, t1, rows, titles=('THE LEGEND', 'THE RECORD, 1955')):
    """rows: [(legend_text, record_text, time)]"""
    bg = L.desk(); bg = Image.blend(Image.new('RGB', bg.size), bg, 0.8)
    u = ease_out((t - t0) / 0.5)
    for col, (title, x0) in enumerate(((titles[0], 150), (titles[1], 1000))):
        p = L.paper(770, 720); d = ImageDraw.Draw(p)
        d.text((60, 50), title, font=inter('InterDisplay-Black.otf', 58), fill=(150, 34, 30) if col else (60, 56, 50))
        d.line([(60, 130), (710, 130)], fill=(120, 110, 90), width=3)
        f = font(L.TYPE, 44)
        for i, row in enumerate(rows):
            txt, tl = row[col], row[2] + (0.55 if col else 0.0)
            n = int(max(0.0, t - tl) * 26)
            if n > 0: d.text((60, 175 + i * 150), txt[:n], font=f, fill=(34, 32, 30))
        pr = p.rotate(-1.0 if col else 1.0, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0))
        m = Image.new('L', p.size, 255).rotate(-1.0 if col else 1.0, expand=True)
        y = int(170 + (1 - u) * (600 + col * 120))
        sh = Image.new('L', bg.size, 0); sh.paste(m, (x0 + 18, y + 26))
        bg.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * 0.65)))
        bg.paste(pr, (x0, y), m)
    z = lerp(1.0, 1.04, ease(clamp((t - t0) / max(0.1, t1 - t0)))); k = 1 / z
    if z > 1.0005:
        bg = bg.transform((W, H), Image.AFFINE, (k, 0, (W - W * k) / 2, 0, k, (H - H * k) / 2), resample=Image.BICUBIC)
    return bg

# ---------- subscribe button that pops in and is "clicked" ----------
def subscribe(img, t, t0, t1):
    if t < t0 or t > t1 + 0.3: return img
    u = ease_out((t - t0) / 0.35); out = clamp((t1 + 0.3 - t) / 0.3)
    a = u * out
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = inter('InterDisplay-Black.otf', 64); txt = 'SUBSCRIBE'
    tw = d.textlength(txt, font=f); bw, bh = tw + 120, 120
    x = (W - bw) / 2; y = 760 + (1 - u) * 80
    pressed = t > t0 + 1.1
    col = (120, 120, 120) if pressed else (204, 30, 30)
    s = 0.94 if t0 + 1.0 < t < t0 + 1.2 else 1.0
    cx, cy = x + bw / 2, y + bh / 2; hw, hh = bw * s / 2, bh * s / 2
    d.rounded_rectangle([cx - hw + 6, cy - hh + 8, cx + hw + 6, cy + hh + 8], radius=22, fill=(0, 0, 0, int(120 * a)))
    d.rounded_rectangle([cx - hw, cy - hh, cx + hw, cy + hh], radius=22, fill=col + (int(255 * a),))
    d.text((cx, cy), 'SUBSCRIBED' if pressed else txt, font=f if not pressed else inter('InterDisplay-Black.otf', 56),
           fill=(255, 255, 255, int(255 * a)), anchor='mm')
    if t > t0 + 0.6:   # pointer
        v = ease_out((t - t0 - 0.6) / 0.45); px = lerp(cx + 420, cx + 60, v); py = lerp(cy + 220, cy + 30, v)
        pts = [(px, py), (px, py + 60), (px + 16, py + 46), (px + 30, py + 74), (px + 42, py + 68), (px + 28, py + 42), (px + 48, py + 42)]
        d.polygon(pts, fill=(255, 255, 255, int(255 * a)), outline=(0, 0, 0, int(255 * a)))
    return Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')


# ---------- 41 missile submarines appear one by one ----------
def sub_icon(d, x, y, s, col):
    """small side view of a Polaris submarine: long hull, sail forward, missile deck hump behind it"""
    h = s * 0.13
    d.rounded_rectangle([x, y - h / 2, x + s, y + h / 2], radius=h / 2, fill=col)
    d.rounded_rectangle([x + s * 0.22, y - h / 2 - s * 0.10, x + s * 0.32, y - h / 2 + 3], radius=4, fill=col)
    d.rectangle([x + s * 0.36, y - h / 2 - s * 0.035, x + s * 0.70, y - h / 2 + 2], fill=col)

def grid41(t, t0, ev):
    img = blueprint(); d = ImageDraw.Draw(img)
    INK, HOT = L.Sonar.INK, L.Sonar.HOT
    cols, s, gx, gy = 7, 190, 44, 108
    X0 = (W - (cols * s + (cols - 1) * gx)) / 2; Y0 = 250
    ta = ev.get('appear', t0 + 0.4); step = ev.get('step', 0.06)
    for i in range(41):
        tt = ta + i * step
        if t < tt: continue
        u = ease_out((t - tt) / 0.2); x = X0 + (i % cols) * (s + gx); y = Y0 + (i // cols) * gy
        sub_icon(d, x + (1 - u) * 30, y, s, HOT if i == 0 else INK)
    mono(d, (110, 80), ev.get('head', 'BY 1967'), 38, INK, t, t0 + 0.2)
    if t > ta + 41 * step:
        mono(d, (W / 2, 930), ev.get('foot', '41 MISSILE SUBMARINES  //  16 MISSILES EACH'), 50, HOT, t, ta + 41 * step, cps=40, anchor='ma')
    return img
