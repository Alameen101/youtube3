# Video 7 thumbnails from real U.S. Marine Corps film frames (National Archives). No AI images.
# Usage: python3 -I thumb7.py FILM_DIR OUT_DIR
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FD = '/usr/share/fonts/opentype/inter/'
def inter(n, s): return ImageFont.truetype(FD + n, s)
TW, TH = 1280, 720
WHITE, RED = (240, 236, 228), (255, 255, 255)

def grab(film, reel, t):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f'{film}/{reel}.mp4', '-frames:v', '1',
                          '-vf', 'crop=1440:1080:240:0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(1080, 1440, 3).astype(np.float32)
    out = np.empty_like(a)
    for ch in range(3):                                   # per-channel levels: removes the faded-print cast
        lo, hi = np.percentile(a[..., ch], 0.6), np.percentile(a[..., ch], 99.5)
        u = np.clip((a[..., ch] - lo) / max(hi - lo, 1), 0, 1); out[..., ch] = u * u * (3 - 2 * u) * 0.3 + u * 0.7
    m = out.mean(-1, keepdims=True); out = m + (out - m) * 1.15
    out = out * np.array([1.03, 1.0, 0.96])
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8))

def place(img, px, py, scale, fx, fy):
    w, h = img.size
    im = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.8, 80, 2))
    can = Image.new('RGB', (TW, TH), (10, 11, 13))
    can.paste(im, (int(fx - px * w * scale), int(fy - py * h * scale)))
    return can

def shade(can, side, a0, a1, dark):
    a = np.asarray(can).astype(np.float32); xs = np.arange(TW)
    m = (np.clip((a1 - xs) / (a1 - a0), 0, 1) if side == 'left' else np.clip((xs - a0) / (a1 - a0), 0, 1)) * dark
    a *= (1 - m)[None, :, None]
    return Image.fromarray(a.astype(np.uint8))

def vignette(can, k=0.45):
    a = np.asarray(can).astype(np.float32); yy, xx = np.mgrid[0:TH, 0:TW]
    r = np.hypot((xx - TW / 2) / (TW / 2), (yy - TH / 2) / (TH / 2))
    a *= (1 - k * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def text_block(can, lines, x, y, anchor='l'):
    d = ImageDraw.Draw(can)
    for txt, size, col, box in lines:
        f = inter('InterDisplay-Black.otf', size); w = d.textlength(txt, font=f)
        xx = x if anchor == 'l' else x - w
        l, t, r, b = d.textbbox((xx, y), txt, font=f)
        if box: d.rectangle((l - 16, t - 12, r + 16, b + 12), fill=(178, 28, 24))
        else:
            for o in range(1, 9): d.text((xx + o * 0.6, y + o * 0.8), txt, font=f, fill=(0, 0, 0))
        d.text((xx, y), txt, font=f, fill=col)
        y = b + (34 if box else 18)
    return can

def main(film, out):
    os.makedirs(out, exist_ok=True)
    B, A = '330-dimoc-23489dn', '127-r-3261'
    # T1: a drill instructor shouting at a recruit (U.S. Marine Corps film "The Beginning", 1969)
    c = place(grab(film, B, 300.5), 0.71, 0.20, 0.95, 965, 200)
    c = shade(c, 'left', 300, 760, 0.9); c = vignette(c)
    c = text_block(c, [('9 WEEKS', 150, WHITE, False), ('MARINE BOOT CAMP, 1960s', 50, RED, True)], 46, 420)
    c.save(f'{out}/thumbnail_T1_9_weeks.jpg', quality=93)
    # T2: a recruit just after the haircut ("The Beginning", 1969)
    c = place(grab(film, B, 157.5), 0.42, 0.42, 0.8, 400, 340)
    c = shade(c, 'right', 640, 980, 0.92); c = vignette(c)
    c = text_block(c, [('DAY', 160, WHITE, False), ('ONE', 160, WHITE, False), ('1960s BOOT CAMP', 60, RED, True)], 1234, 110, anchor='r')
    c.save(f'{out}/thumbnail_T2_day_one.jpg', quality=93)
    # T3: a recruit in a helmet at Parris Island (film 127-R-3261)
    c = place(grab(film, A, 261.0), 0.42, 0.38, 0.8, 400, 320)
    c = shade(c, 'right', 640, 980, 0.92); c = vignette(c)
    c = text_block(c, [('REAL', 150, WHITE, False), ('FILM', 150, WHITE, False), ('PARRIS ISLAND, 1960s', 54, RED, True)], 1234, 120, anchor='r')
    c.save(f'{out}/thumbnail_T3_real_film.jpg', quality=93)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
