# Turns the finished light pictures of the set (NAME_LAMP.npy, linear light) into small files the edit can read: square root of the light in 8 bits.
# Usage: python3 plates.py NPY_DIR PLATE_DIR       (only new ones)
import os, sys, glob, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import counter12 as C
src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True)
for p in sorted(glob.glob(os.path.join(src, '*.npy'))):
    o = os.path.join(dst, os.path.basename(p)[:-4] + '.png')
    if os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(p): continue
    try: a = np.load(p).astype(np.float32)
    except Exception: continue          # still being written
    im = C.encode(a); im.save(o + '.tmp', 'PNG', compress_level=1); os.replace(o + '.tmp', o); print(os.path.basename(o), im.size, round(float(a.mean()), 4))
