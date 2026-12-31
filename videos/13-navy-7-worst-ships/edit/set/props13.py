# The small things of Video 13 in Blender (Cycles): the berth board with its brass hooks, one blank enamel plate, one hook, the roll gauge (housing and
# pendulum) and the razor blade with ten positions of the lamp. Everything is seen straight from the front, so that look13.py can lay letters on it.
# Usage: env/bin/python props13.py OUT_DIR ART_DIR [board plate hook gauge needle blade]
import bpy, math, sys, os, time
import numpy as np
from mathutils import Vector
OUT, ART = sys.argv[1:3]; WANT = sys.argv[3:] or ['board', 'goal', 'plate', 'hook', 'gauge', 'needle', 'blade']; os.makedirs(OUT, exist_ok=True); THREADS = int(os.environ.get('THREADS', '4'))
ROWS = [.555 - .208 * k for k in range(7)]; LET = [-.86, -.66, -.46, -.26]; DIG = [.80, 1.08]; HOOKZ = .068          # middle of each line, places of the hooks (letters, digits), hook above the middle
def reset(w, h, spp, transparent=False, ortho=None):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (.50, .62, .80, 1); b.inputs[1].default_value = .10
    s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 5; s.render.film_transparent = transparent; s.render.threads_mode = 'FIXED'; s.render.threads = THREADS
    im = s.render.image_settings; im.file_format = 'PNG'; im.color_mode = 'RGBA' if transparent else 'RGB'; im.color_depth = '8'; c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); s.camera = o
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho; o.location = (0, -6, 0); o.rotation_euler = (math.pi / 2, 0, 0)
    return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def N(m, k, **kw):
    n = m.node_tree.nodes.new(k)
    for a, b in kw.items(): setattr(n, a, b)
    return n
def LK(m, a, b): m.node_tree.links.new(a, b)
def mat(name, col, rough=.4, metal=0, coat=0, bump=None, wear=None, scale=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['Coat Weight'].default_value = coat; I['Coat Roughness'].default_value = .08; tc = N(m, 'ShaderNodeTexCoord'); mp = N(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale; LK(m, tc.outputs['Object'], mp.inputs['Vector'])
    def noise(sc, det): n = N(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; LK(m, mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    if bump: b = N(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = bump[1]; b.inputs['Distance'].default_value = .01; LK(m, noise(bump[0], 6), b.inputs['Height']); LK(m, b.outputs[0], I['Normal'])
    if wear:                    # (colour below the paint, how much of it shows, size of the spots)
        r = N(m, 'ShaderNodeMapRange'); r.inputs['From Min'].default_value = wear[1]; r.inputs['From Max'].default_value = wear[1] + .05; LK(m, noise(wear[2], 9), r.inputs['Value']); x = N(m, 'ShaderNodeMix', data_type='RGBA'); x.inputs['A'].default_value = (*col, 1); x.inputs['B'].default_value = (*wear[0], 1); LK(m, r.outputs[0], x.inputs['Factor']); LK(m, x.outputs['Result'], I['Base Color'])
    return m
def box(x0, x1, y0, y1, z0, z1, m, bevel=0):
    me = bpy.data.meshes.new('b'); me.from_pydata([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); o = link(bpy.data.objects.new('b', me))
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = 3
    return o
def lathe(at, prof, m, seg=40):
    """a turned thing whose axis points to the camera: prof = (radius, how far towards the camera)"""
    n = len(prof); v = [(at[0] + r * math.cos(a), at[1] - y, at[2] + r * math.sin(a)) for a in [2 * math.pi * i / seg for i in range(seg)] for r, y in prof]; f = [(i * n + k, ((i + 1) % seg) * n + k, ((i + 1) % seg) * n + k + 1, i * n + k + 1) for i in range(seg) for k in range(n - 1)]; me = bpy.data.meshes.new('l'); me.from_pydata(v, [], f); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = link(bpy.data.objects.new('l', me)); return o
def tube(pts, r, m, res=5):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); return link(bpy.data.objects.new('t', c))
def flat(outer, holes, thick, m, bevel=0, res=16):
    """a sheet with holes: outlines are lists of points"""
    c = bpy.data.curves.new('f', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = thick / 2; c.bevel_depth = bevel; c.bevel_resolution = 2
    for pts in (outer, *holes):
        s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, pts): p.co = (*q, 0, 1)
    c.materials.append(m); return link(bpy.data.objects.new('f', c))
def area(at, to, size, power, col, sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = link(bpy.data.objects.new('a', l)); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o
def rounded(w, h, r, n=8): return [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + 90 * i / n) for i in range(n + 1)]]
def circle(x, y, r, n=32): return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def shoot(name): s = bpy.context.scene; s.render.filepath = os.path.join(OUT, name + '.png'); t = time.time(); bpy.ops.render.render(write_still=True); print(name, f'{time.time() - t:.0f}s', flush=True)
def lamps(k=1.0): area((-2.6, -3.2, 2.8), (.1, 0, -.1), .55, 150 * k, (1, .80, .55)); area((3.5, -4, .5), (0, 0, 0), 2.5, 22 * k, (.55, .72, 1))
def hook(x, z, m, base=True):
    """a brass cup hook seen from the front: the screwed base, the shank, the curl that comes up again"""
    base and lathe((x, 0, z), [(.0, .012), (.020, .012), (.0235, .008), (.0235, 0)], m); tube([(x, -.005, z), (x, -.030, z - .001), (x, -.046, z - .010), (x, -.054, z - .024), (x, -.066, z - .034), (x, -.080, z - .031), (x, -.088, z - .018), (x, -.090, z + .004), (x, -.089, z + .018)], .0072, m)
BRASS = lambda: mat('brass', (.62, .40, .13), .24, 1, bump=(60, .06), wear=((.16, .10, .045), .60, 9))
def board():
    reset(3840, 2160, 20, ortho=3.2); lamps(); back = mat('back', (.012, .013, .014), .9); box(-3, 3, .06, .08, -3, 3, back)
    for i in range(9): c = 1 + .10 * math.sin(i * 2.4); p = mat(f'paint{i}', (.052 * c, .086 * c, .088 * c), .46, coat=.12, bump=(3.2, .55), wear=((.20, .135, .075), .665 - .012 * (i % 3), 5.5), scale=(.55, 1, 5)); o = box(-1.52, 1.52, 0, .05, 0, .1955, p, .006); o.location.z = -.885 + .1975 * i
    fr = mat('frame', (.115, .055, .025), .34, coat=.5, bump=(4, .5), scale=(.6, 1, 5)); fv = mat('framev', (.115, .055, .025), .34, coat=.5, bump=(4, .5), scale=(5, 1, .6)); box(-1.6, 1.6, -.045, .05, .835, .925, fr, .012); box(-1.6, 1.6, -.045, .05, -.925, -.845, fr, .012); box(-1.605, -1.515, -.046, .05, -.93, .93, fv, .012); box(1.515, 1.605, -.046, .05, -.93, .93, fv, .012); br = BRASS()
    for x in (-1.56, 1.56):
        for z in (-.885, .88): lathe((x, -.046, z), [(0, .006), (.012, .006), (.017, .002), (.018, 0)], br)
    for z in ROWS:
        for x in LET + DIG: hook(x, z + HOOKZ, br)
    shoot('board')
def goal():
    """a smaller board with four hooks, 2 units wide"""
    reset(2880, 1620, 20, ortho=2.0); lamps(.8); box(-3, 3, .06, .08, -3, 3, mat('back', (.012, .013, .014), .9))
    for i in range(5): c = 1 + .10 * math.sin(i * 2.4 + 1); p = mat(f'paint{i}', (.052 * c, .086 * c, .088 * c), .46, coat=.12, bump=(3.2, .55), wear=((.20, .135, .075), .665 - .012 * (i % 3), 5.5), scale=(.55, 1, 5)); o = box(-1.2, 1.2, 0, .05, 0, .234, p, .007); o.location.z = -.590 + .236 * i
    br = BRASS()
    for x in (-.60, -.20, .20, .60): o0 = set(bpy.data.objects); hook(0, 0, br); [setattr(o, 'scale', (2.1, 2.1, 2.1)) or setattr(o, 'location', (x, 0, .130)) for o in set(bpy.data.objects) - o0]
    for x in (-.93, .93):
        for z in (-.49, .49): lathe((x, 0, z), [(0, .010), (.016, .009), (.024, .003), (.026, 0)], br)
    shoot('goal')
def plate():
    """one enamel plate, 0.150 x 0.176, with its hole; the picture is 0.2 units high, the hook passes the middle of the picture in x and z = +0.068"""
    reset(1000, 1000, 40, True, ortho=.2); lamps(); w = mat('enamel', (.80, .79, .74), .16, coat=1, bump=(14, .05), wear=((.055, .028, .016), .735, 26)); o = flat(rounded(.150, .176, .020), [circle(0, .068, .0125)], .005, w, .0022); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, -.05, -.002); k = mat('rim', (.045, .024, .015), .7, .3)
    r = flat(circle(0, .068, .0150), [circle(0, .068, .0120)], .0065, k); r.rotation_euler = (math.pi / 2, 0, 0); r.location = (0, -.0525, -.002); shoot('plate')
def hook1(): reset(500, 500, 40, True, ortho=.1); lamps(); hook(0, 0, BRASS(), False); shoot('hook')
def gauge():
    reset(1400, 1400, 32, True, ortho=2.8); lamps(1.2); br = mat('brass', (.68, .44, .15), .20, 1, bump=(22, .05), wear=((.22, .14, .06), .62, 4)); lathe((0, 0, 0), [(1.36, 0), (1.36, .10), (1.30, .19), (1.21, .22), (1.14, .20), (1.13, .06)], br, 96); lathe((0, 0, 0), [(1.14, .05), (0, .05)], mat('face', (.012, .013, .016), .5), 96)
    for i in range(6): a = math.radians(30 + 60 * i); lathe((1.245 * math.cos(a), -.21, 1.245 * math.sin(a)), [(0, .030), (.030, .026), (.045, 0)], br, 20)
    shoot('gauge')
def needle():
    """the pendulum, hanging down from the middle of the picture"""
    reset(1400, 1400, 32, True, ortho=2.8); lamps(1.2); br = mat('brass', (.70, .46, .16), .22, 1); wh = mat('white', (.82, .80, .72), .35, coat=.4); tube([(0, -.13, 0), (0, -.13, -.86)], .016, wh); lathe((0, -.10, -.62), [(0, .10), (.075, .095), (.115, .06), (.12, 0)], br, 48); lathe((0, -.10, 0), [(0, .09), (.05, .085), (.075, .05), (.08, 0)], br, 40)
    me = bpy.data.meshes.new('tip'); me.from_pydata([(-.042, -.13, -.84), (.042, -.13, -.84), (0, -.13, -1.02), (0, -.16, -.86)], [], [(0, 1, 3), (1, 2, 3), (2, 0, 3)]); me.materials.append(wh); link(bpy.data.objects.new('tip', me)); shoot('needle')
def blade():
    """1 unit = 1 cm. Ten positions of a long soft lamp, so that a glint can run over the steel"""
    s = reset(1920, 1080, 28); s.world.node_tree.nodes['Background'].inputs[1].default_value = .035; m = bpy.data.materials.new('steel'); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Metallic'].default_value = 1; tc = N(m, 'ShaderNodeTexCoord'); mp = N(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 4.3, 1 / 2.2, 1); mp.inputs['Location'].default_value = (.5, .5, 0); LK(m, tc.outputs['Object'], mp.inputs['Vector'])
    def im(f, data=True): n = N(m, 'ShaderNodeTexImage'); n.image = bpy.data.images.load(os.path.join(ART, f)); n.extension = 'EXTEND'; data and setattr(n.image.colorspace_settings, 'name', 'Non-Color'); LK(m, mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    LK(m, im('blade_col.png', False), I['Base Color']); LK(m, im('blade_rough.png'), I['Roughness']); b = N(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = 1; b.inputs['Distance'].default_value = .022; LK(m, im('blade_height.png'), b.inputs['Height']); LK(m, b.outputs[0], I['Normal'])
    L, B, n = 2.15, 1.10, .26; out = [(L, -B + n), (L - .20, -B + n), (L - .20, -B), (-L + .20, -B), (-L + .20, -B + n), (-L, -B + n), (-L, B - n), (-L + .20, B - n), (-L + .20, B), (L - .20, B), (L - .20, B - n), (L, B - n)]
    slot = [(-1.62, -.10), (-1.44, -.10), (-1.40, -.24), (-1.12, -.24), (-1.08, -.10), (-.34, -.10), (-.30, -.26), (.30, -.26), (.34, -.10), (1.08, -.10), (1.12, -.24), (1.40, -.24), (1.44, -.10), (1.62, -.10)]; slot += [(x, -y) for x, y in reversed(slot)]; o = flat(out, [slot], .012, m); o.location = (0, 0, .07); o.rotation_euler = (math.radians(1.6), math.radians(-1.0), 0)
    t = mat('bench', (.020, .021, .024), .42, .55, bump=(1.6, .8), wear=((.050, .030, .018), .60, 1.2)); me = bpy.data.meshes.new('t'); me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); me.materials.append(t); link(bpy.data.objects.new('t', me)); c = s.camera; c.location = (.55, -4.9, 4.1); tgt = Vector((.0, -.04, .05)); c.rotation_euler = (tgt - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 52; c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector((0, .35, .08)) - c.location).length; c.data.dof.aperture_fstop = .55 / 1.0; c.data.clip_start = .01
    area((-7, 3, 5), (0, 0, 0), 2, 60, (.55, .70, 1)); a = area((0, 6, 5), (0, 0, 0), .9, 620, (1, .86, .66), 5.5)
    for i in range(10):
        p = os.path.join(OUT, f'blade_{i}.png')
        if os.path.exists(p): continue
        x = -6.5 + 13 * i / 9; a.location = (x, 4.6, 4.4); a.rotation_euler = (Vector((x * .12, 0, 0)) - a.location).to_track_quat('-Z', 'Y').to_euler(); shoot(f'blade_{i}')
if __name__ == '__main__':
    F = dict(board=board, goal=goal, plate=plate, hook=hook1, gauge=gauge, needle=needle, blade=blade)
    for w in WANT: F[w]()
