# innercuts.py EDIT_DIR BUILD_DIR [first last]: looks into every finished film scene for a jump from one picture to the next (a cut or a white picture that the scene list of the reel doesn't know)
import sys, os, subprocess; from concurrent.futures import ThreadPoolExecutor
import numpy as np
E, B = sys.argv[1:3]; os.chdir(E); sys.path.insert(0, '.'); import timeline14 as T
SH = T.build()['shots']; a, b = (int(x) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0, len(SH)); f = lambda x: f'{int(x // 60)}:{x % 60:05.2f}'
def look(i):
    p = f'{B}/shots/{i:03d}.mp4'
    if SH[i]['kind'] != 'film' or not os.path.exists(p + '.ok'): return None
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '1', '-i', p, '-vf', 'scale=96:54:flags=area', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, 54, 96, 3)[:, :44].astype(np.float32); d = np.abs(np.diff(v, axis=0)).mean((1, 2, 3))
    if len(d) < 4: return None
    m = float(np.median(d)); return [(k + 1, float(x), m) for k, x in enumerate(d) if x > max(7, 4.5 * m)]
with ThreadPoolExecutor(2) as ex: res = list(ex.map(look, range(a, b)))
n = 0
for i, r in zip(range(a, b), res):
    if r: n += 1; print('LOOK', i, f(SH[i]['t0']), SH[i]['q']['reel'], f(SH[i]['q']['tin']), ' '.join(f"+{k / T.FPS:.2f}s ({x:.0f} against {m:.1f})" for k, x, m in r[:6]))
print(n, 'scenes to look at of', sum(r is not None for r in res))
