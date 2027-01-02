"""The thumbnail of Video 13: WELCOME ABOARD.   python3 -B edit/thumb13.py [folder with cv2]
LEFT: real film, reel 428-NPC-35244 (National Archives 84415), 0:27.6, May 1965: bombs from the ammunition ship USS Pyro on the deck of USS Coral Sea.
RIGHT: real film, reel 428-NPC-36010 (National Archives 84767), 4:30.6, 10 December 1965: a sailor of USS Pyro (AE-24) while his ship gets the Navy Unit Commendation.
Both stills are averaged from neighbouring pictures of the film (channel/film_still.py). Here only light, colour, sharpness and the background are changed;
nothing in the face is drawn or invented, and it stays black and white like the film."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
if len(sys.argv) > 1: sys.path.insert(0, sys.argv[1])
import cv2                                                                     # package opencv-python-headless
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + '/../thumbnail/'; OUT = D + 'thumbnail_video13_SECOND_real_film.jpg'
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL, WHITE, NAVY, RED = (255, 206, 38), (248, 246, 241), (9, 20, 44), (196, 22, 24)
W, H, BAR, SPLIT, SLANT = 1920, 1080, 214, 1000, 46; LUM = np.float32((.299, .587, .114))
def blur(a, r): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), r)
def scurve(q, k): return np.clip(q - k * np.sin(2 * np.pi * np.clip(q, 0, 1)) / (2 * np.pi), 0, 1)
def sat(q, k): y = (q * LUM).sum(2, keepdims=True); return np.clip(y + (q - y) * k, 0, 1)
def fit(a, x, y, k, size): return cv2.warpAffine(a, np.float32([[k, 0, x], [0, k, y]]), size, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8))
def oval(q, cx, cy, rx, ry, p): yy, xx = np.mgrid[0:q.shape[0], 0:q.shape[1]].astype(np.float32); return np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1) ** p

# ---- left: the bombs
a = np.asarray(Image.open(D + 'real_frame_bombs_from_uss_pyro_1965.png').convert('RGB')).astype(np.float32) / 255 * 1.25
a = np.clip(a, 0, 1) ** np.float32((.80, .78, .80)); a = scurve(sat(a, 1.32), .32); bombs = np.clip(a + .55 * (a - blur(a, 2.2)), 0, 1)
# ---- right: the sailor, cut out, on a blue ground
s = np.asarray(Image.open(D + 'real_frame_sailor_uss_pyro_1965.png').convert('L')).astype(np.float32) / 255 * 1.25; m0 = np.asarray(Image.open(D + 'real_frame_sailor_mask.png')); yy, xx = np.mgrid[0:s.shape[0], 0:s.shape[1]]
K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); m = np.where((xx < 900) & (yy > 310), cv2.erode(m0, K(17)), cv2.erode(m0, K(9))); m = blur((blur(m, 3.4) > 127).astype(np.float32), 1.5)      # without the dark edge that the video tape put around him
g = scurve(np.clip(s, 0, 1) ** .66, .30); g = np.clip(g + .75 * (g - blur(g, 2.6)) + .35 * (g - blur(g, 9)), 0, 1); g = g * (1 + .10 * oval(s, 960, 430, 330, 330, .7)) * (1 + .30 * oval(s, 905, 376, 62, 40, .8)); man = np.clip(g[..., None] * np.float32((1.03, 1.0, .95)), 0, 1)

def words(parts, w, h):
    f = ImageFont.truetype(BLACK, 300); L = Image.new('RGBA', (int(sum(f.getlength(t) for t, _ in parts)) + 200, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = 50
    for t, c in parts: d.text((x, 40), t, font=f, fill=c); x += f.getlength(t)
    L = L.crop(L.getbbox()); k = min(w / L.width, h / L.height); return L.resize((round(min(w, L.width * k * 1.10)), round(L.height * k)), Image.LANCZOS)
def make():
    im = Image.new('RGB', (W, H), RED); h = H - BAR; im.paste(img(fit(bombs, 150, 60, 1.11, (SPLIT + SLANT + 10, h))), (0, BAR))
    x0 = SPLIT - SLANT - 10; w = W - x0; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); glow = np.clip(1 - np.sqrt(((X / w - .5) / .75) ** 2 + ((Y / h - .42) / .75) ** 2), 0, 1)[..., None] ** .9
    bg = np.float32((8, 26, 66)) / 255 + glow * np.float32((30, 86, 148)) / 255; k = .64; at = (706 - (SPLIT - x0) * k, 92, k, (w, h)); q = np.clip(fit(m, *at), 0, 1)[..., None]
    M = Image.new('L', (W, H), 0); ImageDraw.Draw(M).polygon([(SPLIT + SLANT, BAR), (W, BAR), (W, H), (SPLIT - SLANT, H)], fill=255); L = Image.new('RGB', (W, H)); L.paste(img(fit(man, *at) * q + bg * (1 - q)), (x0, BAR)); im.paste(L, (0, 0), M)
    a = np.asarray(im).astype(np.float32); n = blur(np.random.default_rng(13).normal(0, 1, (H, W)), .9); n /= n.std(); y = a.mean(2) / 255; im = Image.fromarray(np.clip(a + n[..., None] * 5 * (.45 + 2.2 * y * (1 - y))[..., None], 0, 255).astype(np.uint8))      # the same grain over both halves
    d = ImageDraw.Draw(im); d.line([(SPLIT + SLANT, BAR), (SPLIT - SLANT, H + 4)], fill=WHITE, width=13); d.rectangle((0, 0, W, BAR - 1), fill=RED); t = words([('WELCOME ', WHITE), ('ABOARD', YEL)], 1810, 168); im.paste(t, ((W - t.width) // 2, (BAR - t.height) // 2), t)
    t, size, pad = 'USS PYRO, 1965', 84, 26; f = ImageFont.truetype(BLACK, size); x = SPLIT - SLANT - 6; w, h = d.textlength(t, font=f) + 2 * pad, int(size * 1.24); d.rectangle((x, H - h, x + w, H), fill=WHITE); d.text((x + pad, H - h / 2 + size * .02), t, font=f, fill=NAVY, anchor='lm'); return im
if __name__ == '__main__':
    make().save(OUT, quality=94, subsampling=0, optimize=True); print(OUT, os.path.getsize(OUT) // 1024, 'KB')
