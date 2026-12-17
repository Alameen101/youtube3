"""Video 3 thumbnail T4: a real public-domain photo of Kennedy, black and white,
with the text THEY NEVER KNEW / CUBA 1962.

Photo: p30, President Kennedy signs the Cuba quarantine proclamation,
23 October 1962 (Cecil Stoughton, White House; public domain).

Usage: python3 edit/thumbnail_jfk.py   (run from the video folder)
Writes thumbnail/thumbnail_T4_jfk_they_never_knew.jpg (1280x720).
"""
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps

W, H = 1280, 720
FD = '/usr/share/fonts/opentype/inter/'
RED = (214, 40, 40)
OUT = 'thumbnail/thumbnail_T4_jfk_they_never_knew.jpg'


def font(name, size):
    return ImageFont.truetype(FD + name, size)


def photo_layer():
    im = Image.open('media/photos/p30.jpg').convert('L')
    # head and shoulders, without the press photographer at the top right
    im = im.crop((300, 300, 760, 900))
    im = ImageOps.autocontrast(im, cutoff=1)
    im = ImageEnhance.Contrast(im).enhance(1.25)
    s = H / im.height
    im = im.resize((round(im.width * s), H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    return im


def build():
    bg = Image.new('L', (W, H), 8)
    ph = photo_layer()
    x0 = W - ph.width + 20
    # fade the photo's left edge into black so the text sits on a dark field
    mask = Image.new('L', ph.size, 255)
    md = ImageDraw.Draw(mask)
    fade = 260
    for x in range(fade):
        md.line([(x, 0), (x, H)], fill=round(255 * (x / fade) ** 1.6))
    bg.paste(ph, (x0, 0), mask)
    img = bg.convert('RGB')

    # soft vignette
    vig = Image.new('L', (W, H), 0)
    ImageDraw.Draw(vig).ellipse((-200, -260, W + 200, H + 260), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    img = Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), vig)

    # darken the bright desk and papers at the bottom
    grad = Image.new('L', (W, H), 255)
    gd = ImageDraw.Draw(grad)
    for yy in range(430, H):
        gd.line([(0, yy), (W, yy)], fill=round(255 - 170 * ((yy - 430) / (H - 430)) ** 1.3))
    img = Image.composite(img, Image.new('RGB', (W, H), (0, 0, 0)), grad)

    d = ImageDraw.Draw(img)
    f = font('InterDisplay-Black.otf', 150)
    x, y = 70, 110
    for word in ('THEY', 'NEVER', 'KNEW'):
        d.text((x + 4, y + 5), word, font=f, fill=(0, 0, 0))
        d.text((x, y), word, font=f, fill=(245, 242, 235))
        y += 150
    # red bar with CUBA 1962
    f2 = font('InterDisplay-Bold.otf', 54)
    label = 'CUBA 1962'
    tw = d.textlength(label, font=f2)
    by = y + 28
    d.rectangle((x, by, x + tw + 40, by + 78), fill=RED)
    d.text((x + 20, by + 39), label, font=f2, fill=(255, 255, 255), anchor='lm')
    img.save(OUT, quality=92)
    return OUT


if __name__ == '__main__':
    print(build())
