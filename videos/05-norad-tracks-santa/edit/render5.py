# Renders the full video 5 picture from timeline5.py (built on video 4's render4.py).
# Usage: python3 render5.py BUILD_DIR [--stills t1,t2,...] [--from T --to T] [--jobs 4]
import os, sys, json, math, subprocess, argparse
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import look5 as L, gfx5 as G, timeline5 as T

ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--stills', default='')
ap.add_argument('--start', type=float, default=0.0); ap.add_argument('--to', type=float, default=None)
ap.add_argument('--jobs', type=int, default=4); ap.add_argument('--chunk', type=float, default=20.0)
A = ap.parse_args(); B = A.build
LAND = os.environ.get('LAND_JSON', '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad/wa/package/land-50m.json')
IMG = lambda n: os.path.join(VID, 'media', 'images', n + '.jpg')
PHOTO = lambda n: os.path.join(VID, 'media', 'photos', n + '.jpg')
DOC = lambda n: os.path.join(VID, 'media', 'docs', n + '.jpg')
TL = T.build(); SH = TL['shots']; END = TL['end']; FPS = 30
STARTS = [s['t0'] for s in SH]

_maps = {}
def sonar(name):
    if name not in _maps:
        cfg = {'pole': dict(cx=960, cy=560, k=34.0, lon0=-75.0, minlat=55),
               'range': dict(cx=960, cy=360, k=12.0, lon0=-75.0),
               'giuk': dict(cx=960, cy=-372, k=38.0, lon0=-5.0, minlat=40),
               'bast': dict(cx=960, cy=620, k=10.5, lon0=95.0, minlat=10),
               'over': dict(cx=960, cy=440, k=7.4, lon0=-100.0, minlat=15)}[name]
        _maps[name] = L.Sonar(LAND, **cfg)
    return _maps[name]
SNOW = L.Particles()
BARENTS = [(20, 70), (35, 69), (55, 69), (60, 72), (60, 78), (45, 80), (25, 79), (18, 76)]
OKHOTSK = [(140, 59), (150, 60), (156, 58), (156, 51), (150, 46), (143, 46), (141, 52)]

def draw_paint(sh, t):
    u = (t - sh['t0']) / (sh['t1'] - sh['t0'])
    ez = L.ease_out if sh['zease'] == 'out' else L.ease
    z = L.lerp(*sh['z'], ez(u)); cx = L.lerp(*sh['x'], L.ease(u)); cy = L.lerp(*sh['y'], L.ease(u))
    for tp, amt in sh['punch']:
        if t > tp: z += amt * L.ease_out((t - tp) / 0.22)
    dx = dy = 0.0
    for ts, amp in sh['shake']:
        a, b = L.shake(t, ts, amp=amp, decay=0.4); dx += a; dy += b
    img = L.camera(IMG(sh['img']), z, cx, cy, dx, dy)
    for tf, dur, peak in sh['flash']: img = L.flash(img, t, tf, dur, peak)
    if sh['snow']: img = SNOW.draw(img, t)
    for lines, t0, x, y, size, cps in sh['type']: img = L.typewriter(img, x, y, lines, t, t0, cps=cps, size=size)
    if sh['kin']:
        l1, l2, tk, yk = sh['kin']; img = L.kinetic(img, t, tk, l1, l2, y=yk)
    if sh.get('sub'): img = G.subscribe(img, t, *sh['sub'])
    return img, sh['grade']

def draw_map(sh, t):
    v, ev, t0 = sh['variant'], sh['ev'], sh['t0']
    S = sonar('over'); img = S.frame(t)
    KOLA, COS = (33.0, 68.5), (-104.8, 38.8)
    cx, cy = S.P(*COS); kx, ky = S.P(*KOLA); px, py = S.P(0, 90)
    if v == 'over':
        img = S.blip(img, kx, ky, t, ev['ussr'], 'SOVIET UNION', hot=True)
        img = S.blip(img, cx, cy, t, ev['usa'], 'UNITED STATES')
        img = G.route(S, img, [KOLA, COS], t, ev['route'], 2.2, S.HOT, width=5, great=True)
        img = S.blip(img, px, py, t, ev['pole'], 'NORTH POLE')
        img = S.text(img, 90, 80, 'THE SHORTEST WAY:', t, ev['txt'], size=40)
        img = S.text(img, 90, 132, 'OVER THE TOP OF THE WORLD', t, ev['txt'] + 0.6, size=40, color=S.HOT)
    elif v == 'worry':
        img = S.blip(img, cx, cy, t, t0, 'CONAD, COLORADO SPRINGS')
        img = S.blip(img, px, py, t, ev['pole'], 'NORTH POLE', hot=True)
        img = G.route(S, img, [KOLA, COS], t, ev['route'], 1.4, (214, 60, 48), width=7, great=True)
        img = S.text(img, 90, 80, '"NOT THE ONE I WORRY ABOUT', t, ev['txt'], size=40)
        img = S.text(img, 90, 132, ' COMING FROM THAT DIRECTION."', t, ev['txt'] + 1.0, size=40)
        img = S.text(img, 90, 960, 'NOT A SLEIGH: A SOVIET BOMBER', t, ev['route'] + 0.3, size=40, color=S.HOT)
    return img, 'none'

def frame(fi):
    t = fi / FPS
    i = max(0, min(len(SH) - 1, __import__('bisect').bisect_right(STARTS, t) - 1)); sh = SH[i]; k = sh['kind']
    grade = 'cold'
    if k == 'paint': img, grade = draw_paint(sh, t)
    elif k == 'desk': img = L.desk_scene(t, sh['t0'], sh['t1'], PHOTO(sh['photo']), label=sh['label'], angle=sh['angle'])
    elif k == 'doc':
        img = G.doc_scene(t, sh['t0'], sh['t1'], DOC(sh['page']), sh['focus'], sh['hl'], sh['t_hl'], sh['hl_dur'], sh['label'], zoom_t=sh['zoom_t'])
    elif k == 'file':
        img = G.file2(t, sh['t0'], sh['t1'], sh['lines'], sh['header'], sh['stamp'], sh['stamp_t'], sh['size'], sh['cps'], sh.get('sub'))
    elif k == 'map': img, grade = draw_map(sh, t)
    elif k == 'lr': img = G.lr_card(t, sh['t0'], sh['t1'], sh['rows']); grade = 'none'
    elif k == 'multi':
        img = G.desk_multi(t, sh['t0'], sh['t1'], [(PHOTO(p), x, y, a, dl, cap) for p, x, y, a, dl, cap in sh['items']])
    elif k == 'title': img = G.title_card(t, sh['t0'], sh['t1'], sonar('over').frame(t))
    elif k == 'chapter': img = G.chapter_card(t, sh['t0'], sh['t1'], sh['num'], sh['title'])
    elif k == 'end': img = G.end_card(t, sh['t0'], sonar('over').frame(t)); grade = 'none'
    img = L.finish(img, fi, grade)
    fade = min(1.0, t / 0.6, (END - t) / 1.2)
    if fade < 1: img = Image.blend(Image.new('RGB', img.size), img, max(0.0, fade))
    return img

def chunk(args):
    n, f0, f1 = args
    out = os.path.join(B, 'chunks5', f'c{n:03d}.mp4')
    if os.path.exists(out) and os.path.exists(out + '.ok'): return out
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-g', '60', out], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait(); open(out + '.ok', 'w').write('ok')
    print('chunk', n, 'done', flush=True)
    return out

if __name__ == '__main__':
    if A.stills:
        os.makedirs(os.path.join(B, 'stills5'), exist_ok=True)
        for t in [float(x) for x in A.stills.split(',')]:
            frame(int(round(t * FPS))).save(os.path.join(B, 'stills5', f'f_{t:06.2f}.jpg'), quality=85)
        sys.exit()
    os.makedirs(os.path.join(B, 'chunks5'), exist_ok=True)
    total = int(round(END * FPS)); step = int(A.chunk * FPS)
    jobs = [(n, f0, min(total, f0 + step)) for n, f0 in enumerate(range(0, total, step))]
    with Pool(A.jobs) as pool: outs = pool.map(chunk, jobs, chunksize=1)
    with open(os.path.join(B, 'chunks5', 'list.txt'), 'w') as f:
        for o in outs: f.write(f"file '{o}'\n")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'chunks5', 'list.txt'),
                    '-c', 'copy', os.path.join(B, 'video5_picture.mp4')], check=True)
    json.dump(TL, open(os.path.join(B, 'timeline5.json'), 'w'), indent=1)
    print('video done', END)
