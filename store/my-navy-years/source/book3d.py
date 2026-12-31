# The printed memory book in 3D (Blender, Cycles): 24 sheets, a black spiral, a wooden desk, a ballpoint pen. Units: decimeters. Nothing here is an AI picture.
# Usage: python book3d.py JOB.json   (list of jobs, see DEFAULT)
import bpy, bmesh, math, sys, os, json, time
import numpy as np
from mathutils import Vector, Matrix, Euler
D = os.path.dirname(os.path.abspath(__file__)) + '/'; TEX, OUT = D + 'tex/', D + 'out/'
W, H, PITCH, EDGE, RC, WIRE = 2.159, 2.794, .0635, .040, .046, .0085; NT = int((H - .06) / PITCH); Y0 = (H - (NT - 1) * PITCH) / 2
DEFAULT = dict(name='test', size=[960, 540], spp=48, kind='closed', left='t_left18', right='t_right19', turn=-11, look=[1.05, 1.35, 0], dist=7.4, elev=52, azim=0, lens=62, shift=[0, 0], pen=[2.75, .9, 62], fstop=0)
rng = np.random.default_rng(5)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.80, .88, 1.0, 1); b.inputs[1].default_value = .32
    s.view_settings.view_transform = 'Raw' if 'Raw' in {i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items} else 'Standard'; return s
def link(o, parent=None): bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def mat(name, col=(.8, .8, .8), rough=.4, metal=0.0, coat=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .08
    for k, v in kw.items(): I[k].default_value = v
    return m
def tex_mat(name, f, rough=.62):
    m = mat(name, rough=rough); t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(TEX + f + '.png', check_existing=True); n.interpolation = 'Cubic'; b = t.nodes['Principled BSDF']
    g = t.nodes.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs['Factor'].default_value = 1; g.inputs['B'].default_value = (.86, .85, .82, 1); t.links.new(n.outputs['Color'], g.inputs['A']); t.links.new(g.outputs['Result'], b.inputs['Base Color']); return m
def mesh(name, v, f, m, uv=None, smooth=True, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], f)
    if uv is not None: l = me.uv_layers.new(name='uv'); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.materials.append(m); return link(bpy.data.objects.new(name, me), parent)
def sheet(name, m, z, bend, side=1, dx=0., dy=0., parent=None, nx=54, ny=54):
    """one sheet of paper: x from the spiral outwards (side 1: to the right, -1: to the left), bend(x, y) lifts it"""
    xs, ys = np.linspace(.003, W, nx), np.linspace(0, H, ny); X, Y = np.meshgrid(xs, ys); Z = z + bend(X, Y); v = np.stack([side * (X + dx), Y + dy, Z], -1).reshape(-1, 3)
    u = X / W if side == 1 else 1 - X / W; uv = np.stack([u, Y / H], -1).reshape(-1, 2); f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    if side == -1: f = [q[::-1] for q in f]
    return mesh(name, v, f, m, uv, parent=parent)
def stack(n, z0, paper, side=1, parent=None, bend=lambda x, y: 0 * x):
    """n sheets on top of each other, each a hair out of line; returns the height"""
    z = z0
    for i in range(n): sheet(f's{side}{i}', paper, z, bend, side, dx=float(rng.normal(0, .0030)), dy=float(rng.normal(0, .0030)), parent=parent, nx=14, ny=8); z += .00155
    return z
def curve(name, pts, r, m, parent=None, res=4, cyclic=False):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*map(float, q), 1)
    s.use_cyclic_u = cyclic; s.use_smooth = True; c.materials.append(m); return link(bpy.data.objects.new(name, c), parent)
def spiral(xc, zc, m, parent=None):
    n = 26; t = np.arange((NT - 1) * n + n // 2) / n; a = 2 * math.pi * t; curve('spiral', np.stack([xc + RC * np.cos(a), Y0 + (t - .02) * PITCH, zc + RC * np.sin(a)], -1), WIRE, m, parent)
def lathe(name, prof, m, parent, seg=64):
    v = [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg) for r, z in prof]; n = len(prof); f = [(i * n + k, ((i + 1) % seg) * n + k, ((i + 1) % seg) * n + k + 1, i * n + k + 1) for i in range(seg) for k in range(n - 1)]
    return mesh(name, v, f, m, parent=parent)
def pen(x, y, ang, z=0.):
    """the black government ballpoint of those years: two black halves, a chrome ring, clip and button; no writing on it"""
    e = link(bpy.data.objects.new('pen', None)); blk = mat('black', (.010, .010, .012), .34, coat=.35); chrome = mat('chrome', (.80, .80, .81), .16, 1.0); r = .043
    lathe('nose', [(.010, .075), (.021, .10), (.033, .20), (r, .36), (r, .74)], blk, e); lathe('tip', [(.0015, .0), (.0045, .006), (.0055, .035), (.010, .05), (.013, .085)], chrome, e); lathe('ring', [(r, .738), (.0465, .742), (.0465, .790), (r, .794)], chrome, e)
    lathe('back', [(r, .79), (r * .985, 1.22), (.037, 1.27), (.030, 1.285), (.012, 1.288)], blk, e); lathe('button', [(.013, 1.28), (.013, 1.375), (.010, 1.384), (.0, 1.385)], chrome, e)
    c = mesh('clip', [(sx * .012, r + dz, zz) for zz, dz in ((.86, .004), (.88, .010), (1.24, .014), (1.255, .006)) for sx in (-1, 1)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], chrome, parent=e); so = c.modifiers.new('s', 'SOLIDIFY'); so.thickness = .006; c.rotation_euler = (0, 0, math.radians(-38))
    e.rotation_euler = Euler((0, math.radians(90), math.radians(ang)), 'XYZ'); e.location = (x, y, z + .0465); return e
def desk():
    m = mat('wood', rough=.42, coat=.12); t = m.node_tree; b = t.nodes['Principled BSDF']; co = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.32, 4.2, 1); mp.inputs['Rotation'].default_value = (0, 0, math.radians(3)); n1 = t.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.1; n1.inputs['Detail'].default_value = 9; n1.inputs['Roughness'].default_value = .62; n1.inputs['Distortion'].default_value = .5
    r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .30; r.color_ramp.elements[0].color = (.040, .020, .011, 1); r.color_ramp.elements[1].position = .72; r.color_ramp.elements[1].color = (.155, .078, .040, 1); e = r.color_ramp.elements.new(.5); e.color = (.092, .045, .023, 1)
    t.links.new(co.outputs['Object'], mp.inputs['Vector']); t.links.new(mp.outputs['Vector'], n1.inputs['Vector']); t.links.new(n1.outputs['Fac'], r.inputs['Fac']); t.links.new(r.outputs['Color'], b.inputs['Base Color']); bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .10; bu.inputs['Distance'].default_value = .02; t.links.new(n1.outputs['Fac'], bu.inputs['Height']); t.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    mesh('desk', [(-14, -10, 0), (16, -10, 0), (16, 14, 0), (-14, 14, 0)], [(0, 1, 2, 3)], m, smooth=False)
def light(name, loc, target, size, power, col):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = col; o = link(bpy.data.objects.new(name, l)); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

def scene(j):
    s = reset(); desk(); paper = mat('paper', (.80, .79, .765), .75); plastic = mat('plastic', (.012, .013, .016), .28, coat=.4); card = mat('card', (.020, .032, .070), .55)
    root = link(bpy.data.objects.new('book', None)); root.rotation_euler = (0, 0, math.radians(j['turn']))
    if j['kind'] == 'closed':
        b = link(bpy.data.objects.new('tilt', None), root); lift = RC + WIRE - .018; b.location = (0, 0, lift); b.rotation_euler = (0, math.asin(lift / W), 0)
        sheet('back', card, .001, lambda x, y: 0 * x, parent=b, nx=6, ny=6); z = stack(23, .0035, paper, parent=b)
        sheet('cover', tex_mat('cover', 't_cover', .5), z, lambda x, y: .050 * np.clip((x - 1.35) / .81, 0, 1) ** 2 * np.clip((1.1 - y) / 1.1, 0, 1) ** 2 + .008 * np.clip(x / W, 0, 1) ** 2, parent=b); spiral(.004, .018, plastic, b)
    else:
        for side, n, f in ((-1, 9, j['left']), (1, 14, j['right'])):
            zi = .060; ztop = lambda k: k * .00155
            b = link(bpy.data.objects.new('half', None), root)
            wave = lambda x, y, side=side: -.047 * np.clip(x / W, 0, 1) ** .9 + .075 * np.exp(-((x - .52) / .42) ** 2) * (1 + .15 * (y / H - .5) * side) - .013 * np.exp(-(x / .16) ** 2)
            low = lambda x, y: np.maximum(wave(x, y) - 0.012, -.055 + 0 * x)
            z = zi - n * .00155
            for i in range(n):
                k = i / max(n - 1, 1); sheet(f'p{side}{i}', paper, z + .001, lambda x, y, k=k: (1 - k) * (-.047 * np.clip(x / W, 0, 1) ** .9 - .013 * np.exp(-(x / .16) ** 2)) + k * wave(x, y), side, dx=float(rng.normal(0, .003)), dy=float(rng.normal(0, .003)), parent=b, nx=40, ny=6); z += .00155
            sheet('top', tex_mat(f'top{side}', f, .6), z + .0012, wave, side, parent=b, nx=70, ny=40)
        spiral(0, .050, plastic, root)
    if j['pen']: pen(*j['pen'], **({'z': j['penz']} if 'penz' in j else {}))
    light('window', (-5.2, 5.6, 6.8), (1, 1.2, 0), (4.6, 3.2), j.get('key', 620), (1.0, .93, .83)); light('fill', (7, -3, 6), (1, 1, 0), (5, 5), j.get('fill', 90), (.80, .89, 1.0))
    c = bpy.data.cameras.new('cam'); c.lens = j['lens']; c.shift_x, c.shift_y = j['shift']; o = link(bpy.data.objects.new('cam', c)); a, e = math.radians(j['azim']), math.radians(j['elev']); t = Vector(j['look']); o.location = t + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * j['dist']; o.rotation_euler = (t - o.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = o
    if j['fstop']: c.dof.use_dof = True; c.dof.focus_distance = j['dist']; c.dof.aperture_fstop = j['fstop']
    return s

for job in json.load(open(sys.argv[1])):
    j = {**DEFAULT, **job}; t0 = time.time(); s = scene(j); r = s.render; r.resolution_x, r.resolution_y = j['size']; r.resolution_percentage = 100; y = s.cycles; y.samples = j['spp']; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.use_adaptive_sampling = True; y.adaptive_threshold = .015; y.max_bounces = 6; y.caustics_reflective = y.caustics_refractive = False; y.sample_clamp_indirect = 4; r.threads_mode = 'FIXED'; r.threads = 4
    im = r.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.color_mode = 'RGB'; p = OUT + j['name']; r.filepath = p + '.exr'; bpy.ops.render.render(write_still=True)
    q = bpy.data.images.load(p + '.exr'); w, h = q.size; a = np.empty(w * h * q.channels, np.float32); q.pixels.foreach_get(a); a = a.reshape(h, w, q.channels)[::-1, :, :3]; np.save(p + '.npy', a.astype(np.float16)); os.remove(p + '.exr'); print(j['name'], w, h, f'{time.time() - t0:.0f}s', 'mean', a.mean().round(4), 'p99', np.percentile(a, 99).round(3), flush=True)
