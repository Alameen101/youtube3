# Clean still from archive film for a thumbnail: neighbouring frames are laid exactly on top of each other and averaged. Grain and
# compression blotches go away and nothing is invented. Faded film is stretched from --black to --white (per colour, or measured).
# Usage: python3 film_still.py FILM.mp4 SECONDS OUT.png --box 600,140,1130,700 [-n 16] [--span 1.7] [--gray] [--black r,g,b] [--white r,g,b] [--small]
# --small: for the 720x480 reels at 60 pictures a second (every film picture is in there two or three times; the copies are left out first)
# --box is the part that has to lie still (the head), in pixels of the 1440x1080 film picture. The PNG leaves room above white: it
# holds the stretched value divided by 1.25.
import argparse, subprocess, multiprocessing as mp
import numpy as np
from PIL import Image
W, H, ROOM = 1440, 1080, 1.25

def offset(a, b):
    """how far b has to move to lie on a, in parts of a pixel (phase correlation)"""
    w = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1])); A = np.fft.rfft2((a - a.mean()) * w); B = np.fft.rfft2((b - b.mean()) * w)
    r = A * np.conj(B); c = np.fft.irfft2(r / (np.abs(r) ** .7 + 1e-3), a.shape); h, k = c.shape; y, x = np.unravel_index(c.argmax(), c.shape)
    def part(m, p, n): return 0. if m - 2 * p + n == 0 else float(np.clip(.5 * (m - n) / (m - 2 * p + n), -.5, .5))
    dy = y + part(c[(y - 1) % h, x], c[y, x], c[(y + 1) % h, x]); dx = x + part(c[y, (x - 1) % k], c[y, x], c[y, (x + 1) % k])
    return (dy - h if dy > h / 2 else dy), (dx - k if dx > k / 2 else dx)
def move(im, dy, dx):
    im = im.astype(np.float32); return np.stack([np.asarray(Image.fromarray(im[..., i]).transform((W, H), Image.AFFINE, (1, 0, -dx, 0, 1, -dy), Image.BICUBIC)) for i in range(3)], 2)
def compare(i):
    x0, y0, x1, y1 = BOX; g = F[REF][y0:y1, x0:x1].mean(2); dy, dx = offset(g, F[i][y0:y1, x0:x1].mean(2)); return float(np.abs(g - move(F[i], dy, dx)[y0:y1, x0:x1].mean(2)).mean()), i, dy, dx

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('film'); ap.add_argument('t', type=float); ap.add_argument('out'); ap.add_argument('--box', required=True); ap.add_argument('-n', type=int, default=16)
    ap.add_argument('--span', type=float, default=1.7); ap.add_argument('--gray', action='store_true'); ap.add_argument('--black'); ap.add_argument('--white'); ap.add_argument('--small', action='store_true'); a = ap.parse_args(); BOX = [int(v) for v in a.box.split(',')]
    p, q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', a.film], capture_output=True, text=True).stdout.strip().split('/'); fps = int(p) / int(q)
    mid = round(a.t * fps); k = round(a.span * fps); first = max(0, mid - k); REF = mid - first
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, first - .25) / fps:.4f}', '-i', a.film, '-frames:v', str(REF + k + 1), '-vf', f'crop=686:468:17:6,scale={W}:{H}:flags=lanczos' if a.small else f'crop={W}:{H}:240:0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if a.small:      # one of each film picture: the one that differs clearly from the picture before it
        g = F[:, ::9, ::9].astype(np.float32).mean(3); d = np.abs(np.diff(g, axis=0)).mean((1, 2)); keep = [0] + [i + 1 for i in range(len(d)) if d[i] > .5 * np.percentile(d, 70)]; ref = F[REF]; F = F[sorted(set(keep) | {REF})]; REF = next(i for i in range(len(F)) if (F[i] == ref).all())
    with mp.get_context('fork').Pool(4) as pool: best = sorted(pool.map(compare, range(len(F))))[:a.n]         # frames after a cut never look alike, so they drop out
    m = sum(move(F[i], dy, dx) for _, i, dy, dx in best) / len(best); m = m.mean(2, keepdims=True) if a.gray else m
    lo = np.array([float(v) for v in a.black.split(',')]) if a.black else np.percentile(m, .6, axis=(0, 1)); hi = np.array([float(v) for v in a.white.split(',')]) if a.white else np.percentile(m, 99.7, axis=(0, 1))
    u = np.clip((m - lo) / (hi - lo) / ROOM, 0, 1) * 255; Image.fromarray((u[..., 0] if a.gray else u).round().astype(np.uint8)).save(a.out, optimize=True)
    print(a.out, '|', len(best), 'of', len(F), 'frames, biggest difference', round(best[-1][0], 2), '| black', lo.round(1), 'white', hi.round(1))
