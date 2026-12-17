# Frames each archive photo (media/photos/pNN.*) as a 16:9 picture for the edit:
# photos close to 16:9 are cropped to fill; others sit on a blurred, darkened copy of themselves.
# A small credit line goes in the lower right. Output: BUILD/photos/pNN.jpg (2240x1260).
# Usage: python3 photos.py BUILD_DIR
import os, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'data'))
from photo_credits import CREDIT, FILL
BUILD = sys.argv[1]; OUT = os.path.join(BUILD, 'photos'); os.makedirs(OUT, exist_ok=True)
W, H = 2240, 1260
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 24)

def frame(path, pid):
    im = ImageOps.exif_transpose(Image.open(path))
    im = im.convert('RGB')
    ar = im.width / im.height
    if FILL.get(pid, 1.55 <= ar <= 1.95):
        s = max(W / im.width, H / im.height); im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (im2.width - W) // 2, (im2.height - H) // 2
        out = im2.crop((l, t, l + W, t + H))
    else:
        s = max(W / im.width, H / im.height); bg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        l, t = (bg.width - W) // 2, (bg.height - H) // 2
        bg = bg.crop((l, t, l + W, t + H)).filter(ImageFilter.GaussianBlur(40))
        bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.32).astype(np.uint8))
        s = min((W - 160) / im.width, (H - 120) / im.height)
        fg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        sh = Image.new('L', bg.size, 0); x, y = (W - fg.width) // 2, (H - fg.height) // 2
        ImageDraw.Draw(sh).rectangle([x + 10, y + 14, x + fg.width + 10, y + fg.height + 14], fill=170)
        bg.paste(Image.new('RGB', bg.size, (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
        bg.paste(fg, (x, y)); out = bg
    text = CREDIT.get(pid, '')
    if text:
        d = ImageDraw.Draw(out, 'RGBA'); tw = d.textlength(text, font=F)
        # inside the area the deepest camera move still shows (zoom 1.08)
        x1, y1 = W - W * 0.04 - 40, H - H * 0.04 - 40
        d.rectangle([x1 - tw - 22, y1 - 40, x1 + 8, y1 + 6], fill=(10, 12, 14, 150))
        d.text((x1 - tw - 8, y1 - 34), text, font=F, fill=(225, 218, 200, 255))
    out.save(os.path.join(OUT, pid + '.jpg'), quality=92)

if __name__ == '__main__':
    n = 0
    for p in sorted(glob.glob(os.path.join(VID, 'media', 'photos', 'p*.*'))):
        pid = os.path.splitext(os.path.basename(p))[0]; frame(p, pid); n += 1
    print('framed', n)
