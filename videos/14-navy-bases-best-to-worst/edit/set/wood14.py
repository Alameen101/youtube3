# The forest of Adak (sixteen small fir trees and a sign) and the shoebox in the closet (Video 14). Modelled here from nothing; no photo, no AI picture.
# Usage: env/bin/python wood14.py JOBS.json OUT_DIR    a job: {"name","scene":"forest"|"shoebox","light":"day"|"night"|"flash","part":"open"|"closed"|"lid","size":[W,H],"spp":n}
import sys, os, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'yard14.py')).read().split('# ---------- the mailbox ----------')[0])      # grass, sky and sun as in the country road
# ---------- the forest ----------
def fir(name, h, seed, m, tr):
    """one small fir tree: a trunk, rings of hanging branches, each with a few hundred needles"""
    r = np.random.default_rng(seed); V, C = [], []; K = 17; a0 = r.uniform(0, 6.3)
    for k in range(K):
        q = k / (K - 1); z0 = h * (.10 + .86 * q); R = h * (.34 * (1 - q) ** .85 + .022) * r.uniform(.86, 1.12); nb = int(11 - 6 * q)
        for b in range(nb):
            a = a0 + k * 2.4 + 2 * math.pi * b / nb + r.normal(0, .16); L = R * r.uniform(.78, 1.12); t = np.linspace(0, 1, 30); ca, sa = math.cos(a), math.sin(a); droop = L * (.34 * (1 - q) + .02); rr = .012 + L * t; zz = z0 - droop * t ** 1.3 + droop * .42 * t ** 3.4 + r.normal(0, .004)
            for j in range(2, 30):
                for side in (-1, 1, 0):
                    for _ in range(2):
                        l = h * .052 * (1 - .45 * t[j]) * r.uniform(.7, 1.2); d = a + (side * r.uniform(.55, 1.05)); up = r.uniform(-.25, .35) if side else r.uniform(.5, 1.1); p = np.array([rr[j] * ca, rr[j] * sa, zz[j]]); e = p + l * np.array([math.cos(d) * math.cos(up), math.sin(d) * math.cos(up), math.sin(up)]); n = np.cross(e - p, (0, 0, 1)); n = n / (np.linalg.norm(n) + 1e-9) * h * .0046
                        V += [p - n, p + n, e + n * .25, e - n * .25]; C.append(r.uniform(0, 1) * .6 + .4 * t[j])
    V = np.array(V); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], np.arange(len(V)).reshape(-1, 4).tolist()); me.materials.append(m); f = np.array(C)[:, None]; a, b = np.array((.022, .070, .030)), np.array((.110, .230, .075)); K4 = np.repeat((a * (1 - f) + b * f)[:, None], 4, 1); L = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); L.data.foreach_set('color', np.concatenate([K4, np.ones((len(f), 4, 1))], -1).astype(np.float32).ravel()); return me
TREES = [(-1.42, 2.0, 1.42), (2.75, 1.9, 1.30), (1.42, .95, 1.00), (-1.05, 2.9, 1.70), (-.55, 1.7, 1.35), (.10, .7, .95), (.35, 2.6, 1.60), (1.00, 1.5, 1.30), (1.45, 3.1, 1.75), (1.95, .8, 1.05), (2.45, 2.2, 1.50), (3.05, 1.2, 1.20), (3.45, 3.0, 1.65), (4.10, 1.9, 1.35), (4.75, 2.8, 1.55), (1.93, 2.4, 1.42)]
BOARD = (-1.62, -1.55, .52, 1.56, .90, .13)            # middle, lower edge, width, height, turn
def forest(j):
    day, flash = j['light'] == 'day', j['light'] == 'flash'; c = dict(az=-50, el=36, sun=2.3, col=(.96, .97, 1), zen=(.40, .44, .50), hor=(.66, .69, .72), sky=.95, g=((.055, .058, .020), (.260, .245, .090), .62), leaf=None, ground=(.10, .085, .05), field=(.30, .28, .12))
    if not day: c.update(sun=.16 if not flash else .02, col=(.50, .64, 1.0), zen=(.006, .010, .022), hor=(.020, .030, .055), sky=1.0 if not flash else .30)
    reset('AgX', 'AgX - Medium High Contrast', .25 if day else .35 if not flash else .1); sky_dome(c); sun_of(c); r = np.random.default_rng(3)
    g = mat('tundra', (.10, .09, .05), .95); noisy(g, (.07, .060, .030), (.17, .155, .065), 9, 8, bump=.5); n = 90; xs, ys = np.linspace(-60, 60, n), np.linspace(-14, 90, n); hz = lambda x, y: .10 * math.sin(x * .55 + 1) * math.sin(y * .43) + .05 * math.sin(x * 1.3 + y * .9) if abs(x) < 7 and y < 6 else .10 * math.sin(x * .55 + 1) * math.sin(y * .43) + (max(0, y - 7) * .028) + .9 * math.sin(x * .07 + 2) * max(0, (y - 12) / 60)
    mesh('tundra', [(x, y, hz(x, y) - .03) for y in ys for x in xs], [(i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k) for i in range(n - 1) for k in range(n - 1)], g, True)
    meadow(c, (-5.6, 6.2, -3.4, 5.0), 900, .42, .27, lambda x, y: .75 + .45 * r.random(), 7, 6, .0062); meadow(c, (-14, 15, 5.0, 17), 620, 1.05, .34, lambda x, y: .8 + .4 * r.random(), 27, 4, .016)
    hm = mat('hill', rough=.95); gm = N(hm, 'ShaderNodeNewGeometry'); sp = N(hm, 'ShaderNodeSeparateXYZ'); LK(hm, gm.outputs['Position'], sp.inputs[0]); nz = N(hm, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .045; nz.inputs['Detail'].default_value = 9; LK(hm, gm.outputs['Position'], nz.inputs['Vector']); mu = N(hm, 'ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = .0062; LK(hm, sp.outputs['Z'], mu.inputs[0]); LK(hm, nz.outputs[0], mu.inputs[2]); rp = N(hm, 'ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position, e[1].position = .70, .86; e[0].color = (.115, .112, .062, 1); e[1].color = (.78, .82, .88, 1); LK(hm, mu.outputs[0], rp.inputs[0]); LK(hm, rp.outputs[0], bsdf(hm).inputs['Base Color'])
    m = 120; X, Y = np.linspace(-420, 420, m), np.linspace(95, 640, m); rr = np.random.default_rng(12); ph = rr.uniform(0, 6.3, (7, 2)); fr = [(.006, .009), (.011, .007), (.019, .015), (.031, .027), (.055, .043), (.090, .081), (.16, .13)]; am = [26, 20, 13, 8, 4.5, 2.6, 1.2]
    def hh(x, y): s = sum(a * math.sin(x * u + p0) * math.cos(y * v + p1) for (u, v), a, (p0, p1) in zip(fr, am, ph)); k = min(1, (y - 90) / 190) ** 1.4; return k * (34 + 1.15 * s + 30 * math.exp(-((x + 95) / 90) ** 2) + 18 * math.exp(-((x - 170) / 120) ** 2)) - 1
    mesh('hills', [(x, y, hh(x, y)) for y in Y for x in X], [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(m - 1) for k in range(m - 1)], hm, True)
    gm2 = grass_mat(); tr = mat('bark', (.060, .042, .030), .95); K = [fir(f'fir{k}', 1.0, 50 + k, gm2, tr) for k in range(5)]
    for i, (x, y, h) in enumerate(TREES): o = link(bpy.data.objects.new('fir', K[i % 5])); tilt = (r.normal(0, .035) + .03, r.normal(0, .03) + .05, r.uniform(0, 6.3)); put(o, (x, y, hz(x, y) - .03), tilt, (h * r.uniform(.94, 1.06), h * r.uniform(.94, 1.06), h)); put(lathe([(h * .020, -.05), (h * .016, h * .2), (h * .004, h * .95)], tr, 10, 'stem'), (x, y, hz(x, y) - .03), tilt)
    x, y, z, w, h, a = BOARD; paint = mat('sign', (.5, .5, .5), .62); tc = coords(paint, (w, h), (0, 0), axes='xz'); LK(paint, img(paint, 'forest.png', vec=tc).outputs[0], bsdf(paint).inputs['Base Color']); wd = mat('stake', (.20, .14, .09), .85); noisy(wd, (.10, .070, .045), (.24, .18, .12), 30, 8, .3, .7, bump=.3)
    e = bpy.data.objects.new('S', None); link(e); O = [box(-w / 2, w / 2, -.018, .018, -h / 2, h / 2, paint, .004)] + [box(q - .035, q + .035, .018, .075, -z - h / 2 - .2, h / 2 + .06, wd, .005) for q in (-w * .36, w * .36)]
    for o in O: o.parent = e
    put(e, (x, y, z + h / 2 + hz(x, y)), (.02, .015, a))
    if flash: lamp('torch', 'SPOT', (.60, -13, 2.1), (0, 1.8, .85), 7800, (1, .90, .72), spot_size=.95, spot_blend=.5, shadow_soft_size=.03)
    return camera((.25, -6.35, 1.42), (-.02, 1.6, .86), 32, focus=(0, 1.2, .9), fstop=5.6)
# ---------- the shoebox ----------
def shoebox(j):
    part = j['part']; reset('AgX', 'AgX - Medium High Contrast', .35); sky((.50, .50, .55), .20 if part != 'lid' else .20); T = lambda n, f, size, **k: textured(n, f, size, **k)
    shelf = T('shelf', 'shelf.jpg', (1.3, .8), rough=.5, bump='shelf_b.jpg', strength=.4, dist=.001, coat=.1); wall = mat('wall', (.52, .49, .42), .9); noisy(wall, (.47, .44, .37), (.55, .52, .45), 5, 6, bump=.05)
    if part != 'lid':
        mesh('shelf', [(-.9, -.40, 0), (.9, -.40, 0), (.9, .42, 0), (-.9, .42, 0)], [(0, 1, 2, 3)], shelf); mesh('front', [(-.9, -.40, 0), (.9, -.40, 0), (.9, -.40, -.05), (-.9, -.40, -.05)], [(0, 1, 2, 3)], shelf); mesh('wall', [(-.9, .42, 0), (.9, .42, 0), (.9, .42, .9), (-.9, .42, .9)], [(0, 1, 2, 3)], wall)
        wool = [mat('wool%d' % k, c, .95, **{'Sheen Weight': .4}) for k, c in enumerate(((.045, .070, .15), (.50, .46, .36), (.24, .035, .035)))]      # folded blankets beside the box
        for k, (m, z0, z1, dx) in enumerate(((wool[0], 0, .062, 0), (wool[1], .062, .112, .010), (wool[2], .112, .168, -.006))): noisy(m, tuple(v * .75 for v in bsdf(m).inputs['Base Color'].default_value[:3]), tuple(bsdf(m).inputs['Base Color'].default_value[:3]), 190, 2, bump=.25); b = box(.30 + dx, .74 + dx, -.20 + dx, .24, z0 + .001, z1, m, .022); b.modifiers[0].segments = 6
    board = mat('board', (.44, .315, .19), .88); noisy(board, (.40, .285, .17), (.49, .355, .22), 34, 6, bump=.05); W2, D2, H2, t = .165, .095, .115, .0022; lidm = mat('lid', (.16, .24, .33), .6); noisy(lidm, (.14, .215, .30), (.18, .265, .36), 60, 5, bump=.08); inn = mat('inn', (.62, .56, .46), .9)
    e = bpy.data.objects.new('B', None); link(e)
    if part != 'lid':
        O = [box(-W2, W2, -D2, D2, 0, t, inn)] + [box(-W2, W2, s * D2 - t / 2, s * D2 + t / 2, 0, H2, board, .0006) for s in (-1, 1)] + [box(s * W2 - t / 2, s * W2 + t / 2, -D2, D2, 0, H2, board, .0006) for s in (-1, 1)]
        if part == 'open':
            r = np.random.default_rng(5); names = j['cards']          # old envelopes at the bottom, then the cards
            env = mat('env', (.74, .68, .55), .9)
            for k in range(7): O.append(put(box(-.075, .075, -.048, .048, 0, .0011, env), (r.uniform(-.055, .055), r.uniform(-.022, .022), .030 + k * .0042), (r.normal(0, .03), r.normal(0, .03), r.uniform(-.35, .35))))
            for k, (n, px, py, a) in enumerate(names):
                m = mat('c' + n, rough=.45, coat=.12); v = coords(m, (.140, .089)); LK(m, img(m, os.path.join(os.path.abspath(j['dir']), n + '_front.jpg'), vec=v).outputs[0], bsdf(m).inputs['Base Color']); O.append(put(box(-.070, .070, -.0445, .0445, 0, .0005, m), (px, py, .064 + k * .0062), (r.normal(0, .035), r.normal(0, .035), a)))
        for o in O: o.parent = e
    if part != 'lid' and os.path.exists(os.path.join(os.path.abspath(j['dir']), 'tape_note.png')):      # a strip of tape on the front with a note in handwriting
        m = mat('tapenote', rough=.6); v = coords(m, (.226, .040), (0, 0), axes='xz'); LK(m, img(m, os.path.join(os.path.abspath(j['dir']), 'tape_note.png'), vec=v).outputs[0], bsdf(m).inputs['Base Color']); o = put(box(-.113, .113, -.0003, .0003, -.020, .020, m), (-.012, -D2 - t / 2 - .0005, .046), (0, .022, 0)); o.parent = e
    if part in ('closed', 'lid'):
        g = .0030; L = [box(-W2 - g, W2 + g, -D2 - g, D2 + g, H2 + .001, H2 + .0032, lidm, .0008)] + [box(-W2 - g, W2 + g, s * (D2 + g) - t / 2, s * (D2 + g) + t / 2, H2 - .034, H2 + .0032, lidm, .0006) for s in (-1, 1)] + [box(s * (W2 + g) - t / 2, s * (W2 + g) + t / 2, -D2 - g, D2 + g, H2 - .034, H2 + .0032, lidm, .0006) for s in (-1, 1)]
        for o in L: o.parent = e
    put(e, (-.02, -.03, 0), (0, 0, .09)); lamp('bulb', 'AREA', (-.40, -.62, 1.25), (0, 0, .05), 17, (1, .80, .56), size=.26); lamp('door', 'AREA', (.9, -1.5, .9), (0, 0, .1), 9, (.62, .76, 1.0), size=.9)
    return camera((0, -.455, .640), (-.008, -.012, .070), 40, focus=(0, -.02, .09), fstop=5.0)
JOBS, OUT = json.load(open(sys.argv[1])), sys.argv[2]
for j in JOBS:
    cam = forest(j) if j['scene'] == 'forest' else shoebox(j); W, H = j['size']; P = project(cam, W, H); f = os.path.join(OUT, 'wood.json'); old = json.load(open(f)) if os.path.exists(f) else {}; q = lambda p: [float(v) for v in (lambda a: (a / a[2])[:2])(P @ np.array([*p, 1.0]))]
    old[j['name']] = dict(size=[W, H], P=P.tolist(), trees=[[q((x, y, 0)), q((x, y, h))] for x, y, h in TREES] if j['scene'] == 'forest' else None); json.dump(old, open(f, 'w')); shoot(os.path.join(OUT, j['name'] + '.png'), W, H, j.get('spp', 24), alpha=j.get('part') == 'lid')
