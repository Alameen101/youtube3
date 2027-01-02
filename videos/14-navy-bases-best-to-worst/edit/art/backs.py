# The backs of the postcards (our own drawing; the lines on them are our joke and the card says so), the number stickers, the small paper strips and tags.
# Usage: python3 backs.py OUT_DIR      then shot.js
import sys, os, math, numpy as np
W, H = 1760, 1120
# card: paper, ink of the print, place and date in the postmark, postage of that year (3 cents until January 1963, 4 until January 1968, then 5), colour of the stamp, its picture
BACKS = dict(
    HAWAII=('#efe6cf', '#4c6b5a', 'HONOLULU, HAWAII', 'AUG 12', '1966', '4', '#1f7a8c', 'palm'), ROTA=('#f1e7d2', '#8a4a34', 'ROTA, SPAIN', 'SEP 1', '1965', '4', '#b8452e', 'sun'),
    NAPLES=('#ece4d2', '#3f5f7c', 'NAPLES, ITALY', 'JUL 6', '1965', '4', '#2f6f4a', 'vulcan'), KEYWEST=('#f3ead6', '#2f6f78', 'KEY WEST, FLORIDA', 'NOV 27', '1962', '3', '#b23a5a', 'fish'),
    NORFOLK=('#efe7d4', '#5b4a7a', 'NORFOLK, VIRGINIA', 'OCT 25', '1968', '5', '#35527a', 'ship'), SUBIC=('#f0e5cb', '#3c6b44', 'SUBIC BAY, P.I.', 'AUG 3', '1966', '4', '#7a5a1e', 'hill'),
    CHINALAKE=('#f2e8cf', '#7a5632', 'CHINA LAKE, CALIFORNIA', 'JUN 9', '1963', '4', '#a8642a', 'cactus'), MIDWAY=('#ecebdd', '#2f5f8a', 'MIDWAY ISLANDS', 'JUN 10', '1969', '5', '#2a5f9a', 'bird'),
    ARGENTIA=('#f4f3ef', '#8f9494', 'ARGENTIA, NFLD.', 'SEP 20', '1960', '3', '#6f7a80', 'fog'), ADAK=('#e6e0cd', '#55615c', 'ADAK, ALASKA', 'DEC 14', '1967', '4', '#3f5560', 'rain'))
ICON = dict(
    palm='<path d="M-6 92 C 2 40 10 0 4 -40" stroke="#fff" stroke-width="11" fill="none"/><path d="M4 -40 C -40 -66 -74 -40 -84 -8 C -60 -34 -30 -38 4 -40 C -20 -84 -60 -84 -78 -66 C -44 -66 -20 -56 4 -40 C 20 -88 60 -88 80 -62 C 44 -64 24 -56 4 -40 C 46 -58 80 -36 84 0 C 62 -28 36 -38 4 -40Z" fill="#fff"/><path d="M-95 92 q 48 -26 95 0 t 95 0" stroke="#fff" stroke-width="7" fill="none"/>',
    sun='<circle r="40" fill="#fff"/>' + ''.join(f'<path transform="rotate({a})" d="M0 -54 L-9 -92 L9 -92Z" fill="#fff"/>' for a in range(0, 360, 30)),
    vulcan='<path d="M-98 88 L-22 -30 L-6 -20 L10 -34 L98 88Z" fill="#fff"/><path d="M0 -46 C -16 -66 18 -72 2 -94" stroke="#fff" stroke-width="8" fill="none"/>',
    fish='<path d="M-78 10 C -40 -38 30 -40 62 0 C 30 40 -40 48 -78 10Z M-70 10 L-104 -26 L-96 10 L-104 46Z" fill="#fff"/><path d="M58 -2 L104 -20" stroke="#fff" stroke-width="7"/><path d="M-100 78 q 25 -18 50 0 t 50 0 t 50 0 t 50 0" stroke="#fff" stroke-width="6" fill="none"/>',
    ship='<path d="M-98 30 L98 30 L76 66 L-80 66Z M-40 30 L-40 4 L34 4 L34 30Z M-14 4 L-8 -46 L14 -46 L10 4Z" fill="#fff"/><path d="M54 30 L54 -62 M34 -36 L74 -36" stroke="#fff" stroke-width="6"/><path d="M-100 88 q 25 -16 50 0 t 50 0 t 50 0 t 50 0" stroke="#fff" stroke-width="6" fill="none"/>',
    hill='<path d="M-98 70 C -60 -20 -30 -60 -4 -60 L-4 70Z M14 70 L14 -20 C 40 0 70 30 98 70Z" fill="#fff"/><path d="M-98 88 L98 88" stroke="#fff" stroke-width="7"/>',
    cactus='<path d="M-14 90 L-14 -66 a14 14 0 0 1 28 0 L14 0 L34 0 L34 -32 a10 10 0 0 1 20 0 L54 20 L14 20 L14 90Z M-14 34 L-54 34 L-54 -14 a10 10 0 0 1 20 0 L-34 14 L-14 14Z" fill="#fff"/><circle cx="62" cy="-66" r="20" fill="#fff"/>',
    bird='<path d="M-104 -30 C -60 -60 -24 -30 -4 4 C 20 -36 62 -66 104 -44 C 70 -34 46 -6 26 26 C 10 44 -14 40 -26 22 C -50 -10 -74 -26 -104 -30Z" fill="#fff"/><path d="M-100 76 q 25 -18 50 0 t 50 0 t 50 0 t 50 0" stroke="#fff" stroke-width="6" fill="none"/>',
    fog=''.join(f'<path d="M{-90 + k * 7} {-56 + k * 28} q 40 -16 80 0 t 80 0" stroke="#fff" stroke-width="9" fill="none" opacity="{1 - k * .12}"/>' for k in range(6)),
    rain='<path d="M-62 0 a30 30 0 0 1 8 -58 a42 42 0 0 1 80 -6 a32 32 0 0 1 36 64Z" fill="#fff"/>' + ''.join(f'<path d="M{x} 18 l-16 50" stroke="#fff" stroke-width="7" stroke-linecap="round"/>' for x in (-46, -14, 18, 50)))
def teeth(w, h, n, m, r):
    """paper with the small half-round bites of a stamp edge"""
    d = f'M0 0 L{w} 0 L{w} {h} L0 {h}Z'; c = ''.join(f'<circle cx="{w * (i + .5) / n:.1f}" cy="{y}" r="{r}"/>' for i in range(n) for y in (0, h)) + ''.join(f'<circle cx="{x}" cy="{h * (i + .5) / m:.1f}" r="{r}"/>' for i in range(m) for x in (0, w)); return d, c
def stamp(c, icon, price, i):
    d, h = teeth(232, 284, 10, 12, 6.6); return f'<mask id="t{i}"><rect x="-20" y="-20" width="300" height="340" fill="#fff"/><g fill="#000">{h}</g></mask><g mask="url(#t{i})"><path d="{d}" fill="#fbf7ea"/><rect x="18" y="18" width="196" height="248" fill="{c}"/><rect x="26" y="26" width="180" height="232" fill="none" stroke="#fff" stroke-width="2.5" opacity=".7"/><g transform="translate(112 142) scale(.80)">{ICON[icon]}</g><text x="196" y="74" font-family="abril-fatface" font-size="50" text-anchor="end" fill="#fff">{price}¢</text><text x="117" y="246" font-family="josefin-sans" font-weight="700" font-size="23" letter-spacing="4" text-anchor="middle" fill="#fff">MAIL HOME</text></g>'
def mark(place, day, year, i, ink='#1d1f24'):
    r = 104; wav = ''.join(f'<path d="M112 {y} q 30 -20 60 0 t 60 0 t 60 0 t 60 0 t 60 0" fill="none" stroke="{ink}" stroke-width="6.5"/>' for y in (-60, -30, 0, 30, 60)); fs = 31 if len(place) < 17 else 26
    return f'<g opacity=".80" filter="url(#ink)"><circle r="{r}" fill="none" stroke="{ink}" stroke-width="6"/><circle r="{r - 42}" fill="none" stroke="{ink}" stroke-width="3.5"/><path id="c{i}" d="M{-r + 31} 0 A{r - 31} {r - 31} 0 0 1 {r - 31} 0" fill="none"/><text font-family="josefin-sans" font-weight="700" font-size="{fs}" fill="{ink}" text-anchor="middle" letter-spacing="1"><textPath href="#c{i}" startOffset="50%" textLength="{min(228, 15.2 * len(place)):.0f}">{place}</textPath></text><text y="-6" font-family="josefin-sans" font-weight="700" font-size="35" text-anchor="middle" fill="{ink}">{day}</text><text y="30" font-family="josefin-sans" font-weight="700" font-size="35" text-anchor="middle" fill="{ink}">{year}</text>{wav}</g>'
DEFS = '<defs><filter id="ink" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="3" seed="5" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5" result="d"/><feColorMatrix in="n" values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 -7 0 5.4" result="h"/><feComposite in="d" in2="h" operator="in"/></filter><filter id="pap" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".0045 .007" numOctaves="6" seed="7"/><feColorMatrix values="0 0 0 0 .45 0 0 0 0 .32 0 0 0 0 .14 1.3 0 0 0 -.56"/></filter></defs>'
def svg(b, w=W, h=H): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{DEFS}{b}</svg>'
def back(n, full=True, text=True):
    p, c, place, day, year, price, sc, ic = BACKS[n]; s = f'<rect width="{W}" height="{H}" fill="{p}"/><rect width="{W}" height="{H}" filter="url(#pap)" opacity=".17"/>'
    s += f'<g fill="{c}"><text x="{1150 if n != "ARGENTIA" else 1150}" y="112" font-family="playfair-display" font-weight="700" font-size="70" letter-spacing="15" text-anchor="end">POST CARD</text><rect x="1164" y="176" width="4" height="830"/></g><g stroke="{c}" stroke-width="3.5">' + ''.join(f'<path d="M1216 {y} L1690 {y}"/>' for y in (560, 672, 784, 896)) + '</g>'
    if text: s += f'<text x="64" y="1072" font-family="josefin-sans" font-weight="600" font-size="31" letter-spacing="3" fill="{c}">OUR JOKE, NOT A REAL CARD</text>'
    s += f'<text x="1180" y="1012" transform="rotate(-90 1204 1006)" font-family="josefin-sans" font-size="21" letter-spacing="4" fill="{c}" opacity=".9">WISH YOU WERE HERE</text>' if n != 'ADAK' else ''
    if full: s += f'<g transform="translate(1462 52) rotate(1.6)">{stamp(sc, ic, price, n)}</g><g transform="translate(1302 236) rotate(-7)">{mark(place, day, year, n)}</g>'
    return svg(s)
def seal(k, c, c2):
    n = 22; pts = ' '.join(f'{170 + r * math.cos(math.pi * i / n):.1f},{170 + r * math.sin(math.pi * i / n):.1f}' for i in range(2 * n) for r in ((160 if i % 2 == 0 else 141),)); big = 168 if k < 10 else 142
    return svg(f'<polygon points="{pts}" transform="translate(5 8)" fill="#000" opacity=".30"/><polygon points="{pts}" fill="{c}"/><circle cx="170" cy="170" r="124" fill="none" stroke="{c2}" stroke-width="5"/><text x="170" y="112" font-family="josefin-sans" font-weight="700" font-size="47" letter-spacing="3" text-anchor="middle" fill="{c2}">NO.</text><text x="170" y="242" font-family="abril-fatface" font-size="{big}" text-anchor="middle" fill="{c2}">{k}</text>', 340, 340)
def strip(w, h, seed, c='#e9dfc6', text=''):
    """a torn strip of brown paper tape"""
    r = np.random.default_rng(seed); n = 70; top = [(w * i / n, 14 + r.normal(0, 1.1)) for i in range(n + 1)]; bot = [(w * i / n, h - 14 + r.normal(0, 1.1)) for i in range(n + 1)][::-1]; rt = [(w - 12 + r.uniform(-13, 11), 14 + (h - 28) * i / 24) for i in range(1, 24)]; lf = [(12 + r.uniform(-11, 13), h - 14 - (h - 28) * i / 24) for i in range(1, 24)]; d = 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in top + rt + bot + lf) + 'Z'
    return svg(f'<clipPath id="k"><path d="{d}"/></clipPath><path d="{d}" fill="{c}"/><g clip-path="url(#k)"><rect width="{w}" height="{h}" filter="url(#pap)" opacity=".9"/>' + ''.join(f'<path d="M0 {y:.0f} L{w} {y + r.normal(0, 3):.0f}" stroke="{"#fff" if i % 2 else "#8a7448"}" stroke-width="{r.uniform(1, 3):.1f}" opacity="{r.uniform(.05, .22):.2f}"/>' for i, y in enumerate(r.uniform(10, h - 10, 34))) + f'</g><path d="{d}" fill="none" stroke="#8f7a4e" stroke-width="2" opacity=".55"/>{text}', w, h)
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); L = []
    def out(n, s, w=W, h=H): open(f'{o}/{n}.svg', 'w').write(s); L.append(f'{n} {w} {h}')
    for n in BACKS: out(n + '_back', back(n))
    out('HAWAII_bare', back('HAWAII', False)); out('ADAK_bare', back('ADAK', False, False)); out('ARGENTIA_bare', back('ARGENTIA', False)); p = BACKS['HAWAII']; out('stamp', svg(f'<g transform="translate(14 14)">{stamp(p[6], p[7], p[5], "x")}</g>', 260, 312), 260, 312); out('postmark', svg(f'<g transform="translate(130 130)">{mark(p[2], p[3], p[4], "y")}</g>', 580, 260), 580, 260)
    G = ['#ffd23c', '#ffcb3c', '#ffc23c', '#ffb53a', '#ffa438', '#f78f36', '#ef7a36', '#e46438', '#d84c38', '#c8323a']
    for k in range(1, 11): out(f'seal{k}', seal(k, G[k - 1], '#1b2430' if k < 8 else '#fff8ea'), 340, 340)
    out('strip', strip(1400, 300, 4), 1400, 300); out('strip2', strip(620, 130, 9), 620, 130); out('tape', strip(1400, 470, 14, '#c8a574'), 1400, 470); out('tape2', strip(860, 190, 19, '#c8a574'), 860, 190); open(f'{o}/list.txt', 'w').write('\n'.join(L))
