# The postcards of Video 14: "Greetings from" cards like in the old days, painted here with code (no AI picture, no old card copied).
# For every card three pictures: front without the film, a mask of the letters (the film plays in there), and what lies on top (writing, edges, paper).
# Usage: python3 cards.py OUT_DIR [HAWAII,ROTA,...]   then shot.js turns the SVG files into PNG (see cards.sh)
import sys, os, math, numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.environ.get('FONTS14', os.path.join(HERE, '..', 'fonts')); W, H, B = 1760, 1120, 44
# ---------- letters ----------
def outline(font, text, track=0.0):
    f = TTFont(os.path.join(FD, font + ('.ttf' if os.path.exists(os.path.join(FD, font + '.ttf')) else '.woff2'))); gs, cm, hm = f.getGlyphSet(), f.getBestCmap(), f['hmtx']; x = 0; polys = []
    for ch in text:
        g = cm[ord(ch)]
        if ch == ' ': x += hm[g][0] * .55; continue
        p = DecomposingRecordingPen(gs); gs[g].draw(p); cur = []; pt = (0, 0)
        for op, a in p.value:
            if op == 'moveTo': cur = [a[0]]; pt = a[0]
            elif op == 'lineTo': n = 14; cur += [(pt[0] + (a[0][0] - pt[0]) * k / n, pt[1] + (a[0][1] - pt[1]) * k / n) for k in range(1, n + 1)]; pt = a[0]
            elif op == 'curveTo':
                p0, p1, p2, p3 = pt, *a; cur += [tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i] + 3 * (1 - t) * t * t * p2[i] + t ** 3 * p3[i] for i in (0, 1)) for t in np.linspace(0, 1, 17)[1:]]; pt = p3
            elif op == 'qCurveTo':
                q = list(a)
                for k in range(len(q) - 1):
                    c = q[k]; e = q[k + 1] if k == len(q) - 2 else ((q[k][0] + q[k + 1][0]) / 2, (q[k][1] + q[k + 1][1]) / 2); cur += [tuple((1 - t) ** 2 * pt[i] + 2 * (1 - t) * t * c[i] + t * t * e[i] for i in (0, 1)) for t in np.linspace(0, 1, 11)[1:]]; pt = e
            elif op in ('closePath', 'endPath'):
                if cur: a0 = cur[0]; n = 14; cur += [(pt[0] + (a0[0] - pt[0]) * k / n, pt[1] + (a0[1] - pt[1]) * k / n) for k in range(1, n)]; polys.append([(px + x, py) for px, py in cur])
                cur = []
        x += hm[g][0] * (1 + track)
    a = np.concatenate([np.array(p) for p in polys]); lo, hi = a.min(0), a.max(0); return [(np.array(p) - lo) / (hi - lo) for p in polys]
def place(polys, box, warp='plain', k=.3):
    """box = x0, y0, x1, y1 on the card; the letters stand in it, bent by warp"""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; out = []
    for p in polys:
        u, v = p[:, 0], 1 - p[:, 1]; c = (2 * u - 1)
        if warp == 'arch': d = k * (c ** 2); yy = v * (1 - .18 * (1 - c ** 2)) + d * 1.0
        elif warp == 'bulge': s = 1 - k * c ** 2; yy = .5 + (v - .5) * s
        elif warp == 'valley': s = 1 - k * (1 - c ** 2); yy = .5 + (v - .5) * s
        elif warp == 'rise': s = 1 - k * (1 - u); yy = 1 - (1 - v) * s - k * .55 * u + k * .55
        elif warp == 'wave': yy = v + k * .5 * np.sin(u * 2 * np.pi)
        elif warp == 'roof': yy = 1 - (1 - v) * (1 - k * np.abs(c))
        else: yy = v
        out.append(np.stack([x0 + u * w, y0 + yy * h], 1))
    return out
def path(ps): return ''.join('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in p) + 'Z' for p in ps)
def block(ps, van, depth, c1, c2, steps=34):
    """the sides of the letters: copies that run to a point far away"""
    d = path(ps); s = [f'<path id="L" d="{d}"/>'] and []; vx, vy = van
    a, b = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)]), np.array([int(c2[i:i + 2], 16) for i in (1, 3, 5)])
    for i in range(steps, 0, -1): q = 1 - depth * i / steps; c = a + (b - a) * i / steps; s.append(f'<path d="{d}" transform="translate({vx} {vy}) scale({q:.4f}) translate({-vx} {-vy})" fill="rgb({c[0]:.0f},{c[1]:.0f},{c[2]:.0f})"/>')
    return ''.join(s)
# ---------- painting ----------
G = []
def grad(stops, kind='l', **k):
    i = f'g{len(G)}'; a = dict(x1=0, y1=0, x2=0, y2=1) if kind == 'l' else dict(cx=.5, cy=.5, r=.5); a.update(k); G.append(f'<{"linear" if kind == "l" else "radial"}Gradient id="{i}" ' + ' '.join(f'{q}="{v}"' for q, v in a.items()) + '>' + ''.join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{p[0]}"' if p else '') + '/>' for o, c, *p in stops) + f'</{"linear" if kind == "l" else "radial"}Gradient>'); return f'url(#{i})'
def rect(x, y, w, h, f, **k): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" ' + ' '.join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'
def el(x, y, rx, ry, f, **k): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{f}" ' + ' '.join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'
def poly(p, f, **k): return f'<path d="{"M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p)}Z" fill="{f}" ' + ' '.join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'
def line(p, c, w, **k): return f'<path d="{"M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" ' + ' '.join(f'{a.replace("_", "-")}="{v}"' for a, v in k.items()) + '/>'
def rough(seed, n=257, p=.55, smooth=0):
    r = np.random.default_rng(seed); y = np.zeros(n); a, s = 1.0, n - 1
    while s >= 2: q = r.normal(0, 1, (n - 1) // s + 2); y += a * np.interp(np.arange(n), np.arange(len(q)) * s, q); a *= p; s //= 2
    for _ in range(smooth): y = np.convolve(np.pad(y, 2, 'edge'), np.ones(5) / 5, 'valid')
    return (y - y.min()) / np.ptp(y)
def hills(y, amp, f, seed, x0=0, x1=W, smooth=0, p=.55, base=H, shape=None, light=None):
    r = rough(seed, 257, p, smooth); xs = np.linspace(x0, x1, 257); k = shape(np.linspace(0, 1, 257)) if shape else 1; ys = y - amp * (r * (1 if shape is None else .32) + (0 if shape is None else k * .9)); s = poly([(x0, base)] + list(zip(xs, ys)) + [(x1, base)], f)
    if light:                                      # slopes that face the sun
        rr = np.random.default_rng(seed + 1)
        for i in range(6, 250, 5):
            if ys[i] < ys[i - 3] + 1: continue
            l = rr.uniform(.25, .7) * (base - ys[i]) * .55; s += poly([(xs[i - 3], ys[i - 3]), (xs[i], ys[i]), (xs[i] + l * .35, ys[i] + l), (xs[i] - l * .05, ys[i] + l * .7)], light, opacity=.30)
    return s
def cloud(x, y, w, seed, c='#ffffff', sh='#c9d6e6', o=.95):
    r = np.random.default_rng(seed); s = ''; n = 11
    for q, f, dy in ((1.0, sh, .055), (.94, c, 0)):
        rr = np.random.default_rng(seed)
        for i in range(n): t = i / (n - 1); h = (math.sin(t * math.pi) ** .7) * .20 * w * rr.uniform(.7, 1.15) + .03 * w; s += el(x + (t - .5) * w, y - h * .55 + dy * w, h * .95 * q, h * .80 * q, f, opacity=o)
    return f'<g filter="url(#soft)">{s}</g>'
def water(y0, y1, c1, c2, seed, lt='#ffffff', x0=0, x1=W, n=130):
    r = np.random.default_rng(seed); s = rect(x0, y0, x1 - x0, y1 - y0, grad([(0, c1), (1, c2)]))
    for _ in range(n): t = r.random() ** 1.5; y = y0 + 4 + t * (y1 - y0 - 8); l = 18 + 150 * t * r.random(); x = r.uniform(x0, x1); s += f'<path d="M{x:.0f} {y:.1f} q {l / 4:.0f} {-2 - 7 * t:.1f} {l / 2:.0f} 0 t {l / 2:.0f} 0" fill="none" stroke="{lt}" stroke-width="{1.2 + 3.6 * t:.1f}" opacity="{r.uniform(.14, .5):.2f}" stroke-linecap="round"/>'
    return s
def rays(x, y, n, c, o=.3, a0=0, a1=360, R=2600):
    s = ''
    for i in range(n): a = math.radians(a0 + (a1 - a0) * i / n); b = math.radians(a0 + (a1 - a0) * (i + .5) / n); s += poly([(x, y), (x + R * math.cos(a), y + R * math.sin(a)), (x + R * math.cos(b), y + R * math.sin(b))], c, opacity=o)
    return s
def palm(x, y, h, lean, c='#1f5a3a', c2='#3f8a4a', trunk='#6b4a30', seed=1):
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 16); px = x + lean * h * t ** 1.8; py = y - h * t; w = h * .030 * (1.35 - .75 * t); s = poly(list(zip(px - w, py)) + list(zip((px + w)[::-1], py[::-1])), trunk) + ''.join(line([(px[i] - w[i] * .9, py[i]), (px[i] + w[i] * .9, py[i] + w[i] * .35)], '#3d2818', 2.2, opacity=.55) for i in range(15)); tx, ty = px[-1], py[-1]
    for k, a in enumerate((-172, -150, -122, -98, -72, -48, -22, 2, 196, 24)):
        L = h * r.uniform(.46, .58); an = math.radians(a + r.uniform(-6, 6)); q = np.linspace(0, 1, 15); sx = tx + L * q * math.cos(an); sy = ty + L * q * math.sin(an) + L * (.62 if abs(math.cos(an)) > .3 else .35) * q ** 2.2; dx, dy = np.gradient(sx), np.gradient(sy); m = np.hypot(dx, dy); nx, ny = -dy / m, dx / m; up, dn = [], []
        for i in range(15):
            b = L * .16 * math.sin(math.pi * min(1, q[i] * .92 + .08)) ** .7
            for z, lst in ((1, up), (-1, dn)): lst += [(sx[i] + z * nx[i] * 2, sy[i] + z * ny[i] * 2), (sx[i] + z * nx[i] * b * .9 + dx[i] / m[i] * b * .7, sy[i] + z * ny[i] * b * .9 + dy[i] / m[i] * b * .7 + b * .25)]
        s += poly(up + dn[::-1], c if k % 2 else c2) + line(list(zip(sx, sy)), '#cfe08a', 2.2, opacity=.5)
    return s + ''.join(el(tx + d, ty + 9, 11, 12, '#7a4a22') for d in (-12, 4, 15))
def flower(x, y, r, c, c2, mid='#f7d94c', n=5, turn=0):
    s = ''
    for i in range(n): a = turn + 360 * i / n; s += f'<g transform="translate({x} {y}) rotate({a})"><path d="M0 0 C {r * .75} {-r * .25} {r * .72} {-r * 1.0} {r * .08} {-r} C {-r * .55} {-r * 1.05} {-r * .70} {-r * .30} 0 0Z" fill="{grad([(0, c), (1, c2)])}"/><path d="M0 0 Q {r * .05} {-r * .5} {r * .05} {-r * .85}" stroke="{c2}" stroke-width="3" fill="none" opacity=".6"/></g>'
    return s + el(x, y, r * .17, r * .17, mid) + f'<path d="M{x} {y} q {r * .35} {-r * .1} {r * .62} {-r * .42}" stroke="{mid}" stroke-width="{r * .07}" fill="none" stroke-linecap="round"/>'
def leafs(x, y, r, c, c2, a): return ''.join(f'<g transform="translate({x} {y}) rotate({b})"><path d="M0 0 C {r * .5} {-r * .35} {r * .45} {-r * 1.1} 0 {-r * 1.5} C {-r * .45} {-r * 1.1} {-r * .5} {-r * .35} 0 0Z" fill="{c}"/><path d="M0 0 L0 {-r * 1.35}" stroke="{c2}" stroke-width="3" opacity=".7"/></g>' for b in a)
def gull(x, y, s, c='#ffffff', c2='#7d8792', turn=0, tip='#2d3138', bill='#e2a13a'):
    """a big sea bird with long narrow wings"""
    return f'<g transform="translate({x} {y}) rotate({turn}) scale({s})"><path d="M-8 2 C -40 -34 -88 -50 -150 -34 C -104 -32 -62 -14 -30 14 Z" fill="{c2}"/><path d="M-150 -34 C -128 -42 -112 -43 -98 -42 C -108 -34 -120 -32 -150 -34Z" fill="{tip}"/><path d="M8 2 C 44 -40 96 -60 162 -46 C 112 -42 70 -18 34 14 Z" fill="{c2}"/><path d="M162 -46 C 138 -54 120 -55 106 -53 C 116 -45 130 -43 162 -46Z" fill="{tip}"/><path d="M-62 22 C -30 2 24 -8 58 4 C 72 6 82 10 88 16 C 74 22 60 22 50 22 C 20 36 -24 34 -62 22Z" fill="{c}"/><path d="M-62 22 L-84 30 L-58 30Z" fill="{tip}"/><path d="M86 12 L112 19 L86 20Z" fill="{bill}"/><circle cx="74" cy="11" r="3" fill="#20242a"/></g>'
def ship(x, y, s, c='#6d7a86', c2='#54606b', flip=1):
    """a gray ship from the side"""
    return f'<g transform="translate({x} {y}) scale({s * flip} {s})"><path d="M-300 -34 L-292 0 L262 0 L322 -48 L250 -40 L60 -38 L40 -30 L-300 -34Z" fill="{c}"/><path d="M-40 -36 L-40 -76 L-10 -76 L-10 -100 L64 -100 L72 -38Z M-150 -34 L-150 -62 L-70 -62 L-70 -34Z" fill="{c2}"/><path d="M-66 -62 L-60 -112 L-34 -112 L-40 -62Z M-130 -62 L-124 -104 L-100 -104 L-106 -62Z" fill="{c}"/><path d="M26 -100 L26 -190 M4 -150 L48 -150 M-50 -112 L-50 -150" stroke="{c2}" stroke-width="5"/><path d="M120 -40 L124 -62 L160 -62 L164 -40Z M150 -56 L206 -66 M-226 -34 L-222 -56 L-186 -56 L-182 -34Z M-212 -50 L-266 -60" fill="{c2}" stroke="{c2}" stroke-width="5"/></g>'
def frame(body, over=''): return body, over
def sun(x, y, r, c='#fff4c2', glow='#ffd36b'): return el(x, y, r * 2.6, r * 2.6, grad([(0, glow, .85), (1, glow, 0)], 'r')) + el(x, y, r, r, c)
def script(t, font, x, y, size, c, edge=None, rot=-5, ew=14, sp=0, shadow='#00000055'):
    a = f'font-family="{font}" font-size="{size}" letter-spacing="{sp}"'; s = f'<g transform="translate({x} {y}) rotate({rot})">'
    if edge: s += f'<text {a} fill="{edge}" stroke="{edge}" stroke-width="{ew}" stroke-linejoin="round" x="5" y="7" opacity=".9">{t}</text>'
    return s + f'<text {a} fill="{c}" x="0" y="0">{t}</text></g>'
CARDS = {}
def card(f): CARDS[f.__name__.upper()] = f; return f
@card
def hawaii():
    b = rect(0, 0, W, 760, grad([(0, '#2f8fd0'), (.5, '#8fd0ea'), (.86, '#ffe3b0'), (1, '#ffc98a')])) + cloud(1180, 210, 560, 3) + cloud(330, 330, 380, 6) + cloud(1560, 400, 300, 9)
    dh = lambda t: np.interp(t, [0, .10, .22, .34, .46, .60, .74, .86, 1], [0, .18, .62, 1.0, .74, .62, .44, .20, 0]); b += hills(742, 300, grad([(0, '#b98a5e'), (.5, '#7f8a58'), (1, '#4f7a4e')]), 5, 820, 1760, 1, .5, 746, dh, '#f2c48a') + water(736, H, '#1aa6b8', '#0a5f92', 2, '#eafcff')
    b += f'<path d="M0 {H} L0 905 C 300 880 620 960 900 1010 C 1200 1060 1500 1040 {W} 985 L{W} {H}Z" fill="{grad([(0, "#f8dfa6"), (1, "#dcae6c")])}"/><path d="M0 905 C 300 880 620 960 900 1010 C 1200 1060 1500 1040 {W} 985" stroke="#ffffff" stroke-width="13" fill="none" opacity=".85"/>' + palm(170, 1010, 560, .26, seed=3) + palm(64, 1040, 430, -.10, '#1a4d33', '#357a42', seed=5)
    o = leafs(1560, 1030, 92, '#1f6b3c', '#a5d77a', (-70, -28, 40, 86)) + flower(1540, 1015, 104, '#ff6b5e', '#c81e3a', turn=12) + flower(1672, 940, 74, '#ffd0dc', '#ef5f8d', turn=-20)
    return b, dict(font='rammetto-one', t=['HAWAII'], box=[(190, 372, 1600, 830)], warp='arch', k=.16, van=(880, 1500), depth=.13, side=('#c4382a', '#5c1420'), edge='#fff6dc', line='#5c1420'), script('Greetings from', 'lobster', 330, 300, 176, '#fff6dc', '#b3202e'), o
@card
def rota():
    b = rect(0, 0, W, H, grad([(0, '#e8532a'), (.45, '#f79a3c'), (.75, '#ffd680')])) + rays(1290, 560, 20, '#fff0b8', .30) + el(1290, 560, 190, 190, '#fff3c6') + hills(760, 120, '#b4562f', 11, smooth=2) + water(760, 850, '#2f86a8', '#1c6b94', 4, '#fff1cf')
    wh, sh, rf = '#fff7e6', '#e2c9a4', '#b5462b'; r = np.random.default_rng(3); x = -40
    while x < W:
        w, h = r.uniform(120, 220), r.uniform(110, 240); y = 1010 - h; b += rect(x, y, w, 400, wh) + rect(x + w * .72, y, w * .28, 400, sh) + poly([(x - 10, y + 4), (x + w * .5, y - r.uniform(26, 50)), (x + w + 10, y + 4), (x + w + 10, y + 18), (x - 10, y + 18)], rf); b += ''.join(rect(x + w * q, y + 52 + 74 * k, 25, 40, '#31566e') + rect(x + w * q - 4, y + 93 + 74 * k, 33, 7, '#7c4526') for q in (.16, .46) for k in range(int((h - 20) // 74))); x += w * r.uniform(.86, 1.02)
    b += rect(1392, 560, 92, 460, wh) + rect(1456, 560, 28, 460, sh) + poly([(1380, 566), (1438, 486), (1496, 566)], rf) + f'<path d="M1414 660 v-36 a24 24 0 0 1 48 0 v36Z" fill="#31566e"/>' + line([(1438, 486), (1438, 450)], '#4a2c1c', 6) + line([(1424, 464), (1452, 464)], '#4a2c1c', 6)
    fan = ''.join(f'<g transform="translate(214 1046) rotate({a})"><path d="M0 0 L-17 -262 Q 0 -286 17 -262Z" fill="{"#c9242f" if k % 2 else "#f2b233"}"/><path d="M-15 -232 Q 0 -250 15 -232" stroke="#fff3d0" stroke-width="6" fill="none"/></g>' for k, a in enumerate(range(-72, 73, 9))) + el(214, 1046, 15, 15, '#5b3018')
    gt = f'<g transform="translate(1560 940) rotate(28)"><path d="M-9 -60 L-7 -330 L7 -330 L9 -60Z" fill="#4a2a18"/><rect x="-17" y="-388" width="34" height="64" rx="8" fill="#3a2012"/><path d="M0 -92 C 62 -96 76 -36 52 2 C 46 20 64 34 82 62 C 112 124 60 176 0 176 C -60 176 -112 124 -82 62 C -64 34 -46 20 -52 2 C -76 -36 -62 -96 0 -92Z" fill="{grad([(0, "#e39a45"), (1, "#9c4c1c")])}" stroke="#4a2414" stroke-width="7"/><circle cx="0" cy="20" r="32" fill="#2a140b"/><circle cx="0" cy="20" r="40" fill="none" stroke="#f6dca0" stroke-width="5"/><rect x="-35" y="108" width="70" height="15" rx="4" fill="#3a2012"/>' + ''.join(f'<path d="M{k} -380 L{k} 114" stroke="#fff6df" stroke-width="2.2"/>' for k in (-6, -3.5, -1, 1.5, 4, 6.5)) + '</g>'
    return b, dict(font='bowlby-one', t=['ROTA'], box=[(330, 372, 1420, 850)], warp='roof', k=.20, van=(1260, 1420), depth=.13, side=('#174f74', '#0d2b44'), edge='#fffaea', line='#0d2b44', cap='SPAIN'), script('Greetings from', 'yellowtail', 190, 292, 196, '#fffaea', '#8e1f1c', -6), fan + gt
@card
def naples():
    b = rect(0, 0, W, H, grad([(0, '#3f9bd8'), (.5, '#a9dcef'), (.7, '#fbeccb')])) + cloud(470, 240, 420, 12) + cloud(1480, 190, 380, 14)
    v = lambda t: np.interp(t, [0, .12, .26, .36, .42, .47, .54, .60, .70, .84, 1], [0, .12, .46, .82, .97, .90, .62, .74, .44, .15, 0]); sm = ''.join(el(1120 + 9 * k + 24 * math.sin(k * .8), 330 - 21 * k, 12 + 3.4 * k, 11 + 2.8 * k, '#ffffff', opacity=.62 - .045 * k) for k in range(12)); b += f'<g filter="url(#soft)">{sm}</g>' + hills(790, 480, grad([(0, '#7a6a8e'), (.45, '#7f86a6'), (1, '#8fb0b8')]), 21, 480, 1760, 2, .5, 792, v, '#f4d2c0')
    b += water(786, H, '#2a9ac0', '#12608f', 7, '#f3fdff'); r = np.random.default_rng(8)
    for i in range(46): x = 700 + i * 24 + r.uniform(-6, 6); h = r.uniform(16, 44); b += rect(round(x), round(790 - h), 23, round(h) + 4, r.choice(['#fbe3b4', '#f2b98c', '#f7d0a8', '#e99a78', '#fff2d8'])) + rect(round(x) + 6, round(794 - h), 4, 7, '#5a6a80') + rect(round(x) + 14, round(794 - h), 4, 7, '#5a6a80')
    pine = ''.join(el(210 + dx, 420 + dy, rx, ry, c) for dx, dy, rx, ry, c in ((-96, 22, 118, 46, '#225a3a'), (92, 26, 122, 46, '#225a3a'), (-10, 0, 168, 58, '#2f7445'), (-50, -20, 90, 34, '#4b9253'), (60, -16, 84, 30, '#4b9253'))) + f'<path d="M196 1120 C 190 860 214 660 206 440 L220 440 C 232 660 226 860 246 1120Z" fill="#6a4630"/><path d="M208 560 L138 448 M214 540 L288 452" stroke="#6a4630" stroke-width="12"/>'
    b += f'<path d="M0 {H} L0 900 C 160 880 380 960 560 {H}Z" fill="{grad([(0, "#7fa650"), (1, "#48743a")])}"/>' + pine; o = ''
    for x, y, s in ((1370, 1010, 1.3), (1560, 930, .8), (1070, 1040, 1.0)): o += f'<g transform="translate({x} {y}) scale({s})"><path d="M-58 0 L58 0 L40 24 L-42 24Z" fill="#c43a2c"/><path d="M0 -6 L0 -132 L62 -18Z" fill="#fff8e6"/><path d="M-6 -6 L-6 -112 L-50 -18Z" fill="#f6dfb0"/></g>'
    return b, dict(font='ultra', t=['NAPLES'], box=[(150, 380, 1610, 800)], warp='bulge', k=.24, van=(880, 1500), depth=.13, side=('#1f7a4a', '#0e3a2c'), edge='#fffaf0', line='#0e3a2c', cap='ITALY'), script('Greetings from', 'pacifico', 330, 292, 138, '#c42a2a', '#fffaf0', -5, 20), o
@card
def keywest():
    b = rect(0, 0, W, 720, grad([(0, '#f58aa0'), (.5, '#fbb9a4'), (1, '#fff0c8')])) + sun(1180, 640, 120, '#fffbe0', '#ffd88a') + cloud(500, 250, 460, 31, '#ffe9e2', '#f4a9a9') + cloud(1440, 320, 420, 33, '#fff2e6', '#f3b0a4') + water(716, H, '#35c0b4', '#0d7d94', 9, '#f2fffb')
    b += f'<path d="M1180 716 L1100 {H} L1290 {H} Z" fill="#fff6cf" opacity=".28"/>' + hills(736, 46, '#3a8a6a', 15, 0, 620, 2)
    lh = poly([(196, 730), (214, 330), (286, 330), (304, 730)], '#fffaf0') + ''.join(poly([(196 + (214 - 196) * (730 - y) / 400, y), (304 - 18 * (730 - y) / 400, y), (304 - 18 * (780 - y) / 400, y - 50), (196 + 18 * (780 - y) / 400, y - 50)], '#d8404a') for y in (720, 600, 480)) + poly([(272, 330), (286, 330), (304, 730), (278, 730)], '#00000022') + rect(204, 316, 92, 16, '#2b3b52') + rect(222, 262, 56, 56, '#fff3a8', stroke='#2b3b52', stroke_width=6) + poly([(212, 264), (250, 222), (288, 264)], '#2b3b52'); b += poly([(0, 742), (40, 716), (420, 716), (470, 742)], '#7c9a5c') + lh
    b += palm(1650, 1130, 700, -.16, seed=7) + palm(1752, 1140, 500, .02, '#1a5a3c', '#3c8a50', seed=8); o = ''
    o += f'<g transform="translate(330 1000) rotate(-16)"><path d="M-170 10 C -100 -52 20 -62 110 -22 L286 -40 L120 6 C 60 52 -80 56 -170 10Z" fill="{grad([(0, "#1f5f9a"), (.55, "#3f9fd0"), (1, "#eef8ff")])}"/><path d="M-70 -40 C -40 -104 20 -98 44 -48Z" fill="#1b4f86"/><path d="M-166 10 L-236 -58 L-206 8 L-240 66Z" fill="#1b4f86"/><path d="M-10 34 L-40 74 L26 40Z" fill="#1b4f86"/><circle cx="92" cy="-14" r="6" fill="#0d1d30"/></g>' + ''.join(el(330 + d, 1074 + abs(d) * .05, 34, 9, '#ffffff', opacity=.75) for d in (-170, -110, -50, 10, 70, 120))
    return b, dict(font='titan-one', t=['KEY WEST'], box=[(170, 396, 1600, 800)], warp='rise', k=.26, van=(1000, 1480), depth=.12, side=('#2a5fa8', '#15275c'), edge='#fffdf2', line='#15275c', cap='FLORIDA'), script('Greetings from', 'kaushan-script', 380, 262, 168, '#15275c', '#fff8ea', -5, 20), o
@card
def norfolk():
    b = rect(0, 0, W, 780, grad([(0, '#7fa6c4'), (.6, '#c8dbe2'), (1, '#f4ecd6')])) + cloud(380, 230, 520, 41) + cloud(1240, 180, 640, 43) + hills(756, 30, '#8aa0a8', 17, smooth=3) + water(752, 960, '#5f8fa8', '#3c6a88', 11, '#f0fbff')
    b += ship(470, 812, .95, '#8794a0', '#6b7884') + ship(1260, 836, 1.25) + ''.join(el(1260 + d, 838, 60, 5, '#ffffff', opacity=.6) for d in range(-330, 331, 110)) + f'<path d="M0 {H} L0 940 C 400 916 1300 916 {W} 940 L{W} {H}Z" fill="{grad([(0, "#79b04a"), (1, "#3f7a30")])}"/>'
    r = np.random.default_rng(12); b += ''.join(line([(x, y), (x + r.uniform(-6, 6), y - r.uniform(12, 26))], r.choice(['#8fc458', '#3a7230', '#5f9a3e']), 3) for x, y in zip(r.uniform(0, W, 560), r.uniform(946, H, 560)))
    dog = lambda x, y, k, a: f'<g transform="translate({x} {y}) rotate({a}) scale({k})">' + ''.join(f'<path transform="rotate({q})" d="M0 0 C 44 -18 52 -74 14 -88 Q 0 -70 -14 -88 C -52 -74 -44 -18 0 0Z" fill="{grad([(0, "#fff7f2"), (1, "#f6b9c4")])}" stroke="#e59aa8" stroke-width="2"/>' for q in (0, 90, 180, 270)) + '<circle r="13" fill="#c9c04a"/></g>'
    br = lambda p: line(p, '#5a4434', 11); o = br([(-20, 120), (120, 150), (250, 128), (380, 170)]) + br([(120, 150), (190, 240), (210, 330)]) + leafs(250, 128, 40, '#5f9a4a', '#cfe6a0', (20, 160)) + dog(122, 146, 1.0, 10) + dog(262, 120, .86, 40) + dog(372, 176, .80, 15) + dog(196, 262, .84, 60) + dog(58, 232, .7, 30)
    return b, dict(font='bungee', t=['NORFOLK'], box=[(120, 408, 1640, 780)], warp='valley', k=.22, van=(880, 1520), depth=.12, side=('#c8512e', '#56201a'), edge='#fffdf4', line='#3a1a18', cap='VIRGINIA'), script('Greetings from', 'lobster', 470, 300, 168, '#21466b', '#fffdf4', -4, 20), o
@card
def subic():
    b = rect(0, 0, W, 800, grad([(0, '#58b0c8'), (.55, '#bfe6d8'), (1, '#fff1c4')])) + cloud(1300, 200, 560, 51) + cloud(520, 260, 380, 53)
    b += hills(770, 300, grad([(0, '#6fa6a0'), (1, '#a8cfc0')]), 23, smooth=1, light='#e8f6da') + hills(800, 230, grad([(0, '#2f7d54'), (1, '#4f9a5a')]), 27, smooth=1, light='#a8d878') + water(792, H, '#26a7a0', '#0b6a80', 13, '#eafff8')
    hut = f'<g transform="translate(1410 800)"><path d="M-120 0 L-84 -74 L84 -74 L120 0Z" fill="#b98a4a"/><path d="M-84 -74 L0 -124 L84 -74Z" fill="#9a6e36"/>' + ''.join(line([(k, 0), (k * .74, -74)], '#7c5526', 3) for k in range(-110, 111, 18)) + '<rect x="-74" y="0" width="148" height="52" fill="#d9b679"/><rect x="-16" y="6" width="34" height="46" fill="#5a3c20"/><path d="M-70 52 L-70 104 M70 52 L70 104 M0 52 L0 104" stroke="#6b4826" stroke-width="9"/></g>'; b += hut
    bang = lambda x, y, s, c: f'<g transform="translate({x} {y}) scale({s})"><path d="M-170 0 C -120 30 120 30 190 -12 L170 24 C 100 52 -100 52 -150 28Z" fill="{c}"/><path d="M-10 6 L-10 -190 L128 -30Z" fill="#fff4d6"/><path d="M-10 -190 L128 -30" stroke="#7a5228" stroke-width="5"/><path d="M-16 8 L-16 -200" stroke="#7a5228" stroke-width="7"/><path d="M-120 54 L140 54 M-90 20 L-100 54 M100 20 L110 54" stroke="#8a6030" stroke-width="7" stroke-linecap="round"/></g>'
    b += palm(1690, 1140, 640, -.10, seed=11) + palm(70, 1130, 620, .04, '#1c5c3a', '#3d8c4c', seed=12); o = bang(470, 1050, .92, '#d8452e') + bang(1180, 1060, .8, '#e2b02e')
    return b, dict(font='luckiest-guy', t=['SUBIC BAY'], box=[(150, 400, 1610, 800)], warp='wave', k=.20, van=(880, 1500), depth=.12, side=('#b8322a', '#4a1018'), edge='#fffdf0', line='#4a1018'), script('Greetings from', 'pacifico', 400, 300, 138, '#8c1f24', '#fffdf0', -5, 20), o
def lake(dry=False):
    if not dry:
        b = rect(0, 0, W, 720, grad([(0, '#4a9fe0'), (.6, '#b4e0f2'), (1, '#f2f6dc')])) + cloud(420, 220, 420, 61) + cloud(1330, 190, 520, 63) + hills(716, 330, grad([(0, '#8fa6c8'), (1, '#b9cbd8')]), 31, p=.62, light='#ffffff') + hills(724, 120, '#3f7d4e', 33, p=.7)
        b += water(712, H, '#3fa9dc', '#1560a0', 15, '#f4fdff'); pine = lambda x, y, h, c: ''.join(poly([(x - h * (.20 - .032 * k), y - h * (.12 + .15 * k)), (x + h * (.20 - .032 * k), y - h * (.12 + .15 * k)), (x, y - h * (.42 + .15 * k))], c) for k in range(5)) + rect(x - h * .018, y - h * .13, h * .036, h * .13, '#5a3c26')
        r = np.random.default_rng(6); b += ''.join(pine(x, 742 + r.uniform(0, 10), r.uniform(90, 170), c) for x, c in zip(range(30, W, 62), ['#1f5a3c', '#2b6e46', '#245f40'] * 20)) + f'<path d="M0 {H} L0 980 C 130 960 300 1000 420 {H}Z" fill="#4f8a46"/>' + pine(110, 1030, 560, '#1c5236') + pine(260, 1080, 400, '#256643')
        o = f'<g transform="translate(1250 965)"><path d="M-190 -14 C -120 26 120 26 196 -22 C 176 34 120 44 0 44 C -120 44 -176 36 -190 -14Z" fill="#b3492a"/><path d="M-160 10 C -90 30 90 30 166 4" stroke="#f0c070" stroke-width="6" fill="none"/><path d="M-20 6 L-34 -58 L10 -62 L22 6Z" fill="#2c4f86"/><circle cx="-10" cy="-82" r="21" fill="#e6b48c"/><path d="M-44 -88 L24 -96 L10 -104 L6 -124 L-22 -121 L-28 -99Z" fill="#8a6a3a"/><path d="M4 -44 L66 -62 L172 -176" stroke="#5a3c20" stroke-width="6" fill="none"/><path d="M172 -176 C 210 -120 214 -40 212 26" stroke="#ffffff" stroke-width="2.5" fill="none"/></g>' + ''.join(el(1250 + d, 1012, 50, 6, '#ffffff', opacity=.5) for d in (-170, -80, 20, 110, 190))
        o += f'<g transform="translate(640 1000) rotate(-38)"><path d="M-64 0 C -30 -34 40 -34 76 0 C 40 30 -30 30 -64 0Z" fill="{grad([(0, "#6f9a50"), (.6, "#d9c27c"), (1, "#f2a07c")])}"/><path d="M-60 0 L-98 -28 L-90 0 L-98 30Z" fill="#6f9a50"/><circle cx="52" cy="-6" r="5" fill="#1c2a1c"/></g>' + el(620, 1052, 74, 9, '#ffffff', opacity=.7)
        return b, o
    r = np.random.default_rng(7); b = rect(0, 0, W, 720, grad([(0, '#5aa0d4'), (.55, '#cfe2e0'), (1, '#ffe9bd')])) + sun(1370, 190, 74) + hills(716, 250, grad([(0, '#a9826e'), (1, '#d8b088')]), 31, p=.62, light='#ffe2b8') + rect(0, 708, W, H - 708, grad([(0, '#f0d9a4'), (1, '#c79a5e')]))
    pts = [[(x + r.uniform(-.34, .34)) * 1.0, (y + r.uniform(-.34, .34))] for y in range(-1, 13) for x in range(-2, 24)]; from scipy.spatial import Voronoi; vo = Voronoi(np.array(pts)); persp = lambda p: (W / 2 + (p[0] - 11) * (46 + 11.5 * max(0, p[1])) * 1.0, 716 + 4 * max(0, p[1]) ** 1.9)
    b += ''.join(line([persp(vo.vertices[i]), persp(vo.vertices[j])], '#8a6236', 1.2 + .42 * max(0, vo.vertices[i][1]), opacity=.75) for i, j in vo.ridge_vertices if i >= 0 and j >= 0 and -1 < vo.vertices[i][1] < 13 and -1 < vo.vertices[j][1] < 13)
    def joshua(x, y, h):
        s = f'<g transform="translate({x} {y}) scale({h / 100})"><path d="M-7 0 L-5 -48 L-30 -74 L-26 -79 L0 -58 L4 -92 L10 -92 L9 -60 L30 -82 L35 -77 L10 -46 L9 0Z" fill="#7a5a3c"/>'
        for a, b2 in ((-29, -80), (7, -97), (34, -84), (-16, -66)): s += ''.join(f'<path d="M{a} {b2} l{13 * math.cos(math.radians(q)):.1f} {13 * math.sin(math.radians(q)):.1f} l1.6 2.6Z" fill="#5f7a3e" stroke="#5f7a3e" stroke-width="2.2"/>' for q in range(0, 360, 24))
        return s + '</g>'
    o = joshua(170, 1030, 470) + joshua(1640, 930, 230) + f'<g transform="translate(1250 985)"><path d="M-190 -14 C -120 26 120 26 196 -22 C 176 34 120 44 0 44 C -120 44 -176 36 -190 -14Z" fill="#9a5638"/><path d="M-160 10 C -90 30 90 30 166 4" stroke="#d9b070" stroke-width="6" fill="none"/><path d="M-20 6 L-34 -58 L10 -62 L22 6Z" fill="#2c4f86"/><circle cx="-10" cy="-82" r="21" fill="#e6b48c"/><path d="M-44 -88 L24 -96 L10 -104 L6 -124 L-22 -121 L-28 -99Z" fill="#8a6a3a"/><path d="M4 -44 L66 -62 L172 -176" stroke="#5a3c20" stroke-width="6" fill="none"/><path d="M172 -176 C 210 -120 214 -40 212 40" stroke="#ffffff" stroke-width="2.5" fill="none"/></g>' + el(1250, 1032, 200, 12, '#6b4a2a', opacity=.35)
    o += f'<g transform="translate(640 1030)"><path d="M-70 0 L60 0 M-44 -26 L-44 26 M-20 -30 L-20 30 M4 -28 L4 28 M28 -20 L28 20" stroke="#fffaf0" stroke-width="8" stroke-linecap="round"/><path d="M58 0 C 64 -26 110 -22 118 0 C 110 22 64 26 58 0Z" fill="#fffaf0"/><circle cx="92" cy="-6" r="6" fill="#4a3420"/><path d="M-70 0 L-104 -26 M-70 0 L-104 26" stroke="#fffaf0" stroke-width="8" stroke-linecap="round"/></g>'
    return b, o
LK = dict(font='chango', t=['CHINA', 'LAKE'], box=[(300, 330, 1500, 575), (430, 610, 1370, 860)], warp='plain', k=0, van=(880, 1500), depth=.10, side=('#8a3a24', '#3c1414'), edge='#fffdf2', line='#3c1414')
@card
def chinalake(): b, o = lake(); return b, LK, script('Greetings from', 'kaushan-script', 480, 258, 150, '#1b3f78', '#ffffff', -5, 20), o
@card
def drylake(): b, o = lake(True); return b, LK, script('Greetings from', 'kaushan-script', 480, 258, 150, '#1b3f78', '#ffffff', -5, 20), o
@card
def midway():
    b = rect(0, 0, W, H, grad([(0, '#1d5fa8'), (.55, '#5fb4dc'), (1, '#bfeaf0')])) + rays(880, 1180, 26, '#ffffff', .13, 180, 360) + cloud(330, 420, 480, 71) + cloud(1450, 360, 520, 73) + water(800, H, '#1b86b4', '#0c4f86', 17, '#effcff')
    b += el(880, 950, 640, 86, '#7fdccf', opacity=.9) + el(880, 950, 640, 86, 'none', stroke='#ffffff', stroke_width=12, opacity=.9) + el(880, 952, 560, 66, '#4cc0c4', opacity=.9) + f'<path d="M640 975 C 700 940 860 940 930 968 C 900 1000 700 1004 640 975Z M990 962 C 1040 940 1130 944 1160 964 C 1120 984 1030 984 990 962Z" fill="#f3e2b0"/><path d="M668 972 C 720 950 850 950 900 968 C 860 986 730 988 668 972Z M1014 962 C 1050 949 1110 950 1134 963 C 1100 974 1046 974 1014 962Z" fill="#5f9a58"/>'
    o = gull(232, 300, 1.35, turn=-8) + gull(1500, 250, 1.25, turn=6) + gull(1560, 900, 1.5, turn=-14) + gull(250, 940, .9, turn=10) + gull(960, 905, .55)
    return b, dict(font='rubik-mono-one', t=['MIDWAY'], box=[(210, 372, 1570, 770)], warp='arch', k=-.10, van=(880, 1520), depth=.12, side=('#e0902a', '#6a3410'), edge='#fffdf4', line='#4a2408'), script('Greetings from', 'yellowtail', 420, 270, 196, '#fffdf4', '#143f78', -5), o
@card
def argentia(): return rect(0, 0, W, H, '#f4f3ef'), None, f'<text x="{W / 2}" y="1046" font-family="josefin-sans" font-weight="600" font-size="40" letter-spacing="9" text-anchor="middle" fill="#8d8d88">VIEW OF ARGENTIA, NEWFOUNDLAND</text>', ''
@card
def adak():
    b = rect(0, 0, W, 800, grad([(0, '#3c4854'), (.6, '#76828a'), (1, '#b4b8b2')])) + cloud(420, 260, 760, 81, '#8d979c', '#525d66', .8) + cloud(1290, 220, 820, 83, '#949da1', '#56616a', .8) + cloud(900, 380, 620, 85, '#a8afb0', '#6b757c', .7)
    v = lambda t: np.interp(t, [0, .14, .34, .46, .52, .60, .74, .88, 1], [0, .16, .60, .95, 1.0, .88, .50, .18, 0]); b += hills(800, 470, grad([(0, '#eef2f4'), (.42, '#aeb9c0'), (.75, '#5f6c6c'), (1, '#4c5a52')]), 41, 700, 1760, 1, .56, 804, v, '#ffffff') + hills(806, 120, '#4a564c', 43, p=.6) + water(800, 900, '#4a5c68', '#36474f', 19, '#dfe8ea')
    b += f'<path d="M0 {H} L0 890 C 380 860 900 910 {W} 872 L{W} {H}Z" fill="{grad([(0, "#6f7448"), (1, "#3c4430")])}"/>'; r = np.random.default_rng(15); b += ''.join(line([(x, y), (x + r.uniform(16, 44), y - r.uniform(8, 22))], r.choice(['#98965a', '#545a38', '#b2a868', '#3f4630']), 3.2, opacity=.8) for x, y in zip(r.uniform(0, W, 620), r.uniform(892, H, 620)))
    hut = lambda x, y, s: f'<g transform="translate({x} {y}) scale({s})"><path d="M-74 0 A74 74 0 0 1 74 0Z" fill="#7d8a84"/><path d="M-62 0 A62 62 0 0 1 62 0Z" fill="#5d6a66"/><rect x="-16" y="-44" width="32" height="44" fill="#2f3836"/><rect x="-46" y="-34" width="20" height="18" fill="#ffd98a"/><rect x="26" y="-34" width="20" height="18" fill="#ffd98a"/></g>'; b += hut(250, 960, 1.15) + hut(470, 985, .9) + hut(1480, 950, 1.0)
    o = ''.join(line([(x, y), (x - 34, y + 92)], '#eaf1f4', 2.6, opacity=.42) for x, y in zip(r.uniform(0, W + 40, 170), r.uniform(-60, H, 170)))
    return b, dict(font='ultra', t=['ADAK'], box=[(330, 404, 1430, 836)], warp='rise', k=-.22, van=(880, 1500), depth=.12, side=('#3a5566', '#14202a'), edge='#f6f8f6', line='#14202a', cap='ALASKA'), script('Greetings from', 'lobster', 330, 262, 172, '#f6f8f6', '#1b2a36', -5), o
@card
def adakfoto():
    """a real-photo card: the old black and white film fills the whole card, the writing lies on top"""
    return rect(0, 0, W, H, '#33373a'), dict(font='ultra', t=['ADAK'], box=[(350, 452, 1410, 800)], warp='plain', k=0, van=(880, 1500), depth=.07, side=('#4a4d4e', '#15181a'), edge='#f7f1de', line='#15181a', cap='ALASKA', solid=True), script('Greetings from', 'lobster', 300, 300, 196, '#f7f1de', '#15181a', -5, 16), ''
@card
def vietnam():
    b = rect(0, 0, W, H, grad([(0, '#3a1420'), (.45, '#b23a24'), (.72, '#f2963c')])) + el(1180, 600, 210, 210, '#ffd98a') + cloud(430, 300, 620, 91, '#8a2c2a', '#4a1822', .75) + cloud(1380, 250, 560, 93, '#9c3628', '#521a22', .75) + hills(800, 230, '#5a2426', 51, smooth=1) + hills(820, 140, '#3a1a1e', 53, smooth=1) + water(812, H, '#a8402a', '#2c1018', 21, '#ffc680')
    b += palm(150, 1140, 780, .05, '#170c10', '#22121a', '#170c10', 21) + palm(1650, 1150, 720, -.03, '#170c10', '#22121a', '#170c10', 22); o = ''
    return b, dict(font='league-gothic', t=['VIETNAM'], box=[(200, 352, 1560, 840)], warp='plain', k=0, van=(880, 1560), depth=.11, side=('#5c1016', '#16060a'), edge='#ffeccb', line='#16060a', track=.04), script('Greetings from', 'kaushan-script', 470, 280, 160, '#ffeccb', '#2a0c12', -5), o
# ---------- sheets ----------
def svg(body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs>{"".join(G)}<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter><filter id="paint" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="7"/></filter><clipPath id="in"><rect x="{B}" y="{B}" width="{W - 2 * B}" height="{H - 2 * B}"/></clipPath></defs>{body}</svg>'
def make(name, out):
    G.clear(); b, L, greet, over = CARDS[name](); paper = rect(0, 0, W, H, '#f3ecd9' if name != 'ARGENTIA' else '#f4f3ef'); ps, mask, front = [], '', ''
    if L:
        for t, bx in zip(L['t'], L['box']): ps += place(outline(L['font'], t, L.get('track', .015)), bx, L['warp'], L['k'])
        d = path(ps); front = f'<path d="{d}" transform="translate(10 16)" fill="#000" opacity=".28" filter="url(#soft)"/>' + block(ps, L['van'], L['depth'], *L['side']) + f'<path d="{d}" fill="{L["edge"]}" stroke="{L["line"]}" stroke-width="25" stroke-linejoin="round"/><path d="{d}" fill="{L["edge"]}" stroke="{L["edge"]}" stroke-width="15" stroke-linejoin="round"/>'; mask = f'<path d="{d}" fill="#fff" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'
        if L.get('cap'): greet += f'<g font-family="josefin-sans" font-weight="700" font-size="92" letter-spacing="34" text-anchor="middle"><text x="{W / 2 + 17}" y="1012" fill="{L["line"]}" stroke="{L["line"]}" stroke-width="22" stroke-linejoin="round">{L["cap"]}</text><text x="{W / 2 + 17}" y="1012" fill="{L["edge"]}">{L["cap"]}</text></g>'
    if L and L.get('solid'): over, front, mask = front + f'<path d="{d}" fill="#f7f1de"/>', '', rect(0, 0, W, H, '#fff')
    ins = lambda s: f'<g clip-path="url(#in)">{s}</g>'
    open(f'{out}/{name}_bg.svg', 'w').write(svg(paper + ins(f'<g filter="url(#paint)">{b}</g>' + front))); open(f'{out}/{name}_ov.svg', 'w').write(svg(ins(over + greet))); open(f'{out}/{name}_mk.svg', 'w').write(svg(rect(0, 0, W, H, '#000') + ins(mask)))
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in (sys.argv[2].split(',') if len(sys.argv) > 2 else CARDS): make(n, out); print(n, end=' ', flush=True)
    print()
