# Measures the colour cast of every reel used in Video 12 and writes balance.json: per reel the colour of the darkest and of the brightest
# parts, how the middle grays lean (exponents), and how much colour to keep. Samples come from the shots in the timeline.
# Usage: python3 -I balance.py FILM_DIR data/cast.json SHOTS.json      SHOTS.json: {reel: [file, hd, [[start, length], ...]]}
#        python3 -I balance.py cast.json balance.json                   the measured casts -> settings for the render (table K below)
import sys, json, math, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
# share of the cast that is taken out of the white, of the middle grays and of the black, and the colour strength
K = {'CH': (.9, .85, .95, .85), 'S2': (.85, .75, .95, .8), 'WL': (.5, .3, 1.0, .6), 'SK': (.9, .7, .95, .8), 'RD': (.7, .5, 1.05, .8), 'BR': (.8, .5, 1.05, .8), 'VN': (.85, .65, 1.0, .8), 'CM': (.85, .6, 1.0, .8), 'BL': (1, 0, 1.0, 1), 'PK': (1, 0, 1.0, 1), 'SG': (1, 0, 1.0, 1),
     'FR': (.8, .5, 1.05, .8), 'DD': (.8, .5, 1.05, .8), 'IN': (.8, .5, 1.0, .8), 'BT': (.8, .5, 1.05, .8)}
if len(sys.argv) == 3:
    o = {}
    for r, v in json.load(open(sys.argv[1])).items():
        kw, km, sat, kb = K.get(r, (.8, .5, 1.05, .8)); w = v['white']; g = sum(w) / 3; wh = [round(g + kw * (x - g), 1) for x in w]; bl = v['black']; g = sum(bl) / 3; b = [round(g + kb * (x - g), 1) for x in bl]
        mid = [(x * (q - p) + p - b2) / (w2 - b2) for x, p, q, b2, w2 in zip(v['mid'], bl, w, b, wh)]; G = sum(mid) / 3; o[r] = [b, wh, [1.0, 1.0, 1.0] if G != G else [round(1 + km * (math.log(G) / math.log(x) - 1), 3) for x in mid], sat]
    open(sys.argv[2], 'w').write('{\n' + ',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in o.items()) + '\n}\n'); print(open(sys.argv[2]).read()); sys.exit()
film, out, shots = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
def grab(a):
    path, hd, t = a
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1', '-vf', ('crop=1440:1080:240:0' if hd else 'crop=686:468:17:6') + ',scale=200:150:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(150, 200, 3)[6:-6, 6:-6].astype(np.float32) if len(raw) == 90000 else None
res = {}
for reel, (f, hd, wins) in shots.items():
    ts = [a + d * q for a, d in wins for q in (.15, .5, .85)]
    with ThreadPoolExecutor(4) as ex: fr = [x for x in ex.map(grab, [(f'{film}/{f}.mp4', hd, t) for t in ts]) if x is not None]
    v = np.stack(fr); lum = v @ np.float32((.30, .59, .11)); lo, hi = [], []
    for a, l in zip(v, lum):        # darkest and brightest two per cent of each picture, middle value of all pictures
        q0, q1 = np.percentile(l, 2), np.percentile(l, 98); lo.append(np.median(a[l <= q0], 0)); w = a[(l >= q1) & (a.max(-1) < 254)]
        if len(w) > 20: hi.append(np.median(w, 0))
    lo, hi = np.array(lo), np.array(hi); b = np.median(lo[np.argsort(lo.sum(1))][:max(3, len(lo) // 2)], 0); w = np.median(hi[np.argsort(-hi.sum(1))][:max(3, len(hi) // 2)], 0)
    n = np.clip((v - b) / (w - b), .001, 1).reshape(-1, 3); g = n @ np.float32((.30, .59, .11)); sat = n.max(1) - n.min(1); m = n[(g > .25) & (g < .75) & (sat < np.percentile(sat, 45))]; mm = np.median(m, 0)
    res[reel] = dict(black=[round(float(x), 1) for x in b], white=[round(float(x), 1) for x in w], mid=[round(float(x), 3) for x in mm], n=len(fr), sat=round(float(np.median(sat)), 3)); print(reel, res[reel], flush=True)
json.dump(res, open(out, 'w'), indent=1)
