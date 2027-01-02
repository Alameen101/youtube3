"""The second thumbnail of Video 14: a sailor in a Hawaiian shirt in the snow.   python3 -B edit/thumb14b.py OUT.jpg [layout] [folder with cv2]
The picture is made with ChatGPT (prompt: thumbnail/ChatGPT thumbnail prompt - video 14.txt). The sailor is an invented man, so no "REAL FOOTAGE" on it.
Here: a little closer, a little more light and colour, film grain, then the words."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
if len(sys.argv) > 3: sys.path.insert(0, sys.argv[3])
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); PIC = HERE + '/../thumbnail/chatgpt_picture_video14.webp'
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL, WHITE, NAVY, RED = (255, 206, 38), (248, 246, 241), (9, 20, 44), (196, 22, 24)
W, H = 1920, 1080; LUM = np.float32((.299, .587, .114))
def blur(a, r): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), r)
def picture(zoom, ax=0., ay=1.):
    a = Image.open(PIC).convert('RGB'); w, h = a.size; cw, ch = w / zoom, w / zoom * 9 / 16; x0, y0 = (w - cw) * ax, (h - ch) * ay
    q = np.asarray(a.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32) / 255
    q = np.clip(q - .20 * np.sin(2 * np.pi * q) / (2 * np.pi), 0, 1); y = (q @ LUM)[..., None]; q = np.clip(y + (q - y) * 1.10, 0, 1)
    k = W / cw; fx, fy = (428 - x0) * k, (505 - y0) * k; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); q = np.clip(q * (1 + .16 * np.exp(-(((xx - fx) / (150 * k)) ** 2 + ((yy - fy) / (170 * k)) ** 2)))[..., None], 0, 1)
    q = np.clip(q + .40 * (q - blur(q, 1.8)) + .10 * (q - blur(q, 20)), 0, 1); n = blur(np.random.default_rng(141).normal(0, 1, (H, W)), .9); n /= n.std(); y = q @ LUM
    return Image.fromarray((np.clip(q + (n * .016 * (.45 + 2.2 * y * (1 - y)))[..., None], 0, 1) * 255).round().astype(np.uint8))
def line(parts, w, h, stroke=0, wide=1.06):
    f = ImageFont.truetype(BLACK, 300); L = Image.new('RGBA', (int(sum(f.getlength(t) for t, _ in parts)) + 300, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = 90
    if stroke:
        for t, c in parts: d.text((x, 70), t, font=f, fill=NAVY, stroke_width=stroke, stroke_fill=NAVY); x += f.getlength(t)
        x = 90
    for t, c in parts: d.text((x, 70), t, font=f, fill=c); x += f.getlength(t)
    L = L.crop(L.getbbox()); k = min(w / L.width, h / L.height); return L.resize((round(min(w, L.width * k * wide)), round(L.height * k)), Image.LANCZOS)
def shade(im, t, xy, r=16, a=.55):
    M = Image.new('L', im.size, 0); M.paste(t.getchannel('A'), (xy[0] + 6, xy[1] + 10)); M = M.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * a)); im.paste(NAVY, (0, 0), M); im.paste(t, xy, t)
def make(layout):
    if layout in ('bar', 'not'):
        im = picture(1.0); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 213), fill=NAVY); t = line([('YOU ASKED FOR ', WHITE), ('HAWAII', YEL)] if layout == 'bar' else [('NOT ', WHITE), ('HAWAII', YEL)], 1836, 158); im.paste(t, ((W - t.width) // 2, (214 - t.height) // 2), t)
    if layout == 'stack':
        im = picture(1.08); x0, x1 = 790, 1876; a = line([('YOU ASKED FOR', WHITE)], x1 - x0, 170, 22); b = line([('HAWAII', YEL)], x1 - x0, 330, 20); y = 34; shade(im, a, (x0 + (x1 - x0 - a.width) // 2, y)); shade(im, b, (x0 + (x1 - x0 - b.width) // 2, y + a.height + 2))
    if layout == 'blocks':
        im = picture(1.08); d = ImageDraw.Draw(im); x0 = 800; a = line([('YOU ASKED FOR', WHITE)], W - x0 - 90, 118); b = line([('HAWAII', NAVY)], W - x0 - 90, 262); ha, hb = a.height + 62, b.height + 70
        d.rectangle((x0, 0, W, ha), fill=NAVY); d.rectangle((x0, ha, W, ha + hb), fill=YEL); im.paste(a, (x0 + (W - x0 - a.width) // 2, 31), a); im.paste(b, (x0 + (W - x0 - b.width) // 2, ha + 35), b)
    return im
if __name__ == '__main__': make(sys.argv[2] if len(sys.argv) > 2 else 'stack').save(sys.argv[1], quality=93, subsampling=0, optimize=True)
