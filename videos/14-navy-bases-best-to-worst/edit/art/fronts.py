# Finished fronts of the postcards as plain pictures (Video 14): a still of the real film in the letters, once plain (NAME_front.jpg) and once with the number pressed on
# (NAME_seal.jpg), for cards that only lie on the table; the card with the archive photo of 1976; a written back for the shoebox; stills and photos for the camera.
# Usage: SETS14=... FILM_DIR=... python3 -B art/fronts.py PHOTO_DIR STORE_PICTURES_DIR
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np, cv2
from PIL import Image
import look14 as L, film14 as F, table14 as T
PH, ST = sys.argv[1], sys.argv[2]; OUT = os.path.join(L.SETS, 'cards'); s2 = lambda m: int(m.split(':')[0]) * 60 + float(m.split(':')[1])
def save(name, a, d=OUT): os.makedirs(d, exist_ok=True); Image.fromarray(a).save(os.path.join(d, name), quality=93); print(name, a.shape, flush=True)
STILLS = dict(HAWAII=('HU', '4:55.0', .35), ROTA=('RO', '0:17.0', .30), NAPLES=('VE', '3:30.0', .45), KEYWEST=('KW', '6:02.0', .30), NORFOLK=('NO', '1:10.0', .45), SUBIC=('SU', '7:32.0', .40), CHINALAKE=('CL', '0:20.0', .40), MIDWAY=('MB', '1:03.0', .40), ARGENTIA=None, ADAKFOTO=('AD', '5:20.0', .40), VIETNAM=('VN', '10:05.0', .40))
def gooney():
    """The sign of Gooneyville on Midway (reel 80066, 0:46.33 to 0:47.03): the mean of the steady pictures, aligned, with more contrast in the light tones."""
    import subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '46.33', '-t', '0.70', '-i', os.path.join(os.environ.get('FILM_DIR', '/tmp/film14'), '80066.mp4'), '-vf', 'crop=686:468:17:6,scale=1440:1080:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 1080, 1440, 3); gray = lambda f: cv2.cvtColor(f, cv2.COLOR_RGB2GRAY).astype(np.float32); ref = gray(v[len(v) // 2]); win = cv2.createHanningWindow((1440, 1080), cv2.CV_32F); acc, n = np.zeros((1080, 1440, 3), np.float32), 0
    for f in v:
        (dx, dy), r = cv2.phaseCorrelate(ref, gray(f), win)
        if r >= .3 and abs(dx) <= 90 and abs(dy) <= 90: acc += cv2.warpAffine(f, np.float32([[1, 0, -dx], [0, 1, -dy]]), (1440, 1080), borderMode=cv2.BORDER_REPLICATE); n += 1
    x = np.clip((acc / n - 12) / 184, 0, 1); y = np.clip(x ** 1.45 + 1.25 * (x - cv2.GaussianBlur(x, (0, 0), 26)), 0, 1); g = y.mean(-1, keepdims=True); y = (g + (y - g) * .8) * np.float32([1.03, 1.0, .93])
    o = cv2.GaussianBlur(cv2.resize(np.clip(y * 255, 0, 255).astype(np.uint8)[60:960, 40:1440], (2800, 1800), interpolation=cv2.INTER_CUBIC), (0, 0), 1.6)
    return np.clip(o + cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (1800, 2800)).astype(np.float32), (0, 0), 1.3)[..., None] * 9, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    for k, (name, q) in enumerate(STILLS.items(), 1):
        if len(sys.argv) > 3: break
        f = F.still(q[0], s2(q[1]), z=1.03, y=q[2]) if q else None; a = T.front(name).picture(f, 1); save(f'{name}_front.jpg', a)
        if name == 'VIETNAM': continue
        b = (T.front('DRYLAKE').picture(f, 1) if name == 'CHINALAKE' else a).copy()                                     # the lake is dry when the card lies in the pile
        if name == 'SUBIC':
            for (x, y, w), d in zip(((420, 760, 300), (1010, 300, 330), (1360, 830, 270)), (-5, 4, -3)): b = T.stamped(b, L.load('draw/patch.png'), x, y, 9, round(w * 1.06), d)
            b = T.stamped(b, L.load('draw/rts.png'), 860, 560, 9, 1120, -8)
        x, y = T.seal_at(name); save(f'{name}_seal.jpg', T.stamped(b, L.load(f'cards/seal{k}.png'), x, y, 9, 330, 9))
    # the archive photo from the beach of Adak (National Archives 166692186, 12 June 1976) as a postcard
    p = np.asarray(Image.open(os.path.join(PH, '022-DP-01223.jpg')).convert('RGB')); h, w = p.shape[:2]; hh = round(w * 1032 / 1672); p = cv2.resize(p[h - hh - 6:h - 6], (1672, 1032), interpolation=cv2.INTER_CUBIC); p = L.tint(p, (1.05, 1.03, 1.0)); c = np.full((1120, 1760, 3), (246, 239, 220), np.uint8); c[44:1076, 44:1716] = p; WD, GP, BASE = ('Wish', 'you', 'were', 'here'), 44, 286; Z = 240
    while sum(L.font('lobster', Z).getlength(q) for q in WD) + 3 * GP > 1470: Z -= 2
    x, pos = (1760 - sum(L.font('lobster', Z).getlength(q) for q in WD) - 3 * GP) / 2, {}
    def put(im, x, y): h, w = im.shape[:2]; r = c[y:y + h, x:x + w]; r[:] = L.mix(r.copy(), im[..., :3].copy(), im[..., 3].copy())
    for wd in WD:
        im, base = L.text(wd, 'lobster', Z, (255, 249, 232)); g, _ = L.text(wd, 'lobster', Z, (26, 52, 74)); X = int(x)
        for ax, ay in ((9, 9), (5, 5), (-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3)): put(g, X + ax, BASE - base + ay)
        put(im, X, BASE - base); pos[wd] = (X, X + im.shape[1]); x += L.font('lobster', Z).getlength(wd) + GP
    print('words', pos, 'size', Z); Image.fromarray(c).save(os.path.join(OUT, 'WISH_bg.png')); save('WISH_front.jpg', c)
    # a written card for the shoebox: the back of the Norfolk card with its three lines
    b = L.load('cards/NORFOLK_back.png')[..., :3].copy(); b = T.stamped(b, L.load('cards/stamp.png'), 1586, 214, 9, 250, 2); b = T.stamped(b, L.load('cards/postmark.png'), 1452, 226, 9, 560, -6); rows = [(100, 330, 112, 'Dear Mom,'), (112, 545, 103, "I'm back in America."), (124, 760, 103, "I'm not allowed"), (136, 975, 103, 'to walk on it.')]
    save('NORFOLKW_front.jpg', L.Pen('over-the-rainbow', (84, 40, 116), [(x, y, z, [(w, 0, .1) for w in q.split()]) for x, y, z, q in rows]).draw(b, 9))
    # a strip of cream tape for the front of the shoebox (226 x 40 mm), with a note in Mom's hand
    w, h = 2260, 400; r = np.random.default_rng(4); n = cv2.resize(r.normal(0, 1, (40, 226)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 3 + cv2.resize(r.normal(0, 1, (h // 2, 12)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR) * 4; b = np.clip(np.float32((232, 218, 178)) + n[..., None], 0, 255).astype(np.uint8)
    for txt, z, x0, y0 in (('NAVY. Do not throw out!', 330, 90, 300),):
        im, bs = L.text(txt, 'reenie-beanie', z, (38, 36, 44)); k = 1.9; im = cv2.resize(im, None, fx=min(k, (w - 180) / im.shape[1]), fy=min(k, (w - 180) / im.shape[1]), interpolation=cv2.INTER_CUBIC); a = cv2.dilate(np.ascontiguousarray(im[..., 3]), np.ones((7, 7), np.uint8)); y = (h - a.shape[0]) // 2; c0 = max(0, -y); a = a[c0:c0 + h]; y = max(0, y); R = b[y:y + a.shape[0], x0:x0 + a.shape[1]]; R[:] = L.mix(R.copy(), np.full_like(R, (40, 38, 48)), np.ascontiguousarray(a))
    Image.fromarray(b).save(os.path.join(OUT, 'tape_note.png')); print('tape_note', b.shape)
    D = os.path.join(L.SETS, 'photo'); save('sign.jpg', F.still('AR', s2('4:43.6'), z=1.04, y=.45), D); save('gooney.jpg', gooney(), D)
    for n, f in (('base.jpg', 'DN-ST-83-11426.jpeg'), ('above.jpg', 'DN-ST-88-03610.jpeg')): save(n, np.asarray(Image.open(os.path.join(PH, f)).convert('RGB')), D)
    for n, f in (('book_page.jpg', '2_inside.jpg'), ('book_cover.jpg', '1_cover.jpg')): save(n, np.asarray(Image.open(os.path.join(ST, f)).convert('RGB')), os.path.join(L.SETS, 'photo'))
