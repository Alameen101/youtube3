# Sound for video 10 (from video 9's audio9.py): the six voice parts at their timeline offsets plus synthesised effects (no music).
# Usage: python3 audio10.py BUILD_DIR  -> BUILD/video10_mix.wav (and the voice and the effects alone, for checking)
import os, sys, subprocess
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); sys.path.insert(0, HERE)
import sfx10 as X, timeline10 as T
B = sys.argv[1]; TL = T.build(); SR = X.SR; END = TL['end']; n = int(END * SR) + SR; voice = np.zeros(n); fx = np.zeros(n)
def part(s): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(VID, 'media', 'audio', f'0{s}.mp3'), '-af', 'loudnorm=I=-16:TP=-2:LRA=7', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
with ThreadPoolExecutor(4) as ex:
    for s, v in zip(range(1, 7), ex.map(part, range(1, 7))): a = int(TL['off'][s] * SR); voice[a:a + len(v)] += v[:n - a]
# low hum for the whole film, a little louder in the short breaths between parts
t = np.arange(n) / SR; g = np.full(n, 0.04)
for s_ in range(2, 7): c1 = TL['off'][s_]; c0 = c1 - T.GAP; g += 0.03 * np.clip(np.minimum((t - c0 + 0.3) / 0.3, (c1 + 0.3 - t) / 0.3), 0, 1)
g *= np.clip(t / 2.5, 0, 1) * np.clip((END - t) / 2.0, 0, 1); dr = np.zeros(n); seg = 60 * SR
for k in range(0, n, seg):                      # hum in overlapping minute blocks (fast FFT filters)
    piece = X.drone(min(seg + SR, n - k) / SR); m = min(len(piece), n - k); w = np.ones(m)
    if k > 0: r = min(SR, m); w[:r] = np.linspace(0, 1, SR)[:r]; dr[k:k + r] *= np.linspace(1, 0, SR)[:r]
    dr[k:k + m] += piece[:m] * w
fx += dr * g; cache = {}
BEDS = {'wind': X.wind, 'sea': X.sea, 'jet': X.jet, 'clippers': X.clippers}; ONCE = {'crack': X.gun, 'hit': X.hit, 'thud': X.thud, 'slide': X.slide, 'ding': X.ding, 'slash': X.slash}
def snd(name, kw):
    if name == 'click': return X.click()              # each click a little different
    if name in BEDS: return BEDS[name](kw['dur'])
    if name not in cache: cache[name] = ONCE[name]()
    return cache[name]
for tt, name, gain, kw in TL['fx']: X.place(fx, snd(name, kw), tt, gain)
k = int(END * SR)
for name, x, af in (('video10_mix', voice + fx, 'volume=2dB,alimiter=limit=0.75:attack=2:release=80:level=0'), ('voice_only', voice, 'volume=2dB'), ('fx_only', fx, 'volume=2dB')):
    out = os.path.join(B, name + '.wav'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-c:a', 'pcm_s16le', out], input=x[:k].tobytes(), check=True)
print('audio', B, round(END, 2))
