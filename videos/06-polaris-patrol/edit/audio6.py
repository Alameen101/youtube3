# Sound for video 6 (built on video 5's audio5.py): the six voice parts at their timeline offsets plus synthesised effects
# (no music). Usage: python3 audio4.py BUILD_DIR  -> BUILD/video6_mix.wav
import os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sfx6 as X, timeline6 as T
B = sys.argv[1]; TL = T.build(); SR = X.SR; END = TL['end']
n = int(END * SR) + SR; voice = np.zeros(n); fx = np.zeros(n)
for s in range(1, 7):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(VID, 'media', 'audio', f'0{s}.mp3'),
                          '-af', 'loudnorm=I=-16:TP=-2:LRA=7', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).astype(np.float64)
    a = int(TL['off'][s] * SR); voice[a:a + len(v)] += v[:n - a]
# low hum for the whole film, a little louder over the cards between parts
t = np.arange(n) / SR
g = np.full(n, 0.045)
for s in range(2, 7):
    c0, c1 = T.CH[s], TL['off'][s]; g += 0.03 * np.clip(np.minimum((t - c0 + 0.4) / 0.4, (c1 + 0.4 - t) / 0.4), 0, 1)
g += 0.03 * np.clip(np.minimum((t - TL['title'] + 0.3) / 0.3, (TL['title'] + T.TITLE + 0.3 - t) / 0.3), 0, 1)
g *= np.clip(t / 2.5, 0, 1) * np.clip((END - t) / 2.0, 0, 1)
dr = np.zeros(n); seg = 60 * SR
for k in range(0, n, seg):                      # drone in overlapping minute blocks (fast FFT filters)
    piece = X.drone(min(seg + SR, n - k) / SR)
    m = min(len(piece), n - k); w = np.ones(m)
    if k > 0:
        r = min(SR, m); w[:r] = np.linspace(0, 1, SR)[:r]; dr[k:k + r] *= np.linspace(1, 0, SR)[:r]
    dr[k:k + m] += piece[:m] * w
fx += dr * g
cache = {}
def snd(name, kw):
    key = (name, tuple(sorted(kw.items())))
    if name in ('click',): return X.click()              # each click a little different
    if key not in cache:
        cache[key] = {'ping': lambda: X.ping(kw.get('freq', 1180)), 'crack': X.crack, 'hit': X.hit, 'thud': X.thud,
                      'slide': X.slide, 'ring': X.ring, 'marker': lambda: X.marker(kw.get('dur', 2.0))}[name]()
    return cache[key]
for tt, name, gain, kw in TL['fx']: X.place(fx, snd(name, kw), tt, gain)
mix = (voice + fx)[:int(END * SR)]
out = os.path.join(B, 'video6_mix.wav')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-',
                '-af', 'volume=2dB,alimiter=limit=0.75:attack=2:release=80:level=0', '-c:a', 'pcm_s16le', out], input=mix.tobytes(), check=True)
print('audio', out, round(END, 2))
