# Thumbnail for video 10, 1920x1080, from two real film frames (reel 428-NPC-84581, USS Henderson off Vietnam, August 1965, at 5:13, and
# reel 428-NPC-86280, Navy supply boats on the Cua Viet River, 16 March 1968, at 2:27). The stills were made with channel/film_still.py.
# Only light, colour and background are changed; nothing is drawn onto the men.
# Usage: python3 thumb10.py [OUT_DIR]
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'thumbnail'); OUT = sys.argv[1] if len(sys.argv) > 1 else D; W, H, FW, FH = 1920, 1080, 1440, 1080
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL, WHITE, RED = (255, 206, 38), (248, 246, 241), (200, 28, 28)
yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32); LUM = np.float32((.299, .587, .114))

def mask(pts, soft, shrink=0):
    m = Image.new('L', (FW * 2, FH * 2), 0); ImageDraw.Draw(m).polygon([(float(x) * 2, float(y) * 2) for x, y in pts], fill=255)
    if shrink: m = m.filter(ImageFilter.MinFilter(4 * shrink + 1))
    return np.asarray(m.resize((FW, FH), Image.BOX).filter(ImageFilter.GaussianBlur(soft))).astype(np.float32) / 255
def blur(a, r):
    if a.ndim == 3: return np.stack([blur(a[..., i], r) for i in range(a.shape[2])], 2)
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
def oval(cx, cy, rx, ry, soft): d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2); return np.clip((1 + soft - d) / soft, 0, 1) ** 1.5
def crisp(q, m, r, k):
    """sharpens the men but not their outline"""
    return np.clip(q + k * np.clip((blur(m, 4) - .62) / .33, 0, 1)[..., None] * (q - blur(q, r)), 0, 1)
def sat(q, k): y = (q * LUM).sum(2, keepdims=True); return np.clip(y + (q - y) * k, 0, 1)
def scurve(q, k): return np.clip(q - k * np.sin(2 * np.pi * np.clip(q, 0, 1)) / (2 * np.pi), 0, 1)
def panel(a, k, x, y, w, h): im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); cw, ch = w / k, h / k; return im.resize((w, h), Image.LANCZOS, box=(x, y, x + cw, y + ch))

# ------------------------------------------------------------------------------------------------ the safe job: potatoes on deck, in the sun
a = np.asarray(Image.open(os.path.join(D, 'real_frame_potatoes_uss_henderson_1965.png')).convert('RGB')).astype(np.float32) / 255 * 1.25
SKYLINE = [(-9, 1090), (-9, 640), (100, 640), (100, 610), (105, 570), (120, 540), (140, 500), (150, 460), (165, 430), (180, 395), (190, 360), (195, 330), (200, 300), (210, 280), (230, 265), (250, 255), (275, 248), (290, 250), (320, 243), (350, 232), (380, 222), (395, 212),
           (420, 197), (445, 180), (465, 160), (480, 145), (475, 135), (478, 120), (488, 105), (497, 85), (503, 65), (515, 45), (530, 20), (545, -9), (655, -9), (672, 15), (690, 40), (702, 52), (715, 64), (730, 58), (758, 85), (748, 96), (725, 122), (700, 150),
           (680, 180), (670, 196), (677, 244), (664, 246), (655, 225), (640, 228), (625, 244), (612, 252), (602, 268), (590, 277), (575, 285), (562, 292), (600, 298), (640, 312), (668, 332), (680, 342), (700, 338), (722, 334), (730, 320), (745, 310), (780, 303),
           (815, 300), (825, 293), (850, 280), (865, 268), (880, 250), (895, 220), (900, 200), (915, 185), (935, 168), (950, 162), (975, 145), (1000, 127), (1010, 115), (1040, 95), (1055, 85), (1066, 95), (1080, 120), (1090, 160), (1100, 210), (1109, 243), (1130, 250),
           (1125, 262), (1115, 280), (1100, 298), (1060, 318), (1046, 331), (1035, 339), (1018, 344), (1012, 356), (1008, 368), (1000, 374), (985, 373), (965, 379), (975, 388), (990, 400), (1003, 420), (1010, 450), (1018, 500), (1026, 555), (1020, 563), (1000, 578), (990, 581),
           (992, 612), (995, 631), (1010, 632), (1040, 626), (1062, 631), (1085, 650), (1100, 665), (1108, 680), (1105, 700), (1115, 715), (1150, 728), (1200, 742), (1235, 760), (1255, 780), (1270, 810), (1290, 900), (1303, 1090)]
men = mask(SKYLINE, 1.6, 1); q = np.clip(a, 0, 1) ** .86; dark = np.clip(1 - (q * LUM).sum(2) / .42, 0, 1)[..., None]; q = q + dark * .10 * np.float32((1.10, .92, .74)); q = sat(crisp(scurve(q, .25), men, 2.2, .9), 1.12)
sky = blur(np.clip(a, 0, 1), 2.2); u = np.clip(yy / 520, 0, 1)[..., None]; sky = sat(sky ** 1.25, 1.35) * (np.float32((.36, .60, .92)) * (1 - u) + np.float32((.62, .80, .98)) * u)
safe = q * men[..., None] + sky * (1 - men[..., None])

# ------------------------------------------------------------------------------------------------ where he ended up: helmet, flak jacket, rifle
b = np.asarray(Image.open(os.path.join(D, 'real_frame_helmet_cua_viet_river_1968.png')).convert('RGB')).astype(np.float32) / 255 * 1.25
EDGE = [(-9, 1090), (-9, 790), (20, 748), (48, 697), (90, 655), (105, 640), (115, 622), (138, 605), (150, 588), (165, 565), (172, 552), (185, 556), (200, 548), (240, 545), (300, 542), (350, 540), (372, 548), (360, 520), (352, 503), (340, 500), (326, 503), (322, 520), (320, 530),
        (312, 532), (300, 533), (285, 527), (262, 519), (245, 519), (237, 513), (231, 498), (237, 482), (250, 470), (270, 457), (283, 448), (292, 435), (305, 420), (305, 410), (302, 380), (299, 340), (297, 300), (297, 260), (299, 220), (302, 180), (308, 150), (316, 110),
        (325, 80), (335, 58), (350, 30), (368, 5), (374, -9), (948, -9), (957, 2), (975, 25), (992, 60), (1005, 100), (1018, 150), (1030, 200), (1040, 250), (1046, 288), (1060, 290), (1075, 300), (1087, 320), (1091, 342), (1088, 365), (1078, 385), (1070, 400), (1071, 412),
        (1063, 420), (1045, 434), (1030, 437), (1015, 434), (1000, 437), (980, 443), (970, 443), (967, 480), (964, 512), (975, 518), (990, 530), (1003, 550), (1010, 575), (1015, 610), (1015, 632), (1040, 636), (1070, 645), (1110, 650), (1135, 665), (1160, 690), (1190, 720),
        (1215, 745), (1245, 775), (1275, 800), (1300, 820), (1330, 838), (1449, 838), (1449, 1090)]
FACE = [(350, 505), (400, 400), (430, 372), (560, 352), (700, 338), (860, 322), (955, 318), (960, 380), (968, 440), (964, 512), (955, 600), (935, 665), (925, 690), (905, 745), (880, 800), (850, 850), (800, 868), (690, 868), (560, 860), (500, 760), (450, 640), (430, 592), (395, 580), (372, 548)]
man = mask(EDGE, 1.6, 1); face = mask(FACE, 9); rifle = mask([(560, 870), (600, 760), (640, 680), (1060, 690), (1160, 710), (1175, 880), (1449, 836), (1449, 1090), (40, 1090), (90, 930), (480, 925), (480, 875)], 5)
q = np.clip(b, 0, 1); y = (q * LUM).sum(2); body = scurve(np.clip(q ** .90 * np.float32((1.00, 1.06, .90)), 0, 1), .30)
light = .50 + .62 * oval(820, 560, 330, 330, 1.0) + .12 * oval(600, 500, 260, 260, 1.0); s = q ** .66 * np.float32((1.04, 1.17, 1.02)) * light[..., None] * 1.12; s = scurve(sat(s, .92), .22)
r = np.clip(sat(q ** 1.05, .30) * np.float32((.88, .92, .95)), 0, 1); q = body * (1 - face[..., None]) + s * face[..., None]; q = q * (1 - rifle[..., None]) + r * rifle[..., None]; q = crisp(q, man, 2.4, 1.0)
wall = blur(np.clip(b, 0, 1), 16); wall = sat(wall ** 1.3, .55) * np.float32((.20, .31, .42)) * (.75 + .5 * np.clip(yy / 900, 0, 1))[..., None]
hard = q * man[..., None] + wall * (1 - man[..., None])

def tag(d, x1, y0, lines, size=50):
    f = ImageFont.truetype(BLACK, size); w = int(max(d.textlength(t, font=f) for t, _ in lines)) + 44; d.rectangle((x1 - w, y0, x1, y0 + 18 + int(size * 1.16) * len(lines)), fill=RED)
    for i, (t, c) in enumerate(lines): d.text((x1 - w + 22, y0 + 9 + int(size * .58) + int(size * 1.16) * i), t, font=f, fill=c, anchor='lm')
def grain(im, k):
    """fine film grain, stronger in the middle tones"""
    g = np.random.default_rng(10).normal(0, 1, (H, W)); g = np.asarray(Image.fromarray((np.clip(g * 40 + 128, 0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.9))).astype(np.float32) - 128; g = g / g.std(); a = np.asarray(im).astype(np.float32); y = (a @ LUM)[..., None] / 255
    return Image.fromarray(np.clip(a + g[..., None] * k * (.45 + 2.2 * y * (1 - y)), 0, 255).astype(np.uint8))
SPLIT, BAND = 900, 216
def build():
    """white and yellow words on dark blue, like the thumbnail of video 8; the dark band also keeps its shape on a white YouTube page"""
    im = Image.new('RGB', (W, H)); h = H - BAND; im.paste(panel(safe, 1.13, 372, 0, SPLIT, h), (0, BAND)); im.paste(panel(hard, .98, 208, 60, W - SPLIT, h), (SPLIT, BAND)); im = grain(im, 7.5); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, BAND), fill=(9, 20, 44)); d.rectangle((SPLIT - 6, BAND, SPLIT + 6, H), fill=WHITE)
    f = ImageFont.truetype(BLACK, 300); parts = [('NAVY = ', WHITE), ('SAFE?', YEL)]; lay = Image.new('RGBA', (int(sum(f.getlength(t) for t, _ in parts)) + 60, 420), (0, 0, 0, 0)); g = ImageDraw.Draw(lay); x = 20
    for t, c in parts: g.text((x, 20), t, font=f, fill=c); x += f.getlength(t)
    lay = lay.crop(lay.getbbox()).resize((1800, 182), Image.LANCZOS); im.paste(lay, (60, (BAND - 182) // 2 + 1), lay); tag(d, W, BAND, [('REAL', WHITE), ('FOOTAGE', WHITE)]); return im
if __name__ == '__main__':
    p = os.path.join(OUT, 'thumbnail_video10_USE_THIS.jpg'); build().save(p, quality=93, subsampling=0); print(p, os.path.getsize(p) // 1024, 'KB')
