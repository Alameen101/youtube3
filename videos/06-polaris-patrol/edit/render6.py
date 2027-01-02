# Renders video 6 shot by shot from timeline6.py: real U.S. Navy film (National Archives, Naval Photographic
# Center reels), deck-log pages with a highlighter, sonar-style maps and typed cards. Each shot becomes its own
# MP4 (cached), then all are joined.
# Usage: python3 render6.py BUILD_DIR [--stills t1,t2,...] [--jobs 4]
import os, sys, json, subprocess, argparse
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import look6 as L, gfx6 as G, timeline6 as T

ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--stills', default='')
ap.add_argument('--jobs', type=int, default=4)
A = ap.parse_args(); B = A.build
FILMDIR = os.environ.get('FILM_DIR', '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad/v6arch/film')
LAND = os.environ.get('LAND_JSON', '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad/wa/package/land-50m.json')
DOC = lambda n: os.path.join(VID, 'media', 'docs', n + '.jpg')
TL = T.build(); SH = TL['shots']; END = TL['end']; FPS = 30
W, H = 1920, 1080
SW, SHH = 654, 480            # film frame after square-pixel correction (720x480, SAR 10:11)

_maps = {}
def sonar(name):
    if name not in _maps:
        cfg = {'atl': dict(cx=960, cy=150, k=16.0, lon0=-38.0, minlat=15)}[name]
        _maps[name] = L.Sonar(LAND, **cfg)
    return _maps[name]

CHS, NLO, HOLY = (-79.93, 32.78), (-72.09, 41.35), (-4.92, 55.98)

def draw_map(sh, t):
    v, ev, t0 = sh['variant'], sh['ev'], sh['t0']
    S = sonar('atl'); img = S.frame(t)
    if v == 'patrol':
        x, y = S.P(*CHS); img = S.blip(img, x, y, t, ev['chs'], 'CHARLESTON')
        img = G.route(S, img, [CHS, (-74, 32.5), (-66, 33.5), (-58, 35.5)], t, ev['route'], 2.6, S.HOT, width=5)
        img = S.text(img, 90, 80, 'PATROL AREA:', t, ev['txt'], size=44)
        img = S.text(img, 90, 140, 'CLASSIFIED', t, ev['txt'] + 0.6, size=44, color=S.HOT)
    elif v == 'hide':
        if t > ev['ring']:
            u = L.ease((t - ev['ring']) / 2.2); img = S.ring_km(img, -50, 33, 1700 * u)
        img = S.text(img, 90, 80, 'HIDDEN SOMEWHERE', t, ev['txt'], size=44)
        img = S.text(img, 90, 140, 'IN A HUGE STRETCH OF OCEAN', t, ev['txt'] + 0.7, size=44, color=S.HOT)
    elif v == 'holy':
        x, y = S.P(*NLO); img = S.blip(img, x, y, t, t0 + 0.3, 'NEW LONDON')
        hx, hy = S.P(*HOLY); img = S.blip(img, hx, hy, t, ev['hl'], 'HOLY LOCH', hot=True)
        img = G.route(S, img, [NLO, HOLY], t, ev['route'], 1.8, S.HOT, width=5, great=True)
        img = S.text(img, 90, 80, 'FORWARD BASE:', t, ev['txt'] - 0.4, size=44)
        img = S.text(img, 90, 140, 'HOLY LOCH, SCOTLAND', t, ev['txt'], size=44, color=S.HOT)
    return img

# ---------- film clips ----------
def film_frames(sh, n):
    reel = os.path.join(FILMDIR, sh['reel'] + '.mp4'); sp = sh['speed']
    cmd = ['ffmpeg', '-loglevel', 'error', '-ss', f"{sh['tin']:.3f}", '-i', reel, '-t', f'{n / FPS * sp + 0.5:.3f}',
           '-vf', f'fps={FPS / sp},scale={SW}:{SHH}:flags=lanczos,setsar=1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8)
    k = len(fr) // (SW * SHH * 3)
    fr = fr[:k * SW * SHH * 3].reshape(k, SHH, SW, 3)
    if k == 0: raise SystemExit(f"no frames from {sh['reel']} at {sh['tin']}")
    return fr

def levels_lut(frames, color):
    """auto levels from a few frames: stretch the 0.7-99.6 percentiles of luminance, slight S-curve"""
    sample = frames[:: max(1, len(frames) // 6)].astype(np.float32)
    lum = sample.mean(axis=3) if not color else sample @ np.array([0.299, 0.587, 0.114], np.float32)
    lo, hi = np.percentile(lum, 0.7), np.percentile(lum, 99.6)
    hi = max(hi, lo + 40)
    x = np.arange(256, dtype=np.float32)
    y = np.clip((x - lo) / (hi - lo), 0, 1)
    y = y + 0.2 * np.sin(np.pi * y) * (y - 0.5)                       # gentle S-curve: deeper blacks, cleaner whites
    return np.clip(8 + y * 240, 0, 255).astype(np.uint8)

def clip_frame(sh, frames, lut, i, n, t):
    f = frames[min(i, len(frames) - 1)]
    if not sh['color']:
        g = lut[f.mean(axis=2).astype(np.uint8)]
        a = np.stack([g, g, g], axis=2).astype(np.float32)
        a = a * np.array([1.02, 1.0, 0.96], np.float32)             # faint warm print tone
        f = np.clip(a, 0, 255).astype(np.uint8)
    else:
        f = lut[f]
    u = i / max(1, n - 1)
    z = L.lerp(sh['z'][0], sh['z'][1], L.ease(u))
    cw, chh = SW / z, SW / z * 9 / 16
    if chh > SHH: chh = SHH; cw = chh * 16 / 9
    cx = L.lerp(*sh['x'], L.ease(u)) * SW; cy = L.lerp(*sh['y'], L.ease(u)) * SHH
    cx = min(max(cx, cw / 2), SW - cw / 2); cy = min(max(cy, chh / 2), SHH - chh / 2)
    im = Image.fromarray(f).resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - chh / 2, cx + cw / 2, cy + chh / 2))
    im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=2))
    for tf, dur, peak in sh['flash']: im = L.flash(im, t, tf, dur, peak)
    for lines, t0, x, y, size, cps in sh['type']: im = L.typewriter(im, x, y, lines, t, t0, cps=cps, size=size)
    if sh['kin']:
        l1, l2, tk, yk = sh['kin']; im = L.kinetic(im, t, tk, l1, l2, y=yk)
    if sh.get('sub'): im = G.subscribe(im, t, *sh['sub'])
    return im

def other_frame(sh, t):
    k = sh['kind']
    if k == 'doc':
        return G.doc_scene(t, sh['t0'], sh['t1'], DOC(sh['page']), sh['focus'], sh['hl'], sh['t_hl'], sh['hl_dur'], sh['label'], zoom_t=sh['zoom_t']), 'none'
    if k == 'file':
        return G.file2(t, sh['t0'], sh['t1'], sh['lines'], sh['header'], sh['stamp'], sh['stamp_t'], sh['size'], sh['cps'], sh.get('sub')), 'none'
    if k == 'map': return draw_map(sh, t), 'none'
    if k == 'lr': return G.lr_card(t, sh['t0'], sh['t1'], sh['rows'], tuple(sh['titles'])), 'none'
    if k == 'count': return G.grid41(t, sh['t0'], sh['ev']), 'none'
    if k == 'kincard':
        l1, l2 = sh['text']; bg = Image.blend(Image.new('RGB', (W, H)), G.grid41(t, sh['t0'] - 5, sh['ev']), 0.45)
        return L.kinetic(bg, t, sh['t_k'], l1, l2, y=470, size=130), 'none'
    if k == 'title': return G.title_card(t, sh['t0'], sh['t1'], sonar('atl').frame(t)), 'none'
    if k == 'chapter': return G.chapter_card(t, sh['t0'], sh['t1'], sh['num'], sh['title']), 'none'
    if k == 'end': return G.end_card(t, sh['t0'], sonar('atl').frame(t)), 'none'
    raise SystemExit('unknown shot kind ' + k)

def finish(img, fi, grade, t):
    img = L.finish(img, fi, grade, grain=4.0)
    fade = min(1.0, t / 0.6, (END - t) / 1.2)
    if fade < 1: img = Image.blend(Image.new('RGB', img.size), img, max(0.0, fade))
    return img

def shot_range(i):
    sh = SH[i]; f0 = int(round(sh['t0'] * FPS)); f1 = int(round(sh['t1'] * FPS)); return f0, f1

def render_shot(i):
    sh = SH[i]; out = os.path.join(B, 'shots6', f's{i:03d}.mp4')
    if os.path.exists(out + '.ok'): return out
    f0, f1 = shot_range(i); n = f1 - f0
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-g', '60', out], stdin=subprocess.PIPE)
    if sh['kind'] == 'clip':
        frames = film_frames(sh, n); lut = levels_lut(frames, sh['color'])
        for j in range(n):
            t = (f0 + j) / FPS
            p.stdin.write(finish(clip_frame(sh, frames, lut, j, n, t), f0 + j, 'none', t).tobytes())
    else:
        for j in range(n):
            t = (f0 + j) / FPS; img, grade = other_frame(sh, t)
            p.stdin.write(finish(img, f0 + j, grade, t).tobytes())
    p.stdin.close(); p.wait(); open(out + '.ok', 'w').write('ok')
    return out

def still(t):
    i = max(k for k, s in enumerate(SH) if s['t0'] <= t); sh = SH[i]; f0, f1 = shot_range(i)
    fi = int(round(t * FPS))
    if sh['kind'] == 'clip':
        frames = film_frames(sh, f1 - f0); lut = levels_lut(frames, sh['color'])
        img = clip_frame(sh, frames, lut, fi - f0, f1 - f0, t)
    else:
        img, _ = other_frame(sh, t)
    return finish(img, fi, 'none', t)

if __name__ == '__main__':
    if A.stills:
        os.makedirs(os.path.join(B, 'stills6'), exist_ok=True)
        for t in [float(x) for x in A.stills.split(',')]:
            still(t).save(os.path.join(B, 'stills6', f'f_{t:06.2f}.jpg'), quality=85)
        sys.exit()
    os.makedirs(os.path.join(B, 'shots6'), exist_ok=True)
    with Pool(A.jobs) as pool: outs = pool.map(render_shot, range(len(SH)), chunksize=1)
    with open(os.path.join(B, 'shots6', 'list.txt'), 'w') as f:
        for o in outs: f.write(f"file '{o}'\n")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'shots6', 'list.txt'),
                    '-c', 'copy', os.path.join(B, 'video6_picture.mp4')], check=True)
    json.dump(TL, open(os.path.join(B, 'timeline6.json'), 'w'), indent=1)
    print('video done', END)
