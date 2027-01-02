# The little sign in the corner of every video (YouTube calls it "video watermark"): the channel's S&S with a red SUBSCRIBE bar.
# On a computer a viewer can subscribe with it. YouTube wants a square picture, at least 150x150, under 1 MB.
# Usage: python3 watermark.py OUT.png
import sys
from PIL import Image, ImageDraw, ImageFont
F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; N = 600; K = 4; n = N * K
im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = Image.new('L', (n, n)); ImageDraw.Draw(m).rounded_rectangle([0, 0, n - 1, n - 1], n * .10, fill=255)
p = Image.new('RGBA', (n, n), (10, 22, 48, 255)); q = ImageDraw.Draw(p); top = int(n * .63); q.rectangle([0, top, n, n], fill=(204, 24, 30, 255))
def fit(t, w):
    s = 10
    while ImageFont.truetype(F, s + 4).getlength(t) < w: s += 4
    return ImageFont.truetype(F, s)
q.text((n / 2, top / 2 + n * .01), 'S&S', font=fit('S&S', n * .80), fill=(255, 255, 255, 255), anchor='mm'); q.text((n / 2, (top + n) / 2), 'SUBSCRIBE', font=fit('SUBSCRIBE', n * .90), fill=(255, 255, 255, 255), anchor='mm')
im.paste(p, (0, 0), m); im.resize((N, N), Image.LANCZOS).save(sys.argv[1], optimize=True)
