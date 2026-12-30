# Pictures that go onto the 3D set of Video 12: the counter top (1950s boomerang pattern), the gold thread on the caps, the anchor of a button.
# Usage: python3 textures.py OUT_DIR FONT_DIR
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, FT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def noise(w, h, cell, seed): r = np.random.default_rng(seed).random((max(2, h // cell + 2), max(2, w // cell + 2))).astype(np.float32); return np.asarray(Image.fromarray(r).resize((w, h), Image.BICUBIC)).clip(0, 1)

# ---------- counter top: 1.40 x 0.84 m ----------
W, H = 5600, 3360; PX = 4000       # pixels per metre
base = np.array([118, 158, 146], np.float32); a = np.zeros((H, W, 3), np.float32) + base; a += ((noise(W, H, 700, 1) - .5) * 9 + (noise(W, H, 9, 2) - .5) * 9 + (noise(W, H, 3, 3) - .5) * 8)[..., None]
img = Image.fromarray(a.clip(0, 255).astype(np.uint8)); r = np.random.default_rng(12); pts = []
def boomerang(s, bend, q=3):
    """a filled boomerang with round ends (mask), s = length of one arm in pixels"""
    n = int(3.2 * s) * q; m = Image.new('L', (n, n)); e = ImageDraw.Draw(m); c = n / 2
    for side in (-1, 1):
        an = math.radians(90 + side * bend / 2)
        for k in np.linspace(0, 1, 60): r = s * q * (.36 - .17 * k ** 1.3); x, y = c + side * 0 + math.cos(an) * s * q * k * 1.12, c - .35 * s * q + math.sin(an) * s * q * k * 1.12; e.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return m
def outline(m, w): f = m.filter(ImageFilter.GaussianBlur(w)); v = np.asarray(f, np.float32) / 255; return Image.fromarray((np.clip(1 - np.abs(v - .5) * 3.4, 0, 1) * 255).astype(np.uint8))
SHAPES = [outline(boomerang(s, b), 7) for s, b in ((66, 96), (74, 84), (58, 104))]
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
while len(pts) < 250:
    x, y = r.uniform(0, W), r.uniform(0, H)
    if all((x - u) ** 2 + (y - v) ** 2 > 225 ** 2 for u, v in pts): pts.append((x, y))
    elif r.random() < .0005: break
COL = [(226, 234, 224, 120), (46, 68, 66, 100), (204, 112, 92, 120), (226, 234, 224, 90)]
for i, (x, y) in enumerate(pts):
    q = SHAPES[i % 3].rotate(r.uniform(0, 360), Image.BICUBIC); q = q.resize((q.width // 3, q.height // 3), Image.LANCZOS); c = COL[i % 4]; p = Image.new('RGBA', q.size, c[:3] + (0,)); p.putalpha(q.point(lambda v, a=c[3]: v * a // 255)); lay.alpha_composite(p, (max(0, min(W - q.width, int(x - q.width / 2))), max(0, min(H - q.height, int(y - q.height / 2)))))
d = ImageDraw.Draw(lay)
for _ in range(2600): x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(1.5, 4); d.ellipse([x - q, y - q, x + q, y + q], fill=COL[r.integers(0, 4)][:3] + (70,))
img.paste(lay, (0, 0), lay); img.save(os.path.join(OUT, 'counter.png'))
g = (.55 * noise(W // 4, H // 4, 150, 5) + .3 * noise(W // 4, H // 4, 24, 6) + .15 * noise(W // 4, H // 4, 3, 7)); s = Image.new('L', (W // 4, H // 4)); d = ImageDraw.Draw(s)
for _ in range(150): x, y, an, l = r.uniform(0, W // 4), r.uniform(0, H // 4), r.uniform(0, 3.14), r.uniform(10, 90); d.line([x, y, x + l * math.cos(an), y + l * math.sin(an)], fill=int(r.uniform(40, 150)), width=1)
Image.fromarray(((.20 + .32 * g + .25 * np.asarray(s, np.float32) / 255).clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'counter_rough.png'))

# ---------- the cap: gold thread, laid out as (once around, from the band to the button) ----------
W, H = 8192, 2048; m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
def line(txt, font, size, yc, squeeze=1.0, track=0):
    f = ImageFont.truetype(os.path.join(FT, font), size); wd = [f.getlength(c) for c in txt]; tw = sum(wd) + track * (len(txt) - 1); q = Image.new('L', (int(tw) + 40, int(size * 1.5))); e = ImageDraw.Draw(q); x = 20
    for c, w in zip(txt, wd): e.text((x, int(size * .2)), c, font=f, fill=255); x += w + track
    q = q.crop(q.getbbox()); q = q.resize((int(q.width * squeeze), q.height)); m.paste(q, (W // 2 - q.width // 2, yc - q.height // 2), q)
line('U.S. NAVY', 'cap.ttf', 430, H - 900, .98, 26); line('1964 - 1968', 'cap.ttf', 190, H - 520, 1.0, 18)
k = np.asarray(m, np.float32) / 255; y, x = np.mgrid[0:H, 0:W].astype(np.float32); thread = .5 + .5 * np.sin((x * .55 + y * .28)); soft = np.asarray(m.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255
Image.fromarray((k * 255).astype(np.uint8)).save(os.path.join(OUT, 'cap_mask.png')); Image.fromarray(((soft * (.72 + .28 * thread)) * 255).astype(np.uint8)).save(os.path.join(OUT, 'cap_bump.png'))

# ---------- a black button with an anchor: height picture ----------
n = 700; m = Image.new('L', (n, n), 0); d = ImageDraw.Draw(m); c = n / 2; w = 34
d.ellipse([c - 40, 118, c + 40, 198], outline=255, width=22); d.line([c, 190, c, 560], fill=255, width=w); d.line([c - 95, 250, c + 95, 250], fill=255, width=w - 6)
p = [(c + 190 * math.sin(t), 380 + 190 * math.cos(t)) for t in np.linspace(-1.25, 1.25, 60)]; d.line(p, fill=255, width=w, joint='curve')
for s in (-1, 1): e = (c + s * 190 * math.sin(1.25), 380 + 190 * math.cos(1.25)); d.polygon([(e[0] + s * 34, e[1] - 62), (e[0] - s * 42, e[1] + 4), (e[0] + s * 40, e[1] + 30)], fill=255)
m.filter(ImageFilter.GaussianBlur(6)).save(os.path.join(OUT, 'anchor.png')); 
# ---------- the five dollars: our own green slip, no portrait, no seal, no copy of a bill ----------
W, H = 1560, 660; m = Image.fromarray(np.clip(np.array([176, 192, 158], np.float32) + (noise(W, H, 60, 8)[..., None] - .5) * 16 + (noise(W, H, 2, 9)[..., None] - .5) * 14, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(m); G = (52, 92, 62)
for k in range(26): p = [(60 + t, H / 2 + math.sin(t / 60 + k * .5) * (40 + k * 7)) for t in range(0, W - 120, 8)]; d.line(p, fill=(134, 160, 128), width=3)
d.rectangle([34, 34, W - 34, H - 34], outline=G, width=14); d.rectangle([62, 62, W - 62, H - 62], outline=G, width=4); f = ImageFont.truetype(os.path.join(FT, 'alfa-slab-one.ttf'), 330); d.ellipse([W / 2 - 235, H / 2 - 235, W / 2 + 235, H / 2 + 235], fill=(190, 204, 172), outline=G, width=10); d.text((W / 2, H / 2 - 8), '5', font=f, fill=G, anchor='mm'); f = ImageFont.truetype(os.path.join(FT, 'alfa-slab-one.ttf'), 120)
for x, y in ((150, 140), (W - 150, 140), (150, H - 140), (W - 150, H - 140)): d.text((x, y), '5', font=f, fill=G, anchor='mm')
m.save(os.path.join(OUT, 'five.png')); print('ok', len(pts), 'shapes')
