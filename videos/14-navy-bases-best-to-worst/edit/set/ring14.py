# Two leg rings of a sea bird on the old table: the worn metal ring of 1956 and the red plastic ring Z333 that she wears today (our own 3D picture).
# The lettering comes from tex/ring_red.png and tex/ring_old.png. Usage: bpy_python ring14.py OUT_DIR [WIDTH SPP]      env TEX14 = folder with the pictures
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit14 import *
out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 1920; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 96; os.makedirs(out, exist_ok=True)
reset(); sky((.62, .72, .86), .55)
def around(m, h, turns=1.0, shift=0.0):
    """picture coordinates that run once around the ring"""
    t = N(m, 'ShaderNodeTexCoord'); s = N(m, 'ShaderNodeSeparateXYZ'); LK(m, t.outputs['Object'], s.inputs[0]); a = N(m, 'ShaderNodeMath', operation='ARCTAN2'); LK(m, s.outputs[1], a.inputs[0]); LK(m, s.outputs[0], a.inputs[1]); b = N(m, 'ShaderNodeMath', operation='MULTIPLY_ADD'); LK(m, a.outputs[0], b.inputs[0]); b.inputs[1].default_value = turns / (2 * math.pi); b.inputs[2].default_value = .5 + shift; c = N(m, 'ShaderNodeMath', operation='DIVIDE'); LK(m, s.outputs[2], c.inputs[0]); c.inputs[1].default_value = h; v = N(m, 'ShaderNodeCombineXYZ'); LK(m, b.outputs[0], v.inputs[0]); LK(m, c.outputs[0], v.inputs[1]); return v.outputs[0]
def band(name, r, th, h, gap, m, over=0.0, inner=None):
    """a strip bent to a ring; gap in degrees (open), over = the ends overlap"""
    b = min(th * .38, .0006); prof = [(r, b), (r + b, 0), (r + th - b, 0), (r + th, b), (r + th, h - b), (r + th - b, h), (r + b, h), (r, h - b)]; n = 200; v, f = [], []; a0, a1 = math.radians(gap / 2), 2 * math.pi - math.radians(gap / 2)
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; d = over * max(0, (i / n - .82) / .18) ** .5 * th; v += [((p + d) * math.cos(a), (p + d) * math.sin(a), z) for p, z in prof]
    k = len(prof)
    for i in range(n): f += [(i * k + q, i * k + (q + 1) % k, (i + 1) * k + (q + 1) % k, (i + 1) * k + q) for q in range(k)]
    f += [tuple(range(k)), tuple(range(n * k + k - 1, n * k - 1, -1))]; o = mesh(name, v, f, m, True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if inner:
        o.data.materials.append(inner)
        for q in o.data.polygons:
            if q.normal.x * q.center.x + q.normal.y * q.center.y < -1e-6: q.material_index = 1
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(40); return o
wood = textured('wood', 'table.jpg', (.16, .09), rough=.42, bump='table_b.jpg', strength=.5, dist=.0004, coat=.12); box(-.4, .4, -.3, .6, -.02, 0, wood)
H = .0165; red = mat('red', (.6, .02, .03), .34, 0, .25); LK(red, img(red, 'ring_red.png', vec=around(red, H, 1.0, .5)).outputs[0], bsdf(red).inputs['Base Color'])
alu = mat('alu', (.66, .67, .68), .36, 1.0); noisy(alu, (.42, .43, .45), (.80, .81, .82), scale=420, detail=8, lo=.3, hi=.7); b = N(alu, 'ShaderNodeBump'); b.inputs['Strength'].default_value = .9; b.inputs['Distance'].default_value = .0007; LK(alu, img(alu, 'ring_old.png', False, around(alu, .0115, 1.0, .5)).outputs[0], b.inputs['Height']); LK(alu, b.outputs[0], bsdf(alu).inputs['Normal']); x = N(alu, 'ShaderNodeMixRGB', blend_type='MULTIPLY'); x.inputs[0].default_value = 1; r_ = next(n for n in alu.node_tree.nodes if n.type == 'VALTORGB'); LK(alu, r_.outputs[0], x.inputs[1]); LK(alu, img(alu, 'ring_old_c.png', vec=around(alu, .0115, 1.0, .5)).outputs[0], x.inputs[2]); LK(alu, x.outputs[0], bsdf(alu).inputs['Base Color'])
put(band('red', .0088, .0013, H, 0, red, 1.0, mat('red2', (.42, .012, .02), .36, 0, .2)), (-.0078, 0, 0), (0, 0, math.radians(101)))
put(band('old', .0076, .0010, .0115, 16, alu), (.0200, .0052, 0), (0, 0, math.radians(82)))
lamp('sun', 'SUN', (-1, .8, 1.3), (0, 0, 0), 3.4, (1, .93, .80), angle=.02); lamp('win', 'AREA', (-.35, -.25, .45), (0, 0, 0), 2.6, (.86, .92, 1.0), shape='RECTANGLE', size=.4, size_y=.3)
cam = camera((.010, -.108, .050), (.0065, .002, .0072), 72, focus=(-.0075, -.0100, .008), fstop=7.0); shoot(f'{out}/ring.png', W, W * 9 // 16, SPP)
