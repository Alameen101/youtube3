# make_map.py COUNTRIES-10M.JSON : takes the coast and borders around Vietnam out of Natural Earth's public-domain country shapes (the TopoJSON
# file of the npm package world-atlas 2.0.2) and writes map_vietnam.json: {country: [rings of lon,lat]}. Run once: python3 -I make_map.py FILE
import json, os, sys
W, E, S, N = 99.0, 114.5, 5.0, 25.5
t = json.load(open(sys.argv[1])); (sx, sy), (tx, ty) = t['transform']['scale'], t['transform']['translate']; ARCS = []
for a in t['arcs']:
    x = y = 0; pts = []
    for dx, dy, *_ in a: x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
    ARCS.append(pts)
def ring(ids):
    out = []
    for i in ids: p = ARCS[i] if i >= 0 else ARCS[~i][::-1]; out += p if not out else p[1:]
    return out
def cut(r):
    """keeps the ring inside the window (Sutherland-Hodgman)"""
    for ax, lim, keep in ((0, W, 1), (0, E, -1), (1, S, 1), (1, N, -1)):
        o = []
        for p, q in zip(r, r[1:] + r[:1]):
            a, b = (p[ax] - lim) * keep >= 0, (q[ax] - lim) * keep >= 0
            if a: o.append(p)
            if a != b: k = (lim - p[ax]) / (q[ax] - p[ax]); o.append((p[0] + k * (q[0] - p[0]), p[1] + k * (q[1] - p[1])))
        r = o
        if not r: return r
    return r
out = {}
for g in t['objects']['countries']['geometries']:
    polys = [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
    for p in polys:
        r = cut(ring(p[0]))
        if len(r) > 3: out.setdefault(g['properties']['name'], []).append([[round(x, 3), round(y, 3)] for x, y in r])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map_vietnam.json'), 'w'), separators=(',', ':'))
print({k: (len(v), sum(map(len, v))) for k, v in out.items()})
