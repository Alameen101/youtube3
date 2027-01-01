# The table of Video 14: postcards that fall, slide, flip and fly on the rendered table (set/desk14.py), in the same light and with the same camera.
# A card is a bent or flat sheet in real 3D, projected with the camera of the render; the film plays inside its big letters and can open until it fills the picture.
import json, math, os
import numpy as np, cv2
import look14 as L
from look14 import W, H, clamp, ease, ease_in, ease_out, ease_io, lerp, track
D = json.load(open(os.path.join(L.SETS, 'desk', 'desk.json'))); P = np.float64(D['P']); PW, PH = D['size']; CW, CH = .140, .089          # a postcard, in metres
TW, TH = 1760, 1120                                                                                                                 # its picture
SUN = (.77, -.667)                     # how far a shadow moves for every metre above the table
def proj(p): q = P @ np.vstack([np.float64(p).T, np.ones(len(p))]); return (q[:2] / q[2]).T
_c = {}
def plate():
    """the empty table in three sizes; the dial of the barometer a little brighter than in the render"""
    if 'plate' not in _c:
        a = L.load('desk/desk_wood.png')[..., :3]; x, y, z = D['baro']; r = D['r']; e = proj([(x + r * .985 * math.cos(t), y + r * .985 * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 90)]); m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(e)], 255); m = cv2.GaussianBlur(m, (0, 0), 5); a = L.mix(a, L.tint(a, (1.34, 1.31, 1.26)), m); _c['plate'] = a
    return _c['plate']
def pyramid(a): out = [a]; [out.append(cv2.resize(out[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)) for _ in range(2)]; return out
def light():
    """how the sun and the window bars lie on white paper, 1.0 = full sun"""
    if 'light' not in _c: l = np.load(os.path.join(L.SETS, 'desk', 'desk_white.npy')).astype(np.float32); l = np.power(np.clip(l / 1.00, .02, 1.25), 1 / 2.2); _c['light'] = cv2.GaussianBlur(cv2.resize(l, (1200, 675), interpolation=cv2.INTER_AREA), (0, 0), 1.2)
    return _c['light']
def view_of(cam):
    """cam = x, y of the middle on the table, width of the picture in metres, turn in degrees -> 3x3 matrix from the plate to the screen"""
    x, y, w, a = (*cam, 0)[:4]; c, e = proj([(x, y, 0), (x + .01, y, 0)]); k = W / (w * np.hypot(*(e - c)) / .01); r = math.radians(a); co, si = math.cos(r) * k, math.sin(r) * k; return np.float64([[co, -si, W / 2 - co * c[0] + si * c[1]], [si, co, H / 2 - si * c[0] - co * c[1]], [0, 0, 1]])
def warp(pyr, V, flags=cv2.INTER_LINEAR, full=None):
    """plate -> screen, from the size that fits the zoom"""
    k = math.hypot(V[0, 0], V[1, 0]); f0 = (full or PW) / pyr[0].shape[1]; i = 0
    while i < len(pyr) - 1 and k * f0 * 2 ** i < .62: i += 1
    s = f0 * 2 ** i; M = V @ np.diag([s, s, 1.0]); M[:2, 2] += (M[:2, :2] @ np.float64([.5, .5])) - .5 / 1; return cv2.warpAffine(pyr[i], M[:2], (W, H), flags=flags, borderMode=cv2.BORDER_REFLECT)
# ---------- where a card is ----------
def pose(x, y, rot=0.0, z=0.0, fx=0.0, fy=0.0, bend=0.0, twist=0.0): return dict(x=x, y=y, rot=rot, z=z, fx=fx, fy=fy, bend=bend, twist=twist)
def sheet(p, n):
    """points of the card, n strips from left to right: (n + 1) x 2 points (upper edge, lower edge)"""
    u = np.linspace(-1, 1, n + 1); X = u * CW / 2; out = []; a = math.radians(p['rot']); ca, sa = math.cos(a), math.sin(a); f, g = math.radians(p['fx']), math.radians(p['fy'])
    for s in (1, -1):
        x = X * 1.0; y = np.full_like(x, s * CH / 2); z = p['bend'] * (u ** 2) * CW + p['twist'] * u * s * CH; x = x * (1 - .9 * p['bend'] ** 2)
        y, z = y * math.cos(f) - z * math.sin(f), y * math.sin(f) + z * math.cos(f); x, z = x * math.cos(g) + z * math.sin(g), -x * math.sin(g) + z * math.cos(g); out.append(np.stack([p['x'] + ca * x - sa * y, p['y'] + sa * x + ca * y, np.maximum(0, p['z'] + z)], 1))
    return np.stack(out, 1)
def front_up(p): return math.cos(math.radians(p['fx'])) * math.cos(math.radians(p['fy'])) > 0
def shadow(img, pts, V, z, k=.62):
    """soft shadow of the card on the table: nearer to the table = smaller and sharper"""
    q = pts.copy(); q[..., 0] += SUN[0] * q[..., 2]; q[..., 1] += SUN[1] * q[..., 2]; q[..., 2] = 0; o = np.concatenate([q[:, 0], q[::-1, 1]]); s = proj(o) @ V[:2, :2].T + V[:2, 2]; f = 4; m = np.zeros((H // f, W // f), np.uint8); zoom = math.hypot(V[0, 0], V[1, 0]); b = (3.5 + 900 * z) * zoom / f
    cv2.fillPoly(m, [np.int32(np.round((s + np.float64((3, 5)) * zoom) / f * 16))], int(255 * k / (1 + 3.2 * z)), cv2.LINE_AA, 4); m = cv2.resize(cv2.GaussianBlur(m, (0, 0), max(.8, b)), (W, H), interpolation=cv2.INTER_LINEAR); return cv2.multiply(img, 255 - cv2.merge([m] * 3), scale=1 / 255)
def paste(img, tex, quads, lit=None, op=1.0):
    """tex (RGB or RGBA, any size) on the screen: quads = list of (u0, u1, four corners tl tr br bl)"""
    h, w = tex.shape[:2]
    for u0, u1, q in quads:
        q = np.float32(q); x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 3; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 - x0 < 2 or y1 - y0 < 2: continue
        src = np.float32([(u0 * w - .5, -.5), (u1 * w - .5, -.5), (u1 * w - .5, h - .5), (u0 * w - .5, h - .5)]); M = cv2.getPerspectiveTransform(src, q - np.float32((x0, y0))); c = cv2.warpPerspective(tex, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillConvexPoly(m, np.int32(np.round((q - np.float32((x0, y0))) * 64)), 255, cv2.LINE_AA, 6); al = m if tex.shape[2] == 3 else cv2.multiply(m, c[..., 3], scale=1 / 255)
        if op < 1: al = cv2.convertScaleAbs(al, alpha=op)
        c = c[..., :3]
        if lit is not None: c = cv2.convertScaleAbs(cv2.multiply(c.astype(np.float32), lit[y0:y1, x0:x1]))
        img[y0:y1, x0:x1] = L.mix(img[y0:y1, x0:x1], c.copy() if not c.flags['C_CONTIGUOUS'] else c, al)
    return img
def quads_of(p, V, back=False):
    """the strips of a card on the screen"""
    n = 12 if abs(p['bend']) + abs(p['twist']) > .004 else 1; pts = sheet(p, n); s = proj(pts.reshape(-1, 3)) @ V[:2, :2].T + V[:2, 2]; s = s.reshape(n + 1, 2, 2); out = []
    for i in range(n):
        a, b = i / n, (i + 1) / n; q = [s[i, 0], s[i + 1, 0], s[i + 1, 1], s[i, 1]]
        if back: a, b, q = 1 - b, 1 - a, [s[i + 1, 0], s[i, 0], s[i, 1], s[i + 1, 1]]          # seen from behind: turned around the short side
        out.append((a, b, q))
    return pts, out
# ---------- entrances ----------
def enter(style, t, t0, x, y, rot):
    """where the card is at time t; t0 = the moment it lies on the table. None = not there yet"""
    u = t - t0
    if style == 'there': return pose(x, y, rot)
    if style == 'drop':
        if u < -.34: return None
        if u < 0: v = 1 + u / .34; return pose(x - .05 * (1 - v), y + .06 * (1 - v), rot + 16 * (1 - v), .34 * (1 - v ** 2), 16 * (1 - v), -12 * (1 - v), .06 * (1 - v))
        return pose(x, y, rot, .0045 * abs(math.sin(u * 24)) * math.exp(-u / .07), bend=.025 * math.exp(-u / .06) * math.cos(u * 40))
    if style == 'thump':
        if u < -.22: return None
        return pose(x, y, rot, .42 * (1 - (1 + u / .22) ** 2) if u < 0 else .003 * abs(math.sin(u * 30)) * math.exp(-u / .05))
    if style == 'slide':
        if u < -.60: return None
        v = ease_out(1 + u / .60) if u < 0 else 1; return pose(x + .46 * (1 - v), y - .05 * (1 - v), rot - 30 * (1 - v), .0015)
    if style == 'left':
        if u < -.60: return None
        v = ease_out(1 + u / .60) if u < 0 else 1; return pose(x - .46 * (1 - v), y + .03 * (1 - v), rot + 26 * (1 - v), .0015)
    if style == 'flip':                 # it lay face down and turns over
        v = ease(1 + u / .50); return pose(x, y, rot, .047 * math.sin(math.pi * v) + .0005, 0, 180 * (1 - v), .10 * math.sin(math.pi * v)) if u > -.50 else pose(x, y, rot, .0005, 0, 180)
    if style == 'wind':                 # a gust brings it
        if u < -1.05: return None
        if u < 0: v = ease_out(1 + u / 1.05); w = 1 - v; return pose(x - .40 * w - .04 * math.sin(6 * w), y + .22 * w + .05 * math.sin(7 * w), rot + 110 * w, .16 * w + .02 * math.sin(9 * w) ** 2, 46 * math.sin(5.2 * w), 38 * math.sin(6.5 * w), .16 * math.sin(11 * w), .30 * w * math.sin(9 * w))
        return pose(x, y, rot, .002 * math.exp(-u / .15), bend=.05 * math.exp(-u / .20) * math.sin(u * 26) ** 2)
    if style == 'flutter':              # it beats its wings and sits down like a bird
        if u < -1.25: return None
        if u < 0: v = 1 + u / 1.25; w = 1 - ease(v); return pose(x + .30 * w, y + .26 * w ** 1.3, rot - 24 * w, .20 * w + .012 * math.sin(v * 23), 18 * w, 0, .34 * (.35 + .65 * w) * math.sin(v * 23))
        return pose(x, y, rot, 0, bend=.10 * math.exp(-u / .22) * abs(math.sin(u * 20)))
    raise SystemExit('style ' + style)
# ---------- the front of a card ----------
BOX = dict(HAWAII=(190, 372, 1600, 830), ROTA=(330, 372, 1420, 850), NAPLES=(150, 380, 1610, 800), KEYWEST=(170, 396, 1600, 800), NORFOLK=(120, 408, 1640, 780), SUBIC=(150, 400, 1610, 800), CHINALAKE=(300, 330, 1500, 860), DRYLAKE=(300, 330, 1500, 860), MIDWAY=(210, 372, 1570, 770), VIETNAM=(200, 352, 1560, 840))
def seal_at(name): return {'KEYWEST': (1592, 178), 'NORFOLK': (1570, 190), 'MIDWAY': (1585, 905), 'CHINALAKE': (1585, 920), 'DRYLAKE': (1585, 920), 'ROTA': (1585, 190), 'NAPLES': (1600, 190), 'SUBIC': (1580, 190), 'ARGENTIA': (1560, 210), 'ADAK': (1575, 200)}.get(name, (1590, 190))
class Front:
    """one card: painted background, film in the letters, everything that lies on top"""
    def __init__(s, name):
        s.name = name; s.bg = L.load(f'cards/{name}_bg.png')[..., :3].copy(); s.solo = not os.path.exists(os.path.join(L.SETS, f'cards/{name}_mk.png')); s.ov = np.zeros((TH, TW, 4), np.uint8) if s.solo else L.load(f'cards/{name}_ov.png'); s.mk = np.zeros((TH, TW), np.uint8) if s.solo else L.load(f'cards/{name}_mk.png')[..., 0].copy(); s.lv = {}; x0, y0, x1, y1 = BOX.get(name, (100, 100, 1660, 1020)); w = x1 - x0 + 24; h = round(w * 9 / 16); s.rect = (x0 - 12, (y0 + y1) // 2 - h // 2, w, h)
        if name == 'ADAKFOTO': s.rect = (880 - 918, 43, 1836, 1034)
        s.dist = None
    def level(s, k):
        """the card in full, half or quarter size"""
        if k not in s.lv: f = lambda a: a if k == 1 else cv2.resize(a, (TW // k, TH // k), interpolation=cv2.INTER_AREA); ov = f(s.ov); s.lv[k] = dict(bg=f(s.bg), ov=ov[..., :3].copy(), oa=ov[..., 3].copy(), mk=f(s.mk))
        return s.lv[k]
    def grown(s, r):
        """the letters, r pixels fatter"""
        if s.dist is None: s.dist = cv2.distanceTransform(cv2.resize((s.mk < 128).astype(np.uint8), (TW // 4, TH // 4), interpolation=cv2.INTER_NEAREST), cv2.DIST_L2, 5) * 4
        return s.dist
    def picture(s, film=None, k=1, grow=0.0, glow=1.0):
        """film: RGB picture 16:9 (any size) that plays in the letters"""
        v = s.level(k); out = v['bg'].copy(); play = film is not None and not s.solo and s.name != 'ARGENTIA'
        if play:
            x, y, w, h = (int(round(q / k)) for q in s.rect); f = cv2.resize(film, (w, h), interpolation=cv2.INTER_AREA if film.shape[1] > w else cv2.INTER_LINEAR); x0, x1, y0, y1 = max(0, x), min(TW // k, x + w), max(0, y), min(TH // k, y + h); f = f[y0 - y:y1 - y, x0 - x:x1 - x].copy(); m = v['mk'][y0:y1, x0:x1].copy(); out[y0:y1, x0:x1] = L.mix(out[y0:y1, x0:x1], f, m)
        if not s.solo: out = L.mix(out, v['ov'], v['oa'])
        if play and grow > 0: d = cv2.resize(s.grown(0), (TW // k, TH // k), interpolation=cv2.INTER_LINEAR)[y0:y1, x0:x1]; g = (np.clip((grow - d) / 16 + .5, 0, 1) * 255).astype(np.uint8); out[y0:y1, x0:x1] = L.mix(out[y0:y1, x0:x1], f, g)
        return out
def stamped(tex, im, cx, cy, u, size, deg=-12.0):
    """something round or square pressed on the card (a seal, a stamp): u = seconds since it was pressed on"""
    if u < -.10: return tex
    k = tex.shape[1] / TW; sc = size / im.shape[1] * k * (1 + .7 * (1 - ease_out((u + .10) / .10))); q = L.turned(im, sc, deg); h, w = q.shape[:2]; x, y = int(cx * k - w / 2), int(cy * k - h / 2); x0, y0, x1, y1 = max(0, x), max(0, y), min(tex.shape[1], x + w), min(tex.shape[0], y + h)
    if x1 > x0 and y1 > y0: c = q[y0 - y:y1 - y, x0 - x:x1 - x]; tex[y0:y1, x0:x1] = L.mix(tex[y0:y1, x0:x1], c[..., :3].copy(), cv2.convertScaleAbs(c[..., 3], alpha=clamp((u + .10) / .06)))
    return tex
_fronts = {}
def front(name):
    if name not in _fronts: _fronts[name] = Front(name)
    return _fronts[name]
# ---------- the needle of the barometer ----------
MARK = dict(STORMY=-124, RAIN=-69, CHANGE=0, FAIR=69, DRY=124)
def needle(img, V, deg, t=0.0, set_deg=40.0):
    """blue steel hand over the dial (deg from the top, clockwise), a thin brass hand that somebody set by hand, both with a small shadow"""
    x, y, z = D['baro']; r = D['r']; zoom = math.hypot(V[0, 0], V[1, 0]); S = lambda pts, dz, off=(0, 0): (proj([(x + r * (a * math.cos(q) + b * math.sin(q)) + off[0], y + r * (b * math.cos(q) - a * math.sin(q)) + off[1], z + dz) for a, b in pts]) @ V[:2, :2].T + V[:2, 2]); d = deg + .5 * math.sin(t * 2.1) + .3 * math.sin(t * 5.3)
    lo = S([(-1, -1), (1, 1), (-1, 1), (1, -1)], 0) if not (q := math.radians(0)) else None
    if lo[:, 0].max() < 0 or lo[:, 0].min() > W or lo[:, 1].max() < 0 or lo[:, 1].min() > H: return img
    hand = [(-.012, -.30), (-.050, -.24), (-.030, -.20), (-.014, -.16), (-.020, .0), (-.014, .30), (-.040, .42), (-.016, .50), (0, .90), (.016, .50), (.040, .42), (.014, .30), (.020, .0), (.014, -.16), (.030, -.20), (.050, -.24), (.012, -.30)]; thin = [(-.008, -.22), (-.006, .80), (0, .86), (.006, .80), (.008, -.22)]; ring = [(.055 * math.cos(a), .055 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 26)]
    def fill(pts, col, blur=0.0, al=1.0):
        a = np.int32(np.floor(pts.min(0))) - 8 - int(3 * blur); b = np.int32(np.ceil(pts.max(0))) + 8 + int(3 * blur); a, b = np.maximum(a, 0), np.minimum(b, (W, H))
        if (b - a).min() < 2: return
        m = np.zeros((b[1] - a[1], b[0] - a[0]), np.uint8); cv2.fillPoly(m, [np.int32(np.round((pts - a) * 64))], int(255 * al), cv2.LINE_AA, 6); m = cv2.GaussianBlur(m, (0, 0), blur) if blur else m; c = img[a[1]:b[1], a[0]:b[0]]; img[a[1]:b[1], a[0]:b[0]] = L.mix(c, np.full_like(c, col), m)
    q = math.radians(set_deg); fill(S(thin, .0004, (.0012, -.0011)), (40, 34, 26), 2.5 * zoom, .40); fill(S(thin, .0008), (196, 150, 66))
    q = math.radians(d); fill(S(hand, 0, (.0022, -.0019)), (30, 28, 30), 3.2 * zoom, .48); fill(S(hand, .0012), (22, 38, 74)); fill(S([(a * .35, b) for a, b in hand], .0013), (78, 108, 160), 0, .55); fill(S(ring, .0014), (214, 168, 78)); fill(S([(a * .5 - .012, b * .5 + .014) for a, b in ring], .0015), (255, 236, 180)); return img
# ---------- the whole table ----------
class Table:
    """spec: cam = [(time, x, y, width, turn)], pile = cards that only lie there [(name, x, y, rot, back?)], cards = cards that move, baro = [(time, degrees)]"""
    def __init__(s, pile=(), stills=None, film=None):
        s.pile, s.film = pile, film; a = plate()
        if pile:
            a = a.copy(); lt = light()
            for name, x, y, rot, bk in pile:
                tex = L.load(f'cards/{name}_back.png')[..., :3] if bk else stills(name); p = pose(x, y, rot, .0003); pts = sheet(p, 1)[:, :]; q = proj(pts.reshape(-1, 3)).reshape(2, 2, 2); q = np.float32([q[0, 0], q[1, 0], q[1, 1], q[0, 1]]); x0, y0 = np.maximum(0, np.floor(q.min(0)).astype(int) - 40); x1, y1 = np.minimum((PW, PH), np.ceil(q.max(0)).astype(int) + 60); ww, hh = x1 - x0, y1 - y0
                if ww < 4 or hh < 4: continue
                m = np.zeros((hh, ww), np.uint8); o = q - np.float32((x0, y0)); cv2.fillConvexPoly(m, np.int32(np.round(o * 64)), 255, cv2.LINE_AA, 6); sh = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, 9], [0, 1, 12]]), (ww, hh)), (0, 0), 9); c = a[y0:y1, x0:x1]; c = cv2.multiply(c, 255 - cv2.merge([cv2.convertScaleAbs(sh, alpha=.62)] * 3), scale=1 / 255)
                h_, w_ = tex.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w_, 0), (w_, h_), (0, h_)]), o); t_ = cv2.warpPerspective(tex, M, (ww, hh), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE); k = lt.shape[1] / PW; li = cv2.resize(lt[int(y0 * k):int(math.ceil(y1 * k)), int(x0 * k):int(math.ceil(x1 * k))], (ww, hh), interpolation=cv2.INTER_LINEAR); a[y0:y1, x0:x1] = L.mix(c, cv2.convertScaleAbs(cv2.multiply(t_.astype(np.float32), li)), m)
        s.pyr = pyramid(a); s.lp = [light()]
    def frame(s, t, cam, baro=None, blur=0.0, dark=0.0):
        V = view_of(cam); img = warp(s.pyr, V)
        if baro is not None: img = needle(img, V, baro, t)
        if blur > .4: q = cv2.GaussianBlur(cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), blur / 4 + .3); q = cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR); img = q if blur > 5 else cv2.addWeighted(img, 1 - blur / 5, q, blur / 5, 0)
        return V, L.dim(img, dark)
    def lit(s, V): return warp(s.lp, V, full=PW)
def put_card(img, V, lit, p, tex, back, op=1.0, k=.62):
    """one card with its shadow: tex = its front, back = its back"""
    up = front_up(p); pts, q = quads_of(p, V, not up); z = float(pts[..., 2].mean()); img = shadow(img, pts, V, z, k); t = tex if up else back; l = lit; hi = clamp((z - .006) / .05)
    if hi > 0: l = lit * (1 - hi) + .98 * hi
    if p['bend'] or p['twist'] or p['fx'] or p['fy']: l = l * (1 - .10 * abs(math.sin(math.radians(p['fx']))) - .16 * abs(math.sin(math.radians(p['fy']))))
    return paste(img, t, q, l, op)
def to_screen(name, V, p, u):
    """while the film opens: the card comes up until the film in its letters covers the picture exactly. u = 0..1"""
    x, y, w, h = front(name).rect; _, q = quads_of(dict(p, bend=0, twist=0), V); a = np.float64(q[0][2]); k = W / w; b = np.float64([(-x * k, -y * k), ((TW - x) * k, -y * k), ((TW - x) * k, (TH - y) * k), (-x * k, (TH - y) * k)]); return a + (b - a) * u
