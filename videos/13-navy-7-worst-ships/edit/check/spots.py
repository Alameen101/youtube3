# spots.py VIDEO.mp4 : short flashes of colour (light leaks, lab marks, splices) - a picture or a few that jump away and come back
import sys, subprocess, numpy as np
W, H = 32, 18; raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', sys.argv[1], '-an', '-vf', f'scale={W}:{H}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32); np.save(sys.argv[2], v.astype(np.uint8)) if len(sys.argv) > 2 else None
f = lambda i: f'{int(i / 24 // 60)}:{i / 24 % 60:05.2f}'; out = []; i = 1
while i < len(v) - 12:
    j = np.abs(v[i] - v[i - 1]).mean()
    if j > 14:
        back = [k for k in range(1, 11) if np.abs(v[i + k] - v[i - 1]).mean() < .45 * j]
        if back: out.append((f(i), back[0], round(float(j)))); i += back[0]
    i += 1
print(len(v), 'pictures; jumps that come back (time, pictures long, how strong):', out)
