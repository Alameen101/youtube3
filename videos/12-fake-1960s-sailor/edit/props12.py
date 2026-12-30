# The papers of Video 12, drawn by code: the guest check, napkins, the plan of a ship, a folded newspaper, a cinema ticket, a card with the
# archive's own words. Each function gives a flat picture; counter12.py lays it on the counter in the light of the lamps.
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import look12 as L
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'set')); import check_art as CK
def tex(w, h, col, seed, big=12, fine=8): a = np.zeros((h, w, 3), np.float32) + np.array(col, np.float32); a += ((L.noise(w, h, w // 8, seed) - .5) * big + (L.noise(w, h, 4, seed + 1) - .5) * fine)[..., None]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def put(d, x, y, t, f, col, track=0, mid=False):
    w = sum(d.textlength(c, font=f) + track for c in t) - track; x = x - w / 2 if mid else x
    for c in t: d.text((x, y), c, font=f, fill=col); x += d.textlength(c, font=f) + track
    return w
def check(): return CK.blank(L.FT)
def napkin():
    """a paper napkin, folded once each way, with a pressed edge"""
    n = 1568; im = tex(n, n, (226, 224, 216), 21, 9, 9); a = np.asarray(im, np.float32); y, x = np.mgrid[0:n, 0:n].astype(np.float32); e = np.minimum(np.minimum(x, n - x), np.minimum(y, n - y)); dots = np.zeros((n, n), np.float32)
    for r in (38, 74, 110): dots += np.exp(-((e - r) / 7) ** 2) * (.5 + .5 * np.sin((np.where((x < y) == (x < n - y), y, x)) * 2 * math.pi / 26))
    fold = 9 * np.exp(-((x - n * .5) / 5) ** 2) - 7 * np.exp(-((x - n * .5 - 9) / 6) ** 2) + 8 * np.exp(-((y - n * .5) / 5) ** 2) - 6 * np.exp(-((y - n * .5 - 9) / 6) ** 2); a += (fold - 15 * dots)[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); m = Image.new('L', (n, n), 0); ImageDraw.Draw(m).rounded_rectangle([3, 3, n - 4, n - 4], 26, fill=255); im.putalpha(m); return im
def sheet():
    """the back of a paper placemat, for the plan of the ship"""
    w, h = 2400, 1344; im = tex(w, h, (222, 216, 200), 31, 12, 9); d = ImageDraw.Draw(im); d.rectangle([44, 44, w - 45, h - 45], outline=(176, 92, 78), width=7); d.rectangle([64, 64, w - 65, h - 65], outline=(176, 92, 78), width=3); return im
def news():
    """a folded newspaper. Only the place, the year and the name can be read; no newspaper is copied"""
    w, h = 2400, 1500; im = tex(w, h, (206, 198, 178), 41, 16, 14); d = ImageDraw.Draw(im); INK = (44, 42, 40); f = L.font(L.HEAD, 300); d.line([90, 96, w - 90, 96], fill=INK, width=8); put(d, w / 2, 118, 'KOREA, 1951', f, INK, 14, True); d.line([90, 508, w - 90, 508], fill=INK, width=8); d.line([90, 526, w - 90, 526], fill=INK, width=3); r = np.random.default_rng(9)
    for c in range(4):
        x0 = 100 + c * 560
        for i in range(27):
            y = 566 + i * 34
            if c in (1, 2) and y < 1110: continue
            x = x0
            while x < x0 + 490: q = r.uniform(26, 92); d.rounded_rectangle([x, y, min(x + q, x0 + 500), y + 13], 4, fill=(104, 100, 94)); x += q + 13
    p = np.zeros((520, 1060), np.float32) + 150; yy, xx = np.mgrid[0:520, 0:1060].astype(np.float32); p -= 40 * (yy > 330); p += 10 * np.sin(xx / 26 + yy / 7) * (yy > 330); q = Image.fromarray(p.clip(0, 255).astype(np.uint8)); e = ImageDraw.Draw(q)      # a grey destroyer in dots, like an old press picture
    e.polygon([(90, 330), (150, 392), (900, 392), (985, 318), (880, 330)], fill=62); e.rectangle([330, 268, 640, 332], fill=74); e.rectangle([590, 214, 680, 332], fill=66); e.rectangle([395, 210, 450, 300], fill=58); e.rectangle([500, 210, 552, 300], fill=58); e.line([640, 90, 640, 240], fill=52, width=7); e.line([606, 130, 676, 130], fill=52, width=5); e.rectangle([750, 288, 812, 332], fill=70); e.line([800, 300, 866, 292], fill=60, width=8); e.rectangle([210, 294, 268, 332], fill=70); e.line([220, 304, 160, 296], fill=60, width=8)
    v = np.asarray(q.filter(ImageFilter.GaussianBlur(3)), np.float32); dot = 128 + 60 * (np.sin((xx + yy) * .74) * np.sin((xx - yy) * .74)); bw = np.where(v > dot, 196, 58).astype(np.uint8); z = Image.fromarray(np.stack([bw, (bw * .97).astype(np.uint8), (bw * .88).astype(np.uint8)], -1)).filter(ImageFilter.GaussianBlur(1.1)); im.paste(z, (662, 566)); d.rectangle([655, 1130, 1732, 1290], fill=(208, 200, 180)); put(d, w / 2, 1140, 'Dr. Joseph Cyr, Navy surgeon', L.font(os.path.join(L.FT, 'Cap.ttf'), 80), INK, 1, True)
    a = np.asarray(im, np.float32); y = np.arange(h, dtype=np.float32); a *= (1 - .17 * np.exp(-((y - h * .985) / 46) ** 2) - .10 * np.exp(-((y - 8) / 22) ** 2))[:, None, None]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def ticket():
    w, h = 1700, 860; im = tex(w, h, (222, 178, 104), 51, 14, 10); d = ImageDraw.Draw(im); INK = (112, 28, 24); d.rounded_rectangle([46, 46, w - 47, h - 47], 40, outline=INK, width=9); put(d, w / 2, 92, 'ADMIT ONE', L.font(L.PRINT, 96), INK, 34, True); d.line([150, 236, w - 150, 236], fill=INK, width=5); f = L.font(L.HEAD, 176); put(d, w / 2, 256, 'THE GREAT', f, INK, 8, True); put(d, w / 2, 442, 'IMPOSTOR', f, INK, 8, True); d.line([150, 668, w - 150, 668], fill=INK, width=5); put(d, w / 2, 684, 'TONY CURTIS  ·  1961', L.font(L.PRINT, 88), INK, 10, True); m = Image.new('L', (w, h), 255); e = ImageDraw.Draw(m)
    for y in range(0, h + 1, 62): [e.ellipse([x - 19, y - 19, x + 19, y + 19], fill=0) for x in (0, w)]
    im.putalpha(m.filter(ImageFilter.GaussianBlur(1))); return im
def card():
    """an index card with the words the National Archives uses for this film"""
    w, h = 2100, 1260; im = tex(w, h, (226, 218, 196), 61, 10, 8); d = ImageDraw.Draw(im); d.line([0, 250, w, 250], fill=(196, 92, 84), width=6); [d.line([0, y, w, y], fill=(148, 172, 186), width=3) for y in range(370, h, 120)]; put(d, 120, 96, 'U.S. NATIONAL ARCHIVES  ·  NAVY FILM, APRIL 1962', L.font(L.PRINT, 78), (58, 62, 66), 4); f = L.font(os.path.join(L.FT, 'Cap.ttf'), 132)
    for i, t in enumerate(CARD): put(d, 120, 372 + i * 240, t, f, (40, 42, 48), 2)
    return im
CARD = ('“USS ENTERPRISE (CVAN-65)', 'leading one column of', 'ships in the review.”')
def record():
    """an index card with the words the National Archives uses for the film of the fire room"""
    w, h = 2100, 1260; im = tex(w, h, (228, 220, 198), 62, 10, 8); d = ImageDraw.Draw(im); d.line([0, 250, w, 250], fill=(196, 92, 84), width=6); [d.line([0, y, w, y], fill=(148, 172, 186), width=3) for y in range(370, h, 120)]; put(d, 120, 96, 'U.S. NATIONAL ARCHIVES  ·  NAVY FILM, MARCH 1965', L.font(L.PRINT, 78), (58, 62, 66), 4); f = L.font(os.path.join(L.FT, 'Cap.ttf'), 132)
    for i, t in enumerate(('“Ship’s fire room, showing', 'RICHARD L. ANDERSON, BT3,', 'cutting in burners.”')): put(d, 120, 372 + i * 240, t, f, (40, 42, 48), 2)
    return im
def torn(w, h, seed, col=(214, 226, 202)): return L.scrap(w, h, seed, lines=max(1, h // 330), col=col, torn=(1, 1, 1, 1))
def you():
    im = torn(900, 450, 71).copy(); m = L.ink_mask('you', 300, 6); im.paste(L.BLUE, (int(450 - m.width / 2), int(225 - m.height * .55)), m); return im
def goal(): return torn(1560, 1040, 72)
def nine(): return torn(1200, 600, 73)
def iou():
    """what Tommy owes"""
    im = torn(1680, 720, 74, (228, 216, 186)).copy()
    for t, y, z in (('I owe you $5', 60, 250), ('Tommy', 350, 270)): m = L.ink_mask(t, z, 5); im.paste(L.BLUE, (int(150 if y < 200 else 760), y), m)
    return im
def stain():
    """a coffee ring that a cup has left"""
    n = 900; y, x = np.mgrid[0:n, 0:n].astype(np.float32); r = np.hypot(x - n / 2, y - n / 2); a = np.arctan2(y - n / 2, x - n / 2); q = 330 + 5 * np.sin(a * 3 + 1) + 3 * np.sin(a * 7); al = np.exp(-((r - q) / 9) ** 2) * (.62 + .30 * np.sin(a * 2 + .7) + .15 * np.sin(a * 5)) + .10 * np.exp(-np.clip(q - r, 0, 999) / 46) * (r < q); im = Image.new('RGB', (n, n), (74, 40, 18)); im.putalpha(Image.fromarray((al.clip(0, 1) * 200).astype(np.uint8))); return im
def mailphoto():
    """the Navy's photo NH 94639, 1943, as a print with a white edge (nothing in it is changed; only the line under it on the web page is cut off)"""
    im = Image.open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'media', 'mail_buoy_watch_1943.jpg')).convert('L').crop((3, 0, 587, 734)); k = 2.4; w, h = int(im.width * k), int(im.height * k); im = im.filter(ImageFilter.GaussianBlur(.35)).resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 60, 2)); a = np.asarray(im, np.float32)[..., None] / 255; a = np.array((22, 20, 18), np.float32) * (1 - a) + np.array((238, 233, 222), np.float32) * a
    b = 66; p = tex(w + 2 * b, h + 2 * b, (236, 232, 222), 81, 6, 5); p.paste(Image.fromarray(a.clip(0, 255).astype(np.uint8)), (b, b)); return p
def mailcard():
    """the words of the Navy's own caption, letter by letter"""
    w, h = 2100, 1580; im = tex(w, h, (228, 220, 198), 63, 10, 8); d = ImageDraw.Draw(im); d.line([0, 250, w, 250], fill=(196, 92, 84), width=6); [d.line([0, y, w, y], fill=(148, 172, 186), width=3) for y in range(370, h, 120)]; put(d, 110, 56, '“MAIL BUOY WATCH”, U.S. NAVY PHOTO NH 94639', L.font(L.PRINT, 74), (58, 62, 66), 4); put(d, 110, 152, 'BERING SEA, 10 MARCH 1943', L.font(L.PRINT, 74), (58, 62, 66), 4); f = L.font(os.path.join(L.FT, 'Cap.ttf'), 132)
    for i, t in enumerate(('“This photo represents', 'a learning experience', 'sometimes visited upon', '“green” recruits by older', 'and wiser crew members.”')): put(d, 110, 330 + i * 240, t, f, (40, 42, 48), 2)
    return im
ART = dict(mailphoto=mailphoto, mailcard=mailcard, check=check, napkin=napkin, sheet=sheet, news=news, ticket=ticket, card=card, stain=stain, record=record, you=you, slip=goal, slip2=nine, five=iou)
if __name__ == '__main__':
    o = Image.new('RGB', (1800, 1240), (70, 110, 96))
    for (n, w), (x, y) in zip((('check', 420), ('napkin', 420), ('sheet', 800), ('news', 700), ('ticket', 480), ('record', 460), ('stain', 200), ('you', 220), ('slip', 300), ('slip2', 240), ('five', 380)), ((20, 20), (460, 20), (920, 20), (460, 500), (1200, 500), (1200, 780), (1560, 1030), (30, 900), (270, 960), (30, 1050), (660, 980))): p = ART[n]().convert('RGBA'); p = p.resize((w, int(p.height * w / p.width)), Image.LANCZOS); o.paste(p, (x, y), p)
    o.save(sys.argv[1], quality=88)
