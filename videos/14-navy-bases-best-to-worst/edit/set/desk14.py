# The table of Video 14: old wood under a window, a brass ship's barometer, a sailor's white hat, reading glasses, a pen. Everything is modelled here, nothing is a photo or an AI picture.
# The postcards are laid on it later (cards14.py) with the same camera; 'white' gives the light alone, so the cards stand in the same sun.
# Usage: env/bin/python desk14.py OUT_DIR WIDTH SPP [wood,white]
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit14 import *
OUT, W, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); WHAT = (sys.argv[4] if len(sys.argv) > 4 else 'wood,white').split(','); H = W * 9 // 16; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(5)
BARO = (.236, .070, .0335); BR = .0600          # middle of the dial and its radius
def scene(white):
    s = reset('Standard', exposure=-.15); sky((.50, .60, .80), .62)
    t = mat('white', (.80, .80, .80), .9) if white else textured('wood', 'table.jpg', (1.06, .618), .36, 'table_b.jpg', .5, .0006, coat=.22, **{'Coat Roughness': .28})
    mesh('table', [(-.9, -.7, 0), (.9, -.7, 0), (.9, .7, 0), (-.9, .7, 0)], [(0, 1, 2, 3)], t)
    brass = mat('brass', (.86, .56, .20), .20, 1.0); brass2 = mat('brass2', (.80, .50, .17), .33, 1.0); black = mat('black', (.012, .012, .014), .16, coat=.6); steel = mat('steel', (.72, .73, .75), .18, 1.0)
    x, y, z = BARO; r = BR                      # barometer: case, ring, dial, glass
    case = spline([(r * .90, 0), (r * 1.10, .0015), (r * 1.165, .0060), (r * 1.14, .0125), (r * 1.10, .0190), (r * 1.12, .0265)], 8) + spline([(r * 1.13, .0290), (r * 1.20, .0330), (r * 1.205, .0385), (r * 1.15, .0428), (r * 1.075, .0424), (r * 1.03, .0395), (r * 1.012, .0340), (r * 1.005, z - .0006)], 8)
    put(lathe(case, brass, 200, 'case'), (x, y, 0))
    for k in range(6): a = k * math.pi / 3 + .5; put(lathe(spline([(0, .0030), (.0016, .0029), (.0028, .0018), (.0030, 0)], 5), brass2, 24), (x + r * 1.10 * math.cos(a), y + r * 1.10 * math.sin(a), .0420))
    dm = mat('dial', rough=.55); v = coords(dm, (2 * r, 2 * r)); LK(dm, img(dm, 'dial.png', vec=v).outputs[0], bsdf(dm).inputs['Base Color']); o = lathe([(0, 0), (r * 1.004, 0)], dm, 120, 'dial', False); put(o, (x, y, z)); o.data.update()
    g = bpy.data.materials.new('glass'); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.42
    nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0]); put(lathe([(r * 1.02 * q, .0015 * (1 - q * q)) for q in np.linspace(0, 1, 14)], g, 96, 'glass'), (x, y, .0392))
    put(lathe(spline([(.0125, 0), (.0125, .0020), (.0095, .0020), (.0095, 0)], 2), brass, 40, 'ring'), (x, y + r * 1.20 + .0100, .018), (math.radians(62), 0, 0)); box(x - .004, x + .004, y + r * 1.12, y + r * 1.26, .016, .024, brass2, .001)
    cot = mat('cotton', (.86, .86, .83), .95, **{'Sheen Weight': .25}); noisy(cot, (.80, .80, .77), (.90, .90, .87), 260, 2, .3, .7, bump=.10)     # the white hat, seen from above
    wob = lambda a, zz: .010 * math.sin(3 * a + 1) + .006 * math.sin(7 * a + zz * 90) + .0035 * math.sin(17 * a)
    brim = [(.100, .002), (.104, .004), (.107, .020), (.108, .042), (.107, .060), (.1045, .064), (.1015, .061), (.100, .045), (.0985, .030), (.0970, .028)]; crown = [(.0970, .028), (.0965, .050), (.0955, .066), (.0910, .0745), (.078, .0785), (.055, .0802), (.030, .0790), (.012, .0775), (0, .0772)]
    h = lathe(spline(brim, 7) + spline(crown, 7)[1:], cot, 220, 'hat', True, wob); put(h, (-.276, .136, 0), (0, 0, .4)); st = mat('seam', (.70, .70, .67), .9)
    for zz, rr in ((.0165, .1076), (.0235, .1082), (.0305, .1086), (.0375, .1088), (.0445, .1088), (.0515, .1083)): put(tube([((rr + .0004) * (1 + wob(a, zz)) * math.cos(a), (rr + .0004) * (1 + wob(a, zz)) * math.sin(a), zz) for a in np.linspace(0, 2 * math.pi, 181)], .00035, st), (-.276, .136, 0), (0, 0, .4))
    a = .44; px, py = .252, -.096               # fountain pen
    pen = [(0, 0), (.0030, .0006), (.0046, .0060), (.0056, .0300), (.0060, .0620), (.0060, .0665)]; cap = [(.0066, .0665), (.0068, .0690), (.0069, .0900), (.0064, .1230), (.0050, .1330), (.0025, .1360), (0, .1362)]
    for q, m in ((spline(pen, 6), black), (spline(cap, 6), black), ([(.0064, .0650), (.0072, .0655), (.0072, .0678), (.0064, .0683)], brass), ([(.0069, .0700), (.0073, .0702), (.0073, .0712), (.0069, .0714)], brass), ([(.0052, .1318), (.0056, .1322), (.0054, .1334), (.0048, .1336)], brass)): put(lathe(q, m, 40, 'pen'), (px - .068 * math.cos(a), py - .068 * math.sin(a), .0073), (0, math.pi / 2, a))
    c = [(.0078, 0, .1310), (.0095, 0, .1290), (.0090, 0, .1100), (.0082, 0, .0880), (.0079, 0, .0830)]; put(tube([tuple(p) for p in spline(c, 6)], .00105, brass), (px - .068 * math.cos(a), py - .068 * math.sin(a), .0073), (0, math.pi / 2, a)).rotation_euler.rotate_axis('Z', 2.5)
    wire = mat('wire', (.80, .62, .30), .22, 1.0); gx, gy, ga = -.012, .176, -.10          # reading glasses, folded open
    def at(p): q = Matrix.Rotation(ga, 3, 'Z') @ Vector(p); return (q.x + gx, q.y + gy, q.z)
    for sx in (-1, 1):
        rim = [at((sx * .034 + .0265 * math.copysign(abs(math.cos(t)) ** .80, math.cos(t)), .0035, .0235 + .0205 * math.copysign(abs(math.sin(t)) ** .80, math.sin(t)))) for t in np.linspace(0, 2 * math.pi, 73)]; tube(rim, .00085, wire)
        tube([at(p) for p in spline([(sx * .0605, .0035, .030), (sx * .0635, .006, .030), (sx * .0640, .020, .0285), (sx * .0625, .090, .0190), (sx * .0605, .118, .0120), (sx * .0590, .136, .0020)], 8)], .00075, wire)
    tube([at(p) for p in spline([(-.0085, .0035, .0250), (-.004, .0050, .0300), (.004, .0050, .0300), (.0085, .0035, .0250)], 6)], .0008, wire)
    sun = Vector((-.60, .52, .78)).normalized(); d = 1.5; u = Vector((0, 0, 1)).cross(sun).normalized(); w = sun.cross(u); mid = sun * d + Vector((.055, -.020, 0)); gob = mat('gobo', (.02, .02, .02), 1)         # the window: three by two panes between the sun and the table
    def pane(a0, a1, b0, b1): mesh('bar', [mid + u * p + w * q for p, q in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], [(0, 1, 2, 3)], gob).visible_camera = False
    pw, ph, bar = .236, .262, .019; X = [-(1.5 * pw + bar) + i * (pw + bar) for i in range(4)]; Y = [-(ph + bar / 2) + i * (ph + bar) for i in range(3)]
    for i in range(4): x0 = X[i] - bar; pane(x0, x0 + bar, -.6, .6)
    for i in range(3): pane(-.5, .5, Y[i] - bar, Y[i])
    pane(-1.6, X[0] - bar, -1.2, 1.2); pane(X[3] - bar, 1.6, -1.2, 1.2); pane(-1.6, 1.6, Y[2] - bar, 1.3); pane(-1.6, 1.6, -1.3, Y[0])
    for _ in range(34):                         # leaves in front of the window, far enough away to be soft
        p, q = rng.uniform(-.42, .42), rng.uniform(.02, .40); p = p if q > .2 or abs(p) > .18 else p + .3; l = rng.uniform(.020, .045); k = rng.uniform(0, 6.3); e = mid + sun * 1.2
        mesh('leaf', [e + u * (p + l * math.cos(t) * math.cos(k) - .42 * l * math.sin(t) * math.sin(k)) + w * (q + l * math.cos(t) * math.sin(k) + .42 * l * math.sin(t) * math.cos(k)) for t in np.linspace(0, 2 * math.pi, 12, False)], [tuple(range(12))], gob).visible_camera = False
    for o in bpy.data.objects:
        if o.name.startswith(('bar', 'leaf')): o.visible_diffuse = o.visible_glossy = False
    lamp('sun', 'SUN', sun * 4, (0, 0, 0), 4.3, (1.0, .87, .66), angle=.019); lamp('fill', 'AREA', (-.5, .9, 1.3), (0, 0, 0), 7.5, (.74, .85, 1.0), size=1.2); lamp('warm', 'AREA', (1.1, -.5, 1.0), (.1, 0, 0), 1.6, (1.0, .80, .58), size=1.0)
    return camera((0, -.285, .800), (0, -.004, 0), 49.0)
for what in WHAT:
    cam = scene(what == 'white'); P = project(cam, 4800, 2700); json.dump(dict(P=P.tolist(), size=[4800, 2700], baro=BARO, r=BR), open(os.path.join(OUT, 'desk.json'), 'w'))
    shoot(os.path.join(OUT, f'desk_{what}' + ('.exr' if what == 'white' else '.png')), W, H, SPP, linear=what == 'white')
