# Video 8 thumbnails from real U.S. Navy film frames (National Archives). No AI images.
# Style learned from the channels doing best in this niche (December 2026): a small red tag in the top corner with the
# year and "REAL FOOTAGE", tall narrow capitals with one word in yellow, words that speak to the man who was there.
# Usage: python3 -I thumb8.py FILM_DIR OUT_DIR
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FD = '/usr/share/fonts/opentype/inter/'
TW, TH = 1280, 720
WHITE, YELLOW, RED = (246, 243, 236), (255, 206, 38), (200, 30, 26)

def grab(film, reel, t):
    vf = 'crop=704:480:8:0,scale=654:480' if reel == 'greyhounds' else 'scale=654:480,setsar=1'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f'{film}/{reel}.mp4', '-frames:v', '1', '-vf',
                          vf + ',scale=1308:960:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(960, 1308, 3).astype(np.float32)
    means = a.reshape(-1, 3).mean(0); a *= np.clip(means.mean() / means, 0.65, 1.6)   # gray-world balance
    out = np.empty_like(a)
    for ch in range(3):
        lo, hi = np.percentile(a[..., ch], 0.6), np.percentile(a[..., ch], 99.5)
        u = np.clip((a[..., ch] - lo) / max(hi - lo, 1), 0, 1); out[..., ch] = u * u * (3 - 2 * u) * 0.3 + u * 0.7
    return Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8))

def place(img, px, py, scale, fx, fy):
    w, h = img.size
    im = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.0, 80, 2))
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

def tall_line(words, size, squeeze=0.74):
    """one line of tall, narrow capitals: Inter Black drawn wide, then squeezed; words = [(text, colour), ...]"""
    f = ImageFont.truetype(FD + 'InterDisplay-Black.otf', size)
    d0 = ImageDraw.Draw(Image.new('L', (10, 10)))
    w = int(sum(d0.textlength(t, font=f) for t, _ in words)) + 40; h = int(size * 1.25)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = 10
    for t, col in words:
        for o in range(1, 10): d.text((x + o * 0.7, 4 + o * 0.9), t, font=f, fill=(0, 0, 0, 200))
        d.text((x, 4), t, font=f, fill=col); x += d.textlength(t, font=f)
    return lay.resize((int(w * squeeze), h), Image.LANCZOS)

def tag(can, text, x=34, y=30):
    d = ImageDraw.Draw(can); f = ImageFont.truetype(FD + 'InterDisplay-Black.otf', 38)
    w = d.textlength(text, font=f)
    d.rectangle((x, y, x + w + 36, y + 58), fill=RED); d.text((x + 18, y + 6), text, font=f, fill=WHITE)
    return can

def block(can, lines, x, y, anchor='l'):
    for words, size in lines:
        lay = tall_line(words, size)
        xx = x if anchor == 'l' else x - lay.width
        can.paste(lay, (int(xx), int(y)), lay); y += int(size * 1.02)
    return can

def main(film, out):
    os.makedirs(out, exist_ok=True)
    # T1: the racks aboard USS Biddle, 1964
    c = place(grab(film, '83921', 255.0), 0.24, 0.52, 0.85, 930, 370)
    c = shade(c, 'left', 420, 720, 0.85); c = vignette(c)
    c = tag(c, '1960s • REAL FOOTAGE')
    c = block(c, [([('REMEMBER', WHITE)], 170), ([('YOUR ', WHITE), ('RACK?', YELLOW)], 170)], 40, 150)
    c.save(f'{out}/thumbnail_T1_your_rack.jpg', quality=93)
    # T2: a young destroyer sailor coming home (Destroyer Division 122, 1952)
    c = place(grab(film, '80461', 465.0), 0.42, 0.38, 0.86, 860, 300)
    c = shade(c, 'left', 360, 700, 0.92); c = vignette(c)
    c = tag(c, 'REAL FOOTAGE')
    c = block(c, [([('WERE YOU A', WHITE)], 140), ([('TIN CAN', YELLOW)], 170), ([('SAILOR?', WHITE)], 170)], 40, 120)
    c.save(f'{out}/thumbnail_T2_tin_can_sailor.jpg', quality=93)
    # T3: sailors on deck at sunset, USS Braine, South China Sea, 1965
    c = place(grab(film, '84573', 243.0), 0.55, 0.55, 1.0, 719, 380)
    c = shade(c, 'right', 760, 1100, 0.85); c = vignette(c)
    c = tag(c, 'SOUTH CHINA SEA • 1965', x=TW - 34 - 560)
    c = block(c, [([('YOU', WHITE)], 170), ([('REMEMBER', WHITE)], 170), ([('THIS.', YELLOW)], 170)], TW - 40, 140, anchor='r')
    c.save(f'{out}/thumbnail_T3_you_remember.jpg', quality=93)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
