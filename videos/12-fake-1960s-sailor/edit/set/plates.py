# Turns the finished light pictures of the set (NAME_LAMP.npy, linear light) into small files the edit can read: square root of the light in 8 bits.
# Usage: python3 plates.py NPY_DIR PLATE_DIR       (only new ones)
import os, sys, glob, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import counter12 as C
def calm(a, bad=3, good=1):
    """The lamp hangs right above the fourth button and its shine wipes out the anchor: that button gets the face of the second one, turned to its own angle."""
    r = np.random.default_rng(4); turn = []
    for i in range(13): r.uniform(-.0022, .0022); r.uniform(-.0030, .0030); turn.append(r.uniform(-.5, .5))
    x0, y0, x1, y1 = C.REGION['buttons']; k = a.shape[1] / (x1 - x0); (bx, by), (gx, gy) = C.BUTTONS[bad], C.BUTTONS[good]; f = turn[good] - turn[bad]; c, s = np.cos(f), np.sin(f)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; X, Y = xx / k + x0 - bx, y1 - yy / k - by; m = np.clip((.0107 - np.hypot(X, Y)) / .0004, 0, 1)[..., None]
    u, v = (gx + c * X - s * Y - x0) * k, (y1 - gy - s * X - c * Y) * k; i, j = np.clip(np.floor(u).astype(int), 0, a.shape[1] - 2), np.clip(np.floor(v).astype(int), 0, a.shape[0] - 2); p, q = np.clip(u - i, 0, 1)[..., None], np.clip(v - j, 0, 1)[..., None]
    b = (a[j, i] * (1 - p) + a[j, i + 1] * p) * (1 - q) + (a[j + 1, i] * (1 - p) + a[j + 1, i + 1] * p) * q; return (a * (1 - m) + b * m).astype(np.float32)
src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True)
for p in sorted(glob.glob(os.path.join(src, '*.npy'))):
    o = os.path.join(dst, os.path.basename(p)[:-4] + '.png')
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(p): continue
    try: a = np.load(p).astype(np.float32)
    except Exception: continue          # still being written
    if os.path.basename(p) == 'buttons_mid.npy': a = calm(a)
    im = C.encode(a); im.save(o + '.tmp', 'PNG', compress_level=1); os.replace(o + '.tmp', o); print(os.path.basename(o), im.size, round(float(a.mean()), 4))
