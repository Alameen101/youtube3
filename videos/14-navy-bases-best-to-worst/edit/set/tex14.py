# Textures for the 3D pictures of Video 14, all made from noise and lines: old table wood, weathered post wood, dial of the barometer, cardboard, cloth, snow.
# Usage: python3 tex14.py OUT_DIR
import sys, os, math, numpy as np, cv2
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); R = np.random.default_rng(14)
def noise(h, w, fy, fx, oct=4, seed=0, p=.5):
    """smooth noise; fy, fx: number of waves over the height and the width"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.0; t = 0
    for k in range(oct):
        gy, gx = max(2, int(fy * 2 ** k) + 2), max(2, int(fx * 2 ** k) + 2); g = r.random((gy, gx), np.float32); out += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); t += a; a *= p
    return out / t
def ramp(v, stops):
    xs = [s[0] for s in stops]; c = np.array([s[1] for s in stops], np.float32); return np.stack([np.interp(v, xs, c[:, k]) for k in range(3)], -1).astype(np.float32)
def save(n, a): cv2.imwrite(os.path.join(OUT, n), np.clip(a[..., ::-1] if a.ndim == 3 else a, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
def wood(name, W, H, planks, stops, seed, rings=9, seam=5, wear=.5):
    """planks that run from left to right"""
    col = np.zeros((H, W, 3), np.float32); bump = np.zeros((H, W), np.float32); ys = np.linspace(0, H, planks + 1).astype(int)
    for i in range(planks):
        a, b = ys[i], ys[i + 1]; h = b - a; s = seed * 100 + i * 7; yy = np.linspace(0, 1, h, dtype=np.float32)[:, None] + R.random()
        bend = noise(h, W, 1.5, 2.2, 3, s) * 1.6 + noise(h, W, 4, 6, 2, s + 1) * .25
        for _ in range(R.integers(0, 3)):           # a knot pushes the rings aside
            kx, ky, kr = R.integers(0, W), R.random() * h, h * R.uniform(.10, .17); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(h, dtype=np.float32)); d = np.sqrt(((X - kx) / 2.6) ** 2 + (Y - ky) ** 2); bend += .9 * np.exp(-(d / kr) ** 2)
        ring = .5 + .5 * np.sin(2 * np.pi * rings * (yy * .55 + bend)); ring = ring ** 1.6
        fib = noise(h, W, h / 3.2, 9, 2, s + 2); fine = noise(h, W, h / 1.6, 40, 1, s + 3); pore = np.clip((noise(h, W, h / 2.0, 55, 1, s + 4) - .70) * 4, 0, 1)
        v = .25 + .28 * ring + .28 * fib + .14 * fine + .10 * (R.random() - .5); c = ramp(np.clip(v, 0, 1), stops) * (1 - .5 * pore[..., None]) * (1 + .12 * (R.random() - .5)); q = .35 * ring + .4 * fib + .25 * fine - .7 * pore
        e = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None] / seam; e = np.clip(e, 0, 1); col[a:b] = c * (.25 + .75 * e[..., None] ** .6); bump[a:b] = q * .5 + .5 * e ** .5
    w = noise(H, W, 5, 8, 4, seed + 900); col *= (1 - wear * .35 * np.clip(w * 2 - .8, 0, 1))[..., None]
    for _ in range(26):                             # scratches
        x, y, l, an = R.integers(0, W), R.integers(0, H), R.integers(60, 700), R.normal(0, .5); p2 = (int(x + l * math.cos(an)), int(y + l * math.sin(an))); m = np.zeros((H, W), np.uint8); cv2.line(m, (int(x), int(y)), p2, 255, 1, cv2.LINE_AA); q = m.astype(np.float32) / 255; col += q[..., None] * 16; bump -= q * .25
    save(name + '.jpg', col); save(name + '_b.jpg', (bump - bump.min()) / (np.ptp(bump)) * 255)
if __name__ == '__main__':
    wood('table', 6144, 3584, 5, [(0, (52, 27, 14)), (.35, (96, 54, 28)), (.62, (136, 82, 44)), (.85, (168, 108, 62)), (1, (188, 128, 78))], 3, rings=7)
    wood('post', 2048, 512, 1, [(0, (70, 62, 54)), (.4, (122, 112, 100)), (.75, (160, 150, 136)), (1, (184, 176, 164))], 8, rings=6, wear=.9)
    wood('shelf', 3072, 1400, 3, [(0, (78, 50, 30)), (.4, (140, 100, 66)), (.8, (182, 142, 100)), (1, (204, 166, 124))], 21, rings=5)
    n = noise(1024, 1024, 200, 200, 2, 5); f = noise(1024, 1024, 12, 300, 2, 6); g = .55 * n + .45 * f; save('board.jpg', ramp(g, [(0, (132, 104, 72)), (.5, (168, 136, 98)), (1, (196, 166, 126))])); save('board_b.jpg', g * 255)
    X, Y = np.meshgrid(np.arange(1024), np.arange(1024)); tw = ((X + Y) % 8 < 4).astype(np.float32) * .5 + ((X - Y) % 8 < 4) * .2 + noise(1024, 1024, 300, 300, 1, 9) * .5; save('cloth.jpg', ramp(np.clip(tw, 0, 1), [(0, (10, 13, 28)), (1, (34, 42, 72))])); save('cloth_b.jpg', tw / tw.max() * 255)
    print(sorted(os.listdir(OUT)))
