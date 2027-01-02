# Makes every graphic video 2 needs that is not an AI image:
# maps, title card, fact cards, end screen, date stamps and chapter titles.
# Usage: python3 graphics.py BUILD_DIR   (BUILD_DIR/ne holds Natural Earth 110m countries)
import sys, os, math
import numpy as np
import shapefile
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

R = shapefile.Reader(os.path.join(BUILD, 'ne', 'naturalearth_lowres'))
C = {sr.record[2]: shape(sr.shape.__geo_interface__) for sr in R.shapeRecords()}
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

def draw_geom(d, P, g, fill, outline=BORDER, width=2):
    for p in rings(g):
        ext = [P(*c) for c in p.exterior.coords]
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

def base_map(P, colors, default=LAND_DIM):
    img = sea(); d = ImageDraw.Draw(img, 'RGBA')
    for n, g in C.items():
        if n != 'Antarctica': draw_geom(d, P, g, colors.get(n, default))
    return img, d

def map_u2():
    P = Proj(10, 150, 30, 78)
    img, d = base_map(P, {n: EAST for n in USSR15})
    label(d, P, 90, 62, 'SOVIET UNION', 44)
    title_block(d, '1 MAY 1960', 'A U-2 spy plane is shot down over the Soviet Union')
    finish(img, 'map_u2')

def map_kadena():
    P = Proj(92, 142, 8, 40)
    img, d = base_map(P, {'Laos': EAST, 'Japan': WEST})
    draw_geom(d, P, C['Vietnam'].intersection(box(90, 17, 120, 30)), EAST)
    kad = (127.77, 26.35); hanoi = (105.85, 21.03)
    dashed(d, arc(P(*kad), P(*hanoi), 0.12), AMBER, width=6)
    dot(d, P, *kad, r=12, fill=AMBER)
    label(d, P, 131.6, 27.4, 'KADENA AIR BASE', 30); label(d, P, 131.6, 25.9, 'OKINAWA', 26, fill=(215, 204, 180))
    label(d, P, 104.6, 23.8, 'NORTH VIETNAM', 28); label(d, P, 102.5, 17.0, 'LAOS', 28)
    title_block(d, 'FROM 1968', 'Missions over North Vietnam and Laos')
    finish(img, 'map_kadena')

def map_libya():
    P = Proj(-8, 42, 20, 46)
    img, d = base_map(P, {'Libya': EAST})
    label(d, P, 17.5, 26.5, 'LIBYA', 44); label(d, P, 18.0, 35.6, 'MEDITERRANEAN SEA', 28, fill=(190, 200, 210))
    title_block(d, 'APRIL 1986', 'Photographing the results of the raid')
    finish(img, 'map_libya')

def map_record():
    P = Proj(-126, -66, 23, 51)
    img, d = base_map(P, {'United States of America': LAND})
    la = (-118.25, 34.05); dc = (-77.04, 38.90)
    pts = arc(P(*la), P(*dc), -0.12)
    d.line(pts, fill=AMBER, width=8)
    dot(d, P, *la, r=13, fill=AMBER); dot(d, P, *dc, r=13, fill=AMBER)
    label(d, P, -113.5, 32.6, 'LOS ANGELES', 30); label(d, P, -77.5, 37.2, 'WASHINGTON, D.C.', 30)
    x, y = P(-97, 33.2)
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rectangle([x - 470, y - 20, x + 470, y + 120], fill=200)
    img.paste(Image.new('RGB', img.size, (18, 22, 28)), (0, 0), m.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (x, y), '1 HR  4 MIN  20 SEC', font('InterDisplay-Bold.otf', 76), INK, spacing=0.05, anchor='m')
    title_block(d, '6 MARCH 1990', 'The last flight of its service career')
    finish(img, 'map_record')

def photo_bg(name, dim=0.35, blur=6):
    im = Image.open(os.path.join(IMG, name + '.jpg')).convert('RGB')
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(blur))
    return Image.fromarray((np.asarray(im).astype(np.float32) * dim).astype(np.uint8))

def title_card():
    img = photo_bg('01_007', 0.38, 5); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 360), 'INSIDE THE', font('Inter-SemiBold.otf', 52), (222, 208, 180), spacing=0.4, anchor='m')
    spaced(d, (W / 2, 440), 'SR-71 BLACKBIRD', font('InterDisplay-Black.otf', 176), INK, spacing=0.04, anchor='m')
    d.rectangle([W / 2 - 90, 680, W / 2 + 90, 688], fill=RED)
    spaced(d, (W / 2, 720), 'THE JET BUILT TO OUTRUN MISSILES', font('InterDisplay-Medium.otf', 60), (222, 208, 180), spacing=0.1, anchor='m')
    spaced(d, (W / 2, 1050), 'STEEL AND STRATEGY', font('Inter-SemiBold.otf', 30), (190, 180, 160), spacing=0.3, anchor='m')
    finish(img, 'title_card')

def end_screen():
    img = photo_bg('06_014', 0.28, 8); d = ImageDraw.Draw(img, 'RGBA')
    spaced(d, (W / 2, 170), 'STEEL AND STRATEGY', font('InterDisplay-Bold.otf', 84), INK, spacing=0.12, anchor='m')
    d.rectangle([W / 2 - 80, 290, W / 2 + 80, 297], fill=RED)
    spaced(d, (W / 2, 330), 'THANKS FOR WATCHING', font('Inter-Medium.otf', 34), (205, 195, 175), spacing=0.25, anchor='m')
    finish(img, 'end_screen')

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

if __name__ == '__main__':
    map_u2(); map_kadena(); map_libya(); map_record()
    title_card(); end_screen()
    fact_card('card_heat', '03_001', '600 °F', 'OUTSIDE SURFACES AT MACH 3')
    fact_card('card_mach', '04_015', 'MACH 3.2', 'MORE THAN 16 MILES UP')
    fact_card('card_32', '01_008', '32 BUILT', 'NONE LOST TO ENEMY FIRE')
    print('gfx done')
