"""Video 4 thumbnail T4: the real 1985 U.S. Navy photo of a Typhoon at sea (public domain,
DD-ST-85-06625), black and white, with the text BUILT TO HIDE / UNDER THE ICE.
The line comes from the 1985 CIA estimate (page 48): the Typhoon was "probably built especially"
for under-ice operations.

Usage: python3 edit/thumbnail_photo.py   (run from the video folder)
Writes thumbnail/thumbnail_T4_photo_built_to_hide.jpg (1280x720).
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont, ImageOps

W, H = 1280, 720
FD = '/usr/share/fonts/opentype/inter/'
RED = (214, 40, 40)
OUT = 'thumbnail/thumbnail_T4_photo_built_to_hide.jpg'


def font(name, size):
    return ImageFont.truetype(FD + name, size)


def build():
    im = Image.open('media/photos/typhoon1985.jpg').convert('L')
    # the hull, sail and rudder fill the left two-thirds of the photo
    im = im.crop((0, 40, 1500, 1200))
    im = ImageOps.autocontrast(im, cutoff=1)
    im = ImageEnhance.Contrast(im).enhance(1.2)
    s = H / im.height
    im = im.resize((round(im.width * s), H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
    bg = Image.new('L', (W, H), 10)
    mask = Image.new('L', im.size, 255); md = ImageDraw.Draw(mask)
    fade0 = int(im.width * 0.52)
    for x in range(fade0, im.width):
        md.line([(x, 0), (x, H)], fill=round(255 * (1 - (x - fade0) / (im.width - fade0)) ** 1.4))
    bg.paste(im, (-40, 0), mask)
    # cold tint and a vignette
    img = Image.merge('RGB', (bg.point(lambda v: int(v * 0.86)), bg.point(lambda v: int(v * 0.96)), bg))
    vig = Image.new('L', (W, H), 0)
    ImageDraw.Draw(vig).ellipse((-260, -220, W + 160, H + 220), fill=255)
    img = Image.composite(img, Image.new('RGB', (W, H)), vig.filter(ImageFilter.GaussianBlur(110)))

    d = ImageDraw.Draw(img)
    f = font('InterDisplay-Black.otf', 132)
    x, y = 735, 70
    for word in ('BUILT', 'TO HIDE'):
        d.text((x + 4, y + 5), word, font=f, fill=(0, 0, 0))
        d.text((x, y), word, font=f, fill=(245, 242, 235))
        y += 140
    f2 = font('InterDisplay-Bold.otf', 54)
    label = 'UNDER THE ICE'
    tw = d.textlength(label, font=f2)
    by = y + 26
    d.rectangle((x, by, x + tw + 40, by + 78), fill=RED)
    d.text((x + 20, by + 39), label, font=f2, fill=(255, 255, 255), anchor='lm')
    os.makedirs('thumbnail', exist_ok=True)
    img.save(OUT, quality=92)
    return OUT


if __name__ == '__main__':
    print(build())
