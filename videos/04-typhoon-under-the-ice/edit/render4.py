# Renders the full video 4 picture from timeline4.py in the "declassified file" style.
# Usage: python3 render4.py BUILD_DIR [--stills t1,t2,...] [--from T --to T] [--jobs 4]
import os, sys, json, math, subprocess, argparse
from multiprocessing import Pool
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import look4 as L, gfx4 as G, timeline4 as T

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
               'bast': dict(cx=960, cy=620, k=10.5, lon0=95.0, minlat=10)}[name]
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
    return img, sh['grade']

def draw_map(sh, t):
    v, ev, t0 = sh['variant'], sh['ev'], sh['t0']
    if v == 'pole3':
        S = sonar('pole'); img = S.frame(t); x, y = S.P(0, 90)
        img = S.blip(img, x - 70, y + 40, t, ev['ray'], 'USS RAY')
        img = S.blip(img, x + 60, y - 60, t, ev['arch'], 'USS ARCHERFISH')
        img = S.blip(img, x + 30, y + 110, t, ev['hawk'], 'USS HAWKBILL')
        img = S.text(img, 90, 80, 'ARCTIC OCEAN  //  NORTH POLE', t, ev['three'], size=34)
        img = S.text(img, 90, 128, 'SURFACED TOGETHER  6 MAY 1986', t, ev['surf'], size=34, color=S.HOT)
    elif v == 'range':
        S = sonar('range'); img = S.frame(t)
        u = L.ease((t - ev['r0']) / max(0.5, ev['r1'] - ev['r0']))
        if u > 0: img = S.ring_km(img, 40, 73, 8300 * u)
        bx, by = S.P(40, 73); img = S.blip(img, bx, by, t, ev['bar'], 'BARENTS SEA', hot=True)
        wx, wy = S.P(-77.0, 38.9); img = S.blip(img, wx, wy, t, ev['wash'], 'WASHINGTON  6,700 KM')
        img = S.text(img, 90, 80, ev['text'], t, ev['txt_t'], size=32)
    elif v == 'giuk':
        S = sonar('giuk'); img = S.frame(t)
        img = S.text(img, 90, 70, 'NORTH ATLANTIC  //  1960s', t, t0 + 0.2, size=34)
        img = G.label(S, img, -40, 73.5, 'GREENLAND', t, ev['gre'], size=34)
        img = G.label(S, img, -18.5, 65.0, 'ICELAND', t, ev['ice'], size=30, dy=-6)
        img = G.label(S, img, -2.0, 53.3, 'BRITAIN', t, ev['bri'], size=34)
        if t > ev['gap']:
            lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = G.ImageDraw.Draw(lay)
            u = L.ease_out((t - ev['gap']) / 0.5)
            for seg in ([(-33, 68.6), (-22.5, 66.3)], [(-13.6, 64.9), (-7.0, 62.1), (-3.2, 58.6)]):
                d.line(G.poly_px(S, G.densify(seg)), fill=S.HOT + (int(255 * u),), width=8)
            img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
            img = G.label(S, img, -15.5, 61.4, 'G-I-U-K GAP', t, ev['gap'], size=40, col=S.HOT, anchor='ra', dx=-20)
        if t > ev['sosus']:
            lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = G.ImageDraw.Draw(lay)
            u = L.ease((t - ev['sosus']) / 1.2)
            for seg in ([(-34.5, 67.4), (-24, 64.9)], [(-15.5, 63.6), (-9.5, 60.9), (-6.6, 57.6)]):
                G.dashed(d, G.poly_px(S, G.densify(seg)), S.INK + (240,), width=5, dash=10, gap=10, part=u)
            img = Image.alpha_composite(img.convert('RGBA'), lay).convert('RGB')
            img = G.label(S, img, -31, 63.2, 'U.S. LISTENING LINES', t, ev['sosus'] + 0.6, size=28, anchor='ma')
        kx, ky = S.P(33.5, 69.2); img = S.blip(img, kx, ky, t, ev['fleet'], 'NORTHERN FLEET', hot=True)
        img = G.route(S, img, [(33.5, 70.3), (28, 72.4), (14, 71.2), (3, 67.5), (-6, 64.2), (-11, 61.0), (-17, 57.5), (-27, 54.5)],
                      t, ev['route'], 4.0, S.HOT)
    elif v in ('bastion', 'bastion2', 'strategy', 'plan'):
        S = sonar('bast'); img = S.frame(t)
        tb = ev.get('bar', t0); to = ev.get('okh', t0)
        if v == 'strategy': to = 1e9
        img = G.zone(S, img, BARENTS, t, tb); img = G.label(S, img, 42, 69.5, 'BARENTS SEA', t, tb, size=30, dy=24)
        if v != 'strategy':
            img = G.zone(S, img, OKHOTSK, t, to); img = G.label(S, img, 149, 46.5, 'SEA OF OKHOTSK', t, to, size=30, dy=28)
        if v == 'bastion':
            wx, wy = S.P(-77.0, 38.9); img = S.blip(img, wx, wy, t, ev['usa'], 'UNITED STATES')
            img = G.route(S, img, [(40, 75), (-76.5, 39.6)], t, ev['arc'], 1.4, S.HOT, width=4, great=True)
            img = G.route(S, img, [(150, 54), (-77.5, 39.4)], t, ev['arc'] + 0.5, 1.4, S.HOT, width=4, great=True)
            img = S.text(img, 90, 950, 'FROM THE EARLY 1970s: LONGER-RANGE MISSILES', t, t0 + 0.3, size=32)
            img = S.text(img, 90, 1000, 'DELTA CLASS  //  IN SERVICE 1972', t, ev['delta'], size=32, color=S.HOT)
        elif v == 'bastion2':
            d = G.ImageDraw.Draw(img); G.mono(d, (90, 70), 'BASTIONS', 96, S.HOT, t, ev['word'], cps=20)
            img = S.text(img, 94, 190, 'PROTECTED ZONES CLOSE TO HOME', t, t0 + 0.3, size=32)
        elif v == 'strategy':
            img = S.text(img, 90, 70, 'U.S. MARITIME STRATEGY, 1986', t, t0 + 0.2, size=34)
            img = G.route(S, img, [(-28, 58), (-14, 63.5), (0, 68.5), (18, 72), (34, 73.6)], t, ev['go'], 2.2, S.INK, width=5)
            img = G.route(S, img, [(-95, 72), (-60, 84), (0, 86.5), (35, 79)], t, ev['go'] + 0.6, 2.2, S.INK, width=5)
            img = G.label(S, img, -32, 56, 'U.S. ATTACK SUBMARINES', t, ev['go'], size=28, anchor='ma', dy=20)
            img = S.text(img, 90, 122, 'EVEN INSIDE THE BASTIONS', t, ev['even'], size=40, color=S.HOT)
        else:
            d = G.ImageDraw.Draw(img); G.mono(d, (90, 70), 'THE PLAN:  RIGHT', 80, S.HOT, t, ev['word'], cps=22)
            img = S.text(img, 94, 180, 'BASTIONS CLOSE TO HOME  //  UNDER THE ICE', t, t0 + 0.3, size=32)
    elif v == 'polarice':
        S = sonar('pole'); img = S.frame(t)
        img = G.ice(S, img, t, ev['ice'])
        bx, by = S.P(40, 74); img = S.blip(img, bx, by, t, t0, 'BARENTS SEA', hot=True)
        img = S.text(img, 90, 80, 'ARCTIC OCEAN  //  COVERED BY ICE', t, ev['ice'], size=34)
    elif v == 'compare':
        img = G.compare_card(t, t0, ev)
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
    elif k == 'count': img = G.count_card(t, sh['t0'], sh['mode'], sh['ev']); grade = 'none'
    elif k == 'multi':
        img = G.desk_multi(t, sh['t0'], sh['t1'], [(PHOTO(p), x, y, a, dl, cap) for p, x, y, a, dl, cap in sh['items']])
    elif k == 'title': img = G.title_card(t, sh['t0'], sh['t1'], sonar('pole').frame(t))
    elif k == 'chapter': img = G.chapter_card(t, sh['t0'], sh['t1'], sh['num'], sh['title'])
    elif k == 'end': img = G.end_card(t, sh['t0'], sonar('pole').frame(t)); grade = 'none'
    img = L.finish(img, fi, grade)
    fade = min(1.0, t / 0.6, (END - t) / 1.2)
    if fade < 1: img = Image.blend(Image.new('RGB', img.size), img, max(0.0, fade))
    return img

def chunk(args):
    n, f0, f1 = args
    out = os.path.join(B, 'chunks4', f'c{n:03d}.mp4')
    if os.path.exists(out) and os.path.exists(out + '.ok'): return out
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-g', '60', out], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait(); open(out + '.ok', 'w').write('ok')
    print('chunk', n, 'done', flush=True)
    return out

if __name__ == '__main__':
    if A.stills:
        os.makedirs(os.path.join(B, 'stills4'), exist_ok=True)
        for t in [float(x) for x in A.stills.split(',')]:
            frame(int(round(t * FPS))).save(os.path.join(B, 'stills4', f'f_{t:06.2f}.jpg'), quality=85)
        sys.exit()
    os.makedirs(os.path.join(B, 'chunks4'), exist_ok=True)
    total = int(round(END * FPS)); step = int(A.chunk * FPS)
    jobs = [(n, f0, min(total, f0 + step)) for n, f0 in enumerate(range(0, total, step))]
    with Pool(A.jobs) as pool: outs = pool.map(chunk, jobs, chunksize=1)
    with open(os.path.join(B, 'chunks4', 'list.txt'), 'w') as f:
        for o in outs: f.write(f"file '{o}'\n")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'chunks4', 'list.txt'),
                    '-c', 'copy', os.path.join(B, 'video4_picture.mp4')], check=True)
    json.dump(TL, open(os.path.join(B, 'timeline4.json'), 'w'), indent=1)
    print('video done', END)
