"""The two pictures of the channel's store: logo and banner.   python3 -B store/make_store_pictures.py
Logo: the badge of the channel, drawn again in large. Banner: a destroyer at sea, our real film of 1965 (National Archives, reel 428-NPC-35566 at 3:42, public domain),
only light and colour changed. No Navy emblem and nobody's face, because these pictures are for selling. Everything important lies in the middle 640 lines of the banner,
so it can be cut to 3000 x 640 or to 2000 x 1000 and nothing is lost."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)) + '/'; BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; SERIF = D + 'fonts/Serif.ttf'
NAVY, YEL, WHITE, RED = (9, 20, 44), (255, 206, 38), (248, 246, 241), (196, 22, 24); BADGE = (3, 15, 58)

def logo():
    n = 2400; p = Image.new('RGB', (n, n), BADGE); d = ImageDraw.Draw(p); f = ImageFont.truetype(SERIF, 700); L = Image.new('L', (n, n), 0); q = ImageDraw.Draw(L); x = 400
    for ch in 'S&S': q.text((x, 700), ch, font=f, fill=255); x += f.getlength(ch) - 26
    L = L.crop(L.getbbox()); k = n * .615 / L.width; L = L.resize((round(L.width * k), round(L.height * k)), Image.LANCZOS); y = round(n * .485 - L.height / 2)
    p.paste(Image.new('RGB', L.size, (255, 255, 255)), ((n - L.width) // 2, y), L); d.rectangle((n * .252, n * .660, n * .748, n * .682), fill=(190, 20, 34)); p = p.resize((1000, 1000), Image.LANCZOS); p.save(D + 'store_logo.png', optimize=True); return p

def banner():
    W, H = 3000, 1500; a = np.asarray(Image.open(D + 'source_destroyer_1965.png').convert('RGB')).astype(np.float32) / 255 * 1.25; g = (a @ np.float32([.35, .45, .20]))[:, 14:-22]; im = Image.fromarray((np.clip(g / 1.25, 0, 1) * 65535).astype(np.uint16)); k = 2140 / g.shape[1]
    g = np.asarray(im.convert('F').resize((2140, round(1080 * k)), Image.LANCZOS)) / 65535 * 1.25; y0 = 50; g = g[y0:y0 + H]
    ext = W - g.shape[1]; left = g[:, :ext][:, ::-1]; g = np.concatenate([left, g], 1); g = np.clip((g - .04) / .98, 0, 1.2)            # the sea goes on to the left, under the dark
    s = np.clip(g, 0, 1)[..., None]; c0, c1, c2 = (np.float32(c) / 255 for c in ((7, 16, 38), (92, 112, 140), (255, 243, 214))); q = np.where(s < .5, c0 + (c1 - c0) * (s * 2), c1 + (c2 - c1) * (s * 2 - 1))
    X = np.arange(W, dtype=np.float32)[None, :, None]; m = np.clip((X - 1250) / 950, 0, 1); m = m * m * (3 - 2 * m); q = q * (.10 + .90 * m) + np.float32(NAVY) / 255 * (.90 * (1 - m))
    r = np.random.default_rng(3).normal(0, .010, (H, W, 1)); p = Image.fromarray((np.clip(q + r, 0, 1) * 255).round().astype(np.uint8)); d = ImageDraw.Draw(p); x = 170
    def spaced(t, y, f, fill, gap):
        xx = x
        for ch in t: d.text((xx, y), ch, font=f, fill=fill); xx += f.getlength(ch) + gap
    spaced('STEEL AND STRATEGY', 520, ImageFont.truetype(BOLD, 62), WHITE, 14); f = ImageFont.truetype(BLACK, 186); d.text((x - 8, 606), "THE ", font=f, fill=WHITE); d.text((x - 8 + f.getlength('THE '), 606), 'SHIP\u2019S STORE', font=f, fill=YEL)
    d.rectangle((x, 852, x + 190, 862), fill=RED); d.text((x, 890), 'For those who were there, and their families', font=ImageFont.truetype(BOLD, 60), fill=WHITE); p.save(D + 'store_banner.jpg', quality=92, subsampling=0, optimize=True); return p

if __name__ == '__main__':
    logo(); b = banner(); print(b.size, os.path.getsize(D + 'store_banner.jpg') // 1024, 'KB', os.path.getsize(D + 'store_logo.png') // 1024, 'KB')
