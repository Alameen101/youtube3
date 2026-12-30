# Video 12 thumbnail: the owner's ChatGPT picture (two invented men at a counter) and our words above it, in the lettering of Videos 10 and 11.
# The picture isn't film, so nothing on it says "REAL FOOTAGE".
# Usage: python3 -I thumb12.py PICTURE OUT.jpg [SHIFT] [DOWN] [LIFT]
#   SHIFT 0..1: which part of a picture that is too high stays (0 = top, 1 = bottom, default .35)
#   DOWN: the picture sits this many pixels lower, so the words don't touch the caps (its top edge is black)     LIFT: brighter faces (1 = as it came, default 1.3)
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1280, 720; WHITE, YELLOW = (250, 249, 244), (255, 206, 38); FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
def main(src, out, shift=.35, down=16, lift=1.3):
    im = Image.open(src).convert('RGB'); s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, round((im.height - H) * shift); im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.UnsharpMask(2, 60, 2)); a = np.asarray(im).astype(np.float32); n = int(down)
    if n: a = np.concatenate([np.repeat(a[:1], n, 0), a[:-n]])
    a = 255 * (a / 255) ** (1 / lift)
    ys = np.arange(H); d = np.clip((178 - ys) / 70, 0, 1) * .75; a *= (1 - d)[:, None, None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))   # calm, dark sky for the words
    parts = [('ONE IS A ', WHITE), ('FAKE', YELLOW)]; size = 220
    while sum(ImageFont.truetype(FONT, size).getlength(t) for t, _ in parts) > W - 72: size -= 1
    f = ImageFont.truetype(FONT, size); x0 = (W - sum(f.getlength(t) for t, _ in parts)) / 2; base = 27 + round(size * .73)
    sh = Image.new('L', (W, H)); d = ImageDraw.Draw(sh); x = x0
    for t, _ in parts: d.text((x + 5, base + 7), t, font=f, fill=235, anchor='ls'); x += f.getlength(t)
    im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im); x = x0
    for t, c in parts: d.text((x, base), t, font=f, fill=c, anchor='ls'); x += f.getlength(t)
    im.save(out, quality=93); print(out, im.size, 'letters', size, 'px,', round(os.path.getsize(out) / 1e6, 2), 'MB (limit 2 MB)')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], *(float(q) for q in sys.argv[3:6]))
