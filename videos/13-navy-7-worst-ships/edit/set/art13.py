# Flat drawings that props13.py puts on the 3D things: the maps of the razor blade (colour, roughness, height) and the scale of the roll gauge.
# Usage: python3 art13.py OUT_DIR FONT_DIR
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
O, F = sys.argv[1:3]; os.makedirs(O, exist_ok=True); font = lambda n, s: ImageFont.truetype(os.path.join(F, n + '.ttf'), s); rng = np.random.default_rng(33)
def noise(w, h, cx, cy): r = rng.random((max(2, h // cy + 2), max(2, w // cx + 2))).astype(np.float32); return np.asarray(Image.fromarray(r).resize((w, h), Image.BICUBIC))
def spaced(d, x, y, t, f, sp, fill):
    """text with extra room between the letters, x is the middle"""
    w = sum(d.textlength(c, font=f) + sp for c in t) - sp; x -= w / 2
    for c in t: d.text((x, y), c, font=f, fill=fill, anchor='lm'); x += d.textlength(c, font=f) + sp
# ---------- the blade, 4.3 x 2.2 cm, 800 dots per cm ----------
W, H = 3440, 1760; txt = Image.new('L', (W, H), 0); d = ImageDraw.Draw(txt)
spaced(d, W / 2, 330, 'U.S.S. BAYFIELD', font('Sign', 250), 26, 255); spaced(d, W / 2, H - 330, 'APA-33 · SOLD FOR SCRAP 1969', font('Sign', 118), 15, 255)
for y in (505, H - 505): d.line([(420, y), (W - 420, y)], fill=150, width=5)
g = np.asarray(txt.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255; brush = noise(W, H, 900, 2) * .6 + noise(W, H, 260, 3) * .4; y = np.abs(np.linspace(-1.1, 1.1, H, dtype=np.float32))[:, None]
hone = np.clip((y - .90) / .012, 0, 1) * np.ones((1, W), np.float32); edge = np.clip((y - 1.035) / .012, 0, 1) * np.ones((1, W), np.float32)
height = .5 + .035 * (brush - .5) - .42 * g - .30 * np.clip((y - .90) / .20, 0, 1); Image.fromarray((np.clip(height, 0, 1) * 65535).astype(np.uint16)).save(f'{O}/blade_height.png')
col = .50 + .10 * (brush - .5) - .36 * g + .10 * hone + .16 * edge; col -= .10 * np.clip(noise(W, H, 420, 420) - .55, 0, 1); Image.fromarray((np.clip(np.stack([col * .985, col, col * 1.02], 2), 0, 1) * 255).astype(np.uint8)).save(f'{O}/blade_col.png')
rough = .30 + .14 * brush + .25 * g - .12 * hone - .10 * edge + .10 * noise(W, H, 300, 300); Image.fromarray((np.clip(rough, .05, 1) * 255).astype(np.uint8)).save(f'{O}/blade_rough.png')
# ---------- the roll gauge: a scale from 60 degrees port to 60 degrees starboard, the pendulum hangs from the middle ----------
S = 1400; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); C = S / 2; cream = (236, 226, 198, 255); red = (208, 58, 40, 255); P = lambda a, r: (C + r * math.sin(math.radians(a)), C + r * math.cos(math.radians(a)))
for a in range(-60, 61): r0 = 462 if a % 15 == 0 else 500 if a % 5 == 0 else 522; d.line([P(a, r0), P(a, 548)], fill=red if abs(a) >= 45 else cream, width=10 if a % 15 == 0 else 6 if a % 5 == 0 else 4)
d.arc([C - 550, C - 550, C + 550, C + 550], 30, 150, fill=cream, width=6)
for a in range(-60, 61, 15):
    f = font('Sign', 72); t = Image.new('RGBA', (180, 110), (0, 0, 0, 0)); ImageDraw.Draw(t).text((90, 55), str(abs(a)), font=f, fill=red if abs(a) >= 45 else cream, anchor='mm'); t = t.rotate(a, Image.BICUBIC); x, y = P(a, 404); im.alpha_composite(t, (int(x - 90), int(y - 55)))
f = font('Sign', 62); d.text((C, 236), 'DEGREES OF ROLL', font=f, fill=cream, anchor='mm'); d.text((C - 300, 640), 'PORT', font=f, fill=cream, anchor='mm'); d.text((C + 285, 640), 'STBD', font=f, fill=cream, anchor='mm'); im.save(f'{O}/scale.png'); print('art done')
