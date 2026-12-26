# Thumbnails for video 9, both 1920x1080 with the same words:
#   thumbnail_video9_first_until_26_dec.jpg        two real men from the film, face to face (reels 127-R-3261 at 7:40.5 and 330-DIMOC-23489DN at
#                                        4:57.3, stills made with channel/film_still.py). Only light, colour and background are changed.
#   thumbnail_video9_second_choice.jpg   the owner's ChatGPT picture. Its soft cloth hat was repainted as the hard helmet liner that recruits
#                                        wore. Never put REAL FOOTAGE on this one.
# Usage: python3 thumb9.py
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'thumbnail'); W, H, FW, FH = 1920, 1080, 1440, 1080
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL, WHITE, PAPER, INK, RED = (255, 206, 38), (248, 246, 241), (247, 245, 240), (16, 16, 18), (200, 28, 28)
yy = np.mgrid[0:FH, 0:FW][0].astype(np.float32)

# ---------------------------------------------------------------------------------------------------- tools
def curve(pts):
    """smooth line through the points"""
    p = np.array(pts, float); p = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; t = np.linspace(0, 1, 12, endpoint=False)[:, None]; out = []
    for i in range(1, len(p) - 2): a, b, c, d = p[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.r_[np.concatenate(out), p[-2:-1]]
def mask(pts, soft, shrink=0):
    m = Image.new('L', (FW * 2, FH * 2), 0); ImageDraw.Draw(m).polygon([(float(x) * 2, float(y) * 2) for x, y in pts], fill=255)
    if shrink: m = m.filter(ImageFilter.MinFilter(4 * shrink + 1))
    return np.asarray(m.resize((FW, FH), Image.BOX).filter(ImageFilter.GaussianBlur(soft))).astype(np.float32) / 255
def blur(a, r):
    if a.ndim == 3: return np.stack([blur(a[..., i], r) for i in range(a.shape[2])], 2)
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
def inside(q, m, r):
    """blur that only looks at the man, not at the background"""
    hard = (m > .97).astype(np.float32)[..., None]; return blur(np.clip(q * hard, 0, 1), r) / np.maximum(blur(hard, r), .02), hard
def crisp(q, m, r, k):
    """sharpens the man but not his outline, so the bright film background leaves no line around him"""
    ext, hard = inside(q, m, 4); q = q * hard + np.clip(ext, 0, 1) * (1 - hard); return np.clip(q + k * np.clip((blur(hard, 4) - .62) / .33, 0, 1) * (q - blur(q, r)), 0, 1)
def skin(q, m):
    """smooths the colour patches of the faded film (the detail stays), warms the bright spots, a little more contrast"""
    y = (q * np.array([.299, .587, .114])).sum(2); ch = inside(q - y[..., None] + .5, m, 9)[0] - .5; t = np.clip((y - .60) / .28, 0, 1)[..., None]; ch = ch * (1 - .65 * t) + t * np.array([.030, .004, -.034])
    y = np.clip(y * 1.06, 0, 1); y = y + .05 * np.sin((y - .5) * np.pi * 2) * (y > .1); return np.clip(y[..., None] + ch * 1.10, 0, 1).astype(np.float32)
def place(a, k, x, y, fx, fy, w=W // 2):
    """film point (x, y) lands on (fx, fy) of a panel"""
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); o = Image.new('RGB', (w, H)); o.paste(im.resize((round(FW * k), round(FH * k)), Image.LANCZOS), (int(fx - x * k), int(fy - y * k))); return o
def tall(parts, size, sx=0.80, shadow=10):
    """heavy, slightly narrowed letters with a hard shadow"""
    f = ImageFont.truetype(BLACK, size); w = int(sum(f.getlength(t) for t, _ in parts)) + 60; lay = Image.new('RGBA', (w, int(size * 1.3)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for off, flat in ((shadow, True), (0, False)):
        x = 14 + off
        for t, col in parts: d.text((x, 10 + off), t, font=f, fill=(10, 10, 12, 255) if flat else col); x += f.getlength(t)
    lay = lay.crop(lay.getbbox()); return lay.resize((int(lay.width * sx), lay.height), Image.LANCZOS)
def words(im, tag, out):
    """headline, the two labels (they end before YouTube's time stamp), red tag in the free corner"""
    a = np.asarray(im).astype(np.float32) * (1 - np.clip((np.arange(H) - 800) / 200, 0, 1) * .58)[:, None, None] + np.random.default_rng(9).normal(0, 2.6, (H, W, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.rectangle((W // 2 - 6, 178, W // 2 + 6, H), fill=PAPER); d.rectangle((0, 0, W, 178), fill=PAPER); t = tall([('WHICH ONE WERE YOU?', INK)], 196, shadow=0); k = 1800 / t.width
    t = t.resize((1800, int(t.height * min(1, k))), Image.LANCZOS); im.paste(t, (60, (178 - t.height) // 2 + 2), t)
    for num, x in (('12', 76), ('8', 992)): w = tall([(num + ' ', YEL), ('WEEKS', WHITE)], 188); im.paste(w, (x, 884), w)
    f = ImageFont.truetype(BLACK, 48); x = W - int(max(d.textlength(t, font=f) for t in tag)) - 44; d.rectangle((x, 178, W, 178 + 16 + 58 * len(tag)), fill=RED)
    for i, t in enumerate(tag): d.text((x + 22, 214 + 58 * i), t, font=f, fill=WHITE if i else YEL, anchor='lm')
    im.save(os.path.join(D, out), quality=93, subsampling=0); print(out, im.size, os.path.getsize(os.path.join(D, out)) // 1024, 'KB')

# ---------------------------------------------------------------------------------------------------- left: silver helmet, Parris Island
g = np.clip(np.asarray(Image.open(os.path.join(D, 'real_frame_12_weeks_parris_island.png')).convert('L')).astype(np.float32) / 255 * 1.25, 0, 1)
TOP = curve([(531, 437), (533, 380), (535, 330), (541, 285), (554, 237), (574, 196), (602, 157), (640, 121), (680, 97), (720, 83), (760, 77), (800, 77), (840, 83), (880, 97), (915, 118), (945, 146), (970, 178), (990, 211), (1007, 248),
             (1019, 280), (1031, 304), (1048, 321), (1068, 343), (1083, 366), (1083, 378), (1062, 391), (1022, 407), (1002, 415)])
RIM = curve([(1002, 415), (950, 419), (870, 424), (800, 435), (740, 449), (680, 464), (640, 475), (605, 478), (570, 473), (546, 460), (531, 437)])
FACE = curve([(1002, 418), (1000, 428), (995, 446), (999, 466), (1010, 483), (1017, 500), (1015, 514), (1004, 527), (1000, 541), (1004, 555), (1004, 570), (998, 582), (1003, 592), (1000, 606), (995, 621), (998, 640), (1000, 662), (993, 683), (975, 700), (955, 710)])
RIFLE = [(960, 716), (1000, 692), (1050, 700), (1067, 690), (1067, 400), (1077, 385), (1092, 374), (1090, 190), (1078, 174), (1078, 152), (1091, 142), (1090, 74), (1119, 72), (1119, 97), (1136, 98), (1138, 240), (1138, 350), (1160, 386), (1146, 398), (1144, 694)]
ARMS = [(1200, 728), (1250, 786), (1320, 856), (1400, 918), (1440, 948), (1440, 1080), (215, 1080), (240, 960), (270, 880), (300, 820), (340, 760), (380, 710), (440, 665), (500, 630), (545, 610), (605, 590), (615, 552), (592, 522), (578, 482)]
man = mask(np.r_[TOP, FACE, RIFLE, ARMS], 1.2, 3); helmet = mask(np.r_[TOP, RIM], 1.0)
face = mask(np.r_[FACE, [(955, 712), (900, 740), (840, 870), (780, 800), (735, 740), (660, 660), (620, 580), (585, 500), (580, 478), (605, 480)], RIM[::-1]], 5)
lit = np.clip((blur(g ** .62 * 1.02, .8) - .095) * 2.15, 0, 1.4); lit = lit / (1 + .30 * lit)                  # light on the face under the helmet
p = (g ** 1.05 * .86) * (1 - face) + lit * face; p = p * (1 - helmet) + (.10 + g ** 1.35 * .86) * helmet; p = crisp(p[..., None], man, 2.2, .9)[..., 0]
back = .10 + .12 * blur(g, 20) + .10 * np.clip((yy - 60) / 700, 0, 1); left = np.repeat((p * man + back * (1 - man))[..., None], 3, 2)

# ---------------------------------------------------------------------------------------------------- right: San Diego, 1969
c = np.asarray(Image.open(os.path.join(D, 'real_frame_8_weeks_san_diego_1969.png')).convert('RGB')).astype(np.float32) / 255 * 1.25
HEAD = curve([(600, 392), (607, 360), (611, 320), (610, 292), (613, 266), (627, 236), (639, 206), (652, 176), (664, 150), (673, 133), (690, 105), (715, 80), (745, 55), (780, 38), (820, 29), (860, 30), (900, 37), (940, 55), (980, 82), (1020, 108),
              (1050, 130), (1080, 156), (1100, 186), (1113, 220), (1120, 255), (1124, 290), (1121, 330), (1116, 368), (1115, 392), (1130, 399), (1143, 420), (1147, 455), (1140, 490), (1125, 520), (1100, 548), (1075, 564), (1063, 577), (1058, 600), (1052, 640), (1048, 680), (1047, 722)])
SHIRT = [(1060, 735), (1080, 765), (1098, 800), (1102, 828), (1130, 832), (1200, 850), (1300, 885), (1400, 912), (1440, 922), (1440, 1080), (258, 1080), (280, 1055), (340, 1020), (420, 980), (500, 940), (545, 915), (590, 888), (615, 868), (625, 845),
         (632, 820), (641, 790), (642, 740), (640, 690), (636, 660)]
JAW = curve([(636, 660), (624, 638), (612, 605), (603, 560), (600, 520), (598, 480), (593, 450), (588, 425), (592, 405), (600, 392)])
man = mask(np.r_[HEAD, SHIRT, JAW], 1.3, 3); q = crisp(skin(np.clip(np.clip(c, 0, 1.2) ** .95 * .93, 0, 1), man), man, 2.0, .8)
wall = np.minimum(blur(np.clip(c, 0, 1), 26), .62); gray = wall.mean(2, keepdims=True); wall = np.clip(gray + (wall - gray) * 1.45, 0, 1); wall = (.02 + .52 * wall) * (.62 + .5 * np.clip((yy - 40) / 800, 0, 1))[..., None]
right = q * man[..., None] + wall * (1 - man[..., None])

im = Image.new('RGB', (W, H)); im.paste(place(left, 1.09, 810, 77, 532, 204), (0, 0)); im.paste(place(right, .955, 868, 29, 444, 196), (W // 2, 0)); words(im, ['1960s', 'REAL', 'FOOTAGE'], 'thumbnail_video9_first_until_26_dec.jpg')

# ---------------------------------------------------------------------------------------------------- second choice: the ChatGPT picture
g2 = Image.open(os.path.join(D, 'chatgpt_source', 'gpt_80_hard_helmet.png')).convert('RGB').filter(ImageFilter.UnsharpMask(2, 60, 2)); im = Image.new('RGB', (W, H), (6, 6, 8)); im.paste(g2, (int(W / 2 - 838 / 1672 * g2.width), 44))
words(im, ['1960s', 'MARINES'], 'thumbnail_video9_second_choice.jpg')
