# Video 6 thumbnails, made only from real 1960 U.S. Navy film frames (Naval Photographic Center, via the
# National Archives). No AI images. Usage: python3 -I thumb6.py FILM_DIR OUT_DIR
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

FD = '/usr/share/fonts/opentype/inter/'
def inter(n, s): return ImageFont.truetype(FD + n, s)
TW, TH = 1280, 720

def grab(film, reel, t):
    """Sharpest frame within +-0.6 s of t, at the film's true 4:3 shape (654x480)."""
    best = None
    for dt in np.arange(-0.6, 0.61, 0.1):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t + dt:.2f}', '-i', f'{film}/{reel}.mp4',
                              '-frames:v', '1', '-vf', 'scale=654:480,setsar=1', '-f', 'rawvideo',
                              '-pix_fmt', 'gray', '-'], capture_output=True).stdout
        if len(raw) != 654 * 480: continue
        a = np.frombuffer(raw, np.uint8).reshape(480, 654).astype(np.float32)
        lap = np.abs(4 * a[1:-1, 1:-1] - a[:-2, 1:-1] - a[2:, 1:-1] - a[1:-1, :-2] - a[1:-1, 2:]).var()
        if best is None or lap > best[0]: best = (lap, a)
    return best[1]

def grade(a, gamma=0.95):
    lo, hi = np.percentile(a, 1.0), np.percentile(a, 99.6)
    u = np.clip((a - lo) / max(hi - lo, 1), 0, 1) ** gamma
    u = u * u * (3 - 2 * u) * 0.35 + u * 0.65          # gentle S-curve
    g = (u * 255).astype(np.uint8)
    rgb = np.stack([g, g, g], -1).astype(np.float32)
    rgb[..., 0] *= 1.03; rgb[..., 2] *= 0.95             # faint warm tone, like the video
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))

def compose(img, face_x, face_y, scale, focus_x, focus_y):
    """Place the frame so the point (face_x, face_y) of the source lands at (focus_x, focus_y)."""
    w, h = img.size
    im = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2.2, 90, 2))
    can = Image.new('RGB', (TW, TH), (10, 11, 13))
    can.paste(im, (int(focus_x - face_x * scale), int(focus_y - face_y * scale)))
    return can

def left_shade(can, x0, x1, dark=0.92):
    a = np.asarray(can).astype(np.float32)
    xs = np.arange(TW)
    m = np.clip((x1 - xs) / max(x1 - x0, 1), 0, 1) * dark
    a *= (1 - m)[None, :, None]
    return Image.fromarray(a.astype(np.uint8))

def top_shade(can, y1, dark=0.8):
    a = np.asarray(can).astype(np.float32)
    m = np.clip((y1 - np.arange(TH)) / y1, 0, 1) ** 0.8 * dark
    a *= (1 - m)[:, None, None]
    return Image.fromarray(a.astype(np.uint8))

def vignette(can, k=0.45):
    a = np.asarray(can).astype(np.float32)
    yy, xx = np.mgrid[0:TH, 0:TW]
    r = np.hypot((xx - TW / 2) / (TW / 2), (yy - TH / 2) / (TH / 2))
    a *= (1 - k * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def text_block(can, lines, x, y):
    """lines: (text, size, colour, box) - box draws a red bar behind the text."""
    d = ImageDraw.Draw(can)
    for txt, size, col, box in lines:
        f = inter('InterDisplay-Black.otf', size)
        l, t, r, b = d.textbbox((x, y), txt, font=f)
        if box:
            d.rectangle((l - 16, t - 12, r + 16, b + 12), fill=(178, 28, 24))
        else:
            for o in range(1, 9):                        # soft dark shadow
                d.text((x + o * 0.6, y + o * 0.8), txt, font=f, fill=(0, 0, 0))
        d.text((x, y), txt, font=f, fill=col)
        y = b + (34 if box else 18)
    return can

def stamp(can, txt, x, y):
    d = ImageDraw.Draw(can)
    f = ImageFont.truetype('/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf', 30)
    l, t, r, b = d.textbbox((x, y), txt, font=f)
    d.rectangle((l - 12, t - 8, r + 12, b + 8), outline=(200, 40, 34), width=4)
    d.text((x, y), txt, font=f, fill=(220, 60, 50))
    return can

def main(film, out):
    os.makedirs(out, exist_ok=True)
    W_, Y_, R_ = (240, 236, 228), (255, 210, 60), (255, 255, 255)

    # T1: the sonarman in headphones (reel 83396), real face on the right.
    a = grade(grab(film, '83396', 238.0))
    c = compose(a, 272, 150, 1.62, 880, 250)
    c = left_shade(c, 380, 760, 0.95); c = vignette(c)
    c = text_block(c, [('66 DAYS', 150, W_, False), ('UNDERWATER', 92, R_, True)], 48, 170)
    c = stamp(c, 'REAL U.S. NAVY FILM // 1960', 52, 610)
    c.save(f'{out}/thumbnail_T1_66_days.jpg', quality=93)

    # T2: the officer on the phone, looking up (reel 83396).
    a = grade(grab(film, '83396', 135.0))
    c = compose(a, 300, 175, 1.55, 900, 280)
    c = left_shade(c, 400, 760, 0.95); c = vignette(c)
    c = text_block(c, [('NO CALLS', 128, W_, False), ('HOME', 128, W_, False), ('FOR 66 DAYS', 76, R_, True)], 48, 120)
    c.save(f'{out}/thumbnail_T2_no_calls_home.jpg', quality=93)

    # T3: the real submarine sailing out under the Charleston bridge, November 1960 (reel 83411).
    a = grade(grab(film, '83411', 272.0), 1.05)
    c = compose(a, 0, 300, 2.0, 0, 500)
    c = top_shade(c, 330, 0.8); c = vignette(c, 0.5)
    c = text_block(c, [('HIDDEN', 150, W_, False), ('66 DAYS', 92, R_, True)], 56, 26)
    c.save(f'{out}/thumbnail_T3_hidden.jpg', quality=93)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
