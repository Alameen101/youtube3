# Finds the cuts inside an archive reel, exact to one film picture: python3 -I cuts.py OUT_DIR REEL.mp4 [REEL.mp4 ...]   -> OUT_DIR/REEL.json [[start, end], ...]
import sys, os, json, subprocess, numpy as np
out = sys.argv[1]; os.makedirs(out, exist_ok=True); W, H = 48, 36
for p in sys.argv[2:]:
    n = os.path.basename(p)[:-4]; o = os.path.join(out, n + '.json')
    if os.path.exists(o): continue
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '2', '-i', p, '-an', '-vf', f'fps=24,scale={W}:{H}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32); N = len(v); g = v.reshape(N, 6, 6, 8, 6, 3).mean((2, 4))          # 6 x 8 blocks
    far = lambda a, b: np.abs(g[a] - g[b]).mean((1, 2, 3)); i = np.arange(1, N); d = np.r_[0, far(i, i - 1)]; med = np.array([np.median(d[max(1, k - 14):k + 15]) for k in range(N)]); keep = np.zeros(N); j = np.arange(3, N - 3); keep[j] = far(j + 2, j - 2)
    cut = [k for k in range(3, N - 3) if d[k] > max(7.0, 4.5 * med[k]) and keep[k] > .55 * d[k] and d[k] == d[max(0, k - 3):k + 4].max()]; e = [0] + cut + [N]
    json.dump([[round(a / 24, 3), round(b / 24, 3)] for a, b in zip(e, e[1:])], open(o, 'w')); print(n, round(N / 24, 1), 's', len(e) - 1, 'shots', flush=True)
