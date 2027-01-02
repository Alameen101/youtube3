# The help for everybody who watches on a TV: most of our viewers do, and there the Subscribe button only shows after up or down is pressed on the remote.
# Our own drawing, printed on a stamp: the ring of a remote, its upper arrow in red, and two words. No brand, no real remote.
import numpy as np, cv2
from PIL import Image, ImageDraw
import look14 as L
from look14 import clamp, ease, ease_out
Q = 3; NAVY, RED, CREAM, SKY = (24, 50, 64), (190, 40, 34), (247, 240, 222), (190, 214, 208); _p = {}
def words(d, x, y, parts, size, sp=2.0):
    """one line, middle at x, base line at y; '^' is the arrow"""
    F = L.font('josefin-sans', round(size * Q)); sp *= Q; tri = size * .74 * Q; cap = size * .70 * Q; gap = size * .34 * Q
    wd = lambda s: tri if s == '^' else sum(F.getlength(c) + sp for c in s) - sp
    full = sum(wd(s) for s, _ in parts) + gap * (len(parts) - 1); px = x * Q - full / 2
    for s, col in parts:
        if s == '^': b = y * Q + size * .01 * Q; d.polygon([(px, b), (px + tri, b), (px + tri / 2, b - cap * 1.06)], fill=col); px += tri
        else:
            for c in s: d.text((px, y * Q), c, font=F, fill=col, anchor='ls'); px += F.getlength(c) + sp
            px -= sp
        px += gap
    return full / Q
def ring(d, cx, cy, r):
    """the round button of a remote with its four arrows; the upper one waits for the red one"""
    e = lambda q, c: d.ellipse([(cx - q) * Q, (cy - q) * Q, (cx + q) * Q, (cy + q) * Q], fill=c)
    e(r * 1.06, (12, 26, 34)); e(r, (66, 92, 106)); e(r * .965, (50, 74, 88)); e(r * .43, (22, 40, 50)); e(r * .39, (84, 110, 122))
    F = L.font('josefin-sans', round(r * .30 * Q)); d.text((cx * Q, (cy + r * .105) * Q), 'OK', font=F, fill=(236, 240, 236), anchor='ms')
    for a in (1, 2, 3): arrow(d, cx, cy, r, a, (150, 170, 178), .16)
def arrow(d, cx, cy, r, turn, col, s, out=.70):
    c, n = [(0, -1), (1, 0), (0, 1), (-1, 0)][turn]; x, y = cx + c * r * out, cy + n * r * out; u, v = -n, c; h = r * s
    d.polygon([((x + c * h * .95) * Q, (y + n * h * .95) * Q), ((x - c * h * .75 + u * h * 1.15) * Q, (y - n * h * .75 + v * h * 1.15) * Q), ((x - c * h * .75 - u * h * 1.15) * Q, (y - n * h * .75 - v * h * 1.15) * Q)], fill=col)
def down(im): return cv2.resize(np.asarray(im), (im.size[0] // Q, im.size[1] // Q), interpolation=cv2.INTER_AREA)
def paper(w, h):
    """a stamp: cream paper with round bites on all four sides"""
    r, st = 7.0, 19.0; m = Image.new('L', (w * Q, h * Q), 255); D = ImageDraw.Draw(m); nx, ny = round(w / st), round(h / st)
    for i in range(nx + 1): [D.ellipse([(i * w / nx - r) * Q, (y - r) * Q, (i * w / nx + r) * Q, (y + r) * Q], fill=0) for y in (0, h)]
    for i in range(ny + 1): [D.ellipse([(x - r) * Q, (i * h / ny - r) * Q, (x + r) * Q, (i * h / ny + r) * Q], fill=0) for x in (0, w)]
    return Image.new('RGB', (w * Q, h * Q), CREAM), m
FORM = {'tall': dict(size=(452, 742), pic=(34, 112, 418, 482), ring=(226, 312, 138), head=(226, 84, 62), press=(226, 556, 48), pill=(226, 642, 372, 92, 54)),
        'wide': dict(size=(604, 320), pic=(24, 24, 258, 296), ring=(141, 170, 93), head=(430, 84, 50), press=(430, 158, 39), pill=(430, 233, 296, 80, 45))}
def parts(form):
    """paper with print; the red arrow (still and pressed), the short lines around it, the red button"""
    if form in _p: return _p[form]
    f = FORM[form]; w, h = f['size']; c, m = paper(w, h); d = ImageDraw.Draw(c); a, b, x1, y1 = f['pic']; cx, cy, r = f['ring']
    sky = Image.new('RGB', c.size, SKY); s = ImageDraw.Draw(sky); bw = r * 1.20; top = cy - r * 1.28
    s.rounded_rectangle([(cx - bw + 7) * Q, (top + 9) * Q, (cx + bw + 7) * Q, (h + 200) * Q], radius=r * .62 * Q, fill=(150, 178, 174)); s.rounded_rectangle([(cx - bw) * Q, top * Q, (cx + bw) * Q, (h + 200) * Q], radius=r * .62 * Q, fill=(44, 64, 76)); s.rounded_rectangle([(cx - bw + 5) * Q, (top + 5) * Q, (cx + bw - 5) * Q, (h + 200) * Q], radius=r * .58 * Q, fill=(30, 48, 58)); ring(s, cx, cy, r)
    c.paste(sky.crop((a * Q, b * Q, x1 * Q, y1 * Q)), (a * Q, b * Q)); d.rectangle([a * Q, b * Q, x1 * Q, y1 * Q], outline=NAVY, width=3 * Q)
    hx, hy, hs = f['head']; words(d, hx, hy, [('ON A TV?', RED)], hs, 3); px, py, ps = f['press']; words(d, px, py, [('PRESS', NAVY), ('^', RED), ('THEN', NAVY)], ps)
    base = np.asarray(c).astype(np.float32); g = cv2.resize(np.random.default_rng(4).normal(0, 1, (h * Q // 4, w * Q // 4)).astype(np.float32), (w * Q, h * Q), interpolation=cv2.INTER_CUBIC) * 2.4; c = Image.fromarray(np.clip(base + g[..., None], 0, 255).astype(np.uint8)); base = np.dstack([down(c), down(m)])
    def layer(fn): i = Image.new('RGBA', (w * Q, h * Q), (0, 0, 0, 0)); fn(ImageDraw.Draw(i)); return np.ascontiguousarray(down(i))
    hot = lambda col, o, k: lambda q: (q.pieslice([(cx - r * .965) * Q, (cy - r * .965) * Q, (cx + r * .965) * Q, (cy + r * .965) * Q], 226, 314, fill=col), q.ellipse([(cx - r * .43) * Q, (cy - r * .43) * Q, (cx + r * .43) * Q, (cy + r * .43) * Q], fill=(22, 40, 50)), q.ellipse([(cx - r * .39) * Q, (cy - r * .39) * Q, (cx + r * .39) * Q, (cy + r * .39) * Q], fill=(84, 110, 122)), q.text((cx * Q, (cy + r * .105) * Q), 'OK', font=L.font('josefin-sans', round(r * .30 * Q)), fill=(236, 240, 236), anchor='ms'), arrow(q, cx, cy, r, 0, (255, 250, 238), k, o))
    def rays(q):
        for deg in (-52, -26, 0, 26, 52): an = np.radians(deg); q.line([((cx + np.sin(an) * r * z) * Q, (cy - np.cos(an) * r * z) * Q) for z in (1.10, 1.24)], fill=(255, 214, 90), width=round(r * .055 * Q))
    bx, by, bw, bh, bs = f['pill']
    def pill(q): q.rounded_rectangle([(bx - bw / 2) * Q, (by - bh / 2) * Q, (bx + bw / 2) * Q, (by + bh / 2) * Q], radius=bh / 2 * Q, fill=RED); words(q, bx, by + bs * .335, [('SUBSCRIBE', (255, 250, 238))], bs, 2.4)
    _p[form] = dict(base=base, still=layer(hot(RED, .70, .20)), hit=layer(hot((232, 60, 44), .66, .24)), rays=layer(rays), pill=layer(pill), at=(bx, by)); return _p[form]
def over_(a, b, op=1.0):
    """b on a (both with alpha; the paper below is solid there)"""
    if op <= .004: return a
    k = b[..., 3:].astype(np.float32) / 255 * op; a[..., :3] = (a[..., :3] * (1 - k) + b[..., :3] * k + .5).astype(np.uint8); return a
def hint(img, t, t0, t1, form='tall', x=1656, y=560, deg=2.0, press=(), out=True):
    """comes down like a stamp; at the times in press the arrow is pushed, and right after it the red button answers"""
    u = (t - t0) / .14
    if u <= 0: return img
    p = parts(form); i = p['base'].copy(); hit = max([0.0] + [ease(1 - abs(t - a) / .26) for a in press if abs(t - a) < .26]); glow = max([0.0] + [ease(1 - abs(t - a - .62) / .34) for a in press if abs(t - a - .62) < .34])
    i = over_(i, p['still'], 1); i = over_(i, p['hit'], hit); i = over_(i, p['rays'], hit); b = p['pill']
    if glow > .004: k = 1 + .07 * glow; cx, cy = p['at']; b = cv2.warpAffine(b, np.float32([[k, 0, cx * (1 - k)], [0, k, cy * (1 - k)]]), (b.shape[1], b.shape[0]), flags=cv2.INTER_LINEAR)
    i = over_(i, b); op = clamp(u * 1.5)
    if out: op *= 1 - ease((t - t1 + .22) / .22)
    q = L.turned(i, 1 + .30 * (1 - ease_out(u)), deg); return L.lay(img, q, x - q.shape[1] / 2, y - q.shape[0] / 2, op, .55, (4, 8), 9)
