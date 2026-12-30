# The diner's guest check (pale green, printed lines) as a flat picture: 8.9 x 17.8 cm at 200 dots per centimetre. Used on the 3D set and in the edit.
# Usage: python3 check_art.py OUT.png FONT_DIR
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1780, 3560; HEAD, ROW, N = 640, 245, 9; COLS = (1190, 1485); INK = (62, 112, 84)          # nine lines; columns LEFT and RIGHT
def row_y(i): return HEAD + ROW * i                       # upper edge of line i (0 to 8)
def blank(ft):
    f = lambda n, s: ImageFont.truetype(os.path.join(ft, n), s); r = np.random.default_rng(5); a = np.zeros((H, W, 3), np.float32) + np.array([204, 224, 196], np.float32)
    for c, k in ((90, 9), (9, 7), (2, 7)): g = r.random((H // c + 2, W // c + 2)).astype(np.float32); a += ((np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC)) - .5) * k)[..., None]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    def mid(t, y, ft_, track=0, x=W / 2):
        w = sum(ft_.getlength(c) for c in t) + track * (len(t) - 1); x -= w / 2
        for c in t: d.text((x, y), c, font=ft_, fill=INK); x += ft_.getlength(c) + track
    mid('GUEST CHECK', 95, f('alfa-slab-one.ttf', 188), 12); small = f('oswald.ttf', 58); y = 372
    for t, x0, x1 in (('DATE', 90, 640), ('TABLE', 690, 1090), ('GUESTS', 1140, 1690)): d.text((x0, y), t, font=small, fill=INK); d.line([x0 + small.getlength(t) + 22, y + 76, x1, y + 76], fill=INK, width=4)
    d.rectangle([70, HEAD - 118, W - 70, row_y(N) + 6], outline=INK, width=9); d.line([70, HEAD, W - 70, HEAD], fill=INK, width=7); hd = f('oswald.ttf', 72)
    for t, x in (('LEFT', (COLS[0] + COLS[1]) / 2 - 10), ('RIGHT', (COLS[1] + W - 70) / 2)): mid(t, HEAD - 112, hd, 4, x)
    for i in range(1, N): d.line([70, row_y(i), W - 70, row_y(i)], fill=INK, width=4)
    for x in COLS: d.line([x, HEAD - 118, x, row_y(N)], fill=INK, width=6)
    nf = f('oswald.ttf', 96)
    for i in range(N): d.text((104, row_y(i) + 62), str(i + 1), font=nf, fill=INK)
    d.line([222, HEAD, 222, row_y(N)], fill=INK, width=4); y = row_y(N) + 40; d.text((104, y + 40), 'TOTAL', font=f('oswald.ttf', 104), fill=INK); d.line([440, y + 158, W - 70, y + 158], fill=INK, width=5); mid('THANK YOU  ·  PLEASE PAY THE CASHIER', H - 175, f('oswald.ttf', 62), 6); d.text((W - 330, 34), 'No. 0964', font=f('oswald.ttf', 60), fill=(176, 52, 44)); return im
if __name__ == '__main__': blank(sys.argv[2]).save(sys.argv[1])
