# The mailbox on the country road and the lawn with the sign (Video 14). Modelled here from nothing; no photo, no AI picture.
# Usage: env/bin/python yard14.py JOBS.json OUT_DIR    a job: {"name","scene":"box"|"lawn","season":"summer|autumn|winter|evening","door":0..1,"flag":0..1,"letter":0|1,"sign":0|1,"size":[W,H],"spp":n,"region":[x0,y0,x1,y1]}
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit14 import *
JOBS, OUT = json.load(open(sys.argv[1])), sys.argv[2]; os.makedirs(OUT, exist_ok=True)
SEASON = dict(   # sun: direction and height in degrees, strength, colour; sky; colours of the grass (root, tip, dry), leaves
    summer=dict(az=34, el=47, sun=4.2, col=(1, .93, .80), zen=(.16, .34, .74), hor=(.66, .78, .92), sky=1.0, g=((.030, .075, .012), (.155, .300, .045), .10), leaf=((.030, .085, .018), (.090, .190, .035)), ground=(.10, .085, .05), field=(.17, .25, .06)),
    autumn=dict(az=58, el=25, sun=3.4, col=(1, .80, .56), zen=(.28, .40, .62), hor=(.80, .78, .74), sky=.85, g=((.060, .060, .016), (.300, .270, .075), .55), leaf=((.34, .090, .012), (.62, .30, .035)), ground=(.11, .08, .05), field=(.34, .27, .10)),
    winter=dict(az=46, el=22, sun=1.1, col=(.95, .93, 1), zen=(.48, .54, .64), hor=(.74, .77, .82), sky=1.05, g=((.10, .09, .05), (.34, .30, .18), .9), leaf=None, ground=(.82, .85, .90), field=(.80, .83, .88)),
    evening=dict(az=62, el=17, sun=6.2, col=(1, .62, .32), zen=(.17, .25, .50), hor=(1.0, .62, .36), sky=.95, g=((.040, .066, .012), (.215, .270, .048), .18), leaf=((.030, .070, .016), (.110, .170, .034)), ground=(.10, .075, .045), field=(.24, .24, .07)))
def sky_dome(c):
    w = bpy.context.scene.world; nt = w.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], se.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .0, .55; e[0].color = (*c['hor'], 1); e[1].color = (*c['zen'], 1); nt.links.new(se.outputs['Z'], r.inputs[0])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.4); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 7; nt.links.new(mp.outputs[0], n.inputs['Vector']); q = nt.nodes.new('ShaderNodeValToRGB'); k = q.color_ramp.elements; k[0].position, k[1].position = .50, .72; k[0].color = (0, 0, 0, 1); k[1].color = (.85, .85, .85, 1); nt.links.new(n.outputs[0], q.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(q.outputs[0], mx.inputs[0]); nt.links.new(r.outputs[0], mx.inputs[1]); mx.inputs[2].default_value = (*[min(1.6, .35 + .75 * v + .30 * s) for v, s in zip(c['hor'], c['col'])], 1); nt.links.new(mx.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = c['sky']
def sun_of(c): a, e = math.radians(c['az']), math.radians(c['el']); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); lamp('sun', 'SUN', d * 50, (0, 0, 0), c['sun'], c['col'], angle=.012)
def blades(name, n, size, hgt, c, m, seed, wid=.0042):
    """a square patch of grass made of bent blades; the colour of each blade sits in a colour layer"""
    r = np.random.default_rng(seed); x, y = r.uniform(-size / 2, size / 2, n), r.uniform(-size / 2, size / 2, n); h = hgt * r.uniform(.45, 1.15, n); a = r.uniform(0, 2 * np.pi, n); b = r.uniform(.10, .75, n) * h; w = wid * r.uniform(.6, 1.3, n); S = 5; t = np.linspace(0, 1, S)
    ca, sa = np.cos(a), np.sin(a); V = np.zeros((n, S, 2, 3)); ww = np.array([1, .95, .8, .5, .06])
    for k, q in enumerate(t):
        cx, cy, cz = x + ca * b * q * q, y + sa * b * q * q, h * (q - .22 * (b / h) * q * q); d = w * ww[k] / 2; V[:, k, 0] = np.stack([cx - sa * d, cy + ca * d, cz], 1); V[:, k, 1] = np.stack([cx + sa * d, cy - ca * d, cz], 1)
    i = np.arange(n)[:, None] * (S * 2); q = np.arange(S - 1)[None] * 2; f = np.stack([i + q, i + q + 1, i + q + 3, i + q + 2], -1).reshape(-1, 4); me = bpy.data.meshes.new(name); me.from_pydata(V.reshape(-1, 3).tolist(), [], f.tolist()); me.materials.append(m)
    root, tip, dry = c['g']; u = r.random(n); dr = (r.random(n) < dry).astype(float) * r.uniform(.5, 1, n); base = np.array(root)[None] * (1 - t[:, None]) + np.array(tip)[None] * t[:, None]; col = base[None] * (.70 + .6 * u)[:, None, None]; straw = np.array((.46, .37, .17))[None, None] * (.45 + .55 * t)[None, :, None]; col = col * (1 - dr)[:, None, None] + straw * dr[:, None, None]
    L = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); L.data.foreach_set('color', np.concatenate([np.repeat(col[:, :, None], 2, 2), np.ones((n, S, 2, 1))], -1).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return me
def grass_mat():
    m = mat('grass', rough=.55); a = N(m, 'ShaderNodeVertexColor'); a.layer_name = 'c'; LK(m, a.outputs[0], bsdf(m).inputs['Base Color']); t = N(m, 'ShaderNodeBsdfTranslucent'); LK(m, a.outputs[0], t.inputs[0]); x = N(m, 'ShaderNodeMixShader'); x.inputs[0].default_value = .38; o = m.node_tree.nodes['Material Output']; LK(m, bsdf(m).outputs[0], x.inputs[1]); LK(m, t.outputs[0], x.inputs[2]); LK(m, x.outputs[0], o.inputs[0]); return m
def meadow(c, area, n, size, hgt, keep=None, seed=1, kinds=5, wid=.0042):
    m = grass_mat(); ms = [blades(f'g{k}', n, size * 1.15, hgt, c, m, seed + k, wid) for k in range(kinds)]; r = np.random.default_rng(seed); x0, x1, y0, y1 = area; k = 0
    for i in range(int((x1 - x0) / size) + 1):
        for j in range(int((y1 - y0) / size) + 1):
            x, y = x0 + i * size, y0 + j * size; s = keep(x, y) if keep else 1
            if s <= 0: continue
            o = link(bpy.data.objects.new('gr', ms[r.integers(0, kinds)])); o.location = (x + r.uniform(-.1, .1) * size, y + r.uniform(-.1, .1) * size, 0); o.rotation_euler = (0, 0, r.integers(0, 4) * math.pi / 2 + r.uniform(-.2, .2)); o.scale = (1, 1, s * r.uniform(.8, 1.2)); k += 1
    return k
def tree(at, h, c, seed, w=.34):
    """a round tree for the background: trunk and a cloud of leaves"""
    r = np.random.default_rng(seed); tr = mat('trunk', (.085, .060, .042), .9); put(lathe(spline([(h * .030, 0), (h * .020, h * .12), (h * .016, h * .45), (h * .006, h * .8)], 4), tr, 10), at)
    if c['leaf'] is None:
        for _ in range(26): a = r.uniform(0, 6.3); z = r.uniform(.25, .7) * h; l = (h - z) * r.uniform(.45, .8); e = (at[0] + math.cos(a) * l * .55, at[1] + math.sin(a) * l * .55, z + l * .75); tube([(at[0], at[1], z), ((at[0] * 1.2 + e[0] * .8) / 2, (at[1] * 1.2 + e[1] * .8) / 2, z + l * .30), e], h * .0045, tr, res=1)
        return
    n = 9000; B = np.stack([r.normal(0, w * .40, 16), r.normal(0, w * .40, 16), r.uniform(.42, .88, 16)], 1) * h; k = r.integers(0, 16, n); p = r.normal(0, 1, (n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; q = B[k] + p * (h * w * .46 * r.uniform(.55, 1.05, n) ** .5)[:, None]; s = h * .016 * r.uniform(.6, 1.3, n); u = r.normal(0, 1, (n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, p); V = np.stack([q - u * s[:, None], q + v * s[:, None] * .6, q + u * s[:, None], q - v * s[:, None] * .6], 1).reshape(-1, 3)
    m = grass_mat(); me = bpy.data.meshes.new('leaves'); me.from_pydata(V.tolist(), [], np.arange(4 * n).reshape(-1, 4).tolist()); me.materials.append(m); a, b = np.array(c['leaf'][0]), np.array(c['leaf'][1]); f = r.random(n)[:, None]; C = np.repeat((a * (1 - f) + b * f)[:, None], 4, 1); L = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); L.data.foreach_set('color', np.concatenate([C, np.ones((n, 4, 1))], -1).astype(np.float32).ravel()); put(link(bpy.data.objects.new('leaves', me)), at)
def house(x, y, s=1.0, turn=0.0, lit=False, porch=True):
    """white wooden house with a porch"""
    col = bpy.data.collections.new('house'); before = set(bpy.data.objects); w = mat('boards', (.78, .77, .73), .6); roof = mat('roof', (.10, .095, .10), .85); dark = mat('win', (.03, .035, .045), .08); warm = mat('lit', (.9, .6, .3), .5, **{'Emission Color': (1, .62, .26, 1), 'Emission Strength': 2.6}); tr = mat('trim', (.84, .83, .80), .5); blue = mat('door', (.10, .17, .26), .4)
    box(-5, 5, 0, 7, .5, 6.2, w); [box(-5.02, 5.02, -.03, 0, .5 + k * .19, .5 + k * .19 + .17, w) for k in range(30)]; mesh('roof', [(-5.5, -.7, 5.9), (5.5, -.7, 5.9), (5.5, 3.5, 9.2), (-5.5, 3.5, 9.2), (-5.5, 7.7, 5.9), (5.5, 7.7, 5.9), (-5.5, -.7, 6.1), (5.5, -.7, 6.1)], [(6, 7, 2, 3), (0, 1, 7, 6), (3, 2, 5, 4), (0, 6, 3), (1, 2, 7), (0, 3, 4), (1, 5, 2)], roof); mesh('gab', [(-5, 0, 6.1), (-5, 7, 6.1), (-5, 3.5, 8.9), (5, 0, 6.1), (5, 7, 6.1), (5, 3.5, 8.9)], [(0, 2, 1), (3, 4, 5)], w)
    for xx, zz in ((-3.4, 4.0), (0, 4.0), (3.4, 4.0), (-3.2, 1.5), (3.2, 1.5)): box(xx - .62, xx + .62, -.10, -.04, zz - .08, zz + 1.58, tr); [box(xx - .52 + .54 * a, xx - .04 + .54 * a, -.115, -.105, zz + .02 + .74 * b, zz + .68 + .74 * b, warm if lit and zz < 2 else dark) for a in (0, 1) for b in (0, 1)]
    box(-.62, .62, -.10, -.04, .5, 2.85, tr); box(-.50, .50, -.12, -.10, .5, 2.72, blue)
    if porch:
        box(-4.6, 4.6, -2.3, 0, .30, .50, tr); mesh('pr', [(-4.9, -2.6, 3.15), (4.9, -2.6, 3.15), (4.9, 0, 3.85), (-4.9, 0, 3.85), (-4.9, -2.6, 3.0), (4.9, -2.6, 3.0)], [(0, 1, 2, 3), (4, 5, 1, 0)], roof); [box(q - .08, q + .08, -2.25, -2.09, .5, 3.05, tr) for q in (-4.4, -1.5, 1.5, 4.4)]; [box(-1.1, 1.1, -2.3 - .32 * k, -2.0 - .32 * k, 0, .30 - .10 * k, tr) for k in range(3)]; [(box(a, b, -2.20, -2.14, .98, 1.04, tr), [box(q - .018, q + .018, -2.19, -2.15, .5, 1.0, tr) for q in np.arange(a, b, .16)]) for a, b in ((-4.4, -1.5), (1.5, 4.4))]
    e = bpy.data.objects.new('H', None); link(e)
    for o in set(bpy.data.objects) - before - {e}: o.parent = e
    put(e, (x, y, 0), (0, 0, turn), s)
# ---------- the mailbox ----------
BL, BW, BH = .485, .165, .100                 # length, width, height of the straight wall; the top is a half circle
BZ = 1.085
def arch(w, h, n=28, r=None): r = r or w / 2; return [(-w / 2, 0)] + [(-w / 2, h)] + [(-r * math.cos(t), h + r * math.sin(t)) for t in np.linspace(0, math.pi, n)[1:-1]] + [(w / 2, h), (w / 2, 0)]
def shell(name, prof, y0, y1, m, th=.0016):
    n = len(prof); v = [(x, y, z) for y in (y0, y1) for x, z in prof]; f = [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]; o = mesh(name, v, f, m, False); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = th; s.offset = -1; [setattr(p, 'use_smooth', abs(p.normal.z) < .999 or p.center.z > .01) for p in o.data.polygons]; return o
def mailbox(c, door, flag, letter, snow):
    tin = mat('tin', (.60, .63, .66), .34, .72); noisy(tin, (.46, .49, .52), (.68, .71, .74), 9, 9, .35, .70); nn = N(tin, 'ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 34; rr = N(tin, 'ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .26; rr.inputs['To Max'].default_value = .50; LK(tin, nn.outputs[0], rr.inputs[0]); LK(tin, rr.outputs[0], bsdf(tin).inputs['Roughness'])
    ins = mat('inside', (.16, .17, .18), .6, .4); red = mat('red', (.56, .020, .014), .35, coat=.3); post = textured('post', 'post.jpg', (1.5, .25), .8, 'post_b.jpg', .8, .004, axes='zx'); E = bpy.data.objects.new('box', None); link(E); E.location = (0, 0, BZ); kids = []
    P = arch(BW, BH); kids.append(shell('body', P, 0, BL, tin)); kids.append(mesh('back', [(x, BL - .002, z) for x, z in P], [tuple(range(len(P)))[::-1]], tin)); kids.append(mesh('in_back', [(x * .98, BL - .006, z) for x, z in P], [tuple(range(len(P)))[::-1]], ins)); Q = [(x * .975, z * .985 + .002) for x, z in P]; n = len(Q); kids.append(mesh('in', [(x, y, z) for y in (.004, BL - .006) for x, z in Q], [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)], ins, True))
    for y in (.010, .245, BL - .012): R = arch(BW + .005, BH); kids.append(shell('rib', R, y - .0045, y + .0045, tin, .003))      # ribs
    D = bpy.data.objects.new('door', None); link(D); D.parent = E; D.location = (0, -.002, .006); D.rotation_euler = (math.radians(104) * door, 0, 0); R = arch(BW + .009, BH + .002); dk = []              # the door turns round its lower edge
    dk.append(mesh('door', [(x, y, z - .006) for y in (-.0015, .0015) for x, z in R], [tuple(range(len(R))), tuple(range(len(R), 2 * len(R)))[::-1]] + [(k, k + len(R), (k + 1) % len(R) + len(R), (k + 1) % len(R)) for k in range(len(R))], tin)); dk.append(shell('lip', [(x, z - .006) for x, z in R], .0012, .016, tin, .0016)); R2 = [(x * .80, z * .80 + .016) for x, z in R]; dk.append(mesh('press', [(x, y, z) for y in (-.0040, -.0010) for x, z in R2], [tuple(range(len(R2)))] + [(k, k + len(R2), (k + 1) % len(R2) + len(R2), (k + 1) % len(R2)) for k in range(len(R2))], tin, False, .002))
    dk.append(tube([tuple(p) for p in spline([(-.022, -.002, .156), (-.022, -.020, .158), (-.012, -.026, .159), (.012, -.026, .159), (.022, -.020, .158), (.022, -.002, .156)], 6)], .0028, tin))
    for o in dk: o.parent = D
    F = bpy.data.objects.new('flag', None); link(F); F.parent = E; F.location = (BW / 2 + .007, .150, .088); F.rotation_euler = (math.radians(-90) * (1 - flag), 0, 0); fk = []       # red flag on the right wall: lies towards the back, stands up for outgoing mail
    fk.append(box(-.0012, .0012, -.0085, .0085, -.012, .150, red, .0005)); fk.append(mesh('fl', [(x, y, z) for x in (-.0012, .0012) for y, z in ((-.0085, .150), (-.0085, .205), (.070, .205), (.070, .158), (.060, .150))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], red)); b = lathe(spline([(0, .0045), (.0045, .0040), (.0070, .0015), (.0072, 0)], 5), tin, 20); b.rotation_euler = (0, math.pi / 2, 0); b.location = (.0012, 0, 0); fk.append(b)
    for o in fk: o.parent = F
    for o in kids: o.parent = E
    if letter:
        pap = mat('env', (.88, .85, .76), .8); card = mat('card', (.90, .86, .74), .7); kids2 = [box(-.050, .050, -.000, .165, .0040, .0052, pap), box(-.046, .050, .010, .150, .0052, .0058, card)]; st = mat('st', (.14, .22, .42), .7); rd = mat('rd', (.62, .07, .05), .7); kids2[0].rotation_euler = (math.radians(33), 0, .05); kids2[1].rotation_euler = (math.radians(37), math.radians(3), -.08)
        kids2.append(box(.022, .042, .0150, .0400, .0059, .0060, st)); [kids2.append(box(-.030, .012, .030 + .014 * k, .0318 + .014 * k, .0059, .0060, st)) for k in range(4)]; [setattr(o, 'rotation_euler', (math.radians(37), math.radians(3), -.08)) for o in kids2[2:]]
        for o in kids2: o.parent = E; o.location = (0, .018, .006)
    box(-.046, .046, .195, .287, -.35, BZ - .020, post, .004); box(-.060, .060, .020, .455, BZ - .020, BZ - .0005, post, .003); mesh('brace', [(x, y, z) for x in (-.022, .022) for y, z in ((.19, .80), (.045, BZ - .02), (.085, BZ - .02), (.19, .86))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], post)
    if snow:
        s = mat('snow', (.90, .92, .96), .6, **{'Subsurface Weight': .25, 'Subsurface Scale': .02}); r0 = BW / 2; A = np.linspace(.20, math.pi - .20, 26); Y = np.linspace(-.004, BL + .006, 22); r = np.random.default_rng(3); v = []
        for y in Y:
            for a in A: e = math.sin((a - .20) / (math.pi - .40) * math.pi) ** .55 * min(1, 22 * max(0, min(y + .004, BL + .006 - y))) ** .5; h = .040 * e * (1 + .10 * math.sin(y * 31) + .08 * math.sin(a * 5 + y * 17)) + .001; v.append((-(r0 + h * .55) * math.cos(a), y, BH + (r0 + h * 1.25) * math.sin(a)))
        k = len(A); o = mesh('cap', v, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(Y) - 1) for j in range(k - 1)], s, True); o.parent = E; q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .012; q.offset = -1
    return E
def box_scene(j):
    c = SEASON[j['season']]; snow = j['season'] == 'winter'; reset('AgX', 'AgX - Medium High Contrast', .25 if j['season'] != 'winter' else .1); sky_dome(c); sun_of(c); r = np.random.default_rng(8)
    g = mat('ground', c['ground'], .95); (noisy(g, (.80, .83, .88), (.90, .92, .96), 3, 5, .3, .7, bump=.25) if snow else noisy(g, tuple(v * .6 for v in c['ground']), c['ground'], 22, 8, bump=.5)); mesh('ground', [(-60, -20, 0), (60, -20, 0), (60, 6.5, 0), (-60, 6.5, 0)], [(0, 1, 2, 3)], g); f = mat('field', c['field'], .95); noisy(f, tuple(v * .72 for v in c['field']), c['field'], .35, 6); mesh('field', [(-400, 6.5, .02), (400, 6.5, .02), (400, 500, 3), (-400, 500, 3)], [(0, 1, 2, 3)], f)
    rd = mat('road', (.33, .29, .24), .95); noisy(rd, *( ((.62, .63, .66), (.84, .87, .92)) if snow else ((.25, .215, .17), (.44, .39, .32)) ), 30, 9, .35, .7, bump=.6); mesh('road', [(-60, -6.0, .012), (60, -6.0, .012), (60, -.62, .012), (-60, -.62, .012)], [(0, 1, 2, 3)], rd)
    if not snow: meadow(c, (-5.6, 2.6, -.45, 7.0), 1400, .34, .20, lambda x, y: .55 if y < -.2 else .8 if abs(x) < .25 and abs(y - .24) < .25 else 1.0 if y < 3 else 1.3, 11, 5, .0050)
    else: meadow(c, (-3.0, 3.6, -.2, 4.0), 60, .34, .24, lambda x, y: float(r.random() < .55), 11, 4, .0036)
    fence = textured('fence', 'post.jpg', (2.6, .4), .85, 'post_b.jpg', .6, .004, axes='xz')
    for k in range(-11, 5): box(k * 2.4 - .06, k * 2.4 + .06, 8.94, 9.06, 0, 1.25, fence, .01)
    for z in (.45, .80, 1.12): box(-26, 12, 8.90, 8.94, z - .055, z + .055, fence, .006)
    house(-43, 50, 1.25, .50, j['season'] == 'evening'); [tree((x, y, 0), h, c, 40 + k) for k, (x, y, h) in enumerate(((-58, 58, 15), (-50, 66, 17), (-31, 60, 15), (-25, 52, 12), (-15, 56, 14), (-7, 64, 15), (-36, 74, 17), (8, 50, 13)))]
    if j['season'] == 'autumn':
        m = mat('dead', (.5, .2, .03), .7); noisy(m, c['leaf'][0], c['leaf'][1], 3)
        for _ in range(420): x, y = r.uniform(-2.4, 3.2), r.uniform(-3.2, 2.5); s = r.uniform(.022, .045); z = .015 if y < -.6 else r.uniform(.05, .17); put(mesh('lf', [(0, -s, 0), (s * .55, -s * .2, .1 * s), (s * .35, s * .6, .25 * s), (0, s, 0), (-s * .35, s * .6, .25 * s), (-s * .55, -s * .2, .1 * s)], [(0, 1, 2, 3, 4, 5)], m), (x, y, z), (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6.3)))
    mailbox(c, j.get('door', 0), j.get('flag', 0), j.get('letter', 0), snow)
    if j.get('cam') == 'side': return camera((1.020, -.400, 1.330), (.050, .216, 1.166), 50, focus=(.085, .22, 1.15), fstop=4.5)
    return camera((.700, -1.060, 1.320), (.018, .100, 1.182), 48, focus=(.03, .02, 1.15), fstop=3.5)
# ---------- the lawn ----------
SIGN = (0, 0, .46, .74, .40)                  # middle, height of the lower edge, width, height of the board
def lawn_scene(j):
    c = dict(SEASON['summer']); c['g'] = ((.026, .072, .012), (.130, .290, .050), .06); reset('AgX', 'AgX - Medium High Contrast', .2); sky_dome(c); sun_of(c); r = np.random.default_rng(4); holes = [(-.235, 0), (.235, 0)]
    g = mat('earth', (.09, .062, .038), .95); noisy(g, (.05, .034, .020), (.12, .085, .052), 40, 8, bump=.6); mesh('earth', [(-40, -8, 0), (40, -8, 0), (40, 40, 0), (-40, 40, 0)], [(0, 1, 2, 3)], g)
    near = lambda x, y: min(math.hypot(x - a, y - b) for a, b in holes)
    meadow(c, (-2.6, 2.6, -1.9, 2.2), 2600, .20, .068, lambda x, y: 1.0, 31, 6, .0034); meadow(c, (-9, 9, 2.2, 15), 1500, .60, .075, None, 51, 4, .009)
    if not j.get('sign', 1):                    # two holes with a little earth around them; the grass in them is gone
        for o in [o for o in bpy.data.objects if o.name.startswith('gr') and near(o.location.x, o.location.y) < .26]:
            me = o.data.copy(); o.data = me; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(o.matrix_basis); w = (M[:3, :3] @ v.T).T + M[:3, 3]; b = w.reshape(-1, 10, 3).mean(1); d = np.min([np.hypot(b[:, 0] - a, b[:, 1] - q) for a, q in holes], 0); v2 = v.reshape(-1, 10, 3); v2[d < .047] = (0, 0, -1); low = (d >= .047) & (d < .085); v2[low, :, 2] *= .45; me.vertices.foreach_set('co', v2.ravel())
        dark = mat('hole', (.012, .008, .005), 1); soil = mat('soil', (.11, .072, .042), .95); noisy(soil, (.055, .036, .021), (.15, .10, .062), 120, 8, bump=.9)
        for a, b in holes:
            put(lathe(spline([(.0315, -.16), (.0315, -.02), (.0330, .004), (.0400, .0155), (.0520, .0125), (.0700, .0030), (.0760, -.002)], 6), soil, 44, 'rim', True, lambda q, z: .05 * math.sin(5 * q + a * 9) + .035 * math.sin(11 * q)), (a, b, 0)); put(lathe([(0, -.15), (.034, -.15)], dark, 24), (a, b, 0))
            for _ in range(60): q, d = r.uniform(0, 6.3), .035 + abs(r.normal(0, .045)); s = r.uniform(.002, .0075); put(lathe([(0, -s), (s * .8, -s * .5), (s, .1 * s), (s * .6, .8 * s), (0, s)], soil, 7, 'crumb'), (a + d * math.cos(q), b + d * math.sin(q), .012 if d < .06 else .022), (r.uniform(0, 3), 0, q))
    else:
        x, y, z, w, h = SIGN; paint = mat('paint', (.84, .83, .78), .55, coat=.15); tc = coords(paint, (w, h), (0, z + h / 2), axes='xz'); LK(paint, img(paint, 'sign.png', vec=tc).outputs[0], bsdf(paint).inputs['Base Color']); wd = mat('stake', (.80, .79, .74), .6); noisy(wd, (.62, .60, .55), (.84, .83, .78), 40, 8, .30, .55)
        b = box(x - w / 2, x + w / 2, y - .012, y + .012, z, z + h, paint, .003); [box(a - .021, a + .021, .012, .052, -.1, z + h - .03, wd, .003) for a, _ in holes]; nail = mat('nail', (.25, .22, .20), .5, .8); [put(lathe([(0, .0022), (.0035, .0018), (.0046, 0)], nail, 14), (a, y - .0125, q), (math.pi / 2, 0, 0)) for a, _ in holes for q in (z + .045, z + h - .045)]
    house(3.2, 17.5, .95, -.06); [tree((xx, yy, 0), hh, c, 70 + k) for k, (xx, yy, hh) in enumerate(((-8.5, 17, 9), (-15, 27, 12), (14, 24, 11), (-4.5, 30, 13)))]; bush = [tree((xx, 14.6, -.55), 2.1, c, 90 + k, .62) for k, xx in enumerate((-1.1, .5, 6.1, 7.6))]
    if j.get('sign', 1): return camera((-.42, -2.15, .80), (.035, .10, .600), 50, focus=(0, 0, .65), fstop=3.5)
    if j.get('cam') == 'holes': return camera((-.16, -.92, .80), (0, -.02, .0), 46, focus=(0, 0, .02), fstop=4.5)
    return camera((-.42, -2.15, .80), (.035, .10, .600), 50, focus=(0, 0, .65), fstop=3.5)
info = {}
for j in JOBS:
    cam = box_scene(j) if j['scene'] == 'box' else lawn_scene(j); W, H = j['size']; P = project(cam, W, H); q = lambda p: [float(v) for v in (lambda a: (a / a[2])[:2])(P @ np.array([*p, 1.0]))]
    if j['scene'] == 'box': info[j['name']] = dict(size=[W, H], P=P.tolist(), side=[q((BW / 2 + .0005, y, BZ + z)) for y, z in ((.020, .100), (BL - .020, .100), (BL - .020, .006), (.020, .006))])
    else: x, y, z, w, h = SIGN; info[j['name']] = dict(size=[W, H], P=P.tolist(), board=[q((x + a * w / 2, y - .0125, z + b * h)) for a, b in ((-1, 1), (1, 1), (1, 0), (-1, 0))], holes=[q((a, 0, 0)) for a in (-.235, .235)])
    reg = j.get('region')
    if isinstance(reg, str):                    # only the part of the picture where the door or the flag moves
        pts = [(x, y, BZ + z) for x in (-.095, .095) for y, z in ((-.20, -.05), (-.20, .02), (.02, .20), (.02, -.03), (-.10, .16))] if reg == 'door' else [(BW / 2 + .008, y, BZ + z) for y, z in ((.13, .30), (.24, .30), (.13, .06), (.37, .11), (.37, .0), (.30, .25))]
        q2 = np.array([q(p) for p in pts]); m = W * .012; reg = [int(max(0, q2[:, 0].min() - m)), int(max(0, q2[:, 1].min() - m)), int(min(W, q2[:, 0].max() + m)), int(min(H, q2[:, 1].max() + m))]; info[j['name']]['region'] = reg
    shoot(os.path.join(OUT, j['name'] + '.png'), W, H, j.get('spp', 24), reg); f = os.path.join(OUT, 'yard.json'); old = json.load(open(f)) if os.path.exists(f) else {}; old.update(info); json.dump(old, open(f, 'w'))
