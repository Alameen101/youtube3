# Our own drawings for Video 14, in the painted look of the postcards (vector, drawn by code): the crater near Naples, the mountain at Cubi Point, two flagpoles,
# the map of the Pacific, the year of fog, the page of the rule book, the ask card, the small print, the magnifying glass, holes and patches, the end card.
# Usage: python3 draw.py OUT_DIR PACIFIC_JSON [NAMES]   then art/shot.js turns the SVG files of OUT_DIR/list.txt into PNG (see draw.sh)
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cards as C
from cards import rect, el, poly, line, grad, hills, cloud, water, palm, rough, script, gull, sun
OUT = {}
def pic(w, h, vb=None, pw=None, ph=None):
    def deco(f): OUT[f.__name__] = (f, w, h, vb or (0, 0, w, h), pw or w, ph or h); return f
    return deco
def paint(s, k=7): return f'<g filter="url(#paint)">{s}</g>'
def doc(body, vb, extra=''): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}"><defs>{"".join(C.G)}<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="5"/></filter><filter id="blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="16"/></filter><filter id="paint" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="7"/></filter><filter id="pap" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5" result="n"/><feColorMatrix in="n" values="0 0 0 0 .36 0 0 0 0 .28 0 0 0 0 .18 .22 .22 .22 0 -.26"/></filter><filter id="stain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".006" numOctaves="3" seed="8" result="n"/><feColorMatrix in="n" values="0 0 0 0 .55 0 0 0 0 .42 0 0 0 0 .25 .5 .4 0 0 -.38"/></filter><filter id="ink" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".06" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="4" result="d"/><feColorMatrix in="n" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -5 3.5" result="h"/><feComposite in="d" in2="h" operator="in"/></filter>{extra}</defs>{body}</svg>'
def txt(x, y, s, font, size, fill, anchor='middle', sp=0, edge=None, ew=0, rot=None, op=1):
    a = f'font-family="{font}" font-size="{size}" letter-spacing="{sp}" text-anchor="{anchor}" opacity="{op}"' + (f' transform="rotate({rot} {x} {y})"' if rot else ''); e = f'<text x="{x}" y="{y}" {a} fill="{edge}" stroke="{edge}" stroke-width="{ew}" stroke-linejoin="round">{s}</text>' if edge else ''; return e + f'<text x="{x}" y="{y}" {a} fill="{fill}">{s}</text>'
def paper(w, h, c='#f1e8d2', x=0, y=0): return rect(x, y, w, h, c) + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" filter="url(#stain)" opacity=".5"/><rect x="{x}" y="{y}" width="{w}" height="{h}" filter="url(#pap)" opacity=".55"/>'
# ---------- Naples: a park in the crater of a sleeping volcano ----------
@pic(4800, 2700)
def crater():
    r = np.random.default_rng(6); cx, cy, rx, ry = 2400, 1500, 1620, 560; fx, fy, fw, fh = 2400, 1670, 1130, 330; b = rect(0, 0, 4800, 1100, grad([(0, '#3f9bd8'), (.6, '#a9dcef'), (1, '#fbeccb')])) + cloud(900, 330, 900, 12) + cloud(3000, 240, 760, 14) + cloud(4300, 430, 640, 16)
    v = lambda t: np.interp(t, [0, .12, .26, .36, .42, .47, .54, .60, .70, .84, 1], [0, .12, .46, .82, .97, .90, .62, .74, .44, .15, 0]); b += hills(900, 470, grad([(0, '#7a6a8e'), (.45, '#7f86a6'), (1, '#8fb0b8')]), 21, 3100, 4700, 1, .5, 920, v, '#cbbfd0') + water(880, 2150, '#2a9ac0', '#0f5a88', 7, '#f3fdff', 0, 4800, 360)
    for i in range(70): x = 180 + i * 27 + r.uniform(-7, 7); h = r.uniform(18, 52); b += rect(round(x), round(905 - h), 26, round(h) + 6, r.choice(['#fbe3b4', '#f2b98c', '#f7d0a8', '#e99a78', '#fff2d8'])) + rect(round(x) + 7, round(912 - h), 5, 8, '#5a6a80')
    # the outside of the cone
    a = np.linspace(0, 2 * np.pi, 361); R = rough(5, 257, .5, 1); wob = np.interp(a, np.linspace(0, 2 * np.pi, 257), np.r_[R[:-1], R[0]]); ex, ey = cx + rx * (1 + .03 * (wob - .5)) * np.cos(a), cy + ry * np.sin(a) - 120 * (wob - .3) * (np.sin(a) < .2) - 30 * wob; b += poly([(-200, 2760), (-60, 2000), (380, 1660), (cx - rx, cy - 10)] + list(zip(ex[180:361], ey[180:361])) + [(4420, 1640), (4880, 1980), (5000, 2760)], grad([(0, '#8aa35a'), (.5, '#6f9048'), (1, '#41682f')]))
    for i in range(210):
        q = r.uniform(.04, .96) * np.pi; x0, y0 = cx + rx * 1.01 * math.cos(q), cy + ry * 1.02 * math.sin(q); l = r.uniform(160, 620); dx = (x0 - cx) * .30 * l / 400; b += line([(x0 + dx * .1, y0 + 30), (x0 + dx * .5 + r.uniform(-20, 20), y0 + l * .5), (x0 + dx, y0 + l)], r.choice(['#55783a', '#9db66a', '#4b6e34', '#86a454']), r.uniform(5, 15), opacity=.5)
    # inside: wall, floor
    b += poly(list(zip(ex, ey)), grad([(0, '#7c5f46'), (.35, '#5f7a42'), (1, '#4f8040')])) + poly(list(zip(ex[180:361], ey[180:361])) + [(fx + fw * 1.06, fy), (fx, fy - fh * 1.1), (fx - fw * 1.06, fy)], grad([(0, '#8d6d50'), (.5, '#6d7f48'), (1, '#4c7a3c')]))
    b += poly([(cx - rx, cy)] + list(zip(ex[180:262], ey[180:262])) + [(fx - fw * .2, fy - fh), (fx - fw * .98, fy - 20), (fx - fw * 1.02, fy + 90)], '#26402a', opacity=.34)
    for i in range(60): q = np.pi + r.uniform(.03, .97) * np.pi; x0, y0 = cx + rx * .985 * math.cos(q), cy + ry * .97 * math.sin(q); b += line([(x0, y0), (lerp(x0, fx, .16) + r.uniform(-14, 14), lerp(y0, fy, .38)), (lerp(x0, fx, .26), lerp(y0, fy, .70))], r.choice(['#4f3a2a', '#a98c66', '#3f5c33']), r.uniform(5, 13), opacity=.42)
    b += el(fx, fy, fw, fh, grad([(0, '#79b04c'), (1, '#5b9a3e')])) + el(fx, fy, fw, fh, 'none', stroke='#a7cf6b', stroke_width=12, opacity=.6)
    for k in range(9): b += f'<path d="M{fx - fw * .96 + k * 250:.0f} {fy - 20} q 120 {60 + 16 * k} 60 {200}" stroke="#8fc45a" stroke-width="46" fill="none" opacity=".20"/>'
    # a ball field, a pool, a golf green, a road with cars, tables
    bx, by = 2160, 1700; b += f'<path d="M{bx} {by + 120} L{bx + 330} {by - 20} A 420 150 0 0 0 {bx - 330} {by - 20} Z" fill="#8cc35c"/><path d="M{bx} {by + 120} L{bx + 170} {by + 46} L{bx} {by - 30} L{bx - 170} {by + 46} Z" fill="#c98d56"/><path d="M{bx} {by + 96} L{bx + 116} {by + 46} L{bx} {by - 6} L{bx - 116} {by + 46} Z" fill="#84bb55"/><path d="M{bx} {by + 120} L{bx + 330} {by - 20} M{bx} {by + 120} L{bx - 330} {by - 20}" stroke="#ffffff" stroke-width="7"/>' + ''.join(rect(bx + dx - 11, by + dy - 6, 22, 13, '#ffffff') for dx, dy in ((0, 112), (160, 46), (0, -24), (-160, 46))) + el(bx, by + 44, 24, 10, '#b27743')
    b += f'<path d="M2760 1610 l190 -26 l60 44 l-196 30 Z" fill="#48b8dc" stroke="#ffffff" stroke-width="12"/><path d="M2810 1622 q40 -10 80 0 t 80 -6" stroke="#dff6ff" stroke-width="5" fill="none"/>' + el(2880, 1820, 180, 52, '#93cf5d') + el(2990, 1836, 60, 18, '#f0dca0') + line([(2850, 1816), (2850, 1716)], '#fff8e8', 7) + poly([(2850, 1716), (2912, 1738), (2850, 1758)], '#d8332c')
    b += f'<path d="M1330 1640 C 1560 1560 1900 1590 2420 1560 C 2760 1540 3100 1530 3440 1600" stroke="#d9cfb4" stroke-width="26" fill="none"/>'
    for x, y, c in ((1560, 1586, '#c43a2c'), (1690, 1578, '#2f6fa8'), (1810, 1578, '#f4f0e0'), (2590, 1548, '#e0b23a'), (2700, 1544, '#4b8a5a')): b += f'<g transform="translate({x} {y})"><rect x="-36" y="-20" width="72" height="22" rx="8" fill="{c}"/><path d="M-22 -20 L-12 -36 L16 -36 L26 -20Z" fill="{c}"/><path d="M-15 -21 L-9 -32 L0 -32 L0 -21Z M4 -21 L4 -32 L13 -32 L19 -21Z" fill="#cfe6ef"/><circle cx="-20" cy="3" r="8" fill="#26292c"/><circle cx="20" cy="3" r="8" fill="#26292c"/></g>'
    for x, y in ((1620, 1760), (1740, 1830), (1510, 1700), (1840, 1890), (2560, 1900), (2680, 1938), (2420, 1950), (3080, 1700)): b += el(x + 8, y + 30, 54, 13, '#3d6b2d', opacity=.5) + f'<path d="M{x - 42} {y} L{x + 34} {y - 12} L{x + 50} {y + 8} L{x - 28} {y + 22}Z" fill="#f7f2e4"/><path d="M{x - 24} {y - 3} L{x - 10} {y + 19} M{x - 2} {y - 6} L{x + 12} {y + 15} M{x + 18} {y - 9} L{x + 33} {y + 11} M{x - 36} {y + 10} L{x + 43} {y - 2}" stroke="#d2403a" stroke-width="6"/><path d="M{x - 28} {y + 22} l0 14 M{x + 46} {y + 8} l0 14" stroke="#6b4a30" stroke-width="6"/>'
    b += line(list(zip(ex[3:178], ey[3:178] + 4)), '#b9cf7a', 26, opacity=.55)
    T = []
    for i in range(230):
        q = r.uniform(0, 2 * np.pi); k = r.uniform(.93, 1.30) if math.sin(q) < .15 else r.uniform(.90, 1.02); x, y = fx + fw * k * math.cos(q), fy + fh * k * math.sin(q)
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < .93: T.append((y, x, r.uniform(.7, 1.25) * (.62 + .55 * (y - 1200) / 800), r.integers(3)))
    for y, x, s, k in sorted(T):
        g1, g2 = (('#2f7445', '#4b9253'), ('#276038', '#3f8a4c'), ('#3c7d3c', '#67a650'))[k]; h = 92 * s; b += el(x + 20 * s, y + 4, 46 * s, 12 * s, '#26472a', opacity=.45) + line([(x, y), (x, y - h)], '#5f4028', 8 * s) + el(x, y - h, 56 * s, 32 * s if k < 2 else 48 * s, g1) + el(x - 12 * s, y - h - 9 * s, 34 * s, 17 * s, g2)
    for i in range(70): q = r.uniform(.03, .97) * np.pi; x, y = cx + rx * r.uniform(1.0, 1.10) * math.cos(q), cy + ry * r.uniform(1.03, 1.32) * math.sin(q); s = r.uniform(1.0, 1.7); b += line([(x, y), (x, y - 92 * s)], '#5f4028', 8 * s) + el(x, y - 92 * s, 58 * s, 33 * s, '#2b6a3e') + el(x - 12 * s, y - 102 * s, 35 * s, 17 * s, '#4b9253')
    return paint(b)
def lerp(a, b, t): return a + (b - a) * t
# ---------- Cubi Point: the mountain that was in the way ----------
MX = 1120
def _ridge():
    t = np.linspace(0, 1, 300); R = rough(33, 257, .5); k = np.interp(t, [0, .10, .24, .38, .48, .56, .66, .78, .90, 1], [0, .16, .52, .86, 1, .95, .70, .42, .14, 0]); return 330 + 1660 * t, 900 - 620 * k - 60 * np.interp(t, np.linspace(0, 1, 257), R) * np.sin(np.pi * t)
def _mount(half, whole=False):
    x, y = _ridge(); r = np.random.default_rng(12); cut = [(MX + 9 * math.sin(k * 1.7) + 5 * (k % 2), 900 - 64 * k) for k in range(11)]; ix = np.searchsorted(x, MX); top = y[ix]; cut = [(a, b) for a, b in cut if b > top + 20] + [(MX, top)]; L = list(zip(x[:ix], y[:ix])) + cut[::-1] + [(MX, 930), (330, 930)]; Rr = cut + list(zip(x[ix:], y[ix:])) + [(1990, 930), (MX, 930)]; P = L if half == 'l' else Rr; g = grad([(0, '#5ea257'), (.55, '#3c8049'), (1, '#2b6640')]); i = f'mc{half}'; C.G.append(f'<clipPath id="{i}"><path d="M{"L".join(f"{a:.1f} {b:.1f}" for a, b in P)}Z"/></clipPath>'); s = poly(P, g)
    for _ in range(190): q = r.uniform(.03, .97); j = int(q * 299); yy = y[j] + r.uniform(8, .8 * (930 - y[j])); xx = x[j] + r.uniform(-20, 20); l = r.uniform(40, 150); s += line([(xx, yy), (xx + (l * .35 if q > .48 else -l * .35), yy + l)], r.choice(['#2f6b40', '#78b866', '#255836', '#8cc56f']), r.uniform(5, 14), opacity=.45)
    for _ in range(150): q = r.uniform(.05, .95); j = int(q * 299); yy = y[j] + r.uniform(10, .9 * (930 - y[j])); s += el(x[j], yy, r.uniform(12, 24), r.uniform(9, 17), r.choice(['#2c7043', '#3f8a4c', '#5da458']))
    w = 74 if half == 'l' else 44; e = [(a + (-w if half == 'l' else w) * (.75 + .25 * math.sin(k * 2.2)) * min(1, .25 + (900 - (top if b <= top else b) + 60) and (b - top) / 330 + .12), b) for k, (a, b) in enumerate(cut)]; s += '' if whole else poly(cut + e[::-1], grad([(0, '#c98a52'), (1, '#8a5632')])) + ''.join(line([(a, b - 20), (c, d - 16)], k, 7, opacity=.7) for (a, b), (c, d), k in zip(cut, e, ['#e0ab72', '#6f4226'] * 8)); return paint(f'<g clip-path="url(#{i})">{s}</g>')
@pic(2400, 1350)
def mt_back():
    b = rect(0, 0, 2400, 820, grad([(0, '#3fa6b8'), (.5, '#a8e0d2'), (1, '#fff0c8')])) + cloud(480, 210, 560, 51) + cloud(1750, 160, 640, 53) + cloud(2220, 330, 380, 55) + hills(800, 250, '#7fb0a4', 23, 0, 2400, 1, .5, 830) + hills(820, 150, '#5c9a80', 25, 0, 2400, 1, .5, 840) + water(800, 1350, '#2fb3aa', '#0c6a80', 9, '#eafff8', 0, 2400, 260)
    b += poly([(0, 900), (330, 872), (1180, 880), (1260, 930), (1180, 1010), (620, 1060), (0, 1080)], grad([(0, '#7fae5a'), (1, '#b99a5e')])) + palm(150, 1060, 360, .10, seed=3) + palm(330, 1040, 270, -.12, seed=5); return paint(b)
@pic(2400, 1350)
def mt_left(): return _mount('l')
@pic(2400, 1350)
def mt_right(): return _mount('r')
@pic(2400, 1350)
def mt_whole(): return _mount('l', True) + _mount('r', True)
@pic(2400, 1350)
def mt_strip():
    g = poly([(560, 872), (1180, 872), (2330, 902), (2360, 960), (2290, 1040), (1240, 1046), (560, 1010)], grad([(0, '#a9a06a'), (1, '#c8a468')])) + poly([(560, 1008), (1240, 1044), (2290, 1038), (2360, 960), (2364, 990), (2294, 1076), (1240, 1084), (560, 1044)], '#8a6238'); s = poly([(600, 906), (2250, 934), (2262, 994), (600, 978)], '#565c60') + ''.join(poly([(650 + 130 * k, 938 + 1.9 * k), (720 + 130 * k, 939 + 1.9 * k), (720 + 130 * k, 947 + 2.0 * k), (650 + 130 * k, 946 + 2.0 * k)], '#f6f2e2') for k in range(12)) + ''.join(rect(2200, 940 + 9 * k, 44, 5, '#f6f2e2') for k in range(6)); return paint(g + s)
@pic(460, 220)
def dozer(): return '<g transform="translate(30 20)"><rect x="70" y="120" width="230" height="56" rx="28" fill="#2c2f31"/>' + ''.join(f'<circle cx="{100 + 42 * k}" cy="148" r="16" fill="#6b6f70"/>' for k in range(5)) + '<path d="M92 118 L96 66 L200 62 L214 118Z" fill="#f0b323"/><path d="M200 62 L286 84 L292 118 L206 118Z" fill="#d99a16"/><path d="M104 66 L108 10 L190 10 L194 64Z" fill="none" stroke="#3a3d3f" stroke-width="9"/><rect x="98" y="2" width="102" height="14" rx="5" fill="#f0b323"/><path d="M262 84 L262 40" stroke="#3a3d3f" stroke-width="11"/><path d="M300 126 L352 130" stroke="#3a3d3f" stroke-width="13"/><path d="M346 76 C 366 104 366 150 344 184 L364 184 C 388 150 388 104 366 76Z" fill="#c8881a"/></g>'
# ---------- Rota: two poles, one flag ----------
@pic(1920, 1080)
def poles():
    b = rect(0, 0, 1920, 1080, grad([(0, '#1d6fb8'), (.6, '#7cc0e6'), (1, '#ffe7b8')])) + cloud(330, 300, 460, 61) + cloud(1500, 190, 560, 63) + cloud(960, 560, 380, 65); wh, sh, rf = '#fff7e6', '#e2c9a4', '#b5462b'
    b += rect(-20, 850, 1960, 240, wh) + rect(-20, 850, 1960, 26, sh) + poly([(-30, 852), (20, 806), (1900, 806), (1950, 852)], rf) + ''.join(line([(20 + 38 * k, 808), (4 + 39 * k, 850)], '#8d3420', 5, opacity=.5) for k in range(50)) + ''.join(f'<path d="M{150 + 232 * k} 1080 v-90 a46 46 0 0 1 92 0 v90Z" fill="#31566e"/><path d="M{150 + 232 * k} 1080 v-90 a46 46 0 0 1 92 0" fill="none" stroke="{sh}" stroke-width="12"/>' for k in range(8))
    b = paint(b)
    for x in (560, 1230): b += rect(x - 9, 96, 18, 756, grad([(0, '#ffffff'), (.5, '#e8edf0'), (1, '#9fb0ba')], x1=0, x2=1, y2=0)) + el(x, 88, 19, 19, '#e9b93c') + el(x - 6, 82, 6, 6, '#fff3c0') + line([(x + 15, 112), (x + 19, 480), (x + 15, 800)], '#f7f2e2', 4) + rect(x - 34, 800, 68, 14, '#8a97a0')
    return b
@pic(760, 506)
def flag_es(): return rect(0, 0, 760, 506, '#c8202c') + rect(0, 126, 760, 254, '#f6bd16')
@pic(950, 500)
def flag_us():
    h = 500 / 13; s = rect(0, 0, 950, 500, '#ffffff') + ''.join(rect(0, round(i * h, 1), 950, round(h, 1), '#b22234') for i in range(0, 13, 2)) + rect(0, 0, 380, round(7 * h, 1), '#2b3360'); star = lambda x, y, r: poly([(x + (r if k % 2 == 0 else r * .40) * math.sin(k * math.pi / 5), y - (r if k % 2 == 0 else r * .40) * math.cos(k * math.pi / 5)) for k in range(10)], '#ffffff')
    for r in range(9):
        for c in range(6 if r % 2 == 0 else 5): s += star(380 / 12 * (1 + 2 * c + r % 2), 7 * h / 10 * (r + 1), 15.5)
    return s
# ---------- the map ----------
LON0, LON1, MW = 118.0, 248.0, 2400
def mer(lat): return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
def xy(lon, lat): k = MW / math.radians(LON1 - LON0); return (math.radians(lon - LON0) * k, 1235 - (mer(lat) - mer(4)) * k)
PAC = None
@pic(2400, 1350)
def map_():
    b = rect(0, 0, 2400, 1350, grad([(0, '#3f9dbb'), (.5, '#2b86a8'), (1, '#1f6c92')])); r = np.random.default_rng(4)
    for _ in range(330): x, y, l = r.uniform(0, 2400), r.uniform(0, 1350), r.uniform(26, 90); b += f'<path d="M{x:.0f} {y:.0f} q {l / 4:.0f} -7 {l / 2:.0f} 0 t {l / 2:.0f} 0" fill="none" stroke="#dff4f6" stroke-width="3.2" opacity="{r.uniform(.10, .26):.2f}" stroke-linecap="round"/>'
    for lon in range(120, 250, 10): x = xy(lon, 0)[0]; b += line([(x, 0), (x, 1350)], '#ffffff', 2, opacity=.16)
    for lat in range(0, 71, 10): y = xy(150, lat)[1]; b += line([(0, y), (2400, y)], '#ffffff', 2, opacity=.16)
    d = ''.join('M' + 'L'.join('%.1f %.1f' % xy(a, max(-8, min(74, c))) for a, c in p) + 'Z' for p in PAC if len(p) > 5); b += f'<path d="{d}" fill="none" stroke="#bfe8ea" stroke-width="26" stroke-linejoin="round" opacity=".30"/><path d="{d}" fill="none" stroke="#dff6f0" stroke-width="12" stroke-linejoin="round" opacity=".55"/><path d="{d}" fill="{grad([(0, "#f4edd8"), (.35, "#dcd59a"), (1, "#a9bd6c")], y2=1)}" stroke="#7a6a3c" stroke-width="3.5" stroke-linejoin="round"/>'
    x, y = xy(182.65, 28.2); b += el(x, y, 46, 30, '#8fe0d6', opacity=.75) + el(x - 12, y + 3, 9, 6, '#f6e6b0') + el(x + 11, y + 4, 13, 7, '#f6e6b0'); return b
# ---------- the year of fog ----------
def days():
    """places of the 365 days on the picture: 12 months in 4 columns"""
    out = []; m = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31); wd = 4
    for k, n in enumerate(m):
        x0, y0 = 118 + (k % 4) * 432, 252 + (k // 4) * 262
        for d in range(n): q = d + wd; out.append((x0 + (q % 7) * 53, y0 + (q // 7) * 33, k, d + 1))
        wd = (wd + n) % 7
    return out
@pic(1920, 1080)
def year():
    b = paper(1920, 1080, '#f3ecd8') + txt(960, 142, 'ONE YEAR IN ARGENTIA', 'league-gothic', 112, '#2c4a5c', sp=9); N = 'JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER'.split()
    for k, n in enumerate(N): x0, y0 = 118 + (k % 4) * 432, 252 + (k // 4) * 262; b += txt(x0 - 14, y0 - 32, n, 'josefin-sans', 27, '#b0402e', 'start', 3)
    for x, y, k, d in days(): b += txt(x + 8, y + 9, d, 'josefin-sans', 25, '#33424c')
    return b
# ---------- the page of the rule book ----------
@pic(2400, 1350)
def rule():
    b = paper(2400, 1350, '#efe8d6'); T = lambda y, q, sz=96, f='#23262b', x=210: txt(x, y, q, 'special-elite', sz, f, 'start', 0)
    return b + T(230, 'NAVY PERSONNEL MANUAL, 1306-102', 56, '#7d3a2c') + line([(210, 272), (1400, 272)], '#7d3a2c', 5) + T(430, 'Overseas Remote Land-Based Sea Duty', 84) + T(620, '&#8230; credited as sea duty', 104, '#6a6c70') + T(760, 'for rotational purposes only', 104, '#6a6c70') + T(900, 'due to the relative undesirability', 104) + T(1040, 'of the geographic area.', 104)
# ---------- your card ----------
@pic(1760, 1120)
def ask():
    c = '#23566e'; b = paper(1760, 1120, '#f6efdc') + txt(880, 116, 'POST CARD', 'playfair-display', 74, c, sp=18) + line([(1168, 176), (1168, 1000)], c, 4) + ''.join(line([(70, y), (1110, y)], c, 5) for y in (404, 674, 944, 1056)) + txt(74, 262, 'MY FIRST BASE', 'josefin-sans', 50, '#b0402e', 'start', 6) + txt(74, 536, 'THE YEAR', 'josefin-sans', 50, '#b0402e', 'start', 6) + txt(74, 806, 'THE CARD SAID', 'josefin-sans', 50, '#b0402e', 'start', 6)
    b += f'<rect x="1462" y="58" width="226" height="278" fill="none" stroke="{c}" stroke-width="5" stroke-dasharray="14 10"/>' + ''.join(txt(1575, 150 + 52 * k, s, 'josefin-sans', 39, c, sp=2) for k, s in enumerate(('NO', 'STAMP', 'NEEDED'))) + txt(1220, 522, 'TO', 'josefin-sans', 42, c, 'start', 4) + ''.join(line([(1220, 560 + 112 * k), (1690, 560 + 112 * k)], c, 4) for k in range(4)); return b
# ---------- the small print on the edge of a card ----------
@pic(560, 315, (590, 812, 560, 315), 2880, 1620)
def small():
    b, L, greet, over = C.CARDS['HAWAII'](); ins = f'<g clip-path="url(#in)">{paint(b)}</g>'; C.G.append(f'<clipPath id="in"><rect x="44" y="44" width="1672" height="1032"/></clipPath>'); return rect(0, 0, 1760, 1400, '#f3ecd9') + ins + txt(880, 1106, 'VALID AS LONG AS YOU STAY', 'josefin-sans', 23, '#4b4438', sp=2.4)
@pic(1500, 1500)
def lens():
    a = grad([(0, '#fff3c0'), (.25, '#d9a441'), (.5, '#8a5a1c'), (.72, '#e8bd62'), (1, '#7a4c14')], x1=0, y1=0, x2=1, y2=1); h = grad([(0, '#2a1a12'), (.4, '#7a4a2c'), (.7, '#4a2a18'), (1, '#1c100a')], x1=0, y1=0, x2=0, y2=1)
    return f'<g transform="translate(560 560) rotate(45)"><rect x="468" y="-26" width="120" height="52" fill="{a}"/><rect x="570" y="-44" width="560" height="88" rx="44" fill="{h}"/><rect x="570" y="-48" width="54" height="96" rx="12" fill="{a}"/></g><circle cx="560" cy="560" r="446" fill="none" stroke="#3a2408" stroke-width="58"/><circle cx="560" cy="560" r="446" fill="none" stroke="{a}" stroke-width="50"/><circle cx="560" cy="560" r="428" fill="none" stroke="#fff0b8" stroke-width="4" opacity=".7"/><path d="M262 420 A 330 330 0 0 1 470 248" stroke="#ffffff" stroke-width="22" fill="none" opacity=".35" stroke-linecap="round"/>'
# ---------- holes, patches, the stamp of the post office ----------
def _tear(seed, R): r = np.random.default_rng(seed); n = 15; return [(200 + R * r.uniform(.62, 1.12) * math.cos(2 * math.pi * k / n), 200 + R * r.uniform(.62, 1.12) * math.sin(2 * math.pi * k / n)) for k in range(n)]
def _hole(seed): p = _tear(seed, 112); q = [(200 + (x - 200) * 1.22, 200 + (y - 200) * 1.22) for x, y in _tear(seed, 112)]; return poly(q, '#f6eedb') + poly(q, 'none', stroke='#b9a98a', stroke_width=3) + poly(p, grad([(0, '#1c130d'), (1, '#4a3020')])) + ''.join(line([q[k], (200 + (q[k][0] - 200) * 1.25, 200 + (q[k][1] - 200) * 1.25)], '#cdbd9c', 3) for k in range(0, 15, 3))
@pic(400, 400)
def hole1(): return _hole(3)
@pic(400, 400)
def hole2(): return _hole(8)
@pic(400, 400)
def hole3(): return _hole(15)
@pic(430, 360)
def patch():
    b = f'<rect x="18" y="24" width="400" height="326" rx="10" fill="#000" opacity=".35" filter="url(#soft)"/><rect x="10" y="10" width="404" height="330" rx="9" fill="{grad([(0, "#b9c4ca"), (.5, "#87949c"), (1, "#a7b3b9")], x2=1)}"/><rect x="16" y="16" width="392" height="318" rx="7" fill="none" stroke="#dfe7ea" stroke-width="3" opacity=".7"/>'; return b + ''.join(el(x + 2, y + 3, 10, 10, '#4a555b') + el(x, y, 9.5, 9.5, '#c9d3d8') + el(x - 3, y - 3, 3.5, 3.5, '#ffffff') for k in range(6) for x, y in ((40 + 69 * k, 38), (40 + 69 * k, 312))) + ''.join(el(x + 2, y + 3, 10, 10, '#4a555b') + el(x, y, 9.5, 9.5, '#c9d3d8') + el(x - 3, y - 3, 3.5, 3.5, '#ffffff') for k in range(1, 4) for x, y in ((40, 38 + 68 * k), (385, 38 + 68 * k)))
@pic(1100, 420)
def rts(): c = '#b81f26'; return f'<g filter="url(#ink)"><rect x="22" y="22" width="1056" height="376" rx="18" fill="none" stroke="{c}" stroke-width="20"/><rect x="50" y="50" width="1000" height="320" rx="8" fill="none" stroke="{c}" stroke-width="7"/>' + txt(550, 196, 'RETURN TO', 'league-gothic', 158, c, sp=14) + txt(550, 342, 'SENDER', 'league-gothic', 158, c, sp=42) + '</g>'
# ---------- rubber stamps that fall on the first card ----------
def _rubber(w, h, c, rows): return f'<rect x="14" y="14" width="{w - 28}" height="{h - 28}" rx="20" fill="#fbf6e6" fill-opacity=".86"/><g filter="url(#ink)"><rect x="20" y="20" width="{w - 40}" height="{h - 40}" rx="16" fill="none" stroke="{c}" stroke-width="18"/><rect x="46" y="46" width="{w - 92}" height="{h - 92}" rx="6" fill="none" stroke="{c}" stroke-width="6"/>' + ''.join(txt(w / 2, y, q, 'league-gothic', z, c, sp=sp) for q, y, z, sp in rows) + '</g>'
@pic(1040, 470)
def st_year(): return _rubber(1040, 470, '#173a92', [('1 YEAR', 236, 200, 20), ('ON DRY LAND', 400, 158, 14)])
@pic(1000, 330)
def st_noship(): return _rubber(1000, 330, '#c4161f', [('NO SHIP', 256, 232, 26)])
@pic(1300, 330)
def st_novn(): return _rubber(1300, 330, '#c4161f', [('NO VIETNAM', 256, 232, 22)])
# ---------- more cards to write on ----------
def _back(c, title, right=True): return paper(1760, 1120, '#f6efdc') + txt(880, 116, title, 'playfair-display', 74, c, sp=18) + (line([(1168, 176), (1168, 1000)], c, 4) if right else '')
def _field(c, rows): return f'<rect x="1462" y="58" width="226" height="278" fill="none" stroke="{c}" stroke-width="5" stroke-dasharray="14 10"/>' + ''.join(txt(1575, 150 + 52 * k, s, 'josefin-sans', 39, c, sp=2) for k, s in enumerate(rows))
def _to(c): return txt(1220, 522, 'TO', 'josefin-sans', 42, c, 'start', 4) + ''.join(line([(1220, 560 + 112 * k), (1690, 560 + 112 * k)], c, 4) for k in range(4))
@pic(1760, 1120)
def ask2():
    c, r = '#7a3b22', '#23566e'; sq = lambda x, q: f'<rect x="{x}" y="318" width="92" height="92" fill="#fffaf0" stroke="{c}" stroke-width="7"/>' + txt(x + 122, 392, q, 'josefin-sans', 76, c, 'start', 5)
    return _back(c, 'WITNESS CARD') + txt(74, 262, 'DID YOU SEE THE SIGN?', 'josefin-sans', 50, r, 'start', 5) + sq(78, 'YES') + sq(560, 'NO') + txt(74, 622, 'ON WHICH STREET?', 'josefin-sans', 50, r, 'start', 5) + line([(70, 790), (1110, 790)], c, 5) + line([(70, 950), (1110, 950)], c, 5) + _field(c, ('NO', 'STAMP', 'NEEDED')) + _to(c)
@pic(1760, 1120)
def quote():
    c = '#2f5d4a'; C.G.append('<path id="qa" d="M1242 268 A 116 116 0 0 1 1474 268"/>'); k = '#2b3440'
    st = f'<g transform="rotate(3 1575 200)"><rect x="1458" y="56" width="236" height="288" fill="#fffdf5"/>' + ''.join(el(1458 + 23.6 * j, y, 8, 8, '#efe6d0') for j in range(11) for y in (56, 344)) + ''.join(el(x, 56 + 24 * j, 8, 8, '#efe6d0') for j in range(13) for x in (1458, 1694)) + rect(1476, 74, 200, 252, '#c8692c') + el(1576, 168, 54, 54, '#f6d27a') + poly([(1476, 326), (1476, 250), (1540, 210), (1590, 246), (1640, 206), (1676, 236), (1676, 326)], '#7c3d1c') + txt(1576, 312, 'AIR MAIL', 'josefin-sans', 30, '#fff6df', sp=3) + '</g>'
    mark = f'<g filter="url(#ink)" opacity=".85" transform="rotate(-9 1358 268)"><circle cx="1358" cy="268" r="150" fill="none" stroke="{k}" stroke-width="7"/><circle cx="1358" cy="268" r="98" fill="none" stroke="{k}" stroke-width="4"/><text font-family="josefin-sans" font-size="33" letter-spacing="5" fill="{k}"><textPath href="#qa" startOffset="50%" text-anchor="middle">ASMARA</textPath></text>' + txt(1358, 284, '1966', 'josefin-sans', 60, k, sp=2) + '</g>'
    return _back(c, 'POST CARD') + _to(c) + txt(1338, 548, 'Steel', 'zeyada', 104, '#1c244e', 'start') + txt(1262, 660, 'and Strategy', 'zeyada', 96, '#1c244e', 'start') + st + mark
@pic(1760, 1120)
def plain_back():
    c = '#3b4650'; return paper(1760, 1120, '#efe6cf') + txt(880, 150, 'OFFICIAL BUSINESS', 'league-gothic', 104, c, sp=16) + line([(110, 196), (1650, 196)], c, 6) + line([(110, 210), (1650, 210)], c, 2) + txt(880, 520, 'YOUR NEXT ORDERS', 'special-elite', 148, '#1f2226', sp=2) + txt(880, 760, 'turn over', 'special-elite', 92, '#a02a24', sp=4) + line([(620, 850), (1120, 850), (1060, 812)], '#a02a24', 8) + line([(1120, 850), (1060, 888)], '#a02a24', 8)
@pic(600, 600)
def kwmark():
    c = '#22314f'; C.G.append('<path id="ka" d="M88 300 A 212 212 0 0 1 512 300"/><path id="kb" d="M46 300 A 254 254 0 0 0 554 300"/>'); leaf = ''.join(f'<path d="M300 268 q {dx * .5:.0f} {-46 + abs(dx) * .12:.0f} {dx} {dy} q {-dx * .42:.0f} {-22:.0f} {-dx} {-dy}Z" fill="{c}"/>' for dx, dy in ((-112, 26), (112, 26), (-96, -30), (96, -30), (-44, 66), (48, 64), (-30, -62), (34, -60)))
    return f'<g filter="url(#ink)"><circle cx="300" cy="300" r="282" fill="none" stroke="{c}" stroke-width="15"/><circle cx="300" cy="300" r="176" fill="none" stroke="{c}" stroke-width="8"/><text font-family="josefin-sans" font-size="76" letter-spacing="10" fill="{c}"><textPath href="#ka" startOffset="50%" text-anchor="middle">KEY WEST</textPath></text><text font-family="josefin-sans" font-size="60" letter-spacing="10" fill="{c}"><textPath href="#kb" startOffset="50%" text-anchor="middle">FLORIDA</textPath></text>{leaf}<path d="M292 262 Q 316 350 286 430 L 312 430 Q 332 350 308 262Z" fill="{c}"/><path d="M196 434 q 52 -30 104 -4 q 52 -26 104 4" fill="none" stroke="{c}" stroke-width="12"/></g>'
# ---------- the end card ----------
def _end(part):
    c = '#23566e'; r = '#b0402e'; b = paper(1920, 1080, '#f4ecd8') + f'<rect x="26" y="26" width="1868" height="1028" fill="none" stroke="{c}" stroke-width="5"/><rect x="40" y="40" width="1840" height="1000" fill="none" stroke="{r}" stroke-width="3"/>'
    x0, y0, x1, y1 = 905, 118, 1799, 621; m = 34; n1, n2 = 24, 14; dx, dy = (x1 - x0 + 2 * m) / n1, (y1 - y0 + 2 * m) / n2; b += f'<rect x="{x0 - m + 8}" y="{y0 - m + 12}" width="{x1 - x0 + 2 * m}" height="{y1 - y0 + 2 * m}" fill="#000" opacity=".30" filter="url(#soft)"/><rect x="{x0 - m}" y="{y0 - m}" width="{x1 - x0 + 2 * m}" height="{y1 - y0 + 2 * m}" fill="#fffdf5"/>' + ''.join(el(x0 - m + dx * k, y, 11, 11, '#e9dfc8') for k in range(n1 + 1) for y in (y0 - m, y1 + m)) + ''.join(el(x, y0 - m + dy * k, 11, 11, '#e9dfc8') for k in range(n2 + 1) for x in (x0 - m, x1 + m)) + rect(x0, y0, x1 - x0, y1 - y0, '#16303e')
    if part == 'paper': return b + el(481, 702, 158, 158, '#fffdf5')
    cx, cy = 481, 702; ink = '#2b3440'
    if part == 'mark':
        C.G.append(f'<path id="ta" d="M{cx - 206} {cy} A 206 206 0 0 1 {cx + 206} {cy}"/><path id="tb" d="M{cx - 244} {cy} A 244 244 0 0 0 {cx + 244} {cy}"/>'); w = ''.join(f'<path d="M{cx + 276} {cy - 92 + 46 * k} q 58 -34 116 0 t 116 0 t 116 0 t 116 0" fill="none" stroke="{ink}" stroke-width="9"/>' for k in range(5))
        return f'<g filter="url(#ink)" opacity=".88"><circle cx="{cx}" cy="{cy}" r="268" fill="none" stroke="{ink}" stroke-width="10"/><circle cx="{cx}" cy="{cy}" r="186" fill="none" stroke="{ink}" stroke-width="6"/><text font-family="josefin-sans" font-size="58" letter-spacing="10" fill="{ink}"><textPath href="#ta" startOffset="50%" text-anchor="middle">WRITE HOME</textPath></text><text font-family="josefin-sans" font-size="58" letter-spacing="10" fill="{ink}"><textPath href="#tb" startOffset="50%" text-anchor="middle">SUBSCRIBE</textPath></text>{w}</g>'
    if part == 'hand1': return txt(118, 232, 'Different orders?', 'reenie-beanie', 116, '#24406e', 'start', rot=-3)
    if part == 'hand2': return txt(140, 348, 'We have those, too.', 'reenie-beanie', 98, '#24406e', 'start', rot=-3)
    return '<path d="M596 418 C 690 462 800 440 850 352 M 804 356 L 853 347 L 861 398" fill="none" stroke="#24406e" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
@pic(1920, 1080)
def end(): return _end('paper')
@pic(1920, 1080)
def end_mark(): return _end('mark')
@pic(1920, 1080)
def end_hand1(): return _end('hand1')
@pic(1920, 1080)
def end_hand2(): return _end('hand2')
@pic(1920, 1080)
def end_arrow(): return _end('arrow')
@pic(330, 220)
def bird_u(): return '<g transform="translate(165 126)">' + _bird(-46) + '</g>'
@pic(330, 220)
def bird_m(): return '<g transform="translate(165 126)">' + _bird(-8) + '</g>'
@pic(330, 220)
def bird_d(): return '<g transform="translate(165 126)">' + _bird(34) + '</g>'
def _bird(d):
    """an albatross from the side, wings up, level or down"""
    w = lambda s: f'<path d="M{6 * s} -6 C {50 * s} {-10 + d * .5:.0f} {98 * s} {d - 18:.0f} {156 * s} {d:.0f} C {108 * s} {d + 4:.0f} {62 * s} {d * .35 + 12:.0f} {10 * s} 16Z" fill="{"#4d5660" if s > 0 else "#3c444d"}"/><path d="M{20 * s} 6 C {60 * s} {d * .4 + 2:.0f} {92 * s} {d * .8:.0f} {128 * s} {d * .97:.0f} C {96 * s} {d * .75 + 8:.0f} {58 * s} {d * .35 + 12:.0f} {20 * s} 13Z" fill="#8b959e"/>'; return w(-1) + '<path d="M-52 10 C -30 -10 20 -16 58 -8 C 74 -6 84 -2 88 4 C 74 16 30 24 -8 20 C -30 20 -44 18 -70 24Z" fill="#ffffff"/><path d="M84 0 L112 8 L84 12Z" fill="#e7a93c"/><circle cx="74" cy="0" r="4" fill="#20242a"/><path d="M60 -2 q 8 -7 18 -3" stroke="#6d757c" stroke-width="4" fill="none"/>' + w(1)
if __name__ == '__main__':
    o = sys.argv[1]; PAC = json.load(open(sys.argv[2])); os.makedirs(o, exist_ok=True); L = []
    for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else OUT): C.G.clear(); f, w, h, vb, pw, ph = OUT[n]; s = f(); open(f'{o}/{n}.svg', 'w').write(doc(s, vb)); L.append(f'{n} {pw} {ph}')
    json.dump(days(), open(f'{o}/days.json', 'w')); open(f'{o}/list.txt', 'w').write('\n'.join(L) + '\n'); print(len(L), 'drawings')
