# Makes every graphic the edit needs that is not an AI image:
# maps, title card, text cards, end screen, date stamps and chapter titles.
# Usage: python3 graphics.py BUILD_DIR   (BUILD_DIR/ne holds Natural Earth 110m countries)
import sys, os, math
import numpy as np
import shapefile
from shapely.geometry import shape, Polygon, LineString, box, Point
from shapely.ops import unary_union, split
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BUILD = sys.argv[1] if len(sys.argv) > 1 else 'build'
OUT = os.path.join(BUILD, 'gfx'); os.makedirs(OUT, exist_ok=True)
W, H = 2240, 1260          # maps and cards: a little over 1080p so they can drift slowly
FD = '/usr/share/fonts/opentype/inter/'
def font(name, size): return ImageFont.truetype(FD + name, size)

# palette (matches the gouache images: steel blue, slate, faded red, sepia)
SEA = (38, 52, 64); SEA2 = (24, 33, 42)
LAND = (176, 162, 133); LAND_DIM = (120, 112, 96)
WEST = (86, 120, 158); EAST = (158, 62, 52); AMBER = (196, 150, 82)
INK = (236, 228, 210); RED = (170, 58, 48)
BORDER = (40, 38, 34)

# ---------- countries ----------
R = shapefile.Reader(os.path.join(BUILD, 'ne', 'naturalearth_lowres'))
C = {}
for sr in R.shapeRecords():
    C[sr.record[2]] = shape(sr.shape.__geo_interface__)

USSR15 = ['Russia', 'Ukraine', 'Belarus', 'Estonia', 'Latvia', 'Lithuania', 'Moldova', 'Georgia', 'Armenia',
          'Azerbaijan', 'Kazakhstan', 'Uzbekistan', 'Turkmenistan', 'Kyrgyzstan', 'Tajikistan']
def U(names): return unary_union([C[n] for n in names if n in C])

# inner German border, approximate, north to south (lon, lat)
IGB = [(10.89, 54.3), (10.89, 53.96), (10.80, 53.70), (10.93, 53.58), (10.62, 53.38), (11.0, 53.25), (11.57, 53.04),
       (11.30, 52.88), (10.77, 52.85), (10.93, 52.60), (10.95, 52.40), (11.05, 52.22), (10.75, 52.0), (10.55, 51.75),
       (10.60, 51.60), (10.20, 51.45), (10.05, 51.30), (10.0, 51.05), (10.20, 50.85), (9.95, 50.65), (10.30, 50.45),
       (10.75, 50.35), (10.95, 50.32), (11.30, 50.35), (11.60, 50.40), (11.90, 50.32), (12.10, 50.32), (12.10, 50.0)]
EAST_CLOSE = Polygon(IGB + [(16, 50.0), (16, 54.3)])
GER_E = C['Germany'].intersection(EAST_CLOSE)
GER_W = C['Germany'].difference(EAST_CLOSE)
BERLIN = (13.40, 52.52)

class Proj:
    def __init__(s, lon0, lon1, lat0, lat1, w=W, h=H):
        s.latc = (lat0 + lat1) / 2; s.lonc = (lon0 + lon1) / 2
        s.k = min(w / ((lon1 - lon0) * math.cos(math.radians(s.latc))), h / (lat1 - lat0))
        s.w, s.h = w, h
    def __call__(s, lon, lat):
        return (s.w / 2 + (lon - s.lonc) * math.cos(math.radians(s.latc)) * s.k, s.h / 2 - (lat - s.latc) * s.k)

def rings(g):
    if g.is_empty: return []
    polys = [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
    return polys

def grain(img, amt=10, seed=1):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.float32)
    n = rng.normal(0, 1, (img.size[1] // 3 + 1, img.size[0] // 3 + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize(img.size, Image.BICUBIC)).astype(np.float32) - 128
    a += (n[..., None] / 40) * amt
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def vignette(img, strength=0.45):
    w, h = img.size
    y, x = np.ogrid[0:h, 0:w]
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / math.sqrt(2)
    m = 1 - strength * np.clip(d, 0, 1) ** 2
    a = np.asarray(img).astype(np.float32) * m[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def sea(w=W, h=H):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(SEA, np.float32) * (1 - y) + np.array(SEA2, np.float32) * y
    a = np.broadcast_to(a, (h, w, 3))
    return Image.fromarray(a.astype(np.uint8))

def draw_geom(d, P, g, fill, outline=BORDER, width=2):
    for p in rings(g):
        ext = [P(*c) for c in p.exterior.coords]
        d.polygon(ext, fill=fill)
        d.line(ext + [ext[0]], fill=outline, width=width)

def spaced(d, xy, text, f, fill, spacing=0.12, anchor='l', shadow=True):
    # letter-spaced caps; anchor l/m for left or middle
    sp = f.size * spacing
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + sp * (len(text) - 1)
    x, y = xy
    if anchor == 'm': x -= total / 2
    for ch, cw in zip(text, widths):
        if shadow: d.text((x + 3, y + 3), ch, font=f, fill=(0, 0, 0, 160))
        d.text((x, y), ch, font=f, fill=fill)
        x += cw + sp
    return total

def label(d, P, lon, lat, text, size=30, fill=INK, anchor='m'):
    x, y = P(lon, lat)
    spaced(d, (x, y - size / 2), text, font('Inter-SemiBold.otf', size), fill, anchor=anchor)

def dot(d, P, lon, lat, r=9, fill=INK):
    x, y = P(lon, lat)
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=(20, 20, 20), width=3)

def title_block(d, title, sub=None):
    spaced(d, (110, 90), title, font('InterDisplay-Bold.otf', 64), INK, spacing=0.06)
    d.rectangle([110, 175, 210, 181], fill=RED)
    if sub: spaced(d, (110, 200), sub, font('Inter-Medium.otf', 30), (210, 200, 180), spacing=0.08)

def legend(d, items, x=110, y=H - 110):
    f = font('Inter-SemiBold.otf', 28)
    for col, txt in reversed(items):
        d.rectangle([x, y - 26, x + 40, y + 2], fill=col, outline=BORDER, width=2)
        spaced(d, (x + 58, y - 30), txt, f, INK, spacing=0.08)
        y -= 52

def dashed(d, pts, fill, width=5, dash=22, gap=14):
    acc = 0; on = True
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); t = 0
        while t < L:
            seg = min(L - t, (dash if on else gap) - acc)
            if on:
                d.line([(x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L),
                        (x0 + (x1 - x0) * (t + seg) / L, y0 + (y1 - y0) * (t + seg) / L)], fill=fill, width=width)
            t += seg; acc += seg
            if acc >= (dash if on else gap): acc = 0; on = not on

def finish(img, name):
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img = grain(img, 9); img = vignette(img, 0.5)
    img.save(os.path.join(OUT, name + '.png'))
    print('made', name)

def base_map(P, colors, default=LAND_DIM, world=None):
    img = sea(); d = ImageDraw.Draw(img, 'RGBA')
    for n, g in C.items():
        if n in ('Germany',): continue
        draw_geom(d, P, g, colors.get(n, default))
    return img, d

def germany(d, P, east=EAST, west=WEST):
    draw_geom(d, P, GER_W, west); draw_geom(d, P, GER_E, east)

# ---------- maps ----------
def map_germany_zones():
    P = Proj(3, 22, 46.5, 56.5)
    img, d = base_map(P, {})
    germany(d, P)
    x, y = P(*BERLIN); d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=WEST, outline=INK, width=4)
    label(d, P, 13.4, 53.0, 'BERLIN', 32)
    label(d, P, 12.3, 51.6, 'SOVIET ZONE', 32)
    label(d, P, 8.9, 50.6, 'AMERICAN, BRITISH', 28); label(d, P, 8.9, 50.15, 'AND FRENCH ZONES', 28)
    title_block(d, 'GERMANY, 1945', 'Berlin lay deep inside the Soviet zone')
    finish(img, 'map_germany_zones')

def map_germany90():
    P = Proj(3, 22, 46.5, 56.5)
    img, d = base_map(P, {})
    germany(d, P, WEST, WEST)
    dot(d, P, *BERLIN, r=12)
    label(d, P, 13.4, 53.0, 'BERLIN', 32)
    label(d, P, 10.2, 51.0, 'GERMANY', 40)
    title_block(d, 'GERMANY, 1990', 'Reunified, inside NATO')
    finish(img, 'map_germany90')

def map_berlin_routes():
    P = Proj(6, 18, 49.3, 55.3)
    img, d = base_map(P, {})
    germany(d, P)
    for a in [(10.0, 53.55), (9.73, 52.37), (8.68, 50.11)]:  # Hamburg, Hanover, Frankfurt
        dashed(d, [P(*a), P(*BERLIN)], INK, width=6)
        dot(d, P, *a, r=8)
    x, y = P(*BERLIN); d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=WEST, outline=INK, width=4)
    label(d, P, 13.4, 52.95, 'WEST BERLIN', 32)
    label(d, P, 12.6, 51.3, 'SOVIET ZONE', 30)
    title_block(d, 'BERLIN, 1948', 'Every way in crossed Soviet-held ground')
    finish(img, 'map_berlin_routes')

def map_1946():
    P = Proj(14, 64, 27, 47)
    cols = {n: EAST for n in USSR15}
    for n in ('Greece', 'Turkey', 'Iran'): cols[n] = AMBER
    img, d = base_map(P, cols)
    germany(d, P, LAND_DIM, LAND_DIM)
    label(d, P, 22.0, 39.3, 'GREECE', 30); label(d, P, 34.5, 39.0, 'TURKEY', 32); label(d, P, 54.0, 32.5, 'IRAN', 34)
    label(d, P, 44.0, 45.3, 'SOVIET UNION', 30)
    title_block(d, '1946', 'Pressure on three fronts')
    finish(img, 'map_1946')

NATO49 = ['United Kingdom', 'France', 'Belgium', 'Netherlands', 'Luxembourg', 'Norway', 'Denmark', 'Iceland', 'Italy', 'Portugal']
EAST49 = USSR15 + ['Poland', 'Czechia', 'Slovakia', 'Hungary', 'Romania', 'Bulgaria', 'Albania']

def map_europe(year, nato, east, west_germany, name, sub, east_label):
    P = Proj(-25, 48, 34, 71.5)
    cols = {n: WEST for n in nato}; cols.update({n: EAST for n in east})
    img, d = base_map(P, cols)
    germany(d, P, EAST, WEST if west_germany else LAND_DIM)
    title_block(d, f'EUROPE, {year}', sub)
    legend(d, [(WEST, 'NATO, WITH THE UNITED STATES AND CANADA'), (EAST, east_label)])
    finish(img, name)

def map_korea():
    P = Proj(118, 136, 32.5, 43.8)
    korea = U(['North Korea', 'South Korea'])
    img, d = base_map(P, {'North Korea': LAND, 'South Korea': LAND})
    draw_geom(d, P, korea.intersection(box(100, 38, 140, 50)), EAST)
    draw_geom(d, P, korea.intersection(box(100, 20, 140, 38)), WEST)
    dashed(d, [P(118, 38), P(136, 38)], INK, width=5)
    label(d, P, 133.3, 38.45, '38TH PARALLEL', 30)
    label(d, P, 127.0, 40.3, 'SOVIET ZONE', 28); label(d, P, 127.9, 36.4, 'AMERICAN ZONE', 28)
    title_block(d, 'KOREA, 1945', 'A temporary line')
    finish(img, 'map_korea')

def map_cuba():
    P = Proj(-90, -62, 16.5, 32.5)
    img, d = base_map(P, {'Cuba': EAST, 'United States of America': WEST})
    c = (-74.1, 20.2); r = 7.0
    pts = [P(c[0] + r * math.sin(math.radians(b)) / math.cos(math.radians(21.8)), c[1] + r * math.cos(math.radians(b)))
           for b in range(-28, 170, 3)]
    dashed(d, pts, INK, width=6)
    label(d, P, -79.4, 22.0, 'CUBA', 32); label(d, P, -81.6, 28.6, 'FLORIDA', 30)
    label(d, P, -63.0, 25.4, 'QUARANTINE LINE', 28)
    title_block(d, 'OCTOBER 1962', 'A naval quarantine of Cuba')
    finish(img, 'map_cuba')

def map_vietnam():
    P = Proj(96, 118, 7.5, 24.5)
    vn = C['Vietnam']
    img, d = base_map(P, {'Vietnam': LAND})
    draw_geom(d, P, vn.intersection(box(90, 17, 120, 30)), EAST)
    draw_geom(d, P, vn.intersection(box(90, 0, 120, 17)), WEST)
    label(d, P, 103.4, 22.6, 'NORTH', 28); label(d, P, 103.4, 22.1, 'VIETNAM', 28)
    label(d, P, 108.0, 13.6, 'SOUTH', 28); label(d, P, 108.0, 13.1, 'VIETNAM', 28)
    label(d, P, 108.2, 19.3, 'GULF OF TONKIN', 28)
    dot(d, P, 105.85, 21.03); dot(d, P, 106.66, 10.76)
    label(d, P, 104.2, 10.4, 'SAIGON', 26); label(d, P, 104.0, 20.55, 'HANOI', 24)
    title_block(d, 'VIETNAM', 'August 1964')
    finish(img, 'map_vietnam')

def map_ussr91():
    P = Proj(18, 128, 34, 78)
    shades = [(158, 62, 52), (178, 96, 70), (140, 74, 60), (190, 120, 84), (122, 56, 48)]
    cols = {n: shades[i % len(shades)] for i, n in enumerate(USSR15)}
    img, d = base_map(P, cols)
    germany(d, P, LAND_DIM, LAND_DIM)
    for n, lon, lat, s in [('RUSSIA', 95, 63, 40), ('UKRAINE', 31.5, 49.2, 26), ('BELARUS', 28, 53.6, 22),
                           ('KAZAKHSTAN', 67, 48, 30)]:
        label(d, P, lon, lat, n, s)
    title_block(d, 'DECEMBER 1991', 'The end of the Soviet Union')
    finish(img, 'map_ussr91')

WORLD_WEST = NATO49 + ['United States of America', 'Canada', 'Greece', 'Turkey']
WORLD_EAST = EAST49 + ['China', 'Mongolia', 'North Korea']
def world_bg(dim=0.55):
    P = Proj(-170, 190, -56, 82, W, H)
    cols = {n: WEST for n in WORLD_WEST}; cols.update({n: EAST for n in WORLD_EAST})
    img = sea(); d = ImageDraw.Draw(img, 'RGBA')
    for n, g in C.items():
        if n == 'Antarctica': continue
        draw_geom(d, P, g, cols.get(n, LAND_DIM), width=1)
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(img).astype(np.float32) * dim
    return Image.fromarray(a.astype(np.uint8))

def title_card():
    img = world_bg(0.42); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 420), 'THE COLD WAR', font('InterDisplay-Black.otf', 190), INK, spacing=0.05, anchor='m')
    d.rectangle([W / 2 - 90, 660, W / 2 + 90, 668], fill=RED)
    spaced(d, (W / 2, 700), '1945  –  1991', font('InterDisplay-Medium.otf', 86), (222, 208, 180), spacing=0.12, anchor='m')
    spaced(d, (W / 2, 1050), 'STEEL AND STRATEGY', font('Inter-SemiBold.otf', 30), (190, 180, 160), spacing=0.3, anchor='m')
    finish(img, 'title_card')

def end_screen():
    img = world_bg(0.3); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 170), 'STEEL AND STRATEGY', font('InterDisplay-Bold.otf', 84), INK, spacing=0.12, anchor='m')
    d.rectangle([W / 2 - 80, 290, W / 2 + 80, 297], fill=RED)
    spaced(d, (W / 2, 330), 'THANKS FOR WATCHING', font('Inter-Medium.otf', 34), (205, 195, 175), spacing=0.25, anchor='m')
    finish(img, 'end_screen')

def text_card(name, big, small):
    img = world_bg(0.28); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 470), big, font('InterDisplay-Bold.otf', 110), INK, spacing=0.06, anchor='m')
    d.rectangle([W / 2 - 70, 625, W / 2 + 70, 632], fill=RED)
    spaced(d, (W / 2, 670), small, font('Inter-Medium.otf', 44), (215, 204, 180), spacing=0.1, anchor='m')
    finish(img, name)

# ---------- overlays (1920x1080 RGBA, composited as-is) ----------
def overlay_date(name, text):
    f = font('Inter-SemiBold.otf', 34)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = sum(tmp.textlength(ch, font=f) for ch in text) + f.size * 0.16 * (len(text) - 1)
    w, h = int(tw + 120), 110
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    # soft dark backing strip
    back = Image.new('L', (w, h), 0); bd = ImageDraw.Draw(back)
    bd.rectangle([0, 20, w - 30, h - 20], fill=150)
    back = back.filter(ImageFilter.GaussianBlur(14))
    img.putalpha(back)
    d = ImageDraw.Draw(img)
    d.rectangle([30, 34, 36, 76], fill=RED + (255,))
    spaced(d, (56, 36), text, f, INK + (255,), spacing=0.16)
    img.save(os.path.join(OUT, f'ov_{name}.png'))

def overlay_chapter(name, part, title, years):
    w, h = 1300, 330
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    back = Image.new('L', (w, h), 0); bd = ImageDraw.Draw(back)
    bd.rectangle([0, 40, w - 160, h - 40], fill=205)
    back = back.filter(ImageFilter.GaussianBlur(32))
    img.putalpha(back)
    d = ImageDraw.Draw(img)
    spaced(d, (90, 62), part, font('Inter-SemiBold.otf', 32), (214, 120, 100, 255), spacing=0.3)
    spaced(d, (88, 112), title, font('InterDisplay-Bold.otf', 82), INK + (255,), spacing=0.03)
    spaced(d, (90, 222), years, font('Inter-Medium.otf', 38), (215, 204, 180, 255), spacing=0.14)
    img.save(os.path.join(OUT, f'ch_{name}.png'))

if __name__ == '__main__':
    map_germany_zones(); map_germany90(); map_berlin_routes(); map_1946()
    map_europe(1949, NATO49, EAST49, False, 'map_europe49_nato', 'The North Atlantic Treaty', 'SOVIET UNION AND EASTERN EUROPE')
    map_europe(1949, NATO49, EAST49, False, 'map_europe49_blocs', 'Two armed camps', 'SOVIET UNION AND EASTERN EUROPE')
    map_europe(1955, NATO49 + ['Greece', 'Turkey'], EAST49, True, 'map_europe55', 'Two military blocs', 'WARSAW PACT')
    map_korea(); map_cuba(); map_vietnam(); map_ussr91()
    title_card(); end_screen()
    text_card('card_gorbachev', 'GORBACHEV RESIGNS', '25 DECEMBER 1991')
    text_card('card_testban', 'LIMITED TEST BAN TREATY', '1963')
    text_card('card_china', 'NIXON IN CHINA', 'FEBRUARY 1972')
    text_card('card_moscow72', 'TWO AGREEMENTS IN MOSCOW', '26 MAY 1972')
    text_card('card_coup', 'COUP ATTEMPT IN MOSCOW', 'AUGUST 1991')
    print('gfx done')
