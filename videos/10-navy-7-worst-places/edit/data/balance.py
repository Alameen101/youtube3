# Measures the colour cast of every reel used in Video 10 and writes balance.json: per reel the colour of the darkest and of the brightest
# parts, how the middle grays lean (exponents), and how much colour to keep. Samples come from the shots in the timeline.
# Usage: python3 -I balance.py FILM_DIR OUT.json SHOTS.json      SHOTS.json: {reel: [file, hd, [[start, length], ...]]}
import sys, json, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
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
