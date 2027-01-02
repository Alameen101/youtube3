"""The shop dummy with the Navy cap on the thumbnail of 31 December 2026 (own 3D drawing, no real man): the cap comes from diner.py, head, neck and coat are built here.
Run with the Python that has bpy:  dummy.py diner.py TEXDIR OUT.png 1400 40 6   (TEXDIR: cap_mask.png and cap_bump.png from dummy_cap.py)"""
import sys, os, math, bpy, bmesh
import numpy as np
from mathutils import Vector
src, TEXD, OUTP, SIZE, SPP, TURN = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6])
code = open(src).read().split('\nfor job in json.load')[0]; sys.argv = ['x', '/dev/null', TEXD, os.path.dirname(OUTP)]; exec(compile(code, 'diner', 'exec'))
code = code.replace('(.62, .40, .085, 1)', '(1.0, .60, .035, 1)').replace("m = mat('cloth', (.0055, .0095, .030)", "m = mat('cloth', (.0045, .0085, .032)"); exec(compile(code, 'diner', 'exec')); s = reset(); s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'
s.world.node_tree.nodes['Background'].inputs[0].default_value = (.010, .012, .018, 1)
par = cap(0, 0, 0, math.radians(-4)); par.location = (0, 0, 0)
def ball(els, name, m, res=.006):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = .3; o = link(bpy.data.objects.new(name, mb))
    for (x, y, z), (rx, ry, rz), st in els:
        e = mb.elements.new(type='ELLIPSOID'); e.co = (x, y, z); e.radius = 1.0; e.size_x, e.size_y, e.size_z = rx, ry, rz; e.stiffness = st
    mb.materials.append(m); return o
def egg(name, c, r, m, taper=0.0, seg=96):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=seg, ring_count=seg // 2, location=(0, 0, 0)); o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        z = v.co.z; k = 1 - taper * max(0, -z) ** 1.4; v.co.x *= r[0] * k; v.co.y *= r[1] * (1 - .55 * taper * max(0, -z) ** 1.6); v.co.z *= r[2]
    o.location = c; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
skin = mat('head', (.68, .70, .74), .32, coat=.30); coat = mat('coat', (.010, .018, .050), .80, **{'Sheen Weight': .5, 'Sheen Roughness': .4})
def loft(name, rows, m, seg=128, n=2.3):
    """rings one above the other: (z, half width, half depth, how far back)"""
    z0 = [r[0] for r in rows]; zz = np.linspace(z0[0], z0[-1], 90); o_ = np.argsort(z0); I = [np.interp(zz, np.array(z0)[o_], np.array([r[k] for r in rows])[o_]) for k in (1, 2, 3)]
    for k in range(3):
        for _ in range(6): I[k][1:-1] = (I[k][:-2] + 2 * I[k][1:-1] + I[k][2:]) / 4
    v, f = [], []
    for j, z in enumerate(zz):
        for i in range(seg): t = 2 * math.pi * i / seg; c, q = math.cos(t), math.sin(t); v.append((I[0][j] * math.copysign(abs(c) ** (2 / n), c), I[2][j] + I[1][j] * math.copysign(abs(q) ** (2 / n), q), z))
    for j in range(len(zz) - 1):
        for i in range(seg): i2 = (i + 1) % seg; f.append((j * seg + i, j * seg + i2, (j + 1) * seg + i2, (j + 1) * seg + i))
    f.append(tuple(range(seg))); f.append(tuple(range((len(zz) - 1) * seg, len(zz) * seg)))
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return link(bpy.data.objects.new(name, me))
loft('head', [(.04, .070, .088, .004), (.0, .0745, .0925, .004), (-.03, .0745, .092, .003), (-.06, .071, .089, .001), (-.085, .064, .084, -.003), (-.108, .053, .076, -.008), (-.124, .039, .062, -.013), (-.133, .022, .042, -.018), (-.137, .004, .012, -.020)], skin, n=2.15)
hd = bpy.data.objects['head']; me = hd.data
for _ in range(1):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True); bm.to_mesh(me); bm.free()
def bump(x, z, cx, cz, sx, sz): return math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)
for v in me.vertices:
    x, y, z = v.co
    if y > -.02: continue
    w = min(1, (-.02 - y) / .03); d = 0
    t = min(1, max(0, (-.018 - z) / .050)); nose = math.exp(-((x) / (.0085 + .0055 * t)) ** 2) * (.004 + .0195 * t ** 1.25) * (1 if z > -.068 else math.exp(-((z + .068) / .0065) ** 2)) * (1 if z < -.018 else math.exp(-((z + .018) / .012) ** 2)); d += nose
    d -= .0105 * (bump(x, z, .031, -.034, .0165, .0110) + bump(x, z, -.031, -.034, .0165, .0110)); d += .0045 * (bump(x, z, .030, -.014, .024, .008) + bump(x, z, -.030, -.014, .024, .008))
    d += .0060 * bump(x, z, 0, -.0905, .0200, .0050) + .0062 * bump(x, z, 0, -.1010, .0170, .0055) - .0030 * bump(x, z, 0, -.0957, .0220, .0022) - .0040 * bump(x, z, 0, -.1105, .0200, .0055) + .0070 * bump(x, z, 0, -.1240, .0180, .0100) + .0035 * (bump(x, z, .042, -.060, .016, .016) + bump(x, z, -.042, -.060, .016, .016))
    v.co.y = y - d * w
me.update(); sb = hd.modifiers.new('sm', 'SMOOTH'); sb.iterations = 3; sb.factor = .5
for k in (-1, 1):
    e = egg('ear', (k * .0765, .014, -.040), (.0060, .0165, .0290), skin); e.rotation_euler = (math.radians(-10), math.radians(k * 8), math.radians(k * 20))
loft('neck', [(-.06, .050, .052, .026), (-.13, .054, .058, .026), (-.19, .060, .064, .028), (-.24, .075, .072, .030)], skin, n=2.1)
loft('coat', [(-.186, .066, .068, .026), (-.200, .078, .076, .027), (-.215, .104, .084, .030), (-.235, .146, .092, .034), (-.258, .184, .098, .038), (-.285, .208, .104, .040), (-.33, .222, .110, .042), (-.42, .232, .116, .042), (-.60, .236, .118, .042)], coat, n=2.5)
loft('collar', [(-.158, .0665, .069, .028), (-.168, .071, .073, .028), (-.188, .080, .080, .029), (-.206, .090, .085, .030), (-.216, .092, .086, .030)], coat, n=2.3)
root = link(bpy.data.objects.new('root', None))
for o in list(bpy.data.objects):
    if o.parent is None and o is not root and o.type in ('MESH', 'EMPTY'): o.parent = root
root.rotation_euler = (0, 0, math.radians(TURN))
# light: warm key on the cap from the front, hard red edges from behind on both sides, a little cool fill
lamp('key', 'AREA', (-.55, -1.05, .75), (0, -.03, .045), 19, (1.0, .97, .92), shape='RECTANGLE', size=.55, size_y=.40)
lamp('capfill', 'AREA', (.55, -1.0, .35), (0, -.03, .05), 6, (.80, .90, 1.0), shape='RECTANGLE', size=.5, size_y=.4)
lamp('redL', 'AREA', (-.62, 1.15, .22), (0, 0, -.12), 95, (1.0, .05, .025), shape='RECTANGLE', size=.16, size_y=.9)
lamp('redR', 'AREA', (.66, 1.10, .20), (0, 0, -.12), 95, (1.0, .05, .025), shape='RECTANGLE', size=.16, size_y=.9)
flag = bpy.data.collections.new('lit'); 
for o in bpy.data.objects:
    if o.name.split('.')[0] in ('cap', 'brim', 'Sphere', 'coat', 'collar') : flag.objects.link(o)
for n in ('L_key', 'L_capfill'): bpy.data.objects[n].light_linking.receiver_collection = flag
lamp('face', 'AREA', (-.62, -.95, .16), (0, -.05, -.07), 8.5, (1.0, .98, .95), shape='RECTANGLE', size=.45, size_y=.8); lamp('face2', 'AREA', (.8, -.7, -.10), (0, -.05, -.08), 2.6, (.75, .85, 1.0), shape='RECTANGLE', size=.4, size_y=.8)
fl2 = bpy.data.collections.new('face'); [fl2.objects.link(o) for o in bpy.data.objects if o.name.split('.')[0] in ('head', 'neck', 'ear')]
for n in ('L_face', 'L_face2'): bpy.data.objects[n].light_linking.receiver_collection = fl2
c = bpy.data.cameras.new('cam'); cam = link(bpy.data.objects.new('cam', c)); s.camera = cam; cam.location = (0, -1.55, .02); tgt = Vector((0, 0, -.075)); cam.rotation_euler = (tgt - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler(); c.lens = 36 * 1.55 / .50; c.sensor_width = 36
s.render.resolution_x = s.render.resolution_y = SIZE; s.render.resolution_percentage = 100; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling = True; s.cycles.max_bounces = 5
im = s.render.image_settings; im.file_format = 'PNG'; im.color_mode = 'RGBA'; im.color_depth = '16'; s.render.filepath = OUTP; bpy.ops.render.render(write_still=True); print('done', OUTP)
