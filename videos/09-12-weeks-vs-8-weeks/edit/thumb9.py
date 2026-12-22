# Thumbnail for video 9: two real film frames side by side (National Archives reels 127-R-3261 and 330-DIMOC-23489DN).
# No AI images. Usage: python3 thumb9.py  -> thumbnail/thumbnail_which_one_were_you.jpg
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(os.path.dirname(HERE), 'thumbnail'); W, H = 1920, 1080
FD = '/usr/share/fonts/opentype/inter/'; BLACK = FD + 'InterDisplay-Black.otf'; YEL, WHITE, PAPER, INK, RED = (255, 206, 38), (248, 246, 241), (247, 245, 240), (16, 16, 18), (200, 28, 28)

def levels(im, gamma, sat, lo=0.8, hi=99.6, cast=1.0):
    a = np.asarray(im.convert('RGB')).astype(np.float32); m = a.reshape(-1, 3).mean(0); a *= np.clip(m.mean() / m, .65, 1.6) ** cast
    l, h = np.percentile(a, lo), np.percentile(a, hi); u = np.clip((a - l) / (h - l), 0, 1) ** gamma; g = u.mean(2, keepdims=True); return np.clip(g + (u - g) * sat, 0, 1)
def calm(im, cx, cy, rx, ry, r=5):
    """softens the blocky film noise behind the head only; the face keeps its real grain"""
    a = np.asarray(im.convert('RGB')).astype(np.float32); b = np.asarray(im.convert('RGB').filter(ImageFilter.GaussianBlur(r))).astype(np.float32); y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    m = np.clip((np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) - 1.0) / 0.12, 0, 1)[..., None]; return Image.fromarray(np.clip(a * (1 - m) + b * m, 0, 255).astype(np.uint8))
def spot(shape, cx, cy, rx, ry):
    y, x = np.mgrid[0:shape[0], 0:shape[1]]; r = np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2); return np.clip(1.25 - r, 0, 1)[..., None] ** 1.2
def panel(a, cx, cy, k, w, h, fx, fy):
    im = Image.fromarray((a * 255).astype(np.uint8)); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 80, 2)); c = Image.new('RGB', (w, h), (12, 13, 15)); c.paste(im, (int(fx - cx * k), int(fy - cy * k))); return c
def tall(parts, size, sx=0.80, shadow=10):
    """heavy, slightly narrowed letters with a hard shadow"""
    f = ImageFont.truetype(BLACK, size); w = int(sum(f.getlength(t) for t, _ in parts)) + 60; lay = Image.new('RGBA', (w, int(size * 1.3)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = 14
    for t, col in parts: d.text((x + shadow, 10 + shadow), t, font=f, fill=(10, 10, 12, 255)); x += f.getlength(t)
    x = 14
    for t, col in parts: d.text((x, 10), t, font=f, fill=col); x += f.getlength(t)
    b = lay.getbbox(); lay = lay.crop(b); return lay.resize((int(lay.width * sx), lay.height), Image.LANCZOS)

L = levels(Image.open(os.path.join(D, 'real_frame_12_weeks_parris_island.png')), 1.10, 0.0); m = spot(L.shape, 730, 640, 300, 320); L = L * (1 - m) + np.clip(L, 0, 1) ** 0.74 * m       # a little light on the face under the helmet
R = levels(calm(Image.open(os.path.join(D, 'real_frame_8_weeks_san_diego_1969.png')), 860, 520, 330, 560), 0.94, 1.10, cast=0.85)
left, right = panel(L, 720, 560, 0.96, 1060, H, 476, 596), panel(R, 835, 520, 0.98, 1060, H, 560, 610)
c = Image.new('RGB', (W, H)); c.paste(right, (W - 1060, 0)); mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon([(0, 0), (1000, 0), (918, H), (0, H)], fill=255); l2 = Image.new('RGB', (W, H)); l2.paste(left, (0, 0)); c.paste(l2, (0, 0), mask)
a = np.asarray(c).astype(np.float32); y = np.arange(H); a *= (1 - np.clip((y - 700) / 260, 0, 1) * 0.70)[:, None, None]; a += np.random.default_rng(9).normal(0, 3.2, (H, W, 1)); c = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(c)
d.line([(1000, 0), (918, H)], fill=PAPER, width=14); d.rectangle((0, 0, W, 178), fill=PAPER)
t = tall([('WHICH ONE WERE YOU?', INK)], 196, 0.80, 0); k = min(1.0, 1800 / t.width); t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS); c.paste(t, ((W - t.width) // 2, (178 - t.height) // 2 + 2), t)
for num, cx in (('12', 462), ('8', 1350)): w = tall([(num + ' ', YEL), ('WEEKS', WHITE)], 216); c.paste(w, (cx - w.width // 2, 862), w)
f = ImageFont.truetype(BLACK, 40); s = '1960s • REAL FOOTAGE'; tw = d.textlength(s, font=f); d.rectangle((40, 208, 40 + tw + 44, 208 + 66), fill=RED); d.text((62, 241), s, font=f, fill=WHITE, anchor='lm')
out = os.path.join(D, 'thumbnail_which_one_were_you.jpg'); c.save(out, quality=93, subsampling=0); print(out, c.size, os.path.getsize(out) // 1024, 'KB')
