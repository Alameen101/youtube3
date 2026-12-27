# Thumbnail of video 11: the captain and the chief of the submarine Triton, 10 May 1960 (National Archives reel 83185 at 5:53.5; the clean
# still comes from channel/film_still.py). Only light, colour and the background are changed: the hull behind them is cleaned of two rusty
# holes and made darker, the chief stands in the light, the captain a little in the shade. The faces are as the camera saw them.
# Usage: python3 thumb11.py OUT.jpg
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import look11 as L
W, H = 1920, 1080; BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; VID = os.path.dirname(HERE)
out = sys.argv[1]
a = np.asarray(Image.open(os.path.join(VID, 'media', 'stills', 'triton_captain_and_chief.png')).convert('RGB'), np.float32) / 255 * 1.25          # the still leaves room above white
def clean(a, poly, up, down=None, side=None):
    """covers a rusty hole in the hull with the plain hull just above it (and below it), inside a polygon that stops at the man's edge"""
    m = Image.new('L', (1440, 1080)); ImageDraw.Draw(m).polygon(poly, fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
    row = lambda y, hi: np.concatenate([a[y - 5:y + 5, :hi].mean(0), np.repeat(a[y - 5:y + 5, hi - 12:hi].mean((0, 1))[None], 1440 - hi, 0)])
    y = np.arange(1080, dtype=np.float32)[:, None, None]
    if down: f = np.clip((y - up[0]) / (down[0] - up[0]), 0, 1); fill = row(*up)[None] * (1 - f) + row(*down)[None] * f
    else: ref = a[:, side[0]:side[1]].mean(1)[:, None]; fill = row(*up)[None] * (ref / ref[up[0]])
    fill = fill + np.random.default_rng(2).normal(0, .004, fill.shape); return a * (1 - m) + fill * m
a = clean(a, [(1140, 196), (1256, 196), (1262, 300), (1222, 316), (1200, 297), (1180, 286), (1160, 276), (1140, 268)], (190, 1440), side=(1275, 1310))
a = clean(a, [(832, 602), (999, 602), (1006, 620), (1015, 640), (1024, 660), (1024, 686), (832, 686)], (594, 984), (696, 985))
SC = 1.60; w, h = int(1440 * SC), int(1080 * SC); ch = [np.asarray(Image.fromarray(a[..., i]).resize((w, h), Image.LANCZOS)) for i in range(3)]; a = np.stack(ch, 2); X0, Y0 = w - W - 16, 178; a = a[Y0:Y0 + H, X0:X0 + W]
P = lambda x, y: (x * SC - X0, y * SC - Y0)          # from the 1440x1080 film picture to the thumbnail
lum = a @ np.float32((.30, .59, .11)); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
blob = lambda cx, cy, rx, ry, p=2: np.exp(-(np.hypot((x - cx) / rx, (y - cy) / ry)) ** p)
fx_, fy_ = P(1085, 500); cx_, cy_ = P(420, 330)
light = .62 + .72 * blob(fx_, fy_ + 60, 430, 560, 2.6) + .10 * blob(cx_, cy_ + 40, 330, 430, 2.4)
a = np.clip(a, 0, 1.3) ** .88 * light[..., None]                                             # a little more light in the shadows of the faces
g = (a @ np.float32((.30, .59, .11)))[..., None]; a = g + (a - g) * 1.12                       # a little more colour
b = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)), np.float32) / 255; a = a + .30 * (a - b)          # clearer shapes
a = a * np.float32((1.0, 1.0, .985)); a = np.where(a > .86, .86 + (1 - np.exp(-(a - .86) / .14)) * .14, a)
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(3.2, 85, 2))
G = np.random.default_rng(4).normal(0, 2.6, (H, W, 1)); im = Image.fromarray(np.clip(np.asarray(im, np.float32) + G, 0, 255).astype(np.uint8))

rx, ry = P(1082, 478); ring = L.stroke('ring', L.ring_pts(rx, ry, 376, 424, seed=4, start=-2.0), 30, 6); ring = (np.clip(ring[0] * .45 + .72 * (ring[0] > .05), 0, 1),) + ring[1:]      # fuller than in the film: it has to read at the size of a stamp
def text(items, size, path=BLACK, off=9):
    """items: (text, x, y, colour)"""
    global im
    sh = Image.new('L', (W, H)); d = ImageDraw.Draw(sh); f = ImageFont.truetype(path, size)
    for t, tx, ty, c in items: d.text((tx, ty), t, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .85))); im.paste((0, 0, 0), (off, off), sh.point(lambda v: int(v * .8))); d = ImageDraw.Draw(im)
    for t, tx, ty, c in items: d.text((tx, ty), t, font=f, fill=c)
def wide(t, size, path=BLACK): return ImageFont.truetype(path, size).getlength(t)
L.draw(im, ring, 1.0, L.WAX)
s = 196; text([('HE', 40, 624, L.WAX), ('RAN', 40 + wide('HE ', s), 624, (250, 250, 247)), ('THE SHIP', 40, 624 + int(s * 1.02), (250, 250, 247))], s)          # HE has the colour of the ring
f = ImageFont.truetype(BLACK, 44); t = 'REAL FILM, 1960'; tw = f.getlength(t); d = ImageDraw.Draw(im); d.rectangle([W - 40 - tw - 48, 36, W - 40, 104], fill=L.PLATE); d.text((W - 64, 70), t, font=f, fill=(20, 20, 18), anchor='rm')
im.save(out, quality=93)
