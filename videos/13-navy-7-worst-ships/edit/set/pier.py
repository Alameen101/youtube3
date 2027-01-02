# The Navy pier of Video 13, built and lit in Blender (Cycles): wet concrete, bollards, mooring lines with rat guards, a brow (gangway) with a
# canvas banner, and one kind of ship per berth. Nothing here is a photo or an AI picture. The letters are NOT in the 3D pictures: banner and
# berth sign are blank, light gray canvas, and pier13.py paints the words on them later (it knows the camera from cams.json).
# One picture per lamp ('amb' sky, 'pier' lamp posts and windows, 'brow' the lamp above the banner, 'sig' the signal lamp of the ship, 'red', 'neon')
# is saved as linear light (npy, half floats), 'depth' is the distance from the camera. 'walk' is a row of pictures: somebody comes down the pier.
# Usage: env/bin/python pier.py OUT_DIR SIZE SPP WHAT [VIEW ...]      WHAT: still, walk        SIZE: picture width, 16:9
import bpy, bmesh, math, sys, os, json, time
import numpy as np
from mathutils import Vector, Matrix
OUT, SIZE, SPP, WHAT = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; WANT = sys.argv[5:]; os.makedirs(OUT, exist_ok=True)
FOG = FOG0 = (.0165, .0225, .0290); FOGL = [46.0]; FPS = 24
# berth: kind of ship, height of the deck above the pier, where the brow starts on the ship, way of the camera (start, end), lens
VIEWS = {'b7': dict(ship='ao', deck=3.5, zs=1.75, a=(1.9, -15.2, 1.72), b=(-.55, -9.5, 1.70), look=(-1.5, 0, 1.75), look0=(-3.6, 14, 3.4), lens=30),
         'b6': dict(ship='apa', deck=4.6, zs=1.95, a=(.4, -14.8, 1.72), b=(-1.0, -9.4, 1.68), look=(-1.45, 0, 1.95), look0=(-6.5, 14, 6.4), lens=30),
         'b5': dict(ship='lst', deck=2.6, zs=1.60, a=(3.0, -14.6, 1.72), b=(-.3, -9.5, 1.70), look=(-1.6, 0, 1.70), look0=(-3.0, 10, 2.2), lens=30),
         'b4': dict(ship='ae', deck=4.0, zs=1.75, a=(-1.2, -15.0, 1.72), b=(-.7, -9.6, 1.66), look=(-1.5, 0, 1.75), look0=(-4.2, 16, 5.0), lens=30),
         'b3': dict(ship='mso', deck=.35, zs=.75, a=(3.4, -15.0, 1.74), b=(-.6, -9.4, 1.70), look=(-1.45, 0, 1.35), look0=(2.0, 20, 2.4), lens=30),
         'b2': dict(ship='apb', deck=.9, zs=1.15, a=(1.2, -15.4, 1.72), b=(-.7, -9.8, 1.70), look=(-1.9, 0, 1.95), look0=(-5.0, 10, 4.2), lens=29),
         'b1': dict(ship=None, deck=1.6, zs=1.45, a=(1.6, -15.6, 1.72), b=(-.8, -9.7, 1.70), look=(-1.6, 0, 1.60), look0=(-4.0, 20, 1.2), lens=30),
         'a1': dict(ship='ager', deck=1.6, zs=1.45, a=(1.6, -15.6, 1.72), b=(-.8, -9.7, 1.70), look=(-1.6, 0, 1.60), look0=(-4.0, 20, 1.2), lens=30)}
XS, XP, YB = -8.35, 2.0, 0.0            # ship's side, foot of the brow, place of the brow
EDGE, RIGHT = -6.2, 9.6                 # the two edges of the pier
LAMPS = [(7.4, 5.0 + 23 * k, 6.6) for k in range(6)]

# ---------- small tools ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*FOG, 1); bg.inputs[1].default_value = 1.0
    s.view_settings.view_transform = 'Raw' if 'Raw' in {i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items} else 'Standard'; return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def N(m, kind, **kw):
    n = m.node_tree.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def LK(m, a, b): m.node_tree.links.new(a, b)
def fog_on(m, sh):
    """the fog lies in the material: the further away, the less of the thing and the more of the fog (only for what the camera sees directly)"""
    out = m.node_tree.nodes['Material Output']; cd = N(m, 'ShaderNodeCameraData'); mu = N(m, 'ShaderNodeMath', operation='MULTIPLY'); mu.inputs[1].default_value = -1 / FOGL[0]; LK(m, cd.outputs['View Distance'], mu.inputs[0]); ex = N(m, 'ShaderNodeMath', operation='EXPONENT'); LK(m, mu.outputs[0], ex.inputs[0])
    lp = N(m, 'ShaderNodeLightPath'); iv = N(m, 'ShaderNodeMath', operation='SUBTRACT'); iv.inputs[0].default_value = 1; LK(m, ex.outputs[0], iv.inputs[1]); f = N(m, 'ShaderNodeMath', operation='MULTIPLY'); LK(m, iv.outputs[0], f.inputs[0]); LK(m, lp.outputs['Is Camera Ray'], f.inputs[1])
    e = N(m, 'ShaderNodeEmission'); e.name = 'fog'; e.inputs[0].default_value = (*FOG, 1); mx = N(m, 'ShaderNodeMixShader'); LK(m, f.outputs[0], mx.inputs[0]); LK(m, sh, mx.inputs[1]); LK(m, e.outputs[0], mx.inputs[2]); LK(m, mx.outputs[0], out.inputs['Surface'])
_m = {}
def mat(name, col=(.5, .5, .5), rough=.5, metal=0.0, coat=0.0, emit=None, power=1.0, bump=None, rust=0.0, wet=False, plates=None):
    """bump: (scale, strength); rust: how much of it runs down; wet: puddles; plates: size of steel plates or planks (length, height, depth of the seam)"""
    if name in _m: return _m[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; I = b.inputs; I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .1
    if emit: I['Emission Color'].default_value = (*emit, 1); I['Emission Strength'].default_value = power
    tc = N(m, 'ShaderNodeTexCoord'); P = tc.outputs['Object']; h = None
    def noise(sc, det=3, v=P): n = N(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; LK(m, v, n.inputs['Vector']); return n.outputs[0]
    def ramp(v, a, b_, c=0.0, d=1.0): r = N(m, 'ShaderNodeMapRange'); [r.inputs[k].default_value.__class__ and setattr(r.inputs[k], 'default_value', q) for k, q in (('From Min', a), ('From Max', b_), ('To Min', c), ('To Max', d))]; LK(m, v, r.inputs['Value']); return r.outputs[0]
    base = None
    if wet:
        p = ramp(noise(.33, 4), .50, .64); q = ramp(noise(3.1, 5), .3, .7); r = N(m, 'ShaderNodeMix', data_type='FLOAT'); r.inputs[2].default_value = .46; r.inputs[3].default_value = .045; LK(m, p, r.inputs[0]); LK(m, r.outputs[0], I['Roughness'])
        c = N(m, 'ShaderNodeMix', data_type='RGBA'); c.inputs['A'].default_value = (*[x * .72 for x in col], 1); c.inputs['B'].default_value = (*[x * 1.35 for x in col], 1); LK(m, q, c.inputs['Factor']); c2 = N(m, 'ShaderNodeMix', data_type='RGBA'); c2.inputs['B'].default_value = (*[x * .42 for x in col], 1); LK(m, p, c2.inputs['Factor']); LK(m, c.outputs['Result'], c2.inputs['A']); LK(m, c2.outputs['Result'], I['Base Color'])
        g = N(m, 'ShaderNodeMath', operation='MULTIPLY'); LK(m, noise(26, 5), g.inputs[0]); k = N(m, 'ShaderNodeMath', operation='SUBTRACT'); k.inputs[0].default_value = 1; LK(m, p, k.inputs[1]); LK(m, k.outputs[0], g.inputs[1]); h = g.outputs[0]; bump = bump or (0, .10)
    if rust:
        mp = N(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1.7, .10); LK(m, P, mp.inputs['Vector']); v = ramp(noise(1.6, 6, mp.outputs[0]), .60 - .12 * rust, .80); c = N(m, 'ShaderNodeMix', data_type='RGBA'); c.inputs['A'].default_value = (*col, 1); c.inputs['B'].default_value = (.13, .055, .022, 1); LK(m, v, c.inputs['Factor']); base = c.outputs['Result']; LK(m, base, I['Base Color'])
    if plates:
        sp = N(m, 'ShaderNodeSeparateXYZ'); LK(m, P, sp.inputs[0]); cb = N(m, 'ShaderNodeCombineXYZ'); LK(m, sp.outputs['Y'], cb.inputs[0]); LK(m, sp.outputs['Z'], cb.inputs[1]); br = N(m, 'ShaderNodeTexBrick'); LK(m, cb.outputs[0], br.inputs['Vector']); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = plates[0]; br.inputs['Row Height'].default_value = plates[1]; br.inputs['Mortar Size'].default_value = plates[2]; br.inputs['Mortar Smooth'].default_value = .8
        a = N(m, 'ShaderNodeMath', operation='MULTIPLY_ADD'); a.inputs[1].default_value = -1; LK(m, br.outputs['Fac'], a.inputs[0]); LK(m, ramp(noise(.9, 2), 0, 1, 0, .55), a.inputs[2]); h = a.outputs[0]; bump = bump or (0, .35)
    if bump:
        bp = N(m, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump[1]; bp.inputs['Distance'].default_value = .05; LK(m, h if h else noise(bump[0], 4), bp.inputs['Height']); LK(m, bp.outputs[0], I['Normal'])
    fog_on(m, b.outputs[0]); _m[name] = m; return m
def mesh(name, v, f, m, smooth=False, bevel=0.0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], f); me.materials.append(m); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = link(bpy.data.objects.new(name, me))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    return o
CUBE = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def box(x0, x1, y0, y1, z0, z1, m, bevel=0.0, name='box'): return mesh(name, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], CUBE, m, False, bevel)
def cyl(a, b, r, m, r2=None, seg=14, name='cyl'):
    """a round bar from a to b"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); r2 = r if r2 is None else r2; v = [p + (u * math.cos(t) + w * math.sin(t)) * q for p, q in ((a, r), (b, r2)) for t in [2 * math.pi * i / seg for i in range(seg)]]
    return mesh(name, v, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg)), tuple(range(seg, 2 * seg))], m, seg > 8)
def tube(pts, r, m, name='tube', res=3):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); return link(bpy.data.objects.new(name, c))
def hang(a, b, sag, n=24):
    """a line that hangs between two points"""
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)) for t in [i / n for i in range(n + 1)]]
def lathe(at, prof, m, axis='z', seg=28):
    v, f, n = [], [], len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof: p = (r * math.cos(a), r * math.sin(a), z); p = p if axis == 'z' else (p[0], p[2], p[1]) if axis == 'y' else (p[2], p[0], p[1]); v.append((at[0] + p[0], at[1] + p[1], at[2] + p[2]))
    for i in range(seg): j = (i + 1) % seg; f += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    return mesh('lathe', v, f, m, True)
def lamp(grp, kind, at, power, col, to=None, **kw):
    l = bpy.data.lights.new(grp, kind); l.energy = power; l.color = col
    for k, v in kw.items(): setattr(l, k, v)
    o = link(bpy.data.objects.new(grp, l)); o.location = at; o['grp'] = grp
    if to: o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    return o
def glow(o, grp): o['grp'] = grp; return o
WARM, COLD, WHITE = (1.0, .73, .43), (.78, .90, 1.0), (1.0, .93, .82)

# ---------- the pier ----------
def pier():
    con = mat('concrete', (.115, .118, .118), wet=True); box(EDGE, RIGHT, -40, 150, -.9, 0, con); dark = mat('joint', (.010, .010, .011), .8); st = mat('rail', (.33, .32, .31), .28, .9); tim = mat('timber', (.070, .048, .032), .75, bump=(9, .5))
    for y in range(-40, 150, 6): box(EDGE, RIGHT, y, y + .035, .0005, .003, dark)
    for x in (4.15, 5.58):
        box(x - .10, x + .10, -40, 150, .0005, .004, dark); box(x - .035, x + .035, -40, 150, .002, .012, st)
    for y in range(-40, 150, 5):            # the timber at the edge lies on blocks
        box(EDGE + .02, EDGE + .34, y + .05, y + 4.9, .16, .46, tim, .02); box(EDGE + .05, EDGE + .30, y + 1.2, y + 1.6, 0, .17, tim); box(EDGE + .05, EDGE + .30, y + 3.6, y + 4.0, 0, .17, tim)
    pile = mat('pile', (.030, .024, .020), .6)
    for y in range(-38, 150, 5): cyl((EDGE - .20, y, -3.4), (EDGE - .20, y, .05), .19, pile, seg=10)
    iron = mat('bollard', (.032, .034, .036), .38, .5, coat=.3)
    for y in (-7.5, 7.5, 24, 46, 70, 96):
        for d in (-.42, .42): lathe((EDGE + 1.05, y + d, 0), [(.34, 0), (.34, .06), (.21, .12), (.19, .62), (.27, .70), (.27, .80), (.12, .88), (0, .89)], iron)
        box(EDGE + .62, EDGE + 1.48, y - .95, y + .95, 0, .05, iron, .01)
    post = mat('post', (.05, .055, .058), .45, .6)
    for x, y, z in LAMPS:
        cyl((x + .9, y, 0), (x + .9, y, z + .1), .085, post, .06); cyl((x + .9, y, z + .05), (x, y, z + .18), .045, post); lathe((x, y, z), [(.04, .20), (.12, .16), (.30, .02), (.31, 0)], post)
        glow(lathe((x, y, z - .02), [(0, -.10), (.09, -.08), (.14, 0)], mat('bulb', (0, 0, 0), emit=WARM, power=55)), 'pier')
    wa = mat('water', (.004, .007, .009), .045); g = 160; ys = np.linspace(-60, 200, 3); mesh('water', [(-160, -60, -2.5), (160, -60, -2.5), (160, 260, -2.5), (-160, 260, -2.5)], [(0, 1, 2, 3)], wa)
    # waves: a bump that is stretched along the pier
    if 'waves' not in wa:
        wa['waves'] = 1; tc = N(wa, 'ShaderNodeTexCoord'); mp = N(wa, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.9, .42, 1); LK(wa, tc.outputs['Object'], mp.inputs['Vector']); n = N(wa, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 5; LK(wa, mp.outputs[0], n.inputs['Vector']); bp = N(wa, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .16; bp.inputs['Distance'].default_value = .5; LK(wa, n.outputs[0], bp.inputs['Height']); LK(wa, bp.outputs[0], wa.node_tree.nodes['Principled BSDF'].inputs['Normal'])
def line(a, b, sag, guard=True, slack=False):
    """a mooring line, two metres before the ship a rat guard"""
    rope = mat('rope', (.36, .31, .22), .85, bump=(60, .6)); p = hang(a, b, sag); tube(p, .040, rope)
    if guard: k = 17; q, r = Vector(p[k]), Vector(p[k + 1]); d = (r - q).normalized(); cyl(q, q + d * .16, .05, mat('guard', (.55, .56, .55), .35, .7), .46, 26)
def brow(zs, empty=False):
    """the gangway. Returns the corners of the banner and of the berth sign"""
    al = mat('alu', (.42, .43, .44), .38, .8); wood = mat('plank', (.20, .14, .085), .7, bump=(7, .4)); a, b = Vector((XS + .25, YB, zs)), Vector((XP, YB, .32)); L = (b - a).length; d = (b - a).normalized(); up = Vector((0, 0, 1)); P = lambda u, h, y=0: a + d * u + up * h + Vector((0, y, 0))
    v = [P(u, h, y) for u in (0, L) for y in (0, 1.0) for h in (-.10, -.02)]; mesh('deck', v, CUBE, wood)
    for y in (0, 1.0):
        cyl(P(0, 1.13, y), P(L, 1.13, y), .032, al); cyl(P(0, -.06, y), P(L, -.06, y), .055, al)
        if y: cyl(P(0, .58, y), P(L, .58, y), .022, al)
        for i in range(10): u = .15 + i * (L - .3) / 9; cyl(P(u, -.05, y), P(u, 1.14, y), .024, al)
    for y in (.12, .88): cyl(b + Vector((.02, y - .06, -.17)), b + Vector((.02, y + .06, -.17)), .15, mat('wheel', (.02, .02, .02), .6), seg=22)
    if empty: cyl(P(.1, -.1, .5), (a[0] + .1, .5, -3), .10, al)            # nothing holds it but one post in the water
    can = mat('canvas', (.80, .80, .80), .82, bump=(170, .12)); nu, nh = 96, 10; u0, u1, h0, h1 = .55, L - .95, .035, 1.075; q = lambda i, k: (u0 + (u1 - u0) * i / nu, h0 + (h1 - h0) * k / nh); wave = lambda u, h: -.045 - .020 * math.sin(u * 2.3 + 1.1 * h) * (1 - abs(2 * (h - h0) / (h1 - h0) - 1) ** 3) - .010 * math.sin(u * 5.9)
    mesh('banner', [P(u, h, wave(u, h)) for u, h in (q(i, k) for i in range(nu + 1) for k in range(nh + 1))], [(i * (nh + 1) + k, (i + 1) * (nh + 1) + k, (i + 1) * (nh + 1) + k + 1, i * (nh + 1) + k + 1) for i in range(nu) for k in range(nh)], can, True)
    lace = mat('lace', (.75, .73, .66), .8)
    for i in range(23):
        u = u0 + .06 + (u1 - u0 - .12) * i / 22; tube([P(u, h1 - .03, -.05), P(u + .05, 1.17, -.02), P(u + .1, 1.13, .035)], .007, lace, res=1)
    post = mat('post', (.05, .055, .058), .45, .6); sx, sy = 2.72, -.95; cyl((sx, sy + .06, 0), (sx, sy + .06, 2.42), .038, post); wh = mat('enamel', (.80, .80, .80), .22, coat=.6); box(sx - .40, sx + .40, sy - .012, sy + .012, 1.50, 2.30, wh, .004, 'sign')
    lathe((sx, sy - .30, 2.62), [(.03, .10), (.10, .07), (.17, 0)], post); tube([(sx, sy + .06, 2.42), (sx, sy + .02, 2.72), (sx, sy - .30, 2.72)], .014, post)
    lamp('pier', 'SPOT', (sx, sy - .34, 2.60), 26, WARM, (sx, sy + .02, 1.80), spot_size=math.radians(98), spot_blend=.7, shadow_soft_size=.03)
    return [tuple(P(u, h, -.045)) for u, h in ((u0, h1), (u1, h1), (u1, h0), (u0, h0))], [(sx - .40, sy - .014, 2.30), (sx + .40, sy - .014, 2.30), (sx + .40, sy - .014, 1.50), (sx - .40, sy - .014, 1.50)]

# ---------- the ships ----------
GRAY = (.215, .235, .252)
def side(deck, y0=-46, y1=64, m=None, flare=.0, top=True, rail=True):
    m = m or mat('haze', GRAY, .48, rust=.8, plates=(6.4, 1.9, .022)); boot = mat('boot', (.012, .013, .014), .5); mesh('hull', [(XS, y0, -1.75), (XS, y1, -1.75), (XS - flare, y1, deck), (XS - flare, y0, deck)], [(0, 1, 2, 3)], m); mesh('boot', [(XS, y0, -3.2), (XS, y1, -3.2), (XS, y1, -1.75), (XS, y0, -1.75)], [(0, 1, 2, 3)], boot); box(XS - 14, XS - flare, y0, y1, deck - .05, deck, m)
    mesh('bow', [(XS, y1, -3.2), (XS - 7, y1 + 16, -3.2), (XS - 7, y1 + 18, deck + 1), (XS - flare, y1, deck)], [(0, 1, 2, 3)], m); cyl((XS, y0, deck - .9), (XS, y1, deck - .9), .055, m)
    if rail:
        w = mat('rails', (.42, .44, .45), .5)
        for h in (.38, .72, 1.06): cyl((XS - flare - .12, y0, deck + h), (XS - flare - .12, y1, deck + h), .013, w, seg=6)
        for i in range(int((y1 - y0) / 1.8)): y = y0 + i * 1.8; cyl((XS - flare - .12, y, deck), (XS - flare - .12, y, deck + 1.08), .020, w, seg=6)
def ports(pts, r=.17, power=9, col=WARM, x=XS + .012):
    """lit portholes with a brass ring"""
    br = mat('ring', (.35, .27, .13), .35, .9); e = mat(f'port{power}', (0, 0, 0), emit=col, power=power)
    for y, z in pts: glow(lathe((x, y, z), [(0, 0), (r, 0)], e, 'x', 22), 'pier'); lathe((x, y, z), [(r, .0), (r + .012, .03), (r + .05, .03), (r + .055, -.02)], br, 'x', 22)
def lights_on(pts, col, power, grp='pier'):
    for x, y, z in pts: glow(lathe((x, y, z), [(0, -.09), (.08, -.05), (.09, 0), (.05, .07), (0, .09)], mat(f'deckl{col}{power}', (0, 0, 0), emit=col, power=power), seg=14), grp); lamp(grp, 'POINT', (x, y - .1, z - .12), power * .9, col, shadow_soft_size=.08)
def house(x0, x1, y0, y1, z0, z1, win=None): m = mat('house', (.235, .255, .272), .5, plates=(4.0, 2.3, .015), rust=.35); box(x0, x1, y0, y1, z0, z1, m, .04); win and ports(win, x=x1 + .012)
def mast(x, y, z0, h, r=.20, yards=()):
    m = mat('mastm', (.20, .215, .23), .5); cyl((x, y, z0), (x, y, z0 + h), r, m, r * .6)
    for q, w in yards: cyl((x - w, y, z0 + q), (x + w, y, z0 + q), .05, m, seg=8)
def ship_ao(d):
    side(d); hose = mat('hose', (.012, .012, .013), .42); mast(XS - 3.4, 13, d, 13.5, .34); mast(XS - 3.4, 33, d, 13.5, .34); m = mat('mastm', (.2, .2, .2)); cyl((XS - 3.4, 13, d + 9.5), (XS + 1.4, 10, d + 8.6), .13, m); cyl((XS - 3.4, 33, d + 9.5), (XS + 1.4, 30, d + 8.6), .13, m)
    for k in range(3): tube(hang((XS + 1.3 - .3 * k, 10 + .4 * k, d + 8.4), (XS - 1.0, 21 + 1.2 * k, d + 1.4), 2.6 + .5 * k), .105, hose); tube(hang((XS + 1.2, 30.2, d + 8.4), (XS - 1, 17 - k, d + 1.3), 3.0 + .4 * k), .105, hose)
    tube([(XS - .3, 5.2, d + .4), (XS + .15, 5.2, d + .25), (XS + .3, 5.2, d - .6), (XS + .3, 5.3, .6), (XS + 1.4, 5.5, .35), (EDGE + 1.0, 5.6, .55), (EDGE + 2.2, 5.0, .13), (EDGE + 3.6, 3.6, .13), (EDGE + 3.2, 2.2, .13)], .115, hose)
    house(XS - 9, XS - 1.6, 40, 58, d, d + 8, [(42 + 2.2 * i, d + 1.7 + 2.6 * k) for i in range(7) for k in range(3)]); red = mat('drum', (.21, .030, .020), .42, .3); gr = mat('drum2', (.055, .085, .070), .42, .3)
    for i, (x, y) in enumerate(((-4.55, 4.4), (-3.9, 4.75), (-4.3, 5.15), (6.6, -2.4), (6.0, -2.1), (6.45, -1.7))): lathe((x, y, 0), [(0, 0), (.285, 0), (.295, .02), (.285, .28), (.295, .30), (.285, .58), (.295, .60), (.290, .87), (.27, .88), (.265, .86), (0, .86)], red if i % 2 else gr)
    lights_on([(XS - 1.2, 16, d + 3.2), (XS - 1.2, 28, d + 3.2)], WHITE, 40)
def boat(x, y, z):
    """a landing craft that hangs on the ship"""
    m = mat('boat', (.17, .187, .20), .5); L, w, h = 10.4, 1.55, 1.9; v = [(x - w * .86, y, z + .55), (x + w * .86, y, z + .55), (x - w, y + .15, z + h), (x + w, y + .15, z + h), (x - w * .80, y + 3, z), (x + w * .80, y + 3, z), (x - w * .80, y + L, z + .1), (x + w * .80, y + L, z + .1), (x - w, y + L, z + h - .15), (x + w, y + L, z + h - .15)]
    mesh('lcvp', v, [(0, 1, 3, 2), (0, 1, 5, 4), (4, 5, 7, 6), (6, 7, 9, 8), (1, 3, 9, 7, 5), (0, 4, 6, 8, 2)], m, bevel=.05); return m
def ship_apa(d):
    side(d); m = mat('mastm', (.2, .2, .2))
    for y in (6.5, 21.5, 37):
        boat(XS - .5, y, d + 1.6); boat(XS - .5, y, d + 4.3)
        for q in (y + 1.2, y + 8.6): tube([(XS - 3.2, q, d), (XS - 3.0, q, d + 6.6), (XS - 1.6, q, d + 7.6), (XS + .2, q, d + 7.5)], .15, m, res=2); cyl((XS - .5, q, d + 6.2), (XS - .5, q, d + 7.5), .03, m, seg=6)
    net = mat('net', (.17, .13, .075), .9); r = np.random.default_rng(5); y0, y1, z0 = 3.4, 9.4, .2             # the cargo net on her side
    for i in range(17): y = y0 + (y1 - y0) * i / 16; tube([(XS + .16 + .10 * math.sin(z * 1.9 + i), y + .05 * math.sin(z * 2.7 + i * 1.3), z) for z in np.linspace(z0, d + .1, 14)], .020, net, res=1)
    for k in range(13): z = z0 + (d - z0) * k / 12; tube([(XS + .16 + .10 * math.sin(z * 1.9 + q * 2.6), q, z - .05 * abs(math.sin(q * 2.6 * 3.14))) for q in np.linspace(y0, y1, 30)], .020, net, res=1)
    house(XS - 10, XS - 3.4, 46, 62, d, d + 9, [(48 + 2 * i, d + 1.8 + 2.7 * k) for i in range(6) for k in range(3)]); sea = mat('bag', (.40, .38, .31), .9, bump=(8, .5))
    for x, y, a in ((-4.4, 3.2, .1), (-3.85, 3.5, -.12), (-4.1, 4.1, .3)): b = lathe((0, 0, 0), [(0, 0), (.19, .01), (.215, .10), (.20, .45), (.215, .80), (.17, .93), (.07, .98), (.08, 1.05), (0, 1.05)], sea, seg=18); b.location = (x, y, 0); b.rotation_euler = (a * .6, a * .5, 0)
    lights_on([(XS - .3, 5.2, d + 2.4), (XS - 2, 19.5, d + 3)], WHITE, 40)
def ship_lst(d):
    side(d, m=mat('haze', GRAY, .5, rust=1.3, plates=(6.4, 1.9, .022))); m = mat('pont', (.165, .18, .19), .55, rust=1.2)
    for i in range(12):                     # pontoon sections, strapped to her side
        for k in range(2): box(XS + .02, XS + 1.05, 4.6 + 1.78 * i, 4.6 + 1.78 * i + 1.66, -.75 + 1.62 * k, -.75 + 1.62 * k + 1.50, m, .06)
    ch = mat('mastm', (.2, .2, .2)); boat(XS - 1.5, 27, d + 2.6); [tube([(XS - 4, q, d), (XS - 3.8, q, d + 6), (XS - 1.2, q, d + 6.6)], .13, ch) for q in (28.4, 35.4)]; house(XS - 9, XS - 1.3, 39, 56, d, d + 7.4, [(41 + 2.1 * i, d + 1.7 + 2.5 * k) for i in range(7) for k in range(2)])
    gun = mat('mastm', (.2, .2, .2)); lathe((XS - 2.2, 12, d), [(1.25, 0), (1.25, 1.15), (1.18, 1.15), (1.18, 0)], gun); cyl((XS - 2.2, 12, d + 1.2), (XS - .9, 9.6, d + 2.5), .055, gun); cyl((XS - 2.0, 12.3, d + 1.2), (XS - .7, 9.9, d + 2.5), .055, gun)
    tim = mat('timber', (.07, .048, .032)); [box(-4.9 + .02 * k, -3.2, 3.4 + .38 * i, 3.68 + .38 * i, .02 + .20 * k, .20 + .20 * k, tim, .01) for k in range(3) for i in range(5 - k)]
    lights_on([(XS - .6, 3.4, d + 2.3), (XS - 1, 24, d + 2.6)], WHITE, 40)
def bomb(x, y, z, m, band):
    lathe((x, y, z), [(0, 0), (.035, .01), (.05, .05), (.10, .22), (.135, .42), (.137, 1.05), (.115, 1.32), (.075, 1.50), (.07, 1.52)], m, 'y', 20); lathe((x, y, z), [(.1375, .50), (.1380, .505), (.1380, .56), (.1375, .565)], band, 'y', 20)
def ship_ae(d):
    side(d); mast(XS - 3.2, 14, d, 12, .30, ((10.6, 1.8),)); mast(XS - 3.2, 34, d, 14, .32, ((12, 2.2),)); m = mat('mastm', (.2, .2, .2)); cyl((XS - 3.2, 14, d + 2), (XS + 1.0, 6.6, d + 7.4), .12, m); cyl((XS - 3.2, 34, d + 2), (XS + 1, 23, d + 8), .12, m); cyl((XS + 1.0, 6.6, d + 7.4), (XS + 1.0, 6.6, 1.3), .012, m, seg=6)
    ob, ye, pal = mat('bomb', (.055, .070, .036), .42, coat=.15), mat('band', (.55, .38, .03), .5), mat('pallet', (.20, .15, .09), .85)
    for px, py in ((-4.75, 4.2), (-2.9, 4.5), (6.2, 1.5), (6.35, 4.2), (-4.45, -3.3), (2.35, -2.9), (3.75, -3.2)):
        for i in range(3): box(px - .62, px + .62, py + .25 + .5 * i, py + .35 + .5 * i, .02, .13, pal)
        for k in range(3):
            for i in range(4 - (k % 2)): bomb(px - .45 + .29 * i + .145 * (k % 2), py, .275 + .25 * k, ob, ye)
        for i in (0, 1): tube([(px - .62, py + .42 + .62 * i, .10), (px - .60, py + .42 + .62 * i, .90), (px + .60, py + .42 + .62 * i, .90), (px + .62, py + .42 + .62 * i, .10)], .012, m, res=1)
    house(XS - 9, XS - 1.4, 41, 58, d, d + 8, [(43 + 2.2 * i, d + 1.7 + 2.6 * k) for i in range(7) for k in range(3)])
    glow(lathe((XS - 1.9, 9, d + 5.2), [(0, -.14), (.12, -.08), (.14, 0), (.08, .11), (0, .14)], mat('redlamp', (0, 0, 0), emit=(1, .03, .015), power=160), seg=16), 'red'); lamp('red', 'POINT', (XS - 1.3, 8.4, d + 4.9), 900, (1, .045, .02), shadow_soft_size=.12); lamp('red', 'POINT', (XS + 1.6, 6.5, 6.4), 500, (1, .045, .02), shadow_soft_size=.2)
def ship_mso(d):
    w = mat('wood', (.245, .262, .275), .52, plates=(5.2, .20, .016), rust=.25); side(d, -10, 27, w, rail=False); cap = mat('varnish', (.26, .115, .040), .30, coat=.8, bump=(5, .15)); box(XS - .22, XS + .10, -10, 27, d, d + .09, cap, .015)
    r = mat('rails', (.42, .44, .45), .5)
    for i in range(19): y = -9.5 + i * 2; cyl((XS - .1, y, d), (XS - .1, y, d + 1.0), .022, r, seg=6)
    for h in (.5, 1.0): cyl((XS - .1, -10, d + h), (XS - .1, 27, d + h), .014, r, seg=6)
    house(XS - 5.6, XS - 1.0, 8, 19, d, d + 2.4, [(9.4 + 1.9 * i, d + 1.45) for i in range(5)]); house(XS - 5.0, XS - 1.5, 10.5, 17, d + 2.4, d + 4.7, [(11.6 + 1.5 * i, d + 3.75) for i in range(4)]); mast(XS - 3.2, 15.5, d + 4.7, 8.5, .15, ((5.4, 1.5), (7.2, .8)))
    dr = mat('reel', (.10, .11, .115), .5); cyl((XS - 2.8, 1.9, d + 1.15), (XS - 1.2, 1.9, d + 1.15), .95, dr, seg=30); [cyl((XS - 2.8 + q, 1.9, d + 1.15), (XS - 2.72 + q, 1.9, d + 1.15), 1.22, mat('reelside', (.25, .27, .28), .5), seg=30) for q in (0, 1.6)]
    pig = mat('pig', (.62, .60, .55), .4, coat=.3)
    for y in (4.2, 5.4): b = lathe((0, 0, 0), [(0, 0), (.12, .08), (.22, .35), (.25, .9), (.22, 1.9), (.10, 2.5), (0, 2.6)], pig, 'y'); b.location = (XS - 1.1, y - .2, d + .42 + .5 * (y > 5));
    lights_on([(XS - .75, 9.6, d + 2.15), (XS - .75, 14.6, d + 2.15), (XS - .9, 2.8, d + 2.5)], WARM, 34); cyl((-4.7, 1.4, .02), (EDGE + .25, 1.75, 2.75), .026, cap); tube([(EDGE + .25, 1.75, 2.75), (EDGE + .20, 1.76, 2.92), (EDGE + .33, 1.74, 2.98), (EDGE + .43, 1.73, 2.90)], .018, mat('brass', (.55, .38, .12), .3, 1))
def ship_apb(d):
    m = mat('house', (.235, .255, .272), .5, plates=(4.0, 2.3, .015), rust=.35); side(d, -46, 60, rail=False); box(XS - 12, XS - .9, -46, 58, d, d + 10.5, m); wd = mat('window', (0, 0, 0), emit=(1.0, .66, .30), power=.62); wd2 = mat('window2', (0, 0, 0), emit=(1.0, .76, .46), power=.34); fr = mat('frame', (.36, .38, .39), .5); r = mat('rails', (.42, .44, .45), .5); rng = np.random.default_rng(8)
    for k in range(3):
        z = d + 1.05 + 3.2 * k; box(XS - .9, XS - .02, -46, 58, d + 3.2 * k - .10, d + 3.2 * k, m)
        for h in (.5, 1.0): cyl((XS - .05, -46, d + 3.2 * k + h), (XS - .05, 58, d + 3.2 * k + h), .016, r, seg=6)
        for i in range(50): cyl((XS - .05, -40 + 2 * i, d + 3.2 * k), (XS - .05, -40 + 2 * i, d + 3.2 * k + 1.0), .020, r, seg=6)
        for i in range(34):
            y = -40 + 2.9 * i; box(XS - .905, XS - .875, y - .07, y + 1.17, z - .07, z + .97, fr); on = rng.random() > .16
            glow(mesh('win', [(XS - .865, y, z), (XS - .865, y + 1.1, z), (XS - .865, y + 1.1, z + .9), (XS - .865, y, z + .9)], [(0, 1, 2, 3)], wd if on and rng.random() > .35 else wd2 if on else fr), 'pier'); box(XS - .87, XS - .85, y + .53, y + .57, z, z + .9, fr)
        for y in (6, 14.7, 23.4): lamp('pier', 'AREA', (XS - .8, y + .55, z + .5), 26, (1.0, .72, .40), (XS + 6, y + .55, z - 1.2), size=2.2)
    sg = mat('signbox', (.030, .034, .040), .4, .4); x0 = XS + .55; box(x0, x0 + 1.05, 5.0, 5.22, d + 1.75, d + 6.55, sg, .03); [cyl((XS - .9, 5.1, d + h), (x0, 5.1, d + h), .03, r, seg=8) for h in (2.1, 6.2)]
    lamp('neon', 'AREA', (x0 + .5, 4.72, d + 4.1), 210, (1, .11, .06), (x0 + .5, -4, d + 1.6), size=1.0); return dict(neon=[(x0, 4.99, d + 6.55), (x0 + 1.05, 4.99, d + 6.55), (x0 + 1.05, 4.99, d + 1.75), (x0, 4.99, d + 1.75)])
def ship_ager(d):
    side(d, -14, 30, mat('haze', (.30, .32, .335), .5, plates=(5.0, 1.7, .020), rust=.35)); house(XS - 7, XS - 1.3, 13.5, 22, d, d + 2.6, [(14.8 + 1.7 * i, d + 1.5) for i in range(4)]); house(XS - 6, XS - 1.9, 14.5, 20.5, d + 2.6, d + 5.0, [(15.4 + 1.6 * i, d + 3.8) for i in range(3)]); mast(XS - 3.6, 12.0, d, 14, .22, ((8.5, 2.0), (11, 1.4), (12.6, .7))); mast(XS - 3.6, 25.5, d, 12.5, .22, ((8, 1.8), (10.5, 1.2))); cyl((XS - 3.6, 12, d + 13), (XS - 3.6, 25.5, d + 11.8), .012, mat('mastm', (.2, .2, .2)), seg=6)
    lights_on([(XS - 1.0, 9.6, d + 2.2), (XS - 1.1, 17.8, d + 2.9)], WHITE, 34)
SHIPS = dict(ao=ship_ao, apa=ship_apa, lst=ship_lst, ae=ship_ae, mso=ship_mso, apb=ship_apb, ager=ship_ager)

# ---------- one berth ----------
def berth(v):
    pier(); ex = {}
    if v['ship']: ex = SHIPS[v['ship']](v['deck']) or {}
    ban, sign = brow(v['zs'], not v['ship']); d = v['deck']; B = EDGE + 1.05
    if v['ship']:
        for y, y2, s in ((7.5, 15.5, .55), (-7.5, -16, .5), (24, 34, .5), (7.08, 12.5, .7)): line((B, y, .5), (XS - .1, y2, d + .12), s * (.5 + .1 * d), True)
    else:
        for y, x2, y2 in ((7.5, -7.3, 11.2), (-7.5, -7.4, -11.5), (24, -7.3, 27), (7.08, -7.6, 8.6)):          # the lines of a ship that isn't there: over the edge, into the water
            line((B, y, .5), (EDGE + .1, y + (y2 - y) * .5, .47), .05, False); tube(hang((EDGE + .1, y + (y2 - y) * .5, .47), (x2, y2, -2.6), -.18, 14), .040, mat('rope', (.36, .31, .22), .85))
    # lamps: the sky, the posts, the lamp above the banner, the signal lamp on the ship's bridge
    lamp('amb', 'AREA', (2, -20, 24), 1500, (.50, .68, 1.0), (-2, 6, 0), size=26)
    for x, y, z in LAMPS[:4]: lamp('pier', 'SPOT', (x, y, z - .12), 1150, WARM, (x - 1.0, y, 0), spot_size=math.radians(150), spot_blend=.8, shadow_soft_size=.12)
    lamp('pier', 'SPOT', (7.4, -18, 6.5), 900, WARM, (3.0, -14, 0), spot_size=math.radians(140), spot_blend=.9, shadow_soft_size=.15)
    lamp('brow', 'SPOT', (-2.2, -4.6, 5.4), 620, (1.0, .84, .62), (-2.9, 0, 1.55), spot_size=math.radians(92), spot_blend=.75, shadow_soft_size=.10)
    S = (XS + .4, 13.5, max(5.2, d + 3.1)) if v['ship'] else (XS + .4, 13.5, 5.2); ex['sig'] = S; lamp('sig', 'SPOT', (-6.4, -3.6, 4.6), 1500, COLD, (-2.6, .2, 1.3), spot_size=math.radians(80), spot_blend=.6, shadow_soft_size=.05); lamp('sig', 'POINT', (XS + .9, 12.9, S[2]), 1300, COLD, shadow_soft_size=.16)
    return dict(banner=ban, sign=sign, lamps=LAMPS, **ex)

# ---------- three more views: the whole pier, the wooden hull, the hotel in the river ----------
rngw = np.random.default_rng(3)
def ghost(y0, y1, deck, kind, k):
    """a ship seen from far away: hull, houses, masts, a few lit windows"""
    m = mat('haze', GRAY, .48, rust=.8, plates=(6.4, 1.9, .022)); h = mat('house', (.235, .255, .272), .5, plates=(4.0, 2.3, .015), rust=.35); x1, x0 = XS, XS - 11; mesh('hull', [(x1, y0 + 2, -3.2), (x1, y1 - 4, -3.2), (x0 / 2 + x1 / 2, y1, -3.2), (x0, y1 - 4, -3.2), (x0, y0 + 2, -3.2), (x1, y0 + 1, deck), (x1, y1 - 4, deck), (x0 / 2 + x1 / 2, y1 + 1.5, deck + .8), (x0, y1 - 4, deck), (x0, y0 + 1, deck)], [(0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9), (5, 6, 7, 8, 9)], m); L = y1 - y0; g = f'l{k}'
    e = mat('gw', (0, 0, 0), emit=WARM, power=7)
    def hou(a, b, z0, z1, w=2.4, rows=1):
        box(x0 + 2, x1 - 1.2, y0 + a * L, y0 + b * L, z0, z1, h, .05); n = int((b - a) * L / w)
        for r in range(rows):
            for i in range(n): glow(box(x1 - 1.21, x1 - 1.17, y0 + a * L + .7 + i * w, y0 + a * L + 1.15 + i * w, z0 + 1.2 + 2.6 * r, z0 + 1.65 + 2.6 * r, e), g)
    for i in range(int(L / 1.9)): kind != 'mso' and rngw.random() > .30 and glow(lathe((x1 + .02, y0 + 2.4 + 1.8 * i, deck - 1.5), [(0, 0), (.15, 0)], e, 'x', 10), g)          # lit portholes in her side
    fun = {'ao': (.15, 6.2), 'apa': (.50, 8.4), 'ae': (.49, 7.6), 'lst': (.16, 5.4), 'mso': (.70, 3.2)}.get(kind)
    if fun: cyl(((x0 + x1) / 2 - .4, y0 + fun[0] * L, deck + fun[1] - 1), ((x0 + x1) / 2 - .4, y0 + (fun[0] - .012) * L, deck + fun[1] + 4.0), 1.25 if kind != 'mso' else .6, h, seg=22); box(x0 - .3, x1 + .5, y0 + (fun[0] + .055) * L, y0 + (fun[0] + .055) * L + 2.2, deck + fun[1] - 1.4, deck + fun[1] - 1.2, h)          # funnel, wings of the bridge
    M = lambda q, H, yd=0: (mast((x0 + x1) / 2, y0 + q * L, deck, H, .28, ((H * .75, yd),) if yd else ()))
    if kind == 'ao': hou(.05, .26, deck, deck + 7, rows=2); hou(.60, .72, deck, deck + 6, rows=2); M(.38, 12, 4); M(.50, 12, 4); M(.84, 10, 3)
    if kind == 'apa': hou(.36, .62, deck, deck + 9, rows=3); M(.2, 13, 4); M(.8, 13, 4); [boat(x1 - 1.6, y0 + q * L, deck + 2.2) for q in (.36,)]
    if kind == 'lst': hou(.04, .30, deck, deck + 6, rows=2); M(.22, 13, 2)
    if kind == 'ae': hou(.40, .58, deck, deck + 8, rows=2); M(.16, 13, 5); M(.30, 13, 5); M(.72, 13, 5); M(.86, 12, 5); lamp(g, 'POINT', (x1 - 2, y0 + .3 * L, deck + 13), 700, (1, .05, .02), shadow_soft_size=.2); glow(lathe(((x0 + x1) / 2, y0 + .30 * L, deck + 13.2), [(0, -.25), (.25, 0), (0, .25)], mat('redl', (0, 0, 0), emit=(1, .04, .02), power=60), seg=10), g)
    if kind == 'mso': hou(.35, .62, deck, deck + 2.6); hou(.40, .56, deck + 2.6, deck + 4.8); M(.52, 12, 1.5)
    if kind == 'apb': hou(.04, .94, deck, deck + 9.4, w=2.2, rows=3)
def wide():
    pier(); kinds = ('ao', 'apa', 'lst', 'ae', 'mso', 'apb', None); decks = (4.2, 5.2, 3.0, 4.8, 1.0, 1.4, 0); lens = (22, 22, 20, 22, 11, 20, 14); y = 2.0; mid = []
    for k, (kd, d, L) in enumerate(zip(kinds, decks, lens)): mid.append(y + L / 2); kd and ghost(y, y + L, d, kd, k + 1); y += L + 3.0
    al = mat('alu', (.42, .43, .44), .38, .8); can = mat('canvas', (.80, .80, .80), .82, bump=(170, .12)); info = []
    for o in [o for o in bpy.data.objects if o.get('grp') == 'pier' or o.name.startswith('post')]: bpy.data.objects.remove(o)
    post = mat('post', (.05, .055, .058), .45, .6)
    for k, ym in enumerate(mid):
        g = f'l{k + 1}'; a, b = Vector((XS + .2, ym, 1.7)), Vector((1.9, ym, .3)); v = [a + (b - a) * u + Vector((0, q, h)) for u in (0, 1) for q in (0, 1.0) for h in (-.1, 0)]; mesh('deck', v, CUBE, al); mesh('ban', [a + (b - a) * u + Vector((0, -.04, h)) for u, h in ((.05, 1.1), (.93, 1.1), (.93, .05), (.05, .05))], [(0, 1, 2, 3)], can)
        for q in (0, 1.0): cyl(a + Vector((0, q, 1.12)), b + Vector((0, q, 1.12)), .03, al, seg=6)
        x, z = 7.4, 6.6; cyl((x + .9, ym, 0), (x + .9, ym, z + .1), .085, post, .06); cyl((x + .9, ym, z + .05), (x, ym, z + .18), .045, post); lathe((x, ym, z), [(.04, .20), (.12, .16), (.30, .02), (.31, 0)], post); glow(lathe((x, ym, z - .02), [(0, -.14), (.12, -.10), (.16, 0)], mat('bulb', (0, 0, 0), emit=WARM, power=55)), g); info.append((x, ym, z))
        lamp(g, 'SPOT', (x, ym, z - .15), 2600, WARM, (x - 5.5, ym, 0), spot_size=math.radians(140), spot_blend=.8, shadow_soft_size=.12); lamp(g, 'SPOT', (-1.5, ym - 5.5, 6.5), 420, (1, .84, .62), (-3, ym, 1.2), spot_size=math.radians(80), spot_blend=.8)
    lamp('amb', 'AREA', (30, -30, 60), 11000, (.50, .68, 1.0), (-6, 60, 0), size=40); return dict(lamps=info)
def knock():
    """close to the wooden hull, from the edge of the pier"""
    pier(); w = mat('wood', (.245, .262, .275), .52, plates=(5.2, .20, .016), rust=.25); ship_mso(.35 + .75)
    lamp('amb', 'AREA', (2, -20, 24), 1500, (.50, .68, 1.0), (-2, 6, 0), size=26); lamp('pier', 'SPOT', (-4.3, .2, 3.9), 340, WARM, (XS, 2.6, -.2), spot_size=math.radians(74), spot_blend=.7, shadow_soft_size=.07); lamp('pier', 'SPOT', (7.4, 5, 6.5), 900, WARM, (0, 5, 0), spot_size=math.radians(140), spot_blend=.8, shadow_soft_size=.12); return {}
def river():
    """the hotel lies in the middle of a river, at night"""
    wa = mat('riverw', (.004, .007, .009), .03); mesh('water', [(-260, -300, -2.5), (260, -300, -2.5), (260, 400, -2.5), (-260, 400, -2.5)], [(0, 1, 2, 3)], wa); tc = N(wa, 'ShaderNodeTexCoord'); mp = N(wa, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, .9, 1); LK(wa, tc.outputs['Object'], mp.inputs['Vector']); n = N(wa, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 4; LK(wa, mp.outputs[0], n.inputs['Vector']); bp = N(wa, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .055; bp.inputs['Distance'].default_value = .5; LK(wa, n.outputs[0], bp.inputs['Height']); LK(wa, bp.outputs[0], wa.node_tree.nodes['Principled BSDF'].inputs['Normal'])
    d = -.6; m = mat('house', (.235, .255, .272), .5, plates=(4.0, 2.3, .015), rust=.35); h = mat('haze', GRAY, .48, rust=.8, plates=(6.4, 1.9, .022)); box(-12, 0, -24, 26, -3.4, d, h); box(-11, -.9, -21, 22, d, d + 9.6, m); box(-9, -3, -4, 10, d + 9.6, d + 12.2, m); r = mat('rails', (.42, .44, .45), .5); rng = np.random.default_rng(12)
    for k in range(3):
        z = d + 1.05 + 3.2 * k; box(-.9, -.02, -22, 23, d + 3.2 * k - .10, d + 3.2 * k, m)
        for q in (.5, 1.0): cyl((-.05, -22, d + 3.2 * k + q), (-.05, 23, d + 3.2 * k + q), .018, r, seg=6)
        for i in range(15):
            y = -20 + 2.9 * i; u = rng.random(); e = mat('window', (0, 0, 0), emit=(1.0, .66, .30), power=.62) if u > .45 else mat('window2', (0, 0, 0), emit=(1.0, .76, .46), power=.30) if u > .24 else mat('off', (.02, .025, .03), .2); g = glow(mesh('win', [(-.865, y, z), (-.865, y + 1.2, z), (-.865, y + 1.2, z + .95), (-.865, y, z + .95)], [(0, 1, 2, 3)], e), 'pier')
    mast(-6, 14, d + 9.6, 9, .16, ((6.5, 1.8),)); lathe((-6, 14, d + 18.7), [(0, -.12), (.12, 0), (0, .12)], mat('toplight', (0, 0, 0), emit=(1, .95, .85), power=40)); tr = mat('trees', (.012, .018, .012), .95); q = np.random.default_rng(4)
    for i in range(70): y = -190 + i * 8 + q.uniform(-3, 3); s = q.uniform(5, 11); lathe((-120 + q.uniform(-10, 10), y, -2.6), [(0, 0), (s * .9, .3), (s, s * .42), (s * .7, s * .85), (0, s)], tr, seg=9)
    lamp('amb', 'AREA', (70, -60, 80), 26000, (.42, .60, 1.0), (0, 0, 0), size=30); return {}
MORE = {'gone': (lambda: berth(VIEWS['b1']), (3.05, .50, 1.98), (-8.2, .58, .95), 25, 40.0), 'wide': (wide, (15.5, -25, 12.5), (-3.4, 38, .5), 38, 74.0), 'knock': (knock, (-4.6, -3.0, 1.45), (XS, 2.9, .05), 34, 60.0), 'river': (river, (47, -26, -.55), (-2, 2.5, 1.75), 46, 150.0)}

# ---------- pictures ----------
def look(cam, at, to, lens, roll=0.0): cam.location = at; q = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); cam.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); cam.data.lens = lens
def camera(): c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); bpy.context.scene.camera = o; c.clip_start = .05; c.clip_end = 600; return o
def project(cam):
    """3 x 4 matrix that turns a place into picture coordinates (0..1, y down)"""
    s = bpy.context.scene; bpy.context.view_layer.update(); V = np.array(cam.matrix_world.inverted()); f = cam.data.lens / cam.data.sensor_width; a = s.render.resolution_x / s.render.resolution_y; K = np.array([[f, 0, -.5], [0, -f * a, -.5], [0, 0, -1]]); return (K @ V[:3]).round(6).tolist()
def setup(spp):
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = SIZE, SIZE * 9 // 16, 100; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 1; s.cycles.glossy_bounces = 2; s.cycles.transparent_max_bounces = 2; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 3; s.cycles.use_light_tree = True; s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', '4'))
    im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.color_mode = 'RGB'; im.exr_codec = 'ZIP'
def shoot(p):
    s = bpy.context.scene; s.render.filepath = p + '.exr'; bpy.ops.render.render(write_still=True); q = bpy.data.images.load(p + '.exr'); w, h = q.size; a = np.empty(w * h * q.channels, np.float32); q.pixels.foreach_get(a); a = a.reshape(h, w, q.channels)[::-1, :, :3]; np.save(p + '.tmp.npy', a.astype(np.float16)); os.replace(p + '.tmp.npy', p + '.npy'); bpy.data.images.remove(q); os.remove(p + '.exr'); return a
def switch(groups):
    """only these lamps burn; without 'amb' the fog and the sky are black"""
    for o in bpy.data.objects:
        if o.get('grp'): o.hide_render = o['grp'] not in groups
    f = (*FOG, 1) if 'amb' in groups else (0, 0, 0, 1); bpy.context.scene.world.node_tree.nodes['Background'].inputs[0].default_value = f
    for m in bpy.data.materials:
        n = m.node_tree.nodes.get('fog') if m.node_tree else None
        if n: n.inputs[0].default_value = f
def depth(p):
    m = bpy.data.materials.new('depth'); m.use_nodes = True; nt = m.node_tree; e = nt.nodes.new('ShaderNodeEmission'); c = nt.nodes.new('ShaderNodeCameraData'); nt.links.new(c.outputs['View Distance'], e.inputs[1]); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface']); s = bpy.context.scene; vl = s.view_layers[0]; vl.material_override = m; s.cycles.use_denoising = False; k = s.cycles.samples; s.cycles.samples = 4; bg = s.world.node_tree.nodes['Background'].inputs[0]; bg.default_value = (400, 400, 400, 1); switch_off = [o for o in bpy.data.objects if o.type == 'LIGHT']; [setattr(o, 'hide_render', True) for o in switch_off]; shoot(p); vl.material_override = None; s.cycles.use_denoising = True; s.cycles.samples = k
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def walk_at(v, u, t):
    """camera on the way to the brow: u 0..1, t seconds; the steps fade out at the end"""
    k = u * (2 - u); a, b = Vector(v['a']), Vector(v['b']); p = a.lerp(b, k); w = (1 - u) ** .6 * min(1, .3 + t); p.z += .020 * w * -abs(math.sin(math.pi * 1.75 * t)); p.x += .016 * w * math.sin(math.pi * 1.75 * t); l = Vector(v['look0']).lerp(Vector(v['look']), ease(min(1, u * 1.25))); return tuple(p), tuple(l), .0045 * w * math.sin(math.pi * 1.75 * t + .6)
if __name__ == '__main__':
    cj = os.path.join(OUT, 'cams.json'); C = json.load(open(cj)) if os.path.exists(cj) else {}
    for name in WANT or VIEWS:
        big = name in MORE; FOGL[0] = MORE[name][4] if big else 46.0; v = dict(b=MORE[name][1], look=MORE[name][2], lens=MORE[name][3]) if big else VIEWS[name]; reset(); _m.clear(); info = MORE[name][0]() if big else berth(v); setup(SPP); cam = camera(); names = [g for g in ('amb', 'pier', 'brow', 'sig', 'red', 'neon', *(f'l{k}' for k in range(1, 8))) if any(o.get('grp') == g for o in bpy.data.objects)]; T0 = time.time(); n = 0 if big else int(v.get('secs', 2.6) * FPS)
        look(cam, v['b'], v['look'], v['lens']); C = json.load(open(cj)) if os.path.exists(cj) else {}; C[name] = dict(info, P=project(cam), walk=[project(cam) for i in range(n) if look(cam, *walk_at(v, i / n, i / FPS)[:2], v['lens'], walk_at(v, i / n, i / FPS)[2]) is None], passes=names); json.dump(C, open(cj, 'w'))
        if WHAT == 'still':
            look(cam, v['b'], v['look'], v['lens'])
            for g in names:
                p = os.path.join(OUT, f'{name}_{g}')
                if os.path.exists(p + '.npy'): continue
                t = time.time(); switch({g}); a = shoot(p); print(name, g, f'{time.time() - t:.0f}s mean {a.mean():.4f} max {a.max():.1f}', flush=True)
            if not os.path.exists(os.path.join(OUT, f'{name}_depth.npy')): depth(os.path.join(OUT, f'{name}_depth'))
        if WHAT == 'walk':
            for o in bpy.data.objects:          # one picture with both lights, in the mix that the still pictures have later (amb 2.3 : pier 3.9)
                if o.type == 'LIGHT' and o.get('grp') == 'amb': o.data.energy *= .59
            FOG = tuple(c * .59 for c in FOG0); switch({'amb', 'pier'}); os.makedirs(os.path.join(OUT, name), exist_ok=True)
            for i in range(n):
                p = os.path.join(OUT, name, f'{i:03d}')
                if os.path.exists(p + '.npy'): continue
                t = time.time(); look(cam, *walk_at(v, i / n, i / FPS)[:2], v['lens'], walk_at(v, i / n, i / FPS)[2]); bpy.context.scene.cycles.seed = i; shoot(p)
                if i % 10 == 0: print(name, i, f'{time.time() - t:.1f}s', flush=True)
        print(name, 'done', f'{time.time() - T0:.0f}s', flush=True)
