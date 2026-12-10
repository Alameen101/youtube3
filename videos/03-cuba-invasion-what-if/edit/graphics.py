# Makes every graphic video 3 needs that is not an AI image or an archive photo:
# maps, title card, number cards, quote cards, end screen, date stamps and chapter titles.
# Usage: python3 graphics.py BUILD_DIR   (BUILD_DIR/wa holds the world-atlas package from npm:
# Natural Earth countries 50m and 10m as TopoJSON, public domain; get it with: npm pack world-atlas@2)
import sys, os, math
import numpy as np
from shapely.geometry import shape, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
BUILD = sys.argv[1] if len(sys.argv) > 1 else 'build'
OUT = os.path.join(BUILD, 'gfx'); os.makedirs(OUT, exist_ok=True)
IMG = os.path.join(VID, 'media', 'images')
W, H = 2240, 1260
FD = '/usr/share/fonts/opentype/inter/'
def font(name, size): return ImageFont.truetype(FD + name, size)

SEA = (38, 52, 64); SEA2 = (24, 33, 42)
LAND = (176, 162, 133); LAND_DIM = (120, 112, 96)
WEST = (86, 120, 158); EAST = (158, 62, 52); AMBER = (214, 160, 84)
INK = (236, 228, 210); RED = (170, 58, 48); BORDER = (40, 38, 34)

import json
from shapely.geometry import Polygon, MultiPolygon

def topo(path):
    # minimal TopoJSON reader (world-atlas: Natural Earth countries, public domain)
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
    res = {}
    for g in t['objects']['countries']['geometries']:
        polys = [g['arcs']] if g['type'] == 'Polygon' else g.get('arcs', [])
        if g['type'] not in ('Polygon', 'MultiPolygon'): continue
        ps = [Polygon(ring(p[0]), [r for r in (ring(h) for h in p[1:]) if len(r) >= 4]) for p in polys if len(ring(p[0])) >= 4]
        fixed = []
        for p in ps:  # a piece that wraps the 180th meridian: move it east of 0 and cut it at 180
            if p.bounds[2] - p.bounds[0] > 180:
                p = Polygon([((x + 360) if x < 0 else x, y) for x, y in p.exterior.coords]).buffer(0).intersection(box(0, -90, 180, 90))
            fixed += [p] if p.geom_type == 'Polygon' else [q for q in getattr(p, 'geoms', []) if q.geom_type == 'Polygon']
        ps = fixed
        if not ps: continue
        res[g['properties']['name']] = ps[0] if len(ps) == 1 else MultiPolygon(ps)
    return res

WA = os.path.join(BUILD, 'wa')
C50 = topo(os.path.join(WA, 'countries-50m.json')); C10 = None
C = C50
def detail():
    global C10
    if C10 is None: C10 = topo(os.path.join(WA, 'countries-10m.json'))
    return C10
USSR15 = ['Russia', 'Ukraine', 'Belarus', 'Estonia', 'Latvia', 'Lithuania', 'Moldova', 'Georgia', 'Armenia',
          'Azerbaijan', 'Kazakhstan', 'Uzbekistan', 'Turkmenistan', 'Kyrgyzstan', 'Tajikistan']

class Proj:
    def __init__(s, lon0, lon1, lat0, lat1, w=W, h=H):
        s.latc = (lat0 + lat1) / 2; s.lonc = (lon0 + lon1) / 2
        s.k = min(w / ((lon1 - lon0) * math.cos(math.radians(s.latc))), h / (lat1 - lat0)); s.w, s.h = w, h
    def __call__(s, lon, lat):
        return (s.w / 2 + (lon - s.lonc) * math.cos(math.radians(s.latc)) * s.k, s.h / 2 - (lat - s.latc) * s.k)

def rings(g):
    if g.is_empty: return []
    return [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']

def grain(img, amt=10, seed=1):
    rng = np.random.default_rng(seed); a = np.asarray(img).astype(np.float32)
    n = rng.normal(0, 1, (img.size[1] // 3 + 1, img.size[0] // 3 + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize(img.size, Image.BICUBIC)).astype(np.float32) - 128
    a += (n[..., None] / 40) * amt
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def vignette(img, strength=0.45):
    w, h = img.size; y, x = np.ogrid[0:h, 0:w]
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
    a = np.asarray(img).astype(np.float32) * (1 - strength * np.clip(d, 0, 1) ** 2)[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def sea(w=W, h=H):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(SEA, np.float32) * (1 - y) + np.array(SEA2, np.float32) * y
    return Image.fromarray(np.broadcast_to(a, (h, w, 3)).astype(np.uint8))

def chaikin(pts, n=2):
    for _ in range(n):
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        pts = out
    return pts

def draw_geom(d, P, g, fill, outline=BORDER, width=2, smooth=0):
    for p in rings(g):
        ext = [P(*c) for c in p.exterior.coords][:-1]
        if smooth: ext = chaikin(ext, smooth)
        d.polygon(ext, fill=fill); d.line(ext + [ext[0]], fill=outline, width=width)

def spaced(d, xy, text, f, fill, spacing=0.12, anchor='l', shadow=True):
    sp = f.size * spacing; widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + sp * (len(text) - 1); x, y = xy
    if anchor == 'm': x -= total / 2
    for ch, cw in zip(text, widths):
        if shadow: d.text((x + 3, y + 3), ch, font=f, fill=(0, 0, 0, 160))
        d.text((x, y), ch, font=f, fill=fill); x += cw + sp
    return total

def label(d, P, lon, lat, text, size=30, fill=INK, anchor='m'):
    x, y = P(lon, lat); spaced(d, (x, y - size / 2), text, font('Inter-SemiBold.otf', size), fill, anchor=anchor)

def dot(d, P, lon, lat, r=10, fill=INK):
    x, y = P(lon, lat); d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=(20, 20, 20), width=3)

def title_block(d, title, sub=None):
    # soft dark panel so the title reads over land or sea
    im = d._image
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle([40, 40, 1180, 280], fill=185)
    m = m.filter(ImageFilter.GaussianBlur(40))
    im.paste(Image.new('RGB', im.size, (18, 22, 28)), (0, 0), m)
    spaced(d, (110, 90), title, font('InterDisplay-Bold.otf', 64), INK, spacing=0.06)
    d.rectangle([110, 175, 210, 181], fill=RED)
    if sub: spaced(d, (110, 200), sub, font('Inter-Medium.otf', 30), (210, 200, 180), spacing=0.08)

def dashed(d, pts, fill, width=5, dash=22, gap=14):
    acc = 0; on = True
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); t = 0
        while t < L:
            step = min((dash if on else gap) - acc, L - t)
            if on:
                a = t / L; b = (t + step) / L
                d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=fill, width=width)
            t += step; acc += step
            if acc >= (dash if on else gap): acc = 0; on = not on

def arc(p0, p1, bend=0.18, n=60):
    (x0, y0), (x1, y1) = p0, p1; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0); cx, cy = mx + nx * bend, my + ny * bend
    return [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)
            for t in [i / n for i in range(n + 1)]]

def finish(img, name):
    img = vignette(grain(img.convert('RGB')), 0.4)
    img.save(os.path.join(OUT, name + '.png')); print('made', name)

def base_map(P, colors, default=LAND_DIM, smooth=0, fine=False):
    img = sea(); d = ImageDraw.Draw(img, 'RGBA')
    for n, g in (detail() if fine else C).items():
        if n != 'Antarctica': draw_geom(d, P, g, colors.get(n, default), width=2)
    return img, d

def photo_bg(name, dim=0.35, blur=6):
    im = Image.open(os.path.join(IMG, name + '.jpg')).convert('RGB')
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(blur))
    return Image.fromarray((np.asarray(im).astype(np.float32) * dim).astype(np.uint8))

def fact_card(name, bg, big, small):
    img = photo_bg(bg, 0.3, 7); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 450), big, font('InterDisplay-Black.otf', 150), INK, spacing=0.04, anchor='m')
    d.rectangle([W / 2 - 70, 650, W / 2 + 70, 657], fill=RED)
    spaced(d, (W / 2, 695), small, font('Inter-Medium.otf', 46), (215, 204, 180), spacing=0.1, anchor='m')
    finish(img, name)

def overlay_date(name, text):
    f = font('Inter-SemiBold.otf', 34)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = sum(tmp.textlength(ch, font=f) for ch in text) + f.size * 0.16 * (len(text) - 1)
    w, h = int(tw + 120), 110
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    back = Image.new('L', (w, h), 0); ImageDraw.Draw(back).rectangle([0, 20, w - 30, h - 20], fill=150)
    img.putalpha(back.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img); d.rectangle([30, 34, 36, 76], fill=RED + (255,))
    spaced(d, (56, 36), text, f, INK + (255,), spacing=0.16)
    img.save(os.path.join(OUT, f'ov_{name}.png'))

def overlay_chapter(name, part, title, years):
    w, h = 1300, 330
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    back = Image.new('L', (w, h), 0); ImageDraw.Draw(back).rectangle([0, 40, w - 160, h - 40], fill=205)
    img.putalpha(back.filter(ImageFilter.GaussianBlur(32)))
    d = ImageDraw.Draw(img)
    spaced(d, (90, 62), part, font('Inter-SemiBold.otf', 32), (214, 120, 100, 255), spacing=0.3)
    spaced(d, (88, 112), title, font('InterDisplay-Bold.otf', 82), INK + (255,), spacing=0.03)
    if years: spaced(d, (90, 222), years, font('Inter-Medium.otf', 38), (215, 204, 180, 255), spacing=0.14)
    img.save(os.path.join(OUT, f'ch_{name}.png'))


# ---------------------------------------------------------------- video 3
CUBA = (205, 172, 120); USA = WEST; SOV = EAST
PLACES = {'Havana': (-82.38, 23.13), 'Mariel': (-82.75, 23.02), 'Guantanamo': (-75.15, 19.92),
          'Bay of Pigs': (-81.15, 22.10), 'San Cristobal': (-83.05, 22.72), 'Banes': (-75.72, 20.96),
          'Key West': (-81.78, 24.56), 'Miami': (-80.19, 25.76), 'Washington': (-77.04, 38.90),
          'New York': (-74.0, 40.7), 'Moscow': (37.62, 55.75), 'Kola': (33.4, 69.2), 'Cape Maisi': (-74.13, 20.21),
          'Izmir': (27.14, 38.42)}

def geo_circle(lon, lat, km, b0=0, b1=360, n=180):
    R = 6371.0; d = km / R; la, lo = math.radians(lat), math.radians(lon); out = []
    for i in range(n + 1):
        b = math.radians(b0 + (b1 - b0) * i / n)
        la2 = math.asin(math.sin(la) * math.cos(d) + math.cos(la) * math.sin(d) * math.cos(b))
        lo2 = lo + math.atan2(math.sin(b) * math.sin(d) * math.cos(la), math.cos(d) - math.sin(la) * math.sin(la2))
        out.append((math.degrees(lo2), math.degrees(la2)))
    return out

def place(d, P, name, text=None, dx=0, dy=-1.0, size=30, r=11, fill=AMBER, tcol=INK):
    lon, lat = PLACES[name]; dot(d, P, lon, lat, r=r, fill=fill)
    label(d, P, lon + dx, lat + dy, (text or name).upper(), size, fill=tcol)

def arrowhead(d, p0, p1, fill, size=26):
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    pts = [p1, (p1[0] - size * math.cos(ang - 0.45), p1[1] - size * math.sin(ang - 0.45)),
           (p1[0] - size * math.cos(ang + 0.45), p1[1] - size * math.sin(ang + 0.45))]
    d.polygon(pts, fill=fill)

def smooth_path(P, pts, n=20):
    xy = [P(*p) for p in pts]
    if len(xy) < 3: return xy
    out = [xy[0]]
    for i in range(1, len(xy) - 1):
        a, b, c = xy[i - 1], xy[i], xy[i + 1]
        p0 = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); p1 = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
        if i == 1: p0 = a
        if i == len(xy) - 2: p1 = c
        out += [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * b[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * b[1] + t * t * p1[1]) for t in [k / n for k in range(1, n + 1)]]
    return out

def caption_box(img, x, y, lines, size=34, w=None):
    d = ImageDraw.Draw(img, 'RGBA'); f = font('Inter-SemiBold.otf', size)
    tw = w or max(d.textlength(t, font=f) * 1.12 for t in lines) + 60
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rectangle([x - 30, y - 20, x + tw, y + len(lines) * size * 1.45 + 10], fill=190)
    img.paste(Image.new('RGB', img.size, (18, 22, 28)), (0, 0), m.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img, 'RGBA')
    for i, t in enumerate(lines): spaced(d, (x, y + i * size * 1.45), t, f, INK, spacing=0.06)
    return d

CARIB = dict(lon0=-90, lon1=-68, lat0=17, lat1=28.5)

def shape_scaled(g, k):
    from shapely import affinity
    return affinity.scale(g, 1, k, origin=(0, 0))

def map_ninety():
    P = Proj(-87, -73, 19.0, 27.6)
    img, d = base_map(P, {'Cuba': CUBA, 'United States of America': USA}, fine=True)
    from shapely.geometry import Point
    from shapely.ops import nearest_points
    kw = PLACES['Key West']; cuba = detail()['Cuba']
    near = nearest_points(Point(kw[0], kw[1] * 1.1), shape_scaled(cuba, 1.1))[1]; tgt = (near.x, near.y / 1.1)
    dashed(d, [P(*kw), P(*tgt)], AMBER, width=6); dot(d, P, *tgt, r=9, fill=AMBER)
    place(d, P, 'Key West', dy=0.45); place(d, P, 'Havana', dx=-0.4, dy=-0.5, r=9, fill=INK)
    place(d, P, 'Miami', dx=1.0, dy=-0.15, r=9, fill=INK)
    label(d, P, -79.6, 21.9, 'CUBA', 54)
    x, y = P((kw[0] + tgt[0]) / 2, (kw[1] + tgt[1]) / 2); spaced(d, (x + 40, y - 30), 'ABOUT 90 MILES', font('InterDisplay-Bold.otf', 50), INK, spacing=0.05)
    title_block(d, 'OCTOBER 1962', 'Cuba, ninety miles from Florida')
    finish(img, 'map_ninety')

def map_bay_of_pigs():
    P = Proj(-86, -73.5, 19.2, 25.6)
    img, d = base_map(P, {'Cuba': CUBA, 'United States of America': USA}, fine=True)
    place(d, P, 'Bay of Pigs', dy=-0.5, fill=RED); place(d, P, 'Havana', dy=0.5, r=9, fill=INK)
    title_block(d, 'APRIL 1961', 'The Bay of Pigs landing fails within days')
    finish(img, 'map_bay_of_pigs')

def map_anadyr():
    P = Proj(-95, 45, 8, 74)
    img, d = base_map(P, {'Cuba': CUBA, 'United States of America': USA, **{n: SOV for n in USSR15}})
    routes = [[(33.0, 43.6), (30.0, 42.2), (29.0, 41.25), (27.5, 40.7), (26.2, 40.1), (25.3, 38.6), (24.5, 36.6), (21, 35.4), (15, 36.3), (10.5, 37.6), (3, 37.4), (-3, 36.2), (-5.6, 35.95), (-10, 35.5), (-20, 32), (-45, 26), (-70, 22.5), (-81.2, 23.4)],
              [(33.4, 69.2), (20, 72), (5, 67), (-12, 58), (-30, 44), (-55, 30), (-73, 24), (-81.5, 23.5)]]
    for r in routes:
        pts = smooth_path(P, r); dashed(d, pts, AMBER, width=6); arrowhead(d, pts[-6], pts[-1], AMBER)
    label(d, P, 80 if False else 38, 61, 'SOVIET UNION', 38)
    label(d, P, -78.5, 19.6, 'CUBA', 36); label(d, P, -35, 37.5, 'ATLANTIC OCEAN', 30, fill=(190, 200, 210))
    title_block(d, 'OPERATION ANADYR', 'Summer 1962: Soviet ships cross the Atlantic')
    finish(img, 'map_anadyr')

def map_u2_sites():
    P = Proj(-85.5, -79.0, 20.8, 24.2)
    img, d = base_map(P, {'Cuba': CUBA}, fine=True)
    place(d, P, 'San Cristobal', dy=-0.28, fill=RED); place(d, P, 'Havana', dy=0.3, r=9, fill=INK)
    title_block(d, '14 OCTOBER 1962', 'A U-2 photographs missile sites in western Cuba')
    finish(img, 'map_u2_sites')

def map_range():
    P = Proj(-128, -58, 6, 52)
    img, d = base_map(P, {'Cuba': CUBA, 'United States of America': USA})
    hv = PLACES['Havana']
    for km, col, dash in [(4075, (200, 120, 90), True), (1890, AMBER, False)]:
        ring = [P(*p) for p in geo_circle(*hv, km)]
        m = Image.new('L', img.size, 0); ImageDraw.Draw(m).polygon(ring, fill=40 if not dash else 18)
        img.paste(Image.new('RGB', img.size, col), (0, 0), m); d = ImageDraw.Draw(img, 'RGBA')
        if dash: dashed(d, ring, col, width=5)
        else: d.line(ring, fill=col, width=6)
    place(d, P, 'Washington', dy=0.9, r=10, fill=INK); place(d, P, 'Havana', 'Cuba', dy=-1.0, r=10, fill=AMBER)
    d = caption_box(img, 110, 1040, ['SOLID: R-12, ABOUT 1,890 KM (1,020 NM)', 'DASHED: R-14, ABOUT 4,075 KM (2,200 NM)', 'RANGES AS ESTIMATED BY U.S. INTELLIGENCE, 1962'], 28)
    title_block(d, 'WITHIN REACH', 'Medium-range missiles in Cuba could reach Washington')
    finish(img, 'map_range')

def map_quarantine():
    P = Proj(-90, -55, 10, 36)
    img, d = base_map(P, {'Cuba': CUBA, 'United States of America': USA})
    ring = [P(*p) for p in geo_circle(*PLACES['Cape Maisi'], 926, -25, 130)]
    dashed(d, ring, RED, width=7)
    lx, ly = ring[len(ring) // 2]; spaced(d, (lx + 24, ly - 10), 'QUARANTINE LINE', font('Inter-SemiBold.otf', 32), INK)
    label(d, P, -79.6, 20.0, 'CUBA', 40)
    title_block(d, 'THE QUARANTINE', 'In force from 24 October 1962')
    finish(img, 'map_quarantine')

def map_cuba_warheads():
    P = Proj(-86, -73.2, 18.0, 25.9)
    img, d = base_map(P, {'Cuba': CUBA}, fine=True)
    place(d, P, 'Mariel', 'Mariel: cruise-missile regiment', dx=-0.3, dy=0.45, fill=RED, size=28)
    place(d, P, 'Guantanamo', 'Guantanamo Bay (U.S. base)', dx=0, dy=-0.45, fill=WEST, size=28)
    lon, lat = PLACES['Guantanamo']; dot(d, P, lon - 0.25, lat + 0.25, r=11, fill=RED)
    label(d, P, lon - 0.6, lat + 0.85, 'CRUISE-MISSILE REGIMENT IN THE HILLS', 26)
    place(d, P, 'Havana', dx=0.35, dy=-0.35, r=8, fill=INK, size=26)
    title_block(d, 'BUILT TO STOP AN INVASION', 'Short-range nuclear cruise missiles, October 1962')
    finish(img, 'map_cuba_warheads')

def map_mariel():
    P = Proj(-85.0, -80.0, 21.4, 24.3)
    img, d = base_map(P, {'Cuba': CUBA}, fine=True)
    place(d, P, 'Mariel', dy=-0.22, fill=RED); place(d, P, 'Havana', dy=0.22, r=9, fill=INK)
    title_block(d, '4 OCTOBER 1962', 'The Indigirka arrives at Mariel with ninety warheads')
    finish(img, 'map_mariel')

def map_u2_shootdown():
    P = Proj(-80.5, -72.5, 18.6, 23.4)
    img, d = base_map(P, {'Cuba': CUBA}, fine=True)
    place(d, P, 'Banes', 'Near Banes', dy=0.35, fill=RED); place(d, P, 'Guantanamo', 'Guantanamo Bay', dy=-0.35, r=9, fill=WEST)
    title_block(d, '27 OCTOBER 1962', 'A U-2 is shot down over eastern Cuba')
    finish(img, 'map_u2_shootdown')

def map_subs():
    P = Proj(-90, 45, 10, 76)
    img, d = base_map(P, {'Cuba': CUBA, 'United States of America': USA, **{n: SOV for n in USSR15}})
    sarg = [P(*p) for p in [(-70, 22), (-48, 22), (-40, 30), (-48, 35), (-70, 34)]]
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).polygon(chaikin(sarg, 3), fill=55)
    img.paste(Image.new('RGB', img.size, (120, 150, 170)), (0, 0), m.filter(ImageFilter.GaussianBlur(25))); d = ImageDraw.Draw(img, 'RGBA')
    pts = smooth_path(P, [(33.4, 69.2), (20, 72.5), (4, 68), (-10, 62), (-25, 52), (-40, 40), (-52, 32), (-60, 28)])
    dashed(d, pts, AMBER, width=6); arrowhead(d, pts[-6], pts[-1], AMBER)
    place(d, P, 'Kola', 'Arctic base', dx=0, dy=-2.0, fill=AMBER)
    label(d, P, -57, 25.2, 'SARGASSO SEA', 30, fill=(205, 215, 225)); label(d, P, -78.5, 19.4, 'CUBA', 30)
    title_block(d, 'FOUR SUBMARINES', 'October 1962: from the Arctic towards Cuba')
    finish(img, 'map_subs')

def map_turkey():
    P = Proj(10, 52, 30, 50)
    img, d = base_map(P, {'Turkey': WEST, **{n: SOV for n in USSR15}})
    place(d, P, 'Izmir', 'Jupiter missiles, near Izmir', dx=0, dy=-1.0, fill=AMBER)
    label(d, P, 35.0, 39.0, 'TURKEY', 40); label(d, P, 38, 47.5, 'SOVIET UNION', 36)
    title_block(d, 'JUPITERS IN TURKEY', 'American missiles near the Soviet border')
    finish(img, 'map_turkey')

def map_havana_1992():
    P = Proj(-86, -73.5, 19.2, 25.6)
    img, d = base_map(P, {'Cuba': CUBA}, fine=True)
    place(d, P, 'Havana', dy=0.45)
    title_block(d, 'JANUARY 1992', 'A conference in Havana')
    finish(img, 'map_havana_1992')

def title_card3():
    img = photo_bg('06_006', 0.34, 5); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 330), 'WHAT WAS WAITING IN', font('Inter-SemiBold.otf', 56), (222, 208, 180), spacing=0.32, anchor='m')
    spaced(d, (W / 2, 410), 'CUBA', font('InterDisplay-Black.otf', 220), INK, spacing=0.06, anchor='m')
    d.rectangle([W / 2 - 90, 700, W / 2 + 90, 708], fill=RED)
    spaced(d, (W / 2, 740), 'IF KENNEDY HAD INVADED', font('InterDisplay-Medium.otf', 64), (222, 208, 180), spacing=0.1, anchor='m')
    spaced(d, (W / 2, 1050), 'STEEL AND STRATEGY', font('Inter-SemiBold.otf', 30), (190, 180, 160), spacing=0.3, anchor='m')
    finish(img, 'title_card')

def end_screen3():
    img = photo_bg('06_006', 0.26, 8); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 170), 'STEEL AND STRATEGY', font('InterDisplay-Bold.otf', 84), INK, spacing=0.12, anchor='m')
    d.rectangle([W / 2 - 80, 290, W / 2 + 80, 297], fill=RED)
    spaced(d, (W / 2, 330), 'THANKS FOR WATCHING', font('Inter-Medium.otf', 34), (205, 195, 175), spacing=0.25, anchor='m')
    finish(img, 'end_screen')

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def quote_card(name, bg, text, who, when):
    img = photo_bg(bg, 0.26, 9); d = ImageDraw.Draw(img, 'RGBA')
    f = font('InterDisplay-SemiBold.otf', 76); lines = wrap(d, text, f, 1650)
    lh = 100; y0 = H / 2 - (len(lines) * lh) / 2 - 80
    spaced(d, (W / 2 - 860, y0 - 120), '\u201c', font('InterDisplay-Black.otf', 200), (170, 58, 48), spacing=0, anchor='l')
    for i, t in enumerate(lines): d.text((W / 2 - 830 + 3, y0 + i * lh + 3), t, font=f, fill=(0, 0, 0, 160)); d.text((W / 2 - 830, y0 + i * lh), t, font=f, fill=INK)
    yb = y0 + len(lines) * lh + 50
    d.rectangle([W / 2 - 830, yb, W / 2 - 730, yb + 7], fill=RED)
    spaced(d, (W / 2 - 830, yb + 40), who.upper(), font('Inter-SemiBold.otf', 40), INK, spacing=0.1)
    spaced(d, (W / 2 - 830, yb + 100), when, font('Inter-Medium.otf', 32), (205, 195, 175), spacing=0.06)
    finish(img, name)

def compare_card(name, bg, a_num, a_lab, b_num, b_lab, head):
    img = photo_bg(bg, 0.26, 8); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 250), head, font('Inter-SemiBold.otf', 40), (215, 204, 180), spacing=0.2, anchor='m')
    for cx, num, lab, col in [(W / 2 - 480, a_num, a_lab, (190, 200, 210)), (W / 2 + 480, b_num, b_lab, INK)]:
        spaced(d, (cx, 450), num, font('InterDisplay-Black.otf', 170), col, spacing=0.03, anchor='m')
        spaced(d, (cx, 690), lab, font('Inter-Medium.otf', 40), (215, 204, 180), spacing=0.1, anchor='m')
    d.rectangle([W / 2 - 3, 430, W / 2 + 3, 760], fill=RED)
    finish(img, name)

def triple_card(name, bg, head, items):
    img = photo_bg(bg, 0.26, 8); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 250), head, font('Inter-SemiBold.otf', 40), (215, 204, 180), spacing=0.2, anchor='m')
    for i, (num, l1, l2) in enumerate(items):
        cx = W / 2 + (i - 1) * 640
        spaced(d, (cx, 430), num, font('InterDisplay-Black.otf', 180), INK, spacing=0.03, anchor='m')
        spaced(d, (cx, 680), l1, font('Inter-SemiBold.otf', 38), INK, spacing=0.1, anchor='m')
        spaced(d, (cx, 735), l2, font('Inter-Medium.otf', 34), (205, 195, 175), spacing=0.08, anchor='m')
    for i in (0, 1): x = W / 2 - 320 + i * 640; d.rectangle([x - 3, 450, x + 3, 780], fill=RED)
    finish(img, name)

DATES = ['27 OCTOBER 1962', 'APRIL 1961', 'SUMMER 1962', '4 SEPTEMBER 1962', '14 OCTOBER 1962', '16 OCTOBER 1962',
         '17 OCTOBER 1962', '19 OCTOBER 1962', '20 OCTOBER 1962', '21 OCTOBER 1962', '22 OCTOBER 1962', 'NOVEMBER 1962',
         '4 OCTOBER 1962', '23 OCTOBER 1962', '25 OCTOBER 1962', '26 OCTOBER 1962', '27 OCTOBER, 10:00', '27 OCTOBER, 20:50',
         '28 OCTOBER 1962', '7 NOVEMBER 1962', '20 NOVEMBER 1962', 'APRIL 1963', '1 DECEMBER 1962', 'JANUARY 1992', '1994']

CHAPTERS = [('ch1', 'PART ONE', 'The Invasion That Never Happened', 'OCTOBER 1962'),
            ('ch2', 'PART TWO', "The Generals' Plan", '16 \u2013 22 OCTOBER 1962'),
            ('ch3', 'PART THREE', 'What Was Waiting', 'OCTOBER 1962'),
            ('ch4', 'PART FOUR', 'Saturday, October 27', '27 OCTOBER 1962'),
            ('ch5', 'PART FIVE', 'The Way Out', '28 OCTOBER \u2013 1 DECEMBER 1962'),
            ('ch6', 'PART SIX', 'What We Learned in 1992', 'JANUARY 1992')]

def slug(t): return ''.join(c if c.isalnum() else '_' for c in t.lower()).strip('_')

if __name__ == '__main__':
    map_ninety(); map_bay_of_pigs(); map_anadyr(); map_u2_sites(); map_range(); map_quarantine()
    map_cuba_warheads(); map_mariel(); map_u2_shootdown(); map_subs(); map_turkey(); map_havana_1992()
    title_card3(); end_screen3()
    fact_card('card_800', '02_004', '800 SORTIES', "THE JOINT CHIEFS' AIR STRIKE, 20 OCTOBER")
    fact_card('card_90', '02_002', '90%', 'OF THE KNOWN MISSILES, AT BEST')
    fact_card('card_60', '03_006', '60%', 'OF THE MISSILES HAD BEEN FOUND, AT MOST')
    compare_card('card_troops', '01_004', '16,000', 'U.S. ESTIMATE', '42,000', 'NEARLY, IN REALITY', 'SOVIET TROOPS IN CUBA, 24 OCTOBER 1962')
    fact_card('card_150', '03_002', '150+', 'SOVIET NUCLEAR WARHEADS IN CUBA')
    fact_card('card_indigirka', '03_003', '90', 'WARHEADS ON THE INDIGIRKA, 4 OCTOBER')
    triple_card('card_tactical', '03_007', 'NUCLEAR WEAPONS AIMED AT AN INVASION',
                [('80', 'CRUISE MISSILE', 'WARHEADS, 14 KT'), ('12', 'LUNA ROCKET', 'WARHEADS'), ('6', 'BOMBS FOR', 'IL-28 BOMBERS')])
    fact_card('card_torpedo', '04_005', '22 TORPEDOES', 'ONE OF THEM NUCLEAR, ON EVERY BOAT')
    fact_card('card_59', '05_005', '59 DAYS', 'SOVIET NUCLEAR WEAPONS IN CUBA, 4 OCT \u2013 1 DEC 1962')
    compare_card('card_1992', '06_002', '16,000', 'TROOPS, U.S. ESTIMATE', '40,000+', 'TROOPS, REALITY', 'WHAT THE PLAN WOULD HAVE MET')
    compare_card('card_1992b', '06_002', '0', 'WARHEADS, U.S. BELIEF', '150+', 'WARHEADS, REALITY', 'WHAT THE PLAN WOULD HAVE MET')
    quote_card('q_lemay', '02_001', 'This is almost as bad as the appeasement at Munich.', 'Gen. Curtis LeMay', 'To President Kennedy, Cabinet Room, 19 October 1962 (White House tape)')
    quote_card('q_taylor', '04_002', 'The best we can offer you is to destroy 90% of the known missiles.', 'Gen. Maxwell Taylor', "21 October 1962, from Robert McNamara's notes")
    quote_card('q_jfk', '05_006', 'An attack by the Soviet Union on the United States, requiring a full retaliatory response upon the Soviet Union.', 'President John F. Kennedy', 'Address to the nation, 22 October 1962')
    quote_card('q_beloborodov1', '03_013', 'There was only one way we could repel a massive assault: by using tactical nuclear weapons against the invaders.', 'Col. Nikolai Beloborodov', 'Commander of the Soviet nuclear warhead stores in Cuba, later memoir')
    quote_card('q_beloborodov2', '03_013', 'But that would be the beginning of the end. Only madmen could unleash a nuclear war.', 'Col. Nikolai Beloborodov', 'Later memoir')
    quote_card('q_khrushchev', '04_001', 'Let us not only relax the forces pulling on the ends of the rope, let us take measures to untie that knot.', 'Nikita Khrushchev', 'Letter to President Kennedy, 26 October 1962')
    quote_card('q_time', '04_002', 'The President has a feeling that time is running out.', 'Joint Chiefs of Staff notes', "Gen. Taylor's briefing, evening of 27 October 1962")
    for t in DATES: overlay_date(slug(t), t)
    for c in CHAPTERS: overlay_chapter(*c)
    print('gfx done')
