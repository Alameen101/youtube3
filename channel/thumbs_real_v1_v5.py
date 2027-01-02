# Real-photo thumbnails for videos 1-5, in the style of video 6 (no AI images).
# Every picture is a U.S. government photograph (public domain): see channel/THUMBNAILS_REAL.md.
# Usage: python3 -I thumbs_real_v1_v5.py REPO_DIR SR71_PHOTO_DIR
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FD = '/usr/share/fonts/opentype/inter/'
def inter(n, s): return ImageFont.truetype(FD + n, s)
TW, TH = 1280, 720
WHITE, RED = (240, 236, 228), (255, 255, 255)

def load(p, mono=False, gamma=1.0):
    im = Image.open(p).convert('RGB')
    a = np.asarray(im).astype(np.float32)
    lo, hi = np.percentile(a, 0.8), np.percentile(a, 99.5)
    a = np.clip((a - lo) / max(hi - lo, 1), 0, 1) ** gamma
    a = a * a * (3 - 2 * a) * 0.3 + a * 0.7
    if mono:
        g = a.mean(-1, keepdims=True); a = np.concatenate([g * 1.03, g, g * 0.95], -1)
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))

def place(img, px, py, scale, fx, fy):
    """Scale the photo and put its point (px, py) (fractions of width/height) at (fx, fy) on the canvas."""
    w, h = img.size
    im = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 70, 2))
    can = Image.new('RGB', (TW, TH), (10, 11, 13))
    can.paste(im, (int(fx - px * w * scale), int(fy - py * h * scale)))
    return can

def shade(can, axis, a0, a1, dark):
    a = np.asarray(can).astype(np.float32)
    n = TW if axis == 'x' else TH
    m = np.clip((a1 - np.arange(n)) / (a1 - a0), 0, 1) * dark if a1 > a0 else np.clip((np.arange(n) - a1) / (a0 - a1), 0, 1) * dark
    a *= (1 - m)[None, :, None] if axis == 'x' else (1 - m)[:, None, None]
    return Image.fromarray(a.astype(np.uint8))

def vignette(can, k=0.45):
    a = np.asarray(can).astype(np.float32)
    yy, xx = np.mgrid[0:TH, 0:TW]
    r = np.hypot((xx - TW / 2) / (TW / 2), (yy - TH / 2) / (TH / 2))
    a *= (1 - k * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def text_block(can, lines, x, y):
    d = ImageDraw.Draw(can)
    for txt, size, col, box in lines:
        f = inter('InterDisplay-Black.otf', size)
        l, t, r, b = d.textbbox((x, y), txt, font=f)
        if box:
            d.rectangle((l - 16, t - 12, r + 16, b + 12), fill=(178, 28, 24))
        else:
            for o in range(1, 9):
                d.text((x + o * 0.6, y + o * 0.8), txt, font=f, fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col)
        y = b + (34 if box else 18)
    return can

def stamp(can, txt, x, y):
    d = ImageDraw.Draw(can)
    f = ImageFont.truetype('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf', 28)
    l, t, r, b = d.textbbox((x, y), txt, font=f)
    d.rectangle((l - 12, t - 8, r + 12, b + 8), fill=(0, 0, 0), outline=(200, 40, 34), width=4)
    d.text((x, y), txt, font=f, fill=(230, 70, 60))
    return can

def main(repo, sr):
    V = f'{repo}/videos'
    out = {}

    # Video 1: Kennedy and Khrushchev, Vienna, 4 June 1961 (Stanley Tretick, NARA 193203).
    a = load(f'{V}/03-cuba-invasion-what-if/media/photos/p24.jpg', mono=True, gamma=0.62)
    c = place(a, 0.52, 0.30, TW / a.size[0] * 1.25, 640, 230)
    c = shade(c, 'y', 380, 690, 0.8); c = vignette(c, 0.35)
    c = text_block(c, [('1945 → 1991', 118, WHITE, False), ('THE WHOLE COLD WAR', 64, RED, True)], 46, 430)
    out['01-cold-war-start-to-finish'] = c

    # Video 2: SR-71A in flight, 1990 (U.S. Air Force / DoD, NARA 6506168, DF-ST-99-05069).
    a = load(f'{sr}/DF-ST-99-05069.jpg')
    c = place(a, 0.62, 0.52, TW / a.size[0] * 1.12, 790, 440)
    c = shade(c, 'x', 40, 700, 0.55); c = vignette(c)
    c = text_block(c, [('OUTRAN', 140, WHITE, False), ('MISSILES', 140, WHITE, False), ('MACH 3.2', 74, RED, True)], 46, 40)
    out['02-sr71-blackbird'] = c

    # Video 3: Kennedy signs the quarantine proclamation, 23 October 1962 (Cecil Stoughton, White House).
    a = load(f'{V}/03-cuba-invasion-what-if/media/photos/p30.jpg', mono=True)
    c = place(a, 0.66, 0.42, 1.5, 930, 300)
    c = shade(c, 'x', 380, 720, 0.95); c = vignette(c)
    c = text_block(c, [('WHAT WAS', 124, WHITE, False), ('WAITING', 124, WHITE, False), ('IN CUBA, 1962', 70, RED, True)], 46, 120)
    out['03-cuba-invasion-what-if'] = c

    # Video 4: Soviet Typhoon-class submarine at sea, 1985 (U.S. DoD, DD-ST-85-06625).
    a = load(f'{V}/04-typhoon-under-the-ice/media/photos/typhoon1985.jpg', mono=True)
    c = place(a, 0.45, 0.50, TW / a.size[0] * 1.2, 700, 400)
    c = shade(c, 'x', 120, 620, 0.85); c = vignette(c)
    c = text_block(c, [('BUILT TO', 128, WHITE, False), ('HIDE', 128, WHITE, False), ('UNDER THE ICE', 70, RED, True)], 46, 110)
    out['04-typhoon-under-the-ice'] = c

    # Video 5: NORAD Tracks Santa operations center, 2012 (U.S. DoD / USAF).
    a = load(f'{V}/05-norad-tracks-santa/media/photos/nts2012.jpg')
    c = place(a, 0.60, 0.42, TW / a.size[0] * 1.25, 900, 300)
    c = shade(c, 'x', 380, 720, 0.92); c = vignette(c)
    c = text_block(c, [('TRACKING', 120, WHITE, False), ('SANTA', 120, WHITE, False), ('SINCE 1955', 74, RED, True)], 46, 140)
    out['05-norad-tracks-santa'] = c

    for k, c in out.items():
        p = f'{V}/{k}/thumbnail/thumbnail_REAL.jpg'
        c.save(p, quality=93); print(p)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
