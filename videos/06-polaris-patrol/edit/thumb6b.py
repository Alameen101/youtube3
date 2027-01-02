# New thumbnail of video 6 (28 December 2026): a young sailor at the wheel of USS George Washington, November 1960, with an officer behind him.
# National Archives reel 83408 (428-NPC-31236) at 8:19.3; the clean still comes from channel/film_still.py (four neighbouring film pictures
# averaged). Only light and tone are changed: the left side is darker for the words, the shadows are a little blue. The faces are as the
# camera saw them. Usage: python3 thumb6b.py OUT.jpg [WORDS_WHITE WORDS_YELLOW]
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); W, H = 1920, 1080
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YELLOW = (255, 208, 44); WHITE = (250, 250, 247)
out = sys.argv[1]; one, two = (sys.argv[2:4] if len(sys.argv) > 3 else ("DON'T BE", 'FOUND'))
g = np.asarray(Image.open(os.path.join(VID, 'media', 'stills', 'helmsman_1960.png')).convert('L'), np.float32) / 255 * 1.25          # the still leaves room above white
SC = 1.50; w, h = int(1440 * SC), int(1080 * SC); X0, Y0 = w - W, 4
a = np.asarray(Image.fromarray(g).resize((w, h), Image.LANCZOS))[Y0:Y0 + H, X0:X0 + W]
P = lambda x, y: (x * SC - X0, y * SC - Y0)          # from the 1440x1080 film picture to the thumbnail
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
blob = lambda cx, cy, rx, ry, p=2: np.exp(-(np.hypot((x - cx) / rx, (y - cy) / ry)) ** p)
sx, sy = P(1105, 460); ox, oy = P(715, 160)          # the sailor, the officer
light = .52 + .46 * blob(sx, sy + 40, 420, 480, 2.6) + .30 * blob(ox, oy + 10, 260, 310, 2.6)
dust = np.exp(-(np.hypot(x - 880, y - 848) / 13) ** 4); a = a * (1 - dust) + .02 * dust          # one speck of dust on the film
a = np.clip(a, 0, 1.3) ** .80 * light                                                        # more light in the shadows of the faces
a = a * (1 - .72 * np.clip((760 - x) / 420, 0, 1) * np.clip((y - 330) / 220, 0, 1))            # the words stand here
b = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)), np.float32) / 255; a = a + .16 * (a - b)      # clearer shapes
a = np.where(a > .84, .84 + (1 - np.exp(-(a - .84) / .16)) * .16, np.clip(a, 0, None))
lo, hi = np.float32((.030, .062, .125)), np.float32((1.0, .985, .955)); c = lo * (1 - a[..., None]) ** 1.6 + hi * a[..., None]          # black-and-white film, the shadows a little blue
im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2.6, 45, 2))
G = np.random.default_rng(4).normal(0, 2.4, (H, W, 1)); im = Image.fromarray(np.clip(np.asarray(im, np.float32) + G, 0, 255).astype(np.uint8))

def text(items, size, off=9):
    """items: (text, x, y, colour)"""
    global im
    sh = Image.new('L', (W, H)); d = ImageDraw.Draw(sh); f = ImageFont.truetype(BLACK, size)
    for t, tx, ty, _ in items: d.text((tx, ty), t, font=f, fill=255)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * .9))); im.paste((0, 0, 0), (off, off), sh.point(lambda v: int(v * .8))); d = ImageDraw.Draw(im)
    for t, tx, ty, col in items: d.text((tx, ty), t, font=f, fill=col)
s = 206; text([(one, 44, 578, WHITE), (two, 44, 578 + int(s * 1.03), YELLOW)], s)
f = ImageFont.truetype(BLACK, 44); t = 'REAL FILM, 1960'; tw = f.getlength(t); d = ImageDraw.Draw(im); d.rectangle([40, 36, 40 + tw + 48, 104], fill=(240, 196, 52)); d.text((64, 70), t, font=f, fill=(20, 20, 18), anchor='lm')
im.save(out, quality=93)
