"""The gold letters NAVY for the cap of the dummy (thumbnail of 31 December).   python3 -I edit/set/dummy_cap.py FONT OUTDIR  (font: edit/fonts/Cap.ttf)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FT, OUT = sys.argv[1:3]; W, H = 4096, 1024; m = Image.new('L', (W, H))
def line(txt, size, yc, sx, track):
    f = ImageFont.truetype(FT, size); wd = [f.getlength(c) for c in txt]; q = Image.new('L', (int(sum(wd) + track * len(txt)) + 40, int(size * 1.6))); e = ImageDraw.Draw(q); x = 20
    for c, w in zip(txt, wd): e.text((x, int(size * .2)), c, font=f, fill=255); x += w + track
    q = q.crop(q.getbbox()); q = q.resize((int(q.width * sx), q.height), Image.LANCZOS); m.paste(q, (W // 2 - q.width // 2, yc - q.height // 2), q); print(txt, q.width / W * 360, 'degrees')
line('NAVY', 455, H - 400, .66, 12)
k = np.asarray(m, np.float32) / 255; y, x = np.mgrid[0:H, 0:W].astype(np.float32); thread = .5 + .5 * np.sin((x * 1.1 + y * .56)); soft = np.asarray(m.filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
Image.fromarray((k * 255).astype(np.uint8)).save(OUT + '/cap_mask.png'); Image.fromarray(((soft * (.72 + .28 * thread)) * 255).astype(np.uint8)).save(OUT + '/cap_bump.png')
