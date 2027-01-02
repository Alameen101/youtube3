# Small tools for the 3D pictures of Video 14 (Blender / Cycles): shapes, materials, camera, render. Used by desk14.py, yard14.py and wood14.py
import bpy, bmesh, math, os, json, time
import numpy as np
from mathutils import Vector, Matrix
TEX = os.environ.get('TEX14', 'tex')
def reset(look='Standard', contrast='None', exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    s.view_settings.view_transform = look; s.view_settings.exposure = exposure
    try: s.view_settings.look = contrast
    except TypeError: print('looks:', [i.identifier for i in s.view_settings.bl_rna.properties['look'].enum_items])
    return s
def sky(col, power=1.0): b = bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = power
def link(o): bpy.context.scene.collection.objects.link(o); return o
def N(m, kind, **kw):
    n = m.node_tree.nodes.new(kind)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n
def LK(m, a, b): m.node_tree.links.new(a, b)
def bsdf(m): return m.node_tree.nodes['Principled BSDF']
def mat(name, col=(.8, .8, .8), rough=.5, metal=0.0, coat=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; I = bsdf(m).inputs; I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat
    for k, v in kw.items(): I[k].default_value = v
    return m
def img(m, f, colour=True, vec=None):
    n = N(m, 'ShaderNodeTexImage'); n.image = bpy.data.images.load(f if os.path.isabs(f) else os.path.join(TEX, f), check_existing=True); n.interpolation = 'Cubic'
    if not colour: n.image.colorspace_settings.name = 'Non-Color'
    if vec is not None: LK(m, vec, n.inputs[0])
    return n
def coords(m, size, at=(0, 0, 0), rot=0.0, axes='xy', kind='Object'):
    """object coordinates turned into picture coordinates: the picture covers size = (w, h) with its middle at the point 'at'"""
    tc = N(m, 'ShaderNodeTexCoord'); out = tc.outputs[kind]
    if axes != 'xy':
        s = N(m, 'ShaderNodeSeparateXYZ'); LK(m, out, s.inputs[0]); c = N(m, 'ShaderNodeCombineXYZ'); LK(m, s.outputs['XYZ'.index(axes[0].upper())], c.inputs[0]); LK(m, s.outputs['XYZ'.index(axes[1].upper())], c.inputs[1]); out = c.outputs[0]
    mp = N(m, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (.5 - at[0] / size[0], .5 - at[1] / size[1], 0); mp.inputs['Scale'].default_value = (1 / size[0], 1 / size[1], 1); mp.inputs['Rotation'].default_value = (0, 0, rot); LK(m, out, mp.inputs[0]); return mp.outputs[0]
def textured(name, f, size, rough=.5, bump=None, strength=.3, dist=.001, coat=0.0, axes='xy', at=(0, 0), **kw):
    m = mat(name, rough=rough, coat=coat, **kw); v = coords(m, size, at, axes=axes); LK(m, img(m, f, vec=v).outputs[0], bsdf(m).inputs['Base Color'])
    if bump: b = N(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; LK(m, img(m, bump, False, v).outputs[0], b.inputs['Height']); LK(m, b.outputs[0], bsdf(m).inputs['Normal'])
    return m
def noisy(m, a, b, scale=8.0, detail=6.0, lo=.35, hi=.65, to='Base Color', bump=0.0, stretch=(1, 1, 1)):
    """mixes two colours with noise, and can use the same noise as a bump"""
    tc = N(m, 'ShaderNodeTexCoord'); mp = N(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; LK(m, tc.outputs['Object'], mp.inputs[0]); n = N(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; LK(m, mp.outputs[0], n.inputs['Vector'])
    r = N(m, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = lo, hi; e[0].color = (*a, 1); e[1].color = (*b, 1); LK(m, n.outputs[0], r.inputs[0]); LK(m, r.outputs[0], bsdf(m).inputs[to])
    if bump: q = N(m, 'ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .01; LK(m, n.outputs[0], q.inputs['Height']); LK(m, q.outputs[0], bsdf(m).inputs['Normal'])
    return m
def mesh(name, v, f, m, smooth=False, bevel=0.0, seg=3):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(int(i) for i in q) for q in f]); me.validate(); me.materials.append(m); o = link(bpy.data.objects.new(name, me))
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    return o
CUBE = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def box(x0, x1, y0, y1, z0, z1, m, bevel=0.0, name='box'): return mesh(name, [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], CUBE, m, False, bevel)
def spline(p, n=9):
    p = [np.array(q, float) for q in p]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(n): t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]
def lathe(prof, m, seg=96, name='lathe', smooth=True, wob=None):
    v, f = [], []; n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in prof: q = 1 + (wob(a, z) if wob else 0); v.append((r * q * math.cos(a), r * q * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg; f += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
    o = mesh(name, v, f, m, smooth); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def tube(pts, r, m, name='tube', res=6):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); return link(bpy.data.objects.new(name, c))
def put(o, at=(0, 0, 0), rot=(0, 0, 0), scale=1.0): o.location = at; o.rotation_euler = rot; o.scale = (scale,) * 3 if not isinstance(scale, tuple) else scale; return o
def lamp(name, kind, loc, aim, power, col, **kw):
    li = bpy.data.lights.new(name, kind); li.energy = power; li.color = col
    for k, v in kw.items(): setattr(li, k, v)
    o = link(bpy.data.objects.new('L_' + name, li)); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def camera(at, to, lens, roll=0.0, focus=None, fstop=4.0, start=.02, end=3000):
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); bpy.context.scene.camera = o; c.clip_start, c.clip_end = start, end; o.location = at; q = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); c.lens = lens
    if focus is not None: c.dof.use_dof = True; c.dof.focus_distance = focus if isinstance(focus, (int, float)) else (Vector(focus) - Vector(at)).length; c.dof.aperture_fstop = fstop
    return o
def project(cam, W, H):
    """3x4 matrix: point in the scene -> place in the picture (pixels from the top left)"""
    bpy.context.view_layer.update(); f = cam.data.lens / cam.data.sensor_width * W; R = cam.matrix_world.to_3x3().transposed(); t = -(R @ cam.matrix_world.translation); K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.0]]); F = np.diag([1.0, -1.0, -1.0]) @ np.hstack([np.array(R), np.array(t)[:, None]]); return K @ F
def shoot(p, W, H, spp, box=None, linear=False, alpha=False, noise=.02, limit=0):
    s = bpy.context.scene; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; c = s.cycles; c.samples = spp; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    r.film_transparent = alpha; r.use_border = box is not None; r.use_crop_to_border = box is not None; r.use_persistent_data = True; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('THREADS', '4'))
    if box: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0] / W, box[2] / W, 1 - box[3] / H, 1 - box[1] / H
    f = r.image_settings; f.media_type = 'IMAGE'; f.file_format = 'OPEN_EXR' if linear else 'PNG'; f.color_mode = 'RGBA' if alpha else 'RGB'; f.color_depth = '16' if linear else '8'; r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f'{os.path.basename(p)} {time.time() - t:.0f} s', flush=True)
    if linear:                                  # also as numbers (linear light, half floats, top row first)
        i = bpy.data.images.load(p); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); np.save(p[:-4] + '.npy', a.reshape(h, w, 4)[::-1, :, :3].astype(np.float16)); bpy.data.images.remove(i); os.remove(p)
