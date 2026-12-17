# Puts the thumbnail text on the Flow pictures. Usage: python3 edit/thumbnail.py
# Writes thumbnail/thumbnail_A.jpg and thumbnail_B.jpg (1280x720, under 2 MB).
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
VID = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TH = os.path.join(VID, 'thumbnail')
FD = '/usr/share/fonts/opentype/inter/'
CREAM, GOLD = (246, 239, 224), (232, 190, 105)
W, H = 1280, 720

def fit(path, drop=0):
    # scale to fill 1280x720, then move the picture down by `drop` px to make headroom for the title;
    # the strip opened at the top is filled by stretching the picture's own top rows (plain dark sky)
    im = Image.open(path).convert('RGB')
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    if drop:
        out = Image.new('RGB', (W, H))
        top = im.crop((0, 0, W, 6)).resize((W, drop + 40)).filter(ImageFilter.GaussianBlur(20))
        out.paste(top, (0, 0)); out.paste(im.crop((0, 0, W, H - drop)), (0, drop))
        m = Image.linear_gradient('L').resize((W, 40)).transpose(Image.FLIP_TOP_BOTTOM)
        out.paste(top.crop((0, drop, W, drop + 40)), (0, drop), m)
        im = out
    return im

def text(img, xy, s, size, fill, anchor='la', face='InterDisplay-Black.otf', track=0):
    f = ImageFont.truetype(FD + face, size)
    # soft dark glow, then a hard drop shadow, then the letters
    glow = Image.new('L', img.size, 0); g = ImageDraw.Draw(glow)
    g.text(xy, s, font=f, fill=255, anchor=anchor, stroke_width=10, stroke_fill=255)
    img.paste((0, 0, 0), (0, 0), glow.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.75)))
    d = ImageDraw.Draw(img)
    d.text((xy[0] + 5, xy[1] + 6), s, font=f, fill=(10, 10, 14), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)
    return d.textbbox(xy, s, font=f, anchor=anchor)

def make(src, out, drop):
    img = fit(os.path.join(TH, src), drop)
    # one line across the dark sky, the aircraft's name under it
    text(img, (W // 2, 30), 'IT OUTRAN MISSILES', 112, CREAM, anchor='ma')
    text(img, (W // 2, 160), 'SR-71 BLACKBIRD', 60, GOLD, anchor='ma', face='InterDisplay-ExtraBold.otf')
    img.save(os.path.join(TH, out), quality=92)

if __name__ == '__main__':
    make('source_T1a.png', 'thumbnail_A.jpg', 90)
    make('source_T1b.png', 'thumbnail_B.jpg', 60)
