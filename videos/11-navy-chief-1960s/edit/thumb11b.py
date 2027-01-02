# Second thumbnail of video 11, kept ready in case the first one is clicked too little: only the chief of the Triton, 10 May 1960, looking
# straight at the viewer (the same real film picture as in thumb11.py, reel 83185 at 5:53.5). Only light, colour and the background are
# changed: the hull behind him is cleaned of two rusty holes and darker on the left, where the words stand. The face is as the camera saw it.
# Usage: python3 thumb11b.py OUT.jpg
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); W, H = 1920, 1080
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YELLOW = (255, 208, 44); WHITE = (250, 250, 247); out = sys.argv[1]
a = np.asarray(Image.open(os.path.join(VID, 'media', 'stills', 'triton_captain_and_chief.png')).convert('RGB'), np.float32) / 255 * 1.25          # the still leaves room above white
def clean(a, poly, up, down=None, side=None):
    """covers a rusty hole in the hull with the plain hull just above it (and below it), inside a polygon that stops at the man's edge (as in thumb11.py)"""
    m = Image.new('L', (1440, 1080)); ImageDraw.Draw(m).polygon(poly, fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
    row = lambda y, hi: np.concatenate([a[y - 5:y + 5, :hi].mean(0), np.repeat(a[y - 5:y + 5, hi - 12:hi].mean((0, 1))[None], 1440 - hi, 0)])
    y = np.arange(1080, dtype=np.float32)[:, None, None]
    if down: f = np.clip((y - up[0]) / (down[0] - up[0]), 0, 1); fill = row(*up)[None] * (1 - f) + row(*down)[None] * f
    else: ref = a[:, side[0]:side[1]].mean(1)[:, None]; fill = row(*up)[None] * (ref / ref[up[0]])
    fill = fill + np.random.default_rng(2).normal(0, .004, fill.shape); return a * (1 - m) + fill * m
a = clean(a, [(1140, 196), (1256, 196), (1262, 300), (1222, 316), (1200, 297), (1180, 286), (1160, 276), (1140, 268)], (190, 1440), side=(1275, 1310))
a = clean(a, [(832, 602), (999, 602), (1006, 620), (1015, 640), (1024, 660), (1024, 686), (832, 686)], (594, 984), (696, 985))
SC = 2.12; CX, CY = 1082, 492; TX, TY = 1385, 560          # the middle of the head on the film goes to TX, TY on the thumbnail
x0, y0 = CX - TX / SC, CY - TY / SC; x1, y1 = x0 + W / SC, y0 + H / SC; print('film box', round(x0), round(y0), round(x1), round(y1))
pad = 200; big = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode='edge'); ch = [np.asarray(Image.fromarray(big[..., i]).transform((W, H), Image.EXTENT, (x0 + pad, y0 + pad, x1 + pad, y1 + pad), Image.BICUBIC)) for i in range(3)]; a = np.stack(ch, 2)
y, x = np.mgrid[0:H, 0:W].astype(np.float32); blob = lambda cx, cy, rx, ry, p=2: np.exp(-(np.hypot((x - cx) / rx, (y - cy) / ry)) ** p)
light = .50 + .80 * blob(TX, TY + 40, 520, 640, 2.8)
light = light * (1 - .86 * np.clip((900 - x) / 340, 0, 1) ** 1.3)          # the captain beside him goes into the shade behind the words
a = np.clip(a, 0, 1.3) ** .82 * light[..., None]
g = (a @ np.float32((.30, .59, .11)))[..., None]; a = g + (a - g) * 1.12
b = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30)), np.float32) / 255; a = a + .22 * (a - b)
a = np.where(a > .86, .86 + (1 - np.exp(-(a - .86) / .14)) * .14, a)
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(4.0, 90, 2))
G = np.random.default_rng(4).normal(0, 2.6, (H, W, 1)); im = Image.fromarray(np.clip(np.asarray(im, np.float32) + G, 0, 255).astype(np.uint8))
def text(items, size, off=9):
    global im
    sh = Image.new('L', (W, H)); d = ImageDraw.Draw(sh); f = ImageFont.truetype(BLACK, size)
    for t, tx, ty, _ in items: d.text((tx, ty), t, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .9))); im.paste((0, 0, 0), (off, off), sh.point(lambda v: int(v * .8))); d = ImageDraw.Draw(im)
    for t, tx, ty, c in items: d.text((tx, ty), t, font=f, fill=c)
one, two = (sys.argv[2:4] if len(sys.argv) > 3 else ('REMEMBER', 'HIM?')); s = 172
while ImageFont.truetype(BLACK, s).getlength(one) > 930: s -= 2
text([(one, 44, 330, WHITE)], s); S2 = min(330, int(s * 930 / ImageFont.truetype(BLACK, s).getlength(two))); text([(two, 38, 330 + int(s * 1.02), YELLOW)], S2)
f = ImageFont.truetype(BLACK, 44); t = 'REAL FILM, 1960'; tw = f.getlength(t); d = ImageDraw.Draw(im); d.rectangle([40, 36, 40 + tw + 48, 104], fill=(240, 196, 52)); d.text((64, 70), t, font=f, fill=(20, 20, 18), anchor='lm')
im.save(out, quality=93)
