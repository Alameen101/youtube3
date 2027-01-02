# Renders BUILD/timeline.json to video: Ken Burns moves, dissolves, overlays, fades.
# Frames are drawn with Pillow (sub-pixel smooth motion) and piped to ffmpeg in parallel chunks.
# Usage: python3 render.py BUILD_DIR [--workers 4] [--chunks 12] [--frames t1,t2,...] [--scale 1.0]
import json, os, sys, math, subprocess, argparse
from multiprocessing import Pool
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('build'); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--chunks', type=int, default=12)
ap.add_argument('--frames', default=''); ap.add_argument('--crf', default='19'); ap.add_argument('--preset', default='medium')
A = ap.parse_args()
BUILD = A.build
TL = json.load(open(os.path.join(BUILD, 'timeline.json')))
FPS = 30; OW, OH = 1920, 1080
ITEMS = TL['items']; END = TL['end']; MIXD = TL['mix']
CUTD = 0.0

def trans_len(i):
    if i == 0: return 0.0
    return MIXD if ITEMS[i]['trans'] == 'mix' else CUTD
# visible span of each item (dissolves are centred on the boundary)
for i, it in enumerate(ITEMS):
    it['t0'] = max(0.0, it['b'] - trans_len(i) / 2)
    it['t1'] = (ITEMS[i + 1]['b'] + trans_len(i + 1) / 2) if i + 1 < len(ITEMS) else END

_cache = {}
def source(path):
    if path not in _cache:
        if len(_cache) > 12: _cache.pop(next(iter(_cache)))
        im = Image.open(path).convert('RGB')
        # cover 2240x1260 so the deepest zoom still samples at about 1:1
        s = max(2240 / im.width, 1260 / im.height)
        if abs(s - 1) > 0.01:
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        _cache[path] = im
    return _cache[path]

def lerp(a, b, u): return a + (b - a) * u
def motion(move, u):
    # returns zoom, cx, cy (cx, cy in 0..1 of the free space)
    # AI images never go below 1.06 zoom: some have a painted paper edge
    if move == 'in': return lerp(1.06, 1.18, u), 0.5, 0.5
    if move == 'out': return lerp(1.18, 1.06, u), 0.5, 0.5
    if move == 'pan_lr': return 1.16, lerp(0.15, 0.85, u), 0.5
    if move == 'pan_rl': return 1.16, lerp(0.85, 0.15, u), 0.5
    if move == 'up': return 1.16, 0.5, lerp(0.8, 0.2, u)
    if move == 'down': return 1.16, 0.5, lerp(0.2, 0.8, u)
    if move == 'in_soft': return lerp(1.0, 1.06, u), 0.5, 0.5
    if move == 'still_soft': return lerp(1.0, 1.03, u), 0.5, 0.5
    if move == 'title': return lerp(1.0, 1.05, u), 0.5, 0.5
    # archive photos (already framed to 16:9 by photos.py): gentler moves, no paper edge to hide
    if move == 'p_in': return lerp(1.0, 1.08, u), 0.5, 0.45
    if move == 'p_out': return lerp(1.08, 1.0, u), 0.5, 0.45
    if move == 'p_lr': return 1.07, lerp(0.3, 0.7, u), 0.5
    if move == 'p_rl': return 1.07, lerp(0.7, 0.3, u), 0.5
    return 1.0, 0.5, 0.5

def draw_item(it, t):
    im = source(it['src'][4:])
    u = min(1.0, max(0.0, (t - it['t0']) / max(0.001, it['t1'] - it['t0'])))
    z, cx, cy = motion(it['move'], u)
    s0 = max(OW / im.width, OH / im.height)
    k = 1 / (s0 * z)
    w, h = OW * k, OH * k
    left = cx * (im.width - w); top = cy * (im.height - h)
    return im.transform((OW, OH), Image.AFFINE, (k, 0, left, 0, k, top), resample=Image.BICUBIC)

_ov = {}
def overlay(o):
    if o['png'] not in _ov:
        im = Image.open(o['png']).convert('RGBA'); _ov[o['png']] = (im.convert('RGB'), im.getchannel('A'))
    return _ov[o['png']]

def frame(t):
    act = [i for i, it in enumerate(ITEMS) if it['t0'] <= t < it['t1']]
    if not act: act = [len(ITEMS) - 1]
    base = draw_item(ITEMS[act[0]], t)
    for i in act[1:]:
        it = ITEMS[i]; tl = trans_len(i)
        a = 1.0 if tl == 0 else min(1.0, max(0.0, (t - it['t0']) / tl))
        top = draw_item(it, t)
        base = top if a >= 1 else Image.blend(base, top, a)
    for o in TL['overlays']:
        if o['t0'] <= t < o['t1']:
            f = min(1.0, (t - o['t0']) / 0.45, (o['t1'] - t) / 0.45)
            # small upward drift while fading in
            dy = int(round((1 - min(1.0, (t - o['t0']) / 0.6)) * 14))
            rgb, alpha = overlay(o)
            m = alpha if f >= 1 else alpha.point(lambda v, f=f: int(v * f))
            base.paste(rgb, (o['x'], o['y'] + dy), m)
    fade = min(1.0, t / 0.7, (END - t) / 1.5)
    if fade < 1: base = Image.blend(Image.new('RGB', (OW, OH)), base, max(0.0, fade))
    return base

def render_chunk(args):
    n, f0, f1 = args
    out = os.path.join(BUILD, 'chunks', f'c{n:03d}.mp4')
    if os.path.exists(out + '.done'): return out
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', A.preset, '-crf', A.crf, '-tune', 'film',
                          '-pix_fmt', 'yuv420p', '-g', '60', '-threads', '2', '-x264-params', 'log-level=error', out],
                         stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(frame(fi / FPS).tobytes())
    p.stdin.close(); p.wait()
    open(out + '.done', 'w').write('ok')
    print('chunk', n, 'done', flush=True)
    return out

if __name__ == '__main__':
    if A.frames:
        os.makedirs(os.path.join(BUILD, 'stills'), exist_ok=True)
        for t in [float(x) for x in A.frames.split(',')]:
            frame(t).save(os.path.join(BUILD, 'stills', f'f_{t:08.2f}.jpg'), quality=88)
        sys.exit()
    os.makedirs(os.path.join(BUILD, 'chunks'), exist_ok=True)
    total = int(round(END * FPS))
    step = math.ceil(total / A.chunks)
    jobs = [(n, f0, min(total, f0 + step)) for n, f0 in enumerate(range(0, total, step))]
    with Pool(A.workers) as pool:
        outs = pool.map(render_chunk, jobs, chunksize=1)
    with open(os.path.join(BUILD, 'chunks', 'list.txt'), 'w') as f:
        for o in outs: f.write(f"file '{os.path.abspath(o)}'\n")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i',
                    os.path.join(BUILD, 'chunks', 'list.txt'), '-c', 'copy', os.path.join(BUILD, 'video_only.mp4')], check=True)
    print('video done', total, 'frames')
