# flash.py VIDEO.mp4 : single pictures that jump in brightness, black or frozen stretches, and the loudness of the sound
import sys, subprocess, numpy as np
p = sys.argv[1]; W, H = 64, 36
raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-an', '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32); m = v.mean((1, 2)); f = lambda i: f'{int(i / 24 // 60)}:{i / 24 % 60:05.2f}'
print(len(v), 'pictures,', f(len(v)))
print('flashes:', [f(i) for i in range(1, len(m) - 1) if (m[i] - m[i - 1] > 30 and m[i] - m[i + 1] > 30) or (m[i - 1] - m[i] > 30 and m[i + 1] - m[i] > 30)])
dark = m < 7; d = np.abs(np.diff(v, axis=0)).mean((1, 2)); still = np.r_[False, d < .12]
def runs(b, n):
    out, s = [], None
    for i, x in enumerate(list(b) + [False]):
        if x and s is None: s = i
        if not x and s is not None:
            if i - s >= n: out.append((f(s), round((i - s) / 24, 2)))
            s = None
    return out
print('black for longer than 0.2 s:', runs(dark, 5)); print('frozen for longer than 0.6 s:', runs(still, 15))
r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', p, '-vn', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
print([q.strip() for q in r.splitlines() if 'I:' in q or 'Peak:' in q or 'LRA:' in q][-3:])
