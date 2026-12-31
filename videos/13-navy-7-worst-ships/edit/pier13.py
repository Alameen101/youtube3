# The pier of Video 13, put together from the light pictures of set/pier.py: how bright each lamp burns, the words on the canvas banner and on the berth
# sign, fog that drifts, the signal lamp that blinks real Morse code, the neon sign of the floating hotel, the river at night.
# Everything is added up as light (linear), then developed like film.
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import look13 as L
SETD = os.environ.get('SET_DIR', os.path.join(L.HERE, 'set')); STILL, WALK = os.path.join(SETD, 'still'), os.path.join(SETD, 'walk'); W, H = 1920, 1080
MORSE = dict(A='.-', B='-...', E='.', G='--.', L='.-..', M='--', O='---', P='.--.', R='.-.', S='...', T='-')
FOGC = np.float32((.0165, .0225, .0290)); _c = {}
def cams(): _c.setdefault('cams', json.load(open(os.path.join(STILL, 'cams.json')))); return _c['cams']
def walkcams(): _c.setdefault('wc', json.load(open(os.path.join(WALK, 'cams.json')))); return _c['wc']
def load(name, g):
    k = (name, g)
    if k not in _c:
        p = os.path.join(STILL, f'{name}_{g}.npy'); a = np.load(p).astype(np.float32) if os.path.exists(p) else None
        if a is not None and g == 'depth': a = a[..., 0]
        while sum(isinstance(q, tuple) and len(q) == 2 for q in _c) > 14: _c.pop(next(q for q in _c if isinstance(q, tuple) and len(q) == 2))
        _c[k] = a
    return _c[k]
def lin(rgb): return (np.asarray(rgb, np.float32) / 255) ** 2.2
def small(a, k):
    h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, -1).mean((1, 3))
def big(a, w=W, h=H, mode=Image.BILINEAR): return np.dstack([np.asarray(Image.fromarray(a[..., i].astype(np.float32)).resize((w, h), mode)) for i in range(a.shape[2])]) if a.ndim == 3 else np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), mode))
def blur(a, r):
    """soft light around bright things, for small pictures"""
    k = np.exp(-(np.arange(-3 * r, 3 * r + 1) / r) ** 2 / 2); k /= k.sum(); f = lambda x, ax: np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), ax, x); return f(f(a, 0), 1)
def bloom(a): s = small(np.minimum(a, 9.0), 8); x = blur(np.clip(s - .10, 0, None), 2) * .10 + blur(np.clip(s - .10, 0, None), 9) * .16; return big(x.astype(np.float32))
_LUTN = 4096; _xs = np.linspace(0, 1, _LUTN) ** 2 * 16; _dev = (255 * np.clip(_xs * (2.51 * _xs + .03) / (_xs * (2.43 * _xs + .59) + .14), 0, 1) ** (1 / 2.2)).astype(np.float32)
def develop(a): i = np.sqrt(np.clip(a, 0, 15.9) / 16) * (_LUTN - 1); return Image.fromarray(_dev[i.astype(np.int32)].astype(np.uint8))

# ---------- what is painted on the canvas ----------
BW, BH = 2800, 336; NAVY, WHITE, GOLDC = (17, 34, 74), (238, 236, 226), (226, 178, 74); _art = {}
def fit_font(txt, wmax, size):
    while size > 20 and L.font(L.SIGN, size).getlength(txt) + .06 * size * len(txt) > wmax: size -= 4
    return size
def put(d, x, y, txt, size, fill, sp=.06):
    f = L.font(L.SIGN, size)
    for c in txt: d.text((x, y), c, font=f, fill=fill, anchor='lm'); x += f.getlength(c) + size * sp
    return x
def rough(txt, wmax, size=236, seed=5):
    """words brushed on by the crew: uneven letters, a brush that runs dry, a few drops"""
    s = fit_font(txt, wmax * .94, size); r = np.random.default_rng(seed); m = Image.new('L', (BW, BH + 60), 0); d = ImageDraw.Draw(m); f = L.font(L.SIGN, s); x = (BW - f.getlength(txt) - .05 * s * len(txt)) / 2; drops = []
    for c in txt:
        q = Image.new('L', (int(s * 1.5), BH + 60), 0); ImageDraw.Draw(q).text((s * .3, (BH + 60) / 2), c, font=f, fill=255, anchor='lm', stroke_width=int(s * .018)); q = q.rotate(r.uniform(-4.5, 4.5), Image.BICUBIC); m.paste(255, (int(x - s * .3), int(r.uniform(-11, 11))), q)
        if r.random() < .34 and c not in ' ,': drops.append((x + f.getlength(c) * r.uniform(.25, .8), (BH + 60) / 2 + s * .30, r.uniform(26, 92)))
        x += f.getlength(c) + s * .05
    for a, b, l in drops: d.line([(a, b), (a, b + l)], fill=235, width=7); d.ellipse([a - 6, b + l - 7, a + 6, b + l + 7], fill=235)
    a = np.asarray(m, np.float32)[30:BH + 30]; dx = L.noise(BW, BH, 60, 20, seed) * 10 - 5; a = a[np.arange(BH)[:, None], np.clip(np.arange(BW)[None] + dx.astype(int), 0, BW - 1)]; dry = L.noise(BW, BH, 160, 5, seed + 1) * .6 + L.noise(BW, BH, 30, 3, seed + 2) * .4; return np.clip(a / 255 * np.clip(1.5 - 1.5 * np.clip(dry - .50, 0, 1) * 1.7, .30, 1), 0, 1)
def banner_art(n, letters, word, over=None):
    """how much light each spot of the banner gives back (linear, 0..1). n: number of letters, letters: those that have come so far, word: the kind of ship"""
    k = (n, letters, word, over)
    if k in _art: return _art[k]
    im = Image.new('RGB', (BW, BH), NAVY); d = ImageDraw.Draw(im); d.rectangle([20, 20, BW - 21, BH - 21], outline=WHITE, width=9); d.rectangle([40, 40, BW - 41, BH - 41], outline=GOLDC, width=4); lit = Image.new('L', (BW, BH), 0); q = ImageDraw.Draw(lit)
    for x in (72, BW - 72):
        for y in (72, BH - 72): d.regular_polygon((x, y, 14), 5, fill=GOLDC)
    s, x0 = 250, 170; pitch = 232; f = L.font(L.SIGN, s)
    for i, c in enumerate(letters):
        x = x0 + pitch * (i + .5); d.text((x, BH / 2 + 14), c, font=f, fill=WHITE, anchor='mm')
        if i < n - 1: d.ellipse([x + pitch * .5 - 10, BH / 2 + 66, x + pitch * .5 + 10, BH / 2 + 86], fill=GOLDC)
    if word:
        x1 = x0 + pitch * n + 60; d.line([(x1, 84), (x1, BH - 84)], fill=GOLDC, width=6); x1 += 62; ls = word.split('\n'); wm = BW - x1 - 130; s = min(fit_font(w, wm, 236 if len(ls) == 1 else 112) for w in ls)
        for i, w in enumerate(ls): put(d, x1, BH / 2 + 8 + (i - (len(ls) - 1) / 2) * s * 1.16, w, s, WHITE)
    a = lin(im); wear = np.clip(1.04 - .22 * L.noise(BW, BH, 240, 90, 7) - .10 * L.noise(BW, BH, 24, 24, 8), 0, 1)[..., None]; a = a * wear + .004
    if over:
        txt, col = over; m = rough(txt, BW)[..., None]; a = a * .55; a[84:BH - 84, 104:BW - 104] *= .32; a = a * (1 - m) + lin(col) * m * 1.1      # the old words stay just visible under the brush
    _art[k] = a.astype(np.float32); return _art[k]
def wipe(a, b, u, soft=240):
    """b comes over a from the left"""
    if u >= 1: return b
    x = np.arange(BW, dtype=np.float32); m = np.clip((u * (BW + soft) - x) / soft, 0, 1)[None, :, None]; return a * (1 - m) + b * m * (1 + 1.2 * m * (1 - m))
def sign_art(num, S=640):
    k = ('sign', num)
    if k not in _art:
        im = Image.new('RGB', (S, S), (236, 236, 230)); d = ImageDraw.Draw(im); b = (18, 40, 96); d.rounded_rectangle([16, 16, S - 17, S - 17], 34, outline=b, width=14); d.rectangle([30, 34, S - 31, 176], fill=b); f = L.font(L.SIGN, 116); d.text((S / 2, 112), 'BERTH', font=f, fill=(240, 240, 236), anchor='mm'); d.text((S / 2, 412), str(num), font=L.font(L.SIGN, 450), fill=b, anchor='mm')
        for x in (52, S - 52):
            for y in (S - 52,): d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(120, 116, 108))
        n = L.noise(S, S, 90, 90, num) * .5 + L.noise(S, S, 20, 20, num + 9) * .5; rim = np.minimum.reduce([np.arange(S)[None] * np.ones((S, 1)), np.arange(S)[::-1][None] * np.ones((S, 1)), np.arange(S)[:, None] * np.ones((1, S)), np.arange(S)[::-1][:, None] * np.ones((1, S))]); r = np.clip((n - .56 - .30 * np.clip(rim / 60, 0, 1)) / .03, 0, 1)[..., None]; a = lin(im); a = a * (1 - r) + lin((84, 46, 28)) * r; _art[k] = a.astype(np.float32)
    return _art[k]
def neon_art(on, S=(300, 1370)):
    k = ('neon', on)
    if k not in _art:
        m = Image.new('L', S, 0); d = ImageDraw.Draw(m); f = L.font(L.SIGN, 236)
        for i, c in enumerate('HOTEL'): d.text((S[0] / 2, 160 + 262 * i), c, font=f, fill=255, anchor='mm')
        core = np.asarray(m.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255; tube = np.asarray(ImageDraw.Draw(m) and m.filter(ImageFilter.MinFilter(9)), np.float32) / 255; a = np.float32((3.6, .55, .22)) * core[..., None] + np.float32((3.2, 1.6, 1.0)) * tube[..., None] * .7; _art[k] = a.astype(np.float32) if on else (np.float32((.05, .035, .03)) * core[..., None])
    return _art[k]
def quad(P, pts): a = np.array([P @ np.array([*p, 1.0]) for p in pts]); return [(float(x / w * W), float(y / w * H)) for x, y, w in a]
def warp(art, q, w=W, h=H):
    """the flat art seen by the camera: (picture box, art inside the box, how much of each dot is covered)"""
    x0, y0 = max(0, int(min(p[0] for p in q)) - 2), max(0, int(min(p[1] for p in q)) - 2); x1, y1 = min(w, int(max(p[0] for p in q)) + 3), min(h, int(max(p[1] for p in q)) + 3); ah, aw = art.shape[:2]
    if x1 - x0 < 4 or y1 - y0 < 4: return None
    s = max(1, int(aw / max(1, abs(q[1][0] - q[0][0])) / 1.6)); art = small(art, s) if s > 1 else art; ah, aw = art.shape[:2]; A = []
    for (u, v), (x, y) in zip(((0, 0), (aw, 0), (aw, ah), (0, ah)), q): x -= x0; y -= y0; A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
    c = np.linalg.solve(np.float64(A), np.float64([z for p in ((0, 0), (aw, 0), (aw, ah), (0, ah)) for z in p])); sz = (x1 - x0, y1 - y0); f = lambda ch: np.asarray(Image.fromarray(ch).transform(sz, Image.PERSPECTIVE, tuple(c), Image.BILINEAR)); return (x0, y0, x1, y1), np.dstack([f(np.ascontiguousarray(art[..., i])) for i in range(art.shape[2])]), f(np.ones((ah, aw), np.float32))
def times(img, w, div=.80, add=None):
    if w is None: return
    (x0, y0, x1, y1), a, m = w; m = m[..., None]; img[y0:y1, x0:x1] *= (1 - m) + a / div * 1.0 if add is None else 1
    if add is not None: img[y0:y1, x0:x1] += a * add
def morse(letters, unit=.11):
    """[(from, to)] in seconds from the start: dot 1, dash 3, gap 1, between letters 3"""
    t, out = 0.0, []
    for c in letters:
        for s in MORSE[c]: d = unit * (1 if s == '.' else 3); out.append((round(t, 3), round(t + d, 3))); t += d + unit
        t += 2 * unit
    return out
def burning(t, spans, rise=.03, fall=.07):
    """0..1: the lamp behind its shutter"""
    v = 0.0
    for a, b in spans:
        if a - .01 <= t < b + 6 * fall: v = max(v, L.clamp((t - a) / rise) if t < b else math.exp(-(t - b) / fall))
    return v
def clicked(t, on):
    """an old lamp: it flashes, goes dark for a moment, then stays on"""
    if on is None or t < on: return 0.0
    u = t - on; return .75 if u < .05 else .12 if u < .11 else 1 - .22 * math.exp(-(u - .11) / .16)

# ---------- fog ----------
def drift(t, seed=3):
    """fog clouds as seen by the camera, 0..1 (quarter size)"""
    k = ('fogn', seed)
    if k not in _art:          # the end of the cloud runs into its beginning, so no seam shows when it comes around again
        n = L.noise(1240, 270, 210, 60, seed) * .6 + L.noise(1240, 270, 80, 30, seed + 1) * .4; w = np.linspace(0, 1, 280, dtype=np.float32); w = w * w * (3 - 2 * w); n[:, :280] = n[:, :280] * w + n[:, 960:1240] * (1 - w); _art[k] = np.concatenate([n[:, :960]] * 2, 1)
    n = _art[k]; o1, o2 = (t * 9) % 960, (t * 15 + 300) % 960; g = lambda o, dy: np.asarray(Image.fromarray(n).transform((480, 270), Image.AFFINE, (1, 0, o, 0, 1, dy), Image.BILINEAR)); return .5 * g(o1, 0) + .5 * g(o2, 0)[::-1]
def fogged(img, name, t, thick, glow=0.0, col=FOGC):
    """thick: how much of a cloud lies between us and a thing 25 m away (0..1.5)"""
    if thick <= .01: return img
    dp = small(np.minimum(load(name, 'depth'), 90)[..., None], 4)[..., 0]; n = drift(t); f = 1 - np.exp(-thick * (.30 + 1.5 * n) * np.clip((dp - 5) / 22, 0, 2.2)); f = big(f)[..., None]; warm = (.35 + .9 * big(n))[..., None] * glow; return img * (1 - f) + (col * 1.35 + np.float32((.050, .036, .022)) * warm) * f

# ---------- the pictures ----------
BASE = dict(amb=2.3, pier=3.9, brow=2.6, sig=.15, red=0.0, neon=0.0)
def light(name, w):
    out = None
    for g, k in w.items():
        a = load(name, g) if k > .002 else None
        if a is None: continue
        out = a * k if out is None else out + a * k
    return out
def frame(t, t0, z=1.0, zv=.0035, x=.5, y=.5, still=False):
    """the part of the picture that is seen: small movements of somebody who stands there, and a slow way in"""
    k = 1 / (z * (1.012 + zv * max(0, t - t0))); k = min(k, .995); sx, sy = (0, 0) if still else (.0016 * math.sin(1.1 * t) + .0008 * math.sin(2.7 * t), .0016 * math.sin(.83 * t + 1) + .0006 * math.sin(2.1 * t)); bw, bh = W * k, H * k; x0 = L.clamp((W - bw) * x + sx * W, 0, W - bw); y0 = L.clamp((H - bh) * y + sy * H, 0, H - bh); return x0, y0, x0 + bw, y0 + bh
def push(img, *a, **k): return img.resize((W, H), Image.BICUBIC, box=frame(*a, **k))
def berth(name, t, s):
    """one berth. s: num, n (letters), stop (time the camera stands), lamp (time the light above the banner comes on), let=[(time, letter)], word=(time, text), over=[(time, (text, colour))],
    sig=[(from, to)], red/neon/fog/dawn/dark = [(time, value)] tracks, gone=(from, to): the ship goes in the fog, zoom/x/y tracks"""
    C = cams()[name]; tr = lambda k, d: L.track(s[k], t)[0] if s.get(k) else d; lamp = clicked(t, s.get('lamp')); sg = burning(t, s.get('sig', ())); dawn = tr('dawn', 0.0); w = dict(BASE); w['brow'] = BASE['brow'] * lamp; w['sig'] = 0.0 if name == 'b1' else BASE['sig'] * sg; w['red'] = tr('red', 0.0) * (.62 + .38 * math.sin(2 * math.pi * .85 * t)); ne = tr('neon', 0.0); w['neon'] = ne * (1 if ne < .95 else .94 + .06 * math.sin(41 * t) * math.sin(13 * t)); dk = tr('dark', 1.0); w = {k: v * dk for k, v in w.items()}; w['amb'] += 7.5 * dawn; w['pier'] *= 1 - .55 * dawn
    img = light(name, w)
    if s.get('gone'):
        a, b = s['gone']; k = L.ease((t - a) / (b - a))
        if k > 0: img = img * (1 - k) + light('b1', w) * k
    num, n = s['num'], s.get('n', 0); let = ''.join(c for a, c in s.get('let', ()) if t >= a); wd, art = s.get('word'), None; ov = s.get('over', ()); art = banner_art(n, let, None)
    if wd and t >= wd[0]: art = wipe(art, banner_art(n, let, wd[1]), (t - wd[0]) / .30)
    for a, o in ov:
        if t >= a: art = wipe(art, banner_art(n, let, wd[1] if wd else None, o), (t - a) / 1.5, 60)
    P = np.array(C['P']); Q = quad(P, C['banner']); wb = warp(art, Q); times(img, wb); ws = warp(sign_art(num), quad(P, C['sign'])); times(img, ws)
    for i, (a, c) in enumerate(s.get('let', ())):          # a letter flares up when the lamp hits it
        if 0 <= t - a < 1.2 and wb: k = .55 * math.exp(-(t - a) / .28); q = np.zeros((BH, BW), np.float32); x = 170 + 232 * (i + .5); (x0, y0, x1, y1), aa, m = wb; u = (Q[1][0] - Q[0][0]) / BW; c0 = Q[0][0] + x * u; c1 = (Q[0][1] + Q[3][1]) / 2 + (x / BW) * ((Q[1][1] + Q[2][1]) - (Q[0][1] + Q[3][1])) / 2; yy, xx = np.mgrid[y0:y1, x0:x1]; r = np.exp(-(((xx - c0) / (95 * u * 1.6)) ** 2 + ((yy - c1) / (120 * u * 1.6)) ** 2)); img[y0:y1, x0:x1] += (aa * r[..., None] * k * 2.2).astype(np.float32)
    if C.get('neon') and ne > .01: times(img, warp(neon_art(True), quad(P, C['neon'])), add=w['neon'] * .9)
    elif C.get('neon'): times(img, warp(neon_art(False), quad(P, C['neon'])), add=.6)
    img = fogged(img, name, t, tr('fog', .15), .7, FOGC * (1 + 9 * dawn))
    if sg > .01 and (name != 'b1' or s.get('far')):
        (x, y), = quad(P, [C['sig']]); far = name == 'b1'; x, y = (x + 250, y + 120) if far else (x, y); yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); d = np.sqrt((xx * 8 + 4 - x) ** 2 + (yy * 8 + 4 - y) ** 2); g = 5.5 * np.exp(-(d / 11) ** 2) + .55 * np.exp(-d / 42) + .10 * np.exp(-d / 210) if not far else .42 * np.exp(-(d / 26) ** 2) + .13 * np.exp(-d / 95) + .02 * np.exp(-d / 260); img = img + big(g.astype(np.float32))[..., None] * np.float32((.80, .92, 1.0)) * sg
    if dawn > 0: img = img * (1 - dawn * (1 - np.float32((1.10, .98, .90))))
    img = img + bloom(img); return push(develop(img), t, s.get('stop', 0), tr('zoom', 1.0), s.get('zv', .0025), tr('x', .30), tr('y', .35))
def walk(name, t, s):
    """the way along the pier to the brow; the last picture is reached at s['stop']"""
    K = walkcams()[name]; n = len(K['walk']); i = int(round(n - 1 - (s['stop'] - t) * 24)); i = min(n - 1, max(0, i)); a = np.load(os.path.join(WALK, name, f'{i:03d}.npy')).astype(np.float32); h, w = a.shape[:2]; img = big(a, mode=Image.BICUBIC); img = np.clip(img, 0, None); dk = L.track(s['dark'], t)[0] if s.get('dark') else 1.0; img *= 3.9 * dk; P = np.array(K['walk'][i]); wb = warp(banner_art(s.get('n', 0), '', None), quad(P, K['banner'])) if ahead(P, K['banner']) else None; times(img, wb); times(img, warp(sign_art(s['num']), quad(P, K['sign'])) if ahead(P, K['sign']) else None)
    if K.get('neon') and ahead(P, K['neon']): times(img, warp(neon_art(False), quad(P, K['neon'])), add=.6)
    k = L.clamp((i - (n - 6)) / 5); img = img + bloom(img); im = develop(img); e = L.ease(L.clamp((i - (n - 28)) / 20)); tr = lambda q, d: L.track(s[q], t)[0] if s.get(q) else d
    if e > 0: im = im.resize((W, H), Image.BICUBIC, box=tuple(u * e + v * (1 - e) for u, v in zip(frame(t, s['stop'], tr('zoom', 1.0), s.get('zv', .0025), tr('x', .30), tr('y', .35)), (0, 0, W, H))))      # the part that the standing picture shows
    if k > 0: im = Image.blend(im, berth(name, t, s), L.ease(k))
    return im
def ahead(P, pts): return all((P @ np.array([*p, 1.0]))[2] * np.sign((P @ np.array([-2.0, 0, 1.5, 1.0]))[2]) > .3 for p in pts)
def approach(name, t, s): return walk(name, t, s) if t < s['stop'] else berth(name, t, s)
WIDE = (2.8, 4.4, 1.35)         # night light, the seven lamps, light in the fog
def wide(t, s):
    """the whole pier: the lamp of berth k comes on at s['on'][k - 1]"""
    img = load('wide', 'amb') * WIDE[0]
    for k, a in enumerate(s['on'], 1):
        v = clicked(t, a)
        if v > 0: img = img + load('wide', f'l{k}') * WIDE[1] * v
    img = fogged(img, 'wide', t, s.get('fog', .22), .5, FOGC * WIDE[2]); img = img + bloom(img); return push(develop(img), t, s['t0'], s.get('z', 1.0), s.get('zv', .010), s.get('x', .5), s.get('y', .55))
def moved(im, dx, dy):
    """the whole picture a few pixels to the side; the edge is repeated, nothing comes in from the other side"""
    a = np.asarray(im); return Image.fromarray(a[np.clip(np.arange(H) - dy, 0, H - 1)][:, np.clip(np.arange(W) - dx, 0, W - 1)])
KNOCK = (2.3, 3.4)
def knock(t, s):
    """close to the wooden hull; each knock shakes the picture a little"""
    img = load('knock', 'amb') * KNOCK[0] + load('knock', 'pier') * KNOCK[1]; img = img + bloom(img); e = sum(math.exp(-(t - a) / .055) * math.cos(2 * math.pi * 17 * (t - a)) for a in s['at'] if 0 <= t - a < .5); im = push(develop(img), t, s['t0'], 1.10, .012, .30, .40); dx = int(round(7 * e)); return im if not dx else moved(im, dx, dx // 2)
RIVER = (2.3, 3.3)          # night light, the windows
def river(t, s):
    """the hotel in the river at night; at s['at'] something goes off under the water. boat: (from, to) a small lamp that goes around the ship"""
    on = 1.0          # 'off': [(time, part of the lamps that still burns)], somebody puts the light out
    for q, v in s.get('off', ()):
        if t >= q: on = v
    k = ('river', on)
    if k not in _c: _c[k] = load('river', 'amb') * RIVER[0] + load('river', 'pier') * RIVER[1] * on
    img = _c[k].copy(); y0 = int(H * s.get('water', .655)); yy = np.arange(y0, H, dtype=np.float32); d = (yy - y0) / (H - y0); a = 1.5 + 6 * d; hit = 0.0
    for q in s['at']:
        u = t - q
        if 0 <= u < 3: hit = max(hit, math.exp(-u / .75)); a = a + 30 * math.exp(-u / .55) * np.exp(-((d - .75 + .75 * min(1, u * 1.4)) / .30) ** 2) * (.3 + d)
    dx = a * np.sin(yy * (.38 - .22 * d) + t * 3.1) + .6 * a * np.sin(yy * .11 - t * 2.2 + 1); x = np.arange(W, dtype=np.float32)[None] + dx[:, None]; x0 = np.clip(np.floor(x), 0, W - 2).astype(np.int32); f = (x - x0).clip(0, 1)[..., None]; r = np.arange(y0, H)[:, None]; img[y0:] = img[r, x0] * (1 - f) + img[r, x0 + 1] * f
    if s.get('boat'):
        a, b = s['boat']; u = (t - a) / (b - a); bx = W * L.lerp(1.04, .52, u); by = y0 + 26 + 4 * math.sin(2.1 * t); q = np.zeros((H // 8, W // 8), np.float32); yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32); d = np.sqrt((xx * 8 + 4 - bx) ** 2 + (yy * 8 + 4 - by) ** 2); g = 3.2 * np.exp(-(d / 9) ** 2) + .25 * np.exp(-d / 34) + .06 * np.exp(-d / 150) + .5 * np.exp(-(((xx * 8 - bx) / 10) ** 2 + ((yy * 8 - by - 92) / 60) ** 2)) * (.6 + .4 * math.sin(9 * t)); img = img + big(g)[..., None] * np.float32((1.0, .90, .66))
    img = fogged(img, 'river', t, s.get('fog', .10), .3); img = img + bloom(img); im = push(develop(img), t, s['t0'], s.get('z', 1.03), .004, s.get('x', .5), s.get('y', .55)); e = hit * math.sin(2 * math.pi * 11 * t); dy = int(round(5 * e)); return im if not dy else moved(im, 0, dy)
GONE = (2.2, 3.6, .9, 1.35)          # night light, lamps of the pier, lamp above the brow, light in the fog
def gone(t, s):
    """the brow that leads to nothing, seen from its foot"""
    dawn = L.track(s['dawn'], t)[0] if s.get('dawn') else 0.0; img = load('gone', 'amb') * (GONE[0] + 6.5 * dawn) + load('gone', 'pier') * (GONE[1] - 1.8 * dawn) + load('gone', 'brow') * GONE[2]; img = fogged(img, 'gone', t, L.track(s['fog'], t)[0] if s.get('fog') else .5, .9, FOGC * (GONE[3] + 9 * dawn)); img = img + bloom(img); return push(develop(img), t, s['t0'], s.get('z', 1.0), s.get('zv', .008), .45, .5)
