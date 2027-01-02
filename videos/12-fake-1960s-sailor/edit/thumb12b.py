"""The thumbnail of Video 12 since 31 December 2026: QUESTION 9 GOT HIM.   python3 -B edit/thumb12b.py [folder with cv2]
RIGHT: real film, reel 428-NPC-84393, USS Intrepid, March 1965, 3:18.2 (the same scene is in the video at about 4:42). The clean still was
averaged from 16 neighbouring pictures of the film; here only light, colour and background are changed, nothing in the face is drawn or invented.
LEFT: a shop dummy with a Navy cap, our own 3D drawing (edit/set/dummy.py, edit/set/dummy_cap.py), so no real man is ever shown as the fake."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
if len(sys.argv) > 1: sys.path.insert(0, sys.argv[1])
import cv2                                                                     # package opencv-python-headless
HERE = os.path.dirname(os.path.abspath(__file__)); T = HERE + '/../thumbnail/'; OUT = T + 'thumbnail_video12_NEW_question_9.jpg'
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL, WHITE, NAVY = (255, 206, 38), (248, 246, 241), (9, 20, 44)

# ---- 1. light and colour of the real still
im = np.asarray(Image.open(T + 'real_frame_two_sailors_uss_intrepid_1965.png').convert('RGB')).astype(np.float32) / 255
H, W = im.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); LUM = np.float32((.299, .587, .114)); GL = 1.35
def blur(a, r): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), r)
def sat(q, k): y = (q * LUM).sum(2, keepdims=True); return np.clip(y + (q - y) * k, 0, 1)
def scurve(q, k): return np.clip(q - k * np.sin(2 * np.pi * np.clip(q, 0, 1)) / (2 * np.pi), 0, 1)
def oval(cx, cy, rx, ry, p=1.6): d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2); return np.clip(1 - d, 0, 1) ** p
m0 = np.asarray(Image.open(T + 'real_frame_mask.png').convert('L'))
m1 = np.where(blur(m0.astype(np.float32) / 255, 6) > .5, 255, 0).astype(np.uint8); m = blur(cv2.erode(m1, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32) / 255, 1.7); M = m[..., None]
lo, hi = np.float32((.105, .105, .085)), np.float32((.80, .79, .73)); q = np.clip((im - lo) / (hi - lo), 0, 1.2); y = (q * LUM).sum(2)
skin = np.clip((q[..., 0] - q[..., 2]) * 6 - .25, 0, 1) * np.clip((y - .08) / .12, 0, 1)
box = np.zeros((H, W), np.uint8); cv2.fillPoly(box, [np.int32([(250,540),(330,575),(420,575),(590,500),(600,700),(570,850),(560,935),(450,935),(330,800),(250,690)]), np.int32([(1085,385),(1440,375),(1480,480),(1450,570),(1400,600),(1410,760),(1390,800),(1160,800),(1140,720),(1085,480)])], 255)
box = blur(box.astype(np.float32) / 255, 4); skin = np.clip(blur(np.maximum(skin, .85 * (y > .05)), 4) * box, 0, 1)[..., None]
light = 1 + .34 * oval(470, 660, 330, 330, 1.0)[..., None] + .10 * oval(1260, 580, 380, 380, 1.0)[..., None]
face = np.clip(q * light, 0, 1) ** np.float32((.74, .69, .70)); redder = oval(430, 660, 260, 300, .8)[..., None]; face = scurve(sat(face, 1.0), .10) * (np.float32((1.06, 1.01, .93)) * (1 - redder) + np.float32((1.00, 1.05, .97)) * redder)
violet = np.clip(face[..., 2] - .86 * face[..., 1], 0, 1); face[..., 2] -= violet; face = np.clip(face, 0, 1)      # colour that ran out of the uniform into the skin
rest = np.clip(q, 0, 1) ** .80; rest = scurve(sat(rest, .45), .16) * np.float32((1.03, 1.02, 1.0)); dark = np.clip(1 - y / .24, 0, 1)[..., None]; rest = rest * (1 - dark) + (rest * .85 + np.float32((.026, .042, .092))) * dark
man = np.clip(face * skin + rest * (1 - skin), 0, 1); core = np.clip((blur(m, 5) - .75) / .24, 0, 1)[..., None]; man = np.clip(man + .42 * (man - blur(man, 2.4)) * core, 0, 1)
# the room without the men: their place is filled from the room around them, then everything is put out of focus and toned blue
fill = cv2.dilate(m0, np.ones((31, 31), np.uint8)); w = (fill < 128).astype(np.float32); bg = im.copy(); acc = np.zeros_like(im); wt = np.zeros((H, W, 1), np.float32)
for r in (18, 45, 110, 240): b = blur(im * w[..., None], r); ww = blur(w, r)[..., None]; k = 4.0 ** -[18, 45, 110, 240].index(r); acc += b * k; wt += ww * k
bg = im * w[..., None] + acc / np.maximum(wt, 1e-4) * (1 - w[..., None]); bg = blur(bg, 26); by = np.clip(((bg * LUM).sum(2, keepdims=True) - .08) * 1.7, 0, .62)
glow = .55 + .62 * oval(430, 600, 900, 860, 1.2)[..., None] + .62 * oval(1270, 540, 960, 900, 1.2)[..., None] + .35 * oval(850, 560, 600, 700, 1.2)[..., None]
k = np.clip((by * .62 + .34) * glow * GL, 0, 1.3); bg = np.clip(np.float32((.10, .33, .74)) * k + np.float32((.30, .34, .26)) * np.clip(k - .55, 0, 1) ** 1.3, 0, 1)
base = Image.fromarray((np.clip(man * M + bg * (1 - M), 0, 1) * 255).round().astype(np.uint8)); FIG = Image.open(T + 'dummy_with_navy_cap_3d.png').convert('RGBA')

# ---- 2. the layout, 1920 x 1080
W, H = 1920, 1080
def words(parts, w, h, stroke=0, ink=None):
    f = ImageFont.truetype(BLACK, 300); lay = Image.new('RGBA', (int(sum(f.getlength(t) for t, _ in parts)) + 120, 460), (0, 0, 0, 0)); g = ImageDraw.Draw(lay); x = 50
    for t, c in parts: g.text((x, 40), t, font=f, fill=c, stroke_width=stroke, stroke_fill=ink); x += f.getlength(t)
    lay = lay.crop(lay.getbbox()); k = min(w / lay.width, h / lay.height); 
    return lay.resize((round(min(w, lay.width * k * 1.12)), round(lay.height * k)), Image.LANCZOS)      # at most 12 % wider than drawn
def grain(im, k=6):
    a = np.asarray(im).astype(np.float32); g = np.random.default_rng(12).normal(0, 1, (H, W)); g = np.asarray(Image.fromarray(np.clip(g * 40 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.9))).astype(np.float32) - 128; g /= g.std(); y = a.mean(2, keepdims=True) / 255
    return Image.fromarray(np.clip(a + g[..., None] * k * (.45 + 2.2 * y * (1 - y)), 0, 255).astype(np.uint8))
def halves(parts, bg, SPLIT=930, band=216, k=1.32, x0=905, y0=172, fs=1.66, fx=.485, fy=.088, red=1.0, words_h=178):
    im = Image.new('RGB', (W, H)); h = H - band; yy, xx = np.mgrid[0:h, 0:SPLIT].astype(np.float32); g = np.clip(1 - np.sqrt(((xx - SPLIT * .5) / (SPLIT * .72)) ** 2 + ((yy - h * .42) / (h * .80)) ** 2), 0, 1) ** .9
    L_ = (np.float32((58, 6, 10)) + g[..., None] * np.float32((150, 22, 20)) * red); left = Image.fromarray(np.clip(L_, 0, 255).astype(np.uint8)); n = int(h * fs); f = FIG.resize((n, n), Image.LANCZOS); left.paste(f, (int(SPLIT * fx - n / 2), int(-n * fy)), f)
    im.paste(left, (0, band)); w = W - SPLIT; im.paste(base.resize((w, h), Image.LANCZOS, box=(x0, y0, x0 + w / k, y0 + h / k)), (SPLIT, band)); im = grain(im); d = ImageDraw.Draw(im); d.rectangle((SPLIT - 6, band, SPLIT + 6, H), fill=WHITE); d.rectangle((0, 0, W, band), fill=bg)
    t = words(parts, 1800, words_h); im.paste(t, ((W - t.width) // 2, (band - t.height) // 2 + 1), t); return im
RD = (196, 22, 24)
def corner(im, x, y1, t, size, ink, col=WHITE, pad=26): d = ImageDraw.Draw(im); f = ImageFont.truetype(BLACK, size); w = d.textlength(t, font=f) + 2 * pad; h = int(size * 1.22); d.rectangle((x, y1 - h, x + w, y1), fill=col); d.text((x + pad, y1 - h + size * .62), t, font=f, fill=ink, anchor='lm')
K = dict(fs=1.52, fx=.505, fy=.070, k=1.27, x0=905, y0=172)

if __name__ == '__main__':
    im = halves([('QUESTION 9 ', YEL), ('GOT HIM', WHITE)], NAVY, **K); corner(im, 0, H, 'FAKE', 108, RD, pad=36); corner(im, 936, H, 'REAL, 1965', 108, NAVY, pad=30)
    im.save(OUT, quality=94, subsampling=0, optimize=True); print(OUT, im.size, os.path.getsize(OUT) // 1024, 'KB')
