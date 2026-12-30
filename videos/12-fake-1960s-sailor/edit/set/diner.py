# The diner counter of Video 12, built and lit in Blender (Cycles). Nothing here is a photo or an AI picture: every cup, cap and lamp is modelled below.
# Two views: 'top' looks straight down (papers, words and the film in the coffee are laid on it later, see counter12.py), 'low' is a camera at the counter.
# One picture per lamp is saved as linear light (npy, half floats), so that the lamps can be faded one by one in the edit.
# Usage: env/bin/python diner.py JOBS.json TEX_DIR OUT_DIR        JOBS: list of dicts, see DEFAULT
import bpy, bmesh, math, sys, os, json, time
import numpy as np
from mathutils import Vector
JOBS, TEX, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
DEFAULT = dict(name='test', view='top', size=[960, 540], region=None, spp=48, lamps=['amb', 'left', 'right', 'mid'], left=1.0, right=1.0, third=None, white=False, buttons=0, ring=False, caps=True, cups=True, check=False, note=False)
WIDE, DIST = 1.02, 1.55                       # the top view shows 1.02 m of the counter from 1.55 m above
LX, RX, CY, TY = -.272, .272, -.030, -.142   # cups left and right, their distance from the edge, the third cup

# ---------- small tools ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.004, .006, .010, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    s.view_settings.view_transform = 'Raw' if 'Raw' in {i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items} else 'Standard'; return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mat(name, col=(.8, .8, .8), rough=.4, metal=0.0, coat=0.0, ior=1.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; I = b.inputs; I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['IOR'].default_value = ior; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .06
    for k, v in kw.items(): I[k].default_value = v
    return m
def N(m, kind, **kw):
    n = m.node_tree.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def L(m, a, b): m.node_tree.links.new(a, b)
def bsdf(m): return m.node_tree.nodes['Principled BSDF']
def image(m, f, colour=True):
    n = N(m, 'ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(TEX, f), check_existing=True); n.interpolation = 'Cubic'
    if not colour: n.image.colorspace_settings.name = 'Non-Color'
    return n
def spline(p, n=9):
    """smooth line through the points (Catmull-Rom)"""
    p = [np.array(q, float) for q in p]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(n): t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]
def lathe(name, prof, m, seg=160):
    v, f = [], []; n = len(prof)
    for i in range(seg): a = 2 * math.pi * i / seg; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(seg):
        j = (i + 1) % seg; f += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.validate(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m); return link(bpy.data.objects.new(name, me))
def box(name, x0, x1, y0, y1, z0, z1, m, bevel=0.0):
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); o = link(bpy.data.objects.new(name, me)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o

# ---------- materials ----------
def ceramic(stripe):
    """thick white diner china with one green line. stripe: 'cup' (by height) or 'saucer' (by distance from the middle)"""
    m = mat('china_' + stripe, (.80, .765, .685), .20, coat=.5)
    if stripe == 'plain': return m
    tc = N(m, 'ShaderNodeTexCoord'); sep = N(m, 'ShaderNodeSeparateXYZ'); L(m, tc.outputs['Object'], sep.inputs[0]); mix = N(m, 'ShaderNodeMix', data_type='RGBA'); mix.inputs['A'].default_value = (.80, .765, .685, 1); mix.inputs['B'].default_value = (.035, .16, .105, 1)
    if stripe == 'cup': v = sep.outputs['Z']; bands = [(.0705, .0745), (.0675, .0687)]
    else:
        cm = N(m, 'ShaderNodeCombineXYZ'); L(m, sep.outputs['X'], cm.inputs[0]); L(m, sep.outputs['Y'], cm.inputs[1]); ln = N(m, 'ShaderNodeVectorMath', operation='LENGTH'); L(m, cm.outputs[0], ln.inputs[0]); v = ln.outputs['Value']; bands = [(.0668, .0702), (.0640, .0651)]
    acc = None
    for a, b in bands:
        lo = N(m, 'ShaderNodeMapRange'); lo.inputs['From Min'].default_value = a - .0003; lo.inputs['From Max'].default_value = a + .0003; hi = N(m, 'ShaderNodeMapRange'); hi.inputs['From Min'].default_value = b + .0003; hi.inputs['From Max'].default_value = b - .0003; L(m, v, lo.inputs['Value']); L(m, v, hi.inputs['Value']); q = N(m, 'ShaderNodeMath', operation='MULTIPLY'); L(m, lo.outputs[0], q.inputs[0]); L(m, hi.outputs[0], q.inputs[1])
        if acc is None: acc = q
        else: s = N(m, 'ShaderNodeMath', operation='ADD'); L(m, acc.outputs[0], s.inputs[0]); L(m, q.outputs[0], s.inputs[1]); acc = s
    if stripe == 'cup':         # only outside, not on the inner wall
        cm = N(m, 'ShaderNodeCombineXYZ'); L(m, sep.outputs['X'], cm.inputs[0]); L(m, sep.outputs['Y'], cm.inputs[1]); ln = N(m, 'ShaderNodeVectorMath', operation='LENGTH'); L(m, cm.outputs[0], ln.inputs[0]); g = N(m, 'ShaderNodeMath', operation='GREATER_THAN'); g.inputs[1].default_value = .0385; L(m, ln.outputs['Value'], g.inputs[0]); q = N(m, 'ShaderNodeMath', operation='MULTIPLY'); L(m, acc.outputs[0], q.inputs[0]); L(m, g.outputs[0], q.inputs[1]); acc = q
    L(m, acc.outputs[0], mix.inputs['Factor']); L(m, mix.outputs['Result'], bsdf(m).inputs['Base Color']); return m
def coffee_mat(r):
    m = mat('coffee', (.020, .0080, .0030), .035, ior=1.36); tc = N(m, 'ShaderNodeTexCoord'); ln = N(m, 'ShaderNodeVectorMath', operation='LENGTH'); L(m, tc.outputs['Object'], ln.inputs[0]); mr = N(m, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = r - .0045; mr.inputs['From Max'].default_value = r - .0002; L(m, ln.outputs['Value'], mr.inputs['Value']); mix = N(m, 'ShaderNodeMix', data_type='RGBA'); mix.inputs['A'].default_value = (.020, .0080, .0030, 1); mix.inputs['B'].default_value = (.115, .042, .012, 1); L(m, mr.outputs[0], mix.inputs['Factor']); L(m, mix.outputs['Result'], bsdf(m).inputs['Base Color']); return m
def formica():
    m = mat('formica', rough=.3, coat=.25); tc = N(m, 'ShaderNodeTexCoord'); mp = N(m, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (.5, .5, 0); mp.inputs['Scale'].default_value = (1 / 1.40, 1 / .84, 1); L(m, tc.outputs['Object'], mp.inputs['Vector']); c = image(m, 'counter.png'); L(m, mp.outputs[0], c.inputs['Vector']); g = N(m, 'ShaderNodeHueSaturation'); g.inputs['Saturation'].default_value = 1.12; g.inputs['Value'].default_value = .80; L(m, c.outputs['Color'], g.inputs['Color']); L(m, g.outputs[0], bsdf(m).inputs['Base Color']); r = image(m, 'counter_rough.png', False); L(m, mp.outputs[0], r.inputs['Vector']); L(m, r.outputs['Color'], bsdf(m).inputs['Roughness']); return m

# ---------- things ----------
CUP_OUT = [(0, .0040), (.0255, .0040), (.0275, .0006), (.0300, .0002), (.0318, .0030), (.0350, .0110), (.0382, .0280), (.0402, .0520), (.0414, .0790), (.0419, .0862), (.0413, .0884)]; CUP_IN = [(.0400, .0893), (.0385, .0885), (.0374, .0862), (.0367, .0790), (.0356, .0520), (.0337, .0280), (.0292, .0128), (.0180, .0080), (0, .0074)]
SAU = [(0, .0040), (.0300, .0040), (.0318, .0003), (.0350, .0002), (.0372, .0036), (.0560, .0085), (.0700, .0143), (.0762, .0178), (.0772, .0194), (.0762, .0207), (.0735, .0202), (.0690, .0180), (.0560, .0128), (.0425, .0092), (.0372, .0088), (.0350, .0078), (.0300, .0070), (0, .0070)]
def inner(z): p = sorted((q[1], q[0]) for q in CUP_IN); return float(np.interp(z, [a for a, _ in p], [b for _, b in p]))
def cup(x, y, level, turn, base=.0072):
    """mug on its saucer; level 1 = freshly filled, 0 = empty with a stain"""
    s = lathe('saucer', spline(SAU, 6), ceramic('saucer')); s.location = (x, y, 0); g = lathe('mug', spline(CUP_OUT + CUP_IN, 7), ceramic('cup')); g.location = (x, y, base)
    cu = bpy.data.curves.new('h', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0050; cu.bevel_resolution = 6; sp = cu.splines.new('NURBS'); pts = [(.0385, .0685), (.0500, .0715), (.0660, .0670), (.0700, .0520), (.0660, .0350), (.0520, .0235), (.0370, .0215)]; sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 4; sp.resolution_u = 12
    for q, (a, b) in zip(sp.points, pts): q.co = (a, 0, b, 1)
    cu.materials.append(ceramic('plain')); h = link(bpy.data.objects.new('handle', cu)); h.location = (x, y, base); h.rotation_euler = (0, 0, turn); h.scale = (1, 1.75, 1)
    z = .0105 + level * .0665; r = inner(z) + .0002
    if level > .02:
        n = 96; me = bpy.data.meshes.new('c'); rings = [(0, 0), (.55, 0), (.90, 0), (.965, .0002), (1.0, .0009)]; v = [(0, 0, 0)] + [(r * q * math.cos(2 * math.pi * i / n), r * q * math.sin(2 * math.pi * i / n), dz) for q, dz in rings[1:] for i in range(n)]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        for k in range(len(rings) - 2): f += [(1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n) for i in range(n)]
        me.from_pydata(v, [], f); me.materials.append(coffee_mat(r)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = link(bpy.data.objects.new('coffee', me)); o.location = (x, y, base + z); rng = np.random.default_rng(int(1000 * abs(x) + 97 * level)); bub = mat('bubble', (.16, .065, .022), .12, ior=1.2)
        for _ in range(9): a, rr, q = rng.uniform(0, 6.28), r - rng.uniform(.0012, .0030), rng.uniform(.0005, .0013); bpy.ops.mesh.primitive_uv_sphere_add(radius=q, location=(x + rr * math.cos(a), y + rr * math.sin(a), base + z), segments=16, ring_count=8); b = bpy.context.object; b.data.materials.append(bub); b.data.polygons.foreach_set('use_smooth', [True] * len(b.data.polygons))
    else:                       # what is left: a brown ring and a drop at the bottom
        st = mat('stain', (.10, .038, .013), .25); o = lathe('stain', [(.0, .00805), (.0100, .0081), (.0165, .0083)], st); o.location = (x, y, base)

def cap(x, y, turn, lean):
    """a navy blue ball cap with gold thread; the brim points to -y"""
    a, b, h = .0800, .0960, .1120; nu, nv = 256, 72; me = bpy.data.meshes.new('cap'); v, f, uv = [], [], []
    def crown(ph, th, out=0.0):
        fr = .5 + .5 * math.cos(ph); p = .62 - .16 * fr; q = .86 + .10 * fr; c = math.cos(th) ** p; s = math.sin(th) ** q; seam = min(abs((ph - math.radians(30 + 60 * k) + math.pi) % (2 * math.pi) - math.pi) for k in range(6)) * a * max(c, .02); g = -.0011 * math.exp(-(seam / .0016) ** 2) + .0007 * math.exp(-((seam - .0042) / .0014) ** 2); r = 1 + (g + out) / a; return ((a * c * r) * math.sin(ph), -(b * c * r) * math.cos(ph) + .010 * s, h * s + (g + out) * s)
    for j in range(nv + 1):
        for i in range(nu + 1): v.append(crown(-math.pi + 2 * math.pi * i / nu, (math.pi / 2 - .004) * j / nv)); uv.append((i / nu, j / nv))
    for j in range(nv):
        for i in range(nu): k = j * (nu + 1) + i; f.append((k, k + 1, k + nu + 2, k + nu + 1))
    me.from_pydata(v, [], f); ul = me.uv_layers.new(name='u'); ul.data.foreach_set('uv', [q for p in me.polygons for l in p.loop_indices for q in uv[me.loops[l].vertex_index]]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    m = mat('cloth', (.0055, .0095, .030), .85, **{'Sheen Weight': .35, 'Sheen Roughness': .45}); mk = image(m, 'cap_mask.png', False); bp = image(m, 'cap_bump.png', False); mix = N(m, 'ShaderNodeMix', data_type='RGBA'); mix.inputs['A'].default_value = (.0055, .0095, .030, 1); mix.inputs['B'].default_value = (.62, .40, .085, 1); L(m, mk.outputs['Color'], mix.inputs['Factor']); L(m, mix.outputs['Result'], bsdf(m).inputs['Base Color']); ro = N(m, 'ShaderNodeMapRange'); ro.inputs['To Min'].default_value = .85; ro.inputs['To Max'].default_value = .38; L(m, mk.outputs['Color'], ro.inputs['Value']); L(m, ro.outputs[0], bsdf(m).inputs['Roughness'])
    tc = N(m, 'ShaderNodeTexCoord'); wv = N(m, 'ShaderNodeTexWave', wave_type='BANDS', bands_direction='DIAGONAL'); wv.inputs['Scale'].default_value = 420; L(m, tc.outputs['Object'], wv.inputs['Vector']); b1 = N(m, 'ShaderNodeBump'); b1.inputs['Strength'].default_value = .16; b1.inputs['Distance'].default_value = .0003; L(m, wv.outputs['Color'], b1.inputs['Height']); b2 = N(m, 'ShaderNodeBump'); b2.inputs['Strength'].default_value = .9; b2.inputs['Distance'].default_value = .0011; L(m, bp.outputs['Color'], b2.inputs['Height']); L(m, b1.outputs[0], b2.inputs['Normal']); L(m, b2.outputs[0], bsdf(m).inputs['Normal'])
    me.materials.append(m); o = link(bpy.data.objects.new('cap', me)); par = link(bpy.data.objects.new('capcentre', None)); o.parent = par
    cl = mat('cloth2', (.0050, .0088, .028), .85, **{'Sheen Weight': .35, 'Sheen Roughness': .45}); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0075, segments=32, ring_count=16); k = bpy.context.object; k.scale = (1, 1, .5); k.location = (0, .010, h + .0005); k.data.materials.append(cl); k.data.polygons.foreach_set('use_smooth', [True] * len(k.data.polygons)); k.parent = par
    me = bpy.data.meshes.new('brim'); v, f = [], []; ns, nt = 96, 34; A = math.radians(66)
    for j in range(nt + 1):
        for i in range(ns + 1):
            s = -1 + 2 * i / ns; t = j / nt; ph = s * A; px, py, _ = crown(ph, .02); ln = .070 * (1 - s * s) ** .52 + .002; ex, ey = math.sin(ph) * .42, -1.0; k_ = math.hypot(ex, ey); st = .0005 * math.cos(t * 9 * 2 * math.pi) if .08 < t < .95 else 0; v.append((px + ex / k_ * ln * t, py + ey / k_ * ln * t, .0135 - .0150 * (abs(s) ** 1.8) * (.45 + .55 * t) - .006 * t * t + st))
    for j in range(nt):
        for i in range(ns): k_ = j * (ns + 1) + i; f.append((k_, k_ + ns + 1, k_ + ns + 2, k_ + 1))
    me.from_pydata(v, [], f); me.materials.append(cl); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); br = link(bpy.data.objects.new('brim', me)); so = br.modifiers.new('s', 'SOLIDIFY'); so.thickness = .0034; so.offset = -1; br.parent = par
    par.rotation_euler = (lean, 0, turn); par.location = (x, y, .004 + max(0, math.sin(-lean)) * .06); return par

def buttons(n):
    """thirteen black buttons in two loose rows (seven and six)"""
    m = mat('button', (.007, .008, .012), .22, coat=.4); tc = N(m, 'ShaderNodeTexCoord'); mp = N(m, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (.5, .5, 0); mp.inputs['Scale'].default_value = (62, 62, 1); L(m, tc.outputs['Object'], mp.inputs['Vector']); im = image(m, 'anchor.png', False); im.extension = 'CLIP'; L(m, mp.outputs[0], im.inputs['Vector']); bp = N(m, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = .0011; L(m, im.outputs['Color'], bp.inputs['Height']); L(m, bp.outputs[0], bsdf(m).inputs['Normal']); rng = np.random.default_rng(4)
    for i in range(n): o = lathe('button', spline([(0, .0022), (.0070, .0023), (.0078, .0030), (.0090, .0034), (.0101, .0028), (.0104, .0014), (.0098, .0002), (0, .0001)], 6), m, 96); r_ = i // 7; o.location = ((i % 7 - (3 if r_ == 0 else 2.5)) * .0345 + rng.uniform(-.0022, .0022), .018 - r_ * .037 + rng.uniform(-.0030, .0030), 0); o.rotation_euler = (0, 0, rng.uniform(-.5, .5))

def counter(white):
    me = bpy.data.meshes.new('top'); me.from_pydata([(-1.6, -.238, 0), (1.6, -.238, 0), (1.6, .62, 0), (-1.6, .62, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mat('paperwhite', (.8, .8, .8), .9) if white else formica()); link(bpy.data.objects.new('top', me))
    p = [(.62, -.0400), (.62, -.0010), (-.2382, -.0002)]; ch = mat('chrome', (.82, .82, .84), .16, 1.0); prof = [(-.238, .0006), (-.2400, .0012)]
    for k in range(4): y = -.2412 - k * .0072; prof += [(y, .0004), (y - .0012, -.0012), (y - .0036, -.0016), (y - .0060, -.0010)]
    prof += [(-.2705, -.0006), (-.2735, -.0030), (-.2750, -.0070), (-.2750, -.0400)]; prof = spline(prof, 5); v = [(x, a, b) for x in (-1.6, 1.6) for a, b in prof]; n = len(prof); me = bpy.data.meshes.new('edge'); me.from_pydata(v, [], [(k, k + n, k + n + 1, k + 1) for k in range(n - 1)]); me.materials.append(ch); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); link(bpy.data.objects.new('edge', me))
    vin = mat('vinyl', (.30, .012, .012), .26, coat=.35)
    for x in (-.30, .0, .30):
        s = lathe('stool', spline([(0, 0), (.09, -.001), (.145, -.006), (.168, -.022), (.172, -.040), (.166, -.056)], 8), vin); s.location = (x * 1.12, -.415, -.26); r = lathe('ring', spline([(.166, -.054), (.176, -.058), (.178, -.075), (.170, -.088), (.05, -.090)], 6), ch); r.location = (x * 1.12, -.415, -.26)
    fl = mat('floor', (.5, .5, .5), .22); tc = N(fl, 'ShaderNodeTexCoord'); ck = N(fl, 'ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 5; ck.inputs['Color1'].default_value = (.012, .014, .016, 1); ck.inputs['Color2'].default_value = (.36, .36, .33, 1); L(fl, tc.outputs['Object'], ck.inputs['Vector']); L(fl, ck.outputs[0], bsdf(fl).inputs['Base Color']); me = bpy.data.meshes.new('fl'); me.from_pydata([(-4, -5, -1.05), (4, -5, -1.05), (4, 3, -1.05), (-4, 3, -1.05)], [], [(0, 1, 2, 3)]); me.materials.append(fl); link(bpy.data.objects.new('floor', me))

def check(x=0, y=.052, turn=.03):
    m = mat('checkpaper', rough=.75); tc = N(m, 'ShaderNodeTexCoord'); c = image(m, 'check_blank.png'); L(m, tc.outputs['UV'], c.inputs['Vector']); L(m, c.outputs['Color'], bsdf(m).inputs['Base Color']); w, h, n = .089, .178, 24; me = bpy.data.meshes.new('check'); v = [((i / n - .5) * w, (k / n - .5) * h, .0008 + .006 * max(0, (k / n) - .72) ** 2 * 12 * (.4 + .6 * i / n)) for k in range(n + 1) for i in range(n + 1)]; f = [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for k in range(n) for i in range(n)]
    me.from_pydata(v, [], f); ul = me.uv_layers.new(name='u'); ul.data.foreach_set('uv', [q for p in me.polygons for l in p.loop_indices for q in ((me.loops[l].vertex_index % (n + 1)) / n, (me.loops[l].vertex_index // (n + 1)) / n)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = link(bpy.data.objects.new('check', me)); o.location = (x, y, 0); o.rotation_euler = (0, 0, turn)

def note(x, y, turn):
    """the five dollars: a green slip with a 5, drawn by us, not a copy of a real bill"""
    m = mat('note', rough=.8); tc = N(m, 'ShaderNodeTexCoord'); c = image(m, 'five.png'); L(m, tc.outputs['UV'], c.inputs['Vector']); L(m, c.outputs['Color'], bsdf(m).inputs['Base Color']); w, h, n = .156, .066, 24; v = [((i / n - .5) * w, (k / n - .5) * h, .0012 + .0035 * (.5 + .5 * math.sin(i / n * 7.5 + 1)) * (.35 + .65 * abs(i / n - .3)) + .002 * k / n) for k in range(n + 1) for i in range(n + 1)]; f = [(k * (n + 1) + i, k * (n + 1) + i + 1, (k + 1) * (n + 1) + i + 1, (k + 1) * (n + 1) + i) for k in range(n) for i in range(n)]; me = bpy.data.meshes.new('note'); me.from_pydata(v, [], f); ul = me.uv_layers.new(name='u'); ul.data.foreach_set('uv', [q for p in me.polygons for l in p.loop_indices for q in ((me.loops[l].vertex_index % (n + 1)) / n, (me.loops[l].vertex_index // (n + 1)) / n)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = link(bpy.data.objects.new('note', me)); o.location = (x, y, 0); o.rotation_euler = (0, 0, turn)

def lamp(name, kind, loc, aim, power, col, **kw):
    li = bpy.data.lights.new(name, kind); li.energy = power; li.color = col
    for k, v in kw.items(): setattr(li, k, v)
    o = link(bpy.data.objects.new('L_' + name, li)); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def twin(name, *a, shine=.55, **kw):
    """a lamp in two halves: the light itself (no mirror picture on the counter top) and the mirror picture (only on china, coffee, caps, chrome)"""
    x = lamp(name, *a, **kw); x.visible_glossy = False; y = lamp(name + '_m', *a, **kw); y.data.energy *= shine; y.visible_diffuse = False; c = bpy.data.collections.get('shiny'); y.light_linking.receiver_collection = c; return [x, y]
BACK = False
WARM, COOL = (1.0, .70, .40), (.42, .66, 1.0)
def lights():
    """one group per slider in the edit"""
    g = {'amb': [lamp('win', 'AREA', (-.5, 2.1, 1.5), (0, 0, 0), 10, COOL, shape='RECTANGLE', size=1.6, size_y=.8), lamp('neon', 'AREA', (1.5, .3, .55), (0, 0, 0), 2.4, (1.0, .10, .14), shape='RECTANGLE', size=.9, size_y=.12), lamp('fill', 'AREA', (0, -.6, 1.9), (0, 0, 0), 2.6, (.8, .88, 1.0), shape='RECTANGLE', size=1.4, size_y=1.0)], 'alarm': [lamp('alarm', 'AREA', (0, .9, 1.2), (0, 0, 0), 13, (1.0, .035, .02), shape='RECTANGLE', size=.6, size_y=.3)]}
    if BACK: g['bar'] = [lamp('bar1', 'AREA', (-.7, 1.0, .95), (-.6, 1.4, -.1), 7, WARM, shape='RECTANGLE', size=.9, size_y=.12), lamp('bar2', 'AREA', (.8, 1.0, .95), (.7, 1.4, -.1), 6, (1.0, .62, .34), shape='RECTANGLE', size=.9, size_y=.12)]
    for n, x, y in (('left', LX, .02), ('right', RX, .02), ('mid', 0, -.02)): g[n] = twin(n, 'SPOT', (x * 1.04, y + .10, 1.02), (x, y, 0), 15 if n != 'mid' else 12, WARM, shadow_soft_size=.045, spot_size=math.radians(44 if n != 'mid' else 38), spot_blend=.85)
    return g

def camera(j):
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); s = bpy.context.scene; s.camera = o; c.clip_start = .01
    if j['view'] == 'top': o.location = (0, 0, DIST); o.rotation_euler = (0, 0, 0); c.sensor_width = 36; c.lens = 36 * DIST / WIDE
    else:
        k = j['cam']; o.location = k['at']; o.rotation_euler = (Vector(k['to']) - Vector(k['at'])).to_track_quat('-Z', 'Y').to_euler(); c.lens = k['lens']
        if k.get('focus'): c.dof.use_dof = True; c.dof.focus_distance = (Vector(k['focus']) - Vector(k['at'])).length; c.dof.aperture_fstop = k.get('f', 2.8)

def backbar():
    st = mat('steel2', (.62, .63, .65), .22, 1.0); dark = mat('dark', (.018, .020, .022), .4); gl = mat('glass', (.75, .80, .78), .06, coat=.6); br = mat('brew', (.030, .012, .005), .1, coat=.7); red = mat('ketchup', (.42, .015, .010), .2, coat=.6); wh = ceramic('plain'); box('bar', -2.4, 2.4, 1.05, 1.75, -.30, -.17, st, .006); box('barfront', -2.4, 2.4, 1.10, 1.70, -1.1, -.30, dark); z = -.17
    def put(o, x, y, s=1.0): o.location = (x, y, z); o.scale = (s, s, s); return o
    POT = spline([(0, 0), (.060, .001), (.074, .012), (.078, .045), (.066, .090), (.044, .118), (.040, .135), (.046, .150), (.0, .152)], 6); GL = spline([(0, 0), (.028, .001), (.031, .010), (.034, .060), (.037, .115), (.034, .115), (.030, .02), (0, .012)], 5); BO = spline([(0, 0), (.028, .001), (.031, .010), (.031, .085), (.020, .125), (.012, .150), (.014, .172), (0, .176)], 6); URN = spline([(0, 0), (.115, .001), (.120, .015), (.120, .330), (.108, .355), (.050, .385), (.018, .392), (.018, .412), (0, .415)], 6); DOME = spline([(0, 0), (.13, .002), (.135, .012), (.05, .014), (.115, .020), (.118, .080), (.095, .145), (.045, .172), (.012, .176), (.014, .196), (0, .200)], 6)
    for x, y in ((-.62, 1.30), (-.42, 1.33)): put(lathe('pot', POT, br, 64), x, y, 1.15); put(lathe('lid', [(0, .150), (.048, .150), (.048, .162), (.010, .170), (0, .172)], dark, 48), x, y, 1.15)
    put(lathe('urn', URN, st, 80), -1.02, 1.36); put(lathe('urn', URN, st, 80), 1.12, 1.38)
    for i in range(5): put(lathe('glass', GL, gl, 48), -.16 + i * .092, 1.30 + .02 * (i % 2))
    for i in range(4):
        for k in range(3): o = put(lathe('stack', CUP_OUT + CUP_IN, wh, 48), .42 + i * .10, 1.32 + .02 * (i % 2)); o.location.z += k * .062
    put(lathe('dome', DOME, gl, 64), .02, 1.52, 1.1)
    for x, m in ((.86, red), (.93, mat('mustard', (.62, .36, .02), .2, coat=.6))): put(lathe('bottle', BO, m, 48), x, 1.27, 1.05)
    box('napkins', -.30, -.20, 1.24, 1.32, z, z + .13, st, .008)
def night():
    """what stands behind the counter in the low view: dark wall, window, lights of the street, a neon sign"""
    backbar(); wall = mat('wall', (.030, .036, .040), .6); box('wall', -4, 4, 2.6, 2.7, -1, 3, wall); st = mat('steel', (.55, .56, .58), .25, 1.0); box('shelf', -2.2, 2.2, 2.05, 2.35, .30, .33, st, .004); rng = np.random.default_rng(3); cols = [(1, .55, .2), (1, .2, .12), (.3, .6, 1), (.95, .85, .6), (.2, .9, .6)]
    for i in range(46):
        e = mat(f'e{i}', (0, 0, 0)); c = cols[rng.integers(0, 5)]; bsdf(e).inputs['Emission Color'].default_value = (*c, 1); bsdf(e).inputs['Emission Strength'].default_value = float(rng.uniform(3, 16)); bpy.ops.mesh.primitive_uv_sphere_add(radius=float(rng.uniform(.008, .022)), location=(float(rng.uniform(-1.9, 1.9)), 2.5, float(rng.uniform(.10, 1.25))), segments=12, ring_count=8); bpy.context.object.data.materials.append(e); bpy.context.object['amb'] = 1

def render(j, lampset):
    s = bpy.context.scene; W, H = j['size']; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100; s.cycles.samples = j['spp']; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02; s.cycles.max_bounces = 7; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 4; s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('THREADS', '4'))
    if j['region']:             # (x0, y0, x1, y1) in 0..1 of the top view, y from the top; the size is the size of the piece
        x0, y0, x1, y1 = j['region']; fw, fh = W / (x1 - x0), H / (y1 - y0); s.render.resolution_x, s.render.resolution_y = int(round(fw)), int(round(fh)); s.render.use_border = True; s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, 1 - y1, 1 - y0
    im = s.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.color_mode = 'RGB'; im.exr_codec = 'ZIP'
    for name in j['lamps']:
        t = time.time()
        for g, ls in lampset.items():
            for o in ls: o.hide_render = g != name
        for o in bpy.data.objects:
            if o.get('amb'): o.hide_render = name != 'amb'
        p = os.path.join(OUT, f"{j['name']}_{name}"); s.render.filepath = p + '.exr'; bpy.ops.render.render(write_still=True); q = bpy.data.images.load(p + '.exr'); w, h = q.size; a = np.empty(w * h * q.channels, np.float32); q.pixels.foreach_get(a); a = a.reshape(h, w, q.channels)[::-1, :, :3]; np.save(p + '.npy', a.astype(np.float16)); bpy.data.images.remove(q); os.remove(p + '.exr'); print(f"{j['name']} {name} {w}x{h} {time.time() - t:.0f}s mean {a.mean():.4f} max {a.max():.2f}", flush=True)

for job in json.load(open(JOBS)):
    j = {**DEFAULT, **job}
    if all(os.path.exists(os.path.join(OUT, f"{j['name']}_{n}.npy")) for n in j['lamps']): continue
    reset(); counter(j['white'])
    if j['cups']:
        if j['left'] is not None: cup(LX, CY, j['left'], math.radians(-32))
        if j['right'] is not None: cup(RX, CY, j['right'], math.radians(-24))
        if j['third'] is not None: cup(0, TY, j['third'], math.radians(-28))
    if j['caps']: cap(-.300, .250, math.radians(9), math.radians(-13)); cap(.300, .250, math.radians(-8), math.radians(-13))
    if j['buttons']: buttons(j['buttons'])
    if j['check']: check()
    if j['note']: note(.150, -.075, .32)
    BACK = j['view'] != 'top'
    if BACK: night()
    col = bpy.data.collections.new('shiny')
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE') and o.name.split('.')[0] not in ('top', 'floor', 'wall', 'check', 'note'): col.objects.link(o)
    camera(j); render(j, lights())
