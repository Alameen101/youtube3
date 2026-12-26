# Renders video 7 shot by shot from timeline8.py: real U.S. Marine Corps colour film (National Archives) with typed
# captions, kinetic numbers, two real quotations and a subscribe prompt. Each shot becomes its own MP4 (cached), then
# all are joined. Usage: python3 render7.py BUILD_DIR [--stills t1,t2,...] [--jobs 4]
import os, sys, json, subprocess, argparse
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import look8 as L, gfx8 as G, timeline8 as T

ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--stills', default='')
ap.add_argument('--jobs', type=int, default=4)
A = ap.parse_args(); B = A.build
SCR = '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad'
FILMDIR = os.environ.get('FILM_DIR', SCR + '/v8film'); GWDIR = os.environ.get('GW_DIR', SCR + '/v6arch/film')
TL = T.build(); SH = TL['shots']; END = TL['end']; FPS = 30
W, H = 1920, 1080

def reel_src(reel):
    if reel == '83411':      # video 6's Navy reel: 720x480, SAR 10:11
        return os.path.join(GWDIR, reel + '.mp4'), 'scale=654:480:flags=lanczos,setsar=1', (654, 480)
    if reel == '86023':      # USS Ozbourn: 4:3 picture inside a 1920x1080 frame
        return os.path.join(FILMDIR, reel + '.mp4'), 'crop=1440:1080:240:0,scale=654:480:flags=lanczos,setsar=1', (654, 480)
    if reel == 'greyhounds': # 720x480 with a thin black border
        return os.path.join(FILMDIR, reel + '.mp4'), 'crop=704:480:8:0,scale=654:480:flags=lanczos,setsar=1', (654, 480)
    return os.path.join(FILMDIR, reel + '.mp4'), 'scale=654:480:flags=lanczos,setsar=1', (654, 480)

def film_frames(sh, n):
    path, vf, (sw, shh) = reel_src(sh['reel']); sp = sh['speed']
    cmd = ['ffmpeg', '-loglevel', 'error', '-ss', f"{sh['tin']:.3f}", '-i', path, '-t', f'{n / FPS * sp + 0.5:.3f}',
           '-vf', f'fps={FPS / sp},{vf}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8); k = len(fr) // (sw * shh * 3)
    if k == 0: raise SystemExit(f"no frames from {sh['reel']} at {sh['tin']}")
    return fr[:k * sw * shh * 3].reshape(k, shh, sw, 3)

def levels(frames, color):
    """per-channel auto levels (removes the faded-print colour cast), gentle S-curve, a little saturation"""
    sample = frames[:: max(1, len(frames) // 6)].astype(np.float32)
    x = np.arange(256, dtype=np.float32)
    if not color:
        lum = sample.mean(axis=3); lo, hi = np.percentile(lum, 0.7), np.percentile(lum, 99.6); hi = max(hi, lo + 40)
        y = np.clip((x - lo) / (hi - lo), 0, 1); y = y + 0.2 * np.sin(np.pi * y) * (y - 0.5)
        return ('mono', np.clip(8 + y * 240, 0, 255).astype(np.uint8))
    luts = []
    means = sample.reshape(-1, 3).mean(axis=0); gray = means.mean()
    gains = np.clip(gray / np.maximum(means, 1), 0.65, 1.6)          # gray-world balance for faded colour prints
    for ch in range(3):
        v = sample[..., ch] * gains[ch]; lo, hi = np.percentile(v, 0.5), np.percentile(v, 99.5); hi = max(hi, lo + 40)
        y = np.clip((x * gains[ch] - lo) / (hi - lo), 0, 1); y = y + 0.16 * np.sin(np.pi * y) * (y - 0.5)
        luts.append(np.clip(6 + y * 243, 0, 255).astype(np.uint8))
    return ('color', luts)

def graded(f, lv):
    kind, lut = lv
    if kind == 'mono':
        g = lut[f.mean(axis=2).astype(np.uint8)]
        a = np.stack([g, g, g], axis=2).astype(np.float32) * np.array([1.02, 1.0, 0.96], np.float32)
        return np.clip(a, 0, 255).astype(np.uint8)
    a = np.stack([lut[0][f[..., 0]], lut[1][f[..., 1]], lut[2][f[..., 2]]], axis=2).astype(np.float32)
    m = a.mean(axis=2, keepdims=True); a = m + (a - m) * 0.95          # faded prints: keep colour gentle
    a = a * np.array([1.0, 1.0, 0.99], np.float32)                      # neutral (these prints are already warm)
    return np.clip(a, 0, 255).astype(np.uint8)

def frame_at(sh, frames, lv, i, n):
    f = graded(frames[min(i, len(frames) - 1)], lv); shh, sw = f.shape[:2]
    u = i / max(1, n - 1)
    z = L.lerp(sh['z'][0], sh['z'][1], L.ease(u))
    cw, chh = sw / z, sw / z * 9 / 16
    if chh > shh: chh = shh; cw = chh * 16 / 9
    cx = L.lerp(*sh['x'], L.ease(u)) * sw; cy = L.lerp(*sh['y'], L.ease(u)) * shh
    cx = min(max(cx, cw / 2), sw - cw / 2); cy = min(max(cy, chh / 2), shh - chh / 2)
    im = Image.fromarray(f).resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - chh / 2, cx + cw / 2, cy + chh / 2))
    return im.filter(ImageFilter.UnsharpMask(radius=2.0, percent=60, threshold=2))

def clip_frame(sh, frames, lv, i, n, t):
    im = frame_at(sh, frames, lv, i, n)
    for tf, dur, peak in sh['flash']: im = L.flash(im, t, tf, dur, peak)
    for lines, t0, x, y, size, cps in sh['type']: im = L.typewriter(im, x, y, lines, t, t0, cps=cps, size=size)
    if sh['kin']:
        l1, l2, tk, yk = sh['kin']; im = L.kinetic(im, t, tk, l1, l2, y=yk)
    if sh.get('sub'): im = G.subscribe(im, t, *sh['sub'])
    return im

def quote_frame(sh, frames, lv, i, n, t):
    im = frame_at(sh, frames, lv, i, n)
    u = L.ease_out((t - sh['t0']) / 0.6)
    im = Image.blend(im, Image.new('RGB', im.size), 0.62 * u)
    d = ImageDraw.Draw(im)
    fh = L.font(L.MONO, 30); ft = L.font(L.TYPE, 52); fc = L.font(L.MONO, 28)
    n_h = int(max(0, t - sh['t0'] - 0.3) * 26)
    d.text((170, 250), sh['header'][:n_h], font=fh, fill=(236, 196, 96))
    d.line([(170, 300), (170 + int(1580 * u), 300)], fill=(236, 196, 96), width=2)
    y = 350
    for txt, tl in sh['lines']:
        k = int(max(0.0, t - tl) * 30)
        if k > 0: d.text((170, y), ('"' if y == 350 else '') + txt[:k], font=ft, fill=(240, 236, 226))
        y += 84
    if t >= sh['t_credit']:
        k = int((t - sh['t_credit']) * 30); d.text((170, y + 40), sh['credit'][:k], font=fc, fill=(190, 184, 170))
    return im

def end_frame(sh, frames, lv, i, n, t):
    return G.end_card(t, sh['t0'], frame_at(sh, frames, lv, i, n).filter(ImageFilter.GaussianBlur(6)))

def finish(img, fi, t):
    img = L.finish(img, fi, 'none', grain=3.5)
    fade = min(1.0, t / 0.6, (END - t) / 1.2)
    if fade < 1: img = Image.blend(Image.new('RGB', img.size), img, max(0.0, fade))
    return img

DRAW = {'clip': clip_frame, 'quote': quote_frame, 'end': end_frame}
def prep(sh, n):
    s = dict(sh); s.setdefault('speed', 1.0); s.setdefault('z', (1.0, 1.04)); s.setdefault('x', (0.5, 0.5)); s.setdefault('y', (0.5, 0.5))
    s.setdefault('color', True)
    fr = film_frames(s, n); return s, fr, levels(fr, s['color'])

def shot_range(i):
    sh = SH[i]; return int(round(sh['t0'] * FPS)), int(round(sh['t1'] * FPS))

def render_shot(i):
    out = os.path.join(B, 'shots8', f's{i:03d}.mp4')
    if os.path.exists(out + '.ok'): return out
    f0, f1 = shot_range(i); n = f1 - f0
    sh, frames, lv = prep(SH[i], n)
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-g', '60', out], stdin=subprocess.PIPE)
    for j in range(n):
        t = (f0 + j) / FPS
        p.stdin.write(finish(DRAW[sh['kind']](sh, frames, lv, j, n, t), f0 + j, t).tobytes())
    p.stdin.close(); p.wait(); open(out + '.ok', 'w').write('ok')
    return out

def still(t):
    i = max(k for k, s in enumerate(SH) if s['t0'] <= t); f0, f1 = shot_range(i)
    sh, frames, lv = prep(SH[i], f1 - f0); fi = int(round(t * FPS))
    return finish(DRAW[sh['kind']](sh, frames, lv, fi - f0, f1 - f0, t), fi, t)

if __name__ == '__main__':
    if A.stills:
        os.makedirs(os.path.join(B, 'stills8'), exist_ok=True)
        for t in [float(x) for x in A.stills.split(',')]:
            still(t).save(os.path.join(B, 'stills8', f'f_{t:06.2f}.jpg'), quality=85)
        sys.exit()
    os.makedirs(os.path.join(B, 'shots8'), exist_ok=True)
    with Pool(A.jobs) as pool: outs = pool.map(render_shot, range(len(SH)), chunksize=1)
    with open(os.path.join(B, 'shots8', 'list.txt'), 'w') as f:
        for o in outs: f.write(f"file '{o}'\n")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'shots8', 'list.txt'),
                    '-c', 'copy', os.path.join(B, 'video8_picture.mp4')], check=True)
    json.dump(TL, open(os.path.join(B, 'timeline8.json'), 'w'), indent=1)
    print('video done', END)
