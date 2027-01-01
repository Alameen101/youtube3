"""The thumbnail of Video 14: YOU ASKED / YOU GOT.   python3 -B edit/thumb14.py OUT.jpg [folder with cv2]
LEFT: real film, reel 428-NPC-37718 (National Archives 85523), December 1966: a dancer of the hula show at Waikiki.
RIGHT: real film, reel 18-CS-53 (National Archives 2954), 8:28, the winter of 1943: a man in a parka on Adak, Alaska, from behind.
Both stills are averaged from neighbouring pictures of the film (channel/film_still.py). Only light, colour and sharpness are changed here;
on the right the dust in the sky and a small pole on the hill were taken out of the background."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
if len(sys.argv) > 2: sys.path.insert(0, sys.argv[2])
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + '/../thumbnail/'
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL, WHITE, NAVY, RED = (255, 206, 38), (248, 246, 241), (9, 20, 44), (196, 22, 24)
W, H, BAR, SPLIT, SLANT = 1920, 1080, 214, 965, 46; LUM = np.float32((.299, .587, .114))
def blur(a, r): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), r)
def scurve(q, k): return np.clip(q - k * np.sin(2 * np.pi * np.clip(q, 0, 1)) / (2 * np.pi), 0, 1)
def sat(q, k): y = (q * LUM).sum(2, keepdims=True); return np.clip(y + (q - y) * k, 0, 1)
def fit(a, x, y, k, size): return cv2.warpAffine(a, np.float32([[k, 0, x], [0, k, y]]), size, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).round().astype(np.uint8))
def oval(q, cx, cy, rx, ry, p): yy, xx = np.mgrid[0:q.shape[0], 0:q.shape[1]].astype(np.float32); return np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1)[..., None] ** p
def word(t, col, w, h):
    f = ImageFont.truetype(BLACK, 300); L = Image.new('RGBA', (int(f.getlength(t)) + 200, 460), (0, 0, 0, 0)); ImageDraw.Draw(L).text((50, 40), t, font=f, fill=col); L = L.crop(L.getbbox()); k = min(w / L.width, h / L.height); return L.resize((round(min(w, L.width * k * 1.06)), round(L.height * k)), Image.LANCZOS)
def make(left='real_frame_hula_waikiki_1966.png', right='real_frame_adak_1943.png', words=('YOU ASKED', 'YOU GOT'), lx=215, ly=0, lk=.86, rx=352, ry=168, rk=.585, face=(700, 300, 330, 330), labels=(('NO. 1', 'l'), ('NO. 10', 'r'))):
    h = H - BAR; im = Image.new('RGB', (W, H), NAVY)
    a = np.asarray(Image.open(left if os.path.isabs(left) else D + left).convert('RGB')).astype(np.float32) / 255 * 1.25; a = np.clip(a, 0, 1) ** np.float32((.74, .75, .78)); a = a * (1 + .16 * oval(a, *face, .8)); a = scurve(sat(a, 1.14), .22); a = np.clip(a + .42 * (a - blur(a, 2.4)) + .14 * (a - blur(a, 14)), 0, 1)
    g = np.asarray(Image.open(right if os.path.isabs(right) else D + right).convert('L')).astype(np.float32) / 255 * 1.25; g = scurve(np.clip(g, 0, 1) ** .74, .40); g = np.clip(g + .7 * (g - blur(g, 1.8)) + .30 * (g - blur(g, 12)), 0, 1); g = np.clip(g[..., None] * np.float32((.89, .99, 1.10)), 0, 1)
    im.paste(img(fit(a, lx, ly, lk, (SPLIT + SLANT + 10, h))), (0, BAR)); x0 = SPLIT - SLANT - 10; M = Image.new('L', (W, H), 0); ImageDraw.Draw(M).polygon([(SPLIT + SLANT, BAR), (W, BAR), (W, H), (SPLIT - SLANT, H)], fill=255); L = Image.new('RGB', (W, H)); L.paste(img(fit(g, rx, ry, rk, (W - x0, h))), (x0, BAR)); im.paste(L, (0, 0), M)
    q = np.asarray(im).astype(np.float32); n = blur(np.random.default_rng(14).normal(0, 1, (H, W)), .9); n /= n.std(); y = q.mean(2) / 255; im = Image.fromarray(np.clip(q + n[..., None] * 4.5 * (.45 + 2.2 * y * (1 - y))[..., None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    top = SPLIT + SLANT + 2 * SLANT * BAR / h; d.rectangle((0, 0, W, BAR - 1), fill=NAVY); d.polygon([(0, 0), (top, 0), (SPLIT + SLANT, BAR), (0, BAR)], fill=YEL); d.line([(top + 2, -4), (SPLIT - SLANT, H + 4)], fill=WHITE, width=13)
    for t, col, a0, a1 in ((words[0], NAVY, 0, SPLIT + SLANT), (words[1], WHITE, top, W)): t = word(t, col, a1 - a0 - 96, 150); im.paste(t, (round((a0 + a1 - t.width) / 2), (BAR - t.height) // 2), t)
    for t, side in labels or []:
        size, pad = 92, 28; f = ImageFont.truetype(BLACK, size); w, b = d.textlength(t, font=f) + 2 * pad, int(size * 1.26); x = 0 if side == 'l' else SPLIT - SLANT + 24; d.rectangle((x, H - b, x + w, H), fill=WHITE if side == 'l' else RED); d.text((x + pad, H - b / 2 + size * .02), t, font=f, fill=NAVY if side == 'l' else WHITE, anchor='lm')
    return im
if __name__ == '__main__': make().save(sys.argv[1], quality=93, subsampling=0)
