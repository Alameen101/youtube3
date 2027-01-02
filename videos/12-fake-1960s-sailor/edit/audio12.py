# Sound for video 12: the six recordings, opened up where the viewer gets time to think, and the sounds made in sfx12.py. No music.
# Usage: python3 audio12.py BUILD_DIR   (DRAFT=1: other recordings stand in for the voice, only to test the levels)
import os, sys, subprocess
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); sys.path.insert(0, HERE)
import sfx12 as X, timeline12 as T
B = sys.argv[1]; TL = T.build(); SR = X.SR; END = TL['end']; n = int(END * SR) + SR; voice, fx = np.zeros(n), np.zeros(n)
AUD_DIR = os.path.join(os.path.dirname(VID), '10-navy-7-worst-places', 'media', 'audio') if T.DRAFT else os.path.join(VID, 'media', 'audio')
def run(cmd): return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', *cmd, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def lufs(x):
    r = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], input=x.tobytes(), capture_output=True).stderr.decode(); return float(r[r.rindex('I:') + 2:].split()[0])
def soft(x, a=.008, b=.012): return x * X.fades(len(x), a, b)
def lay(buf, x, t): i = int(round(t * SR)); buf[i:i + len(x)] += x[:max(0, n - i)]

# ---------- the reading ----------
def part(s): return run(['-i', os.path.join(AUD_DIR, f'0{s}.mp3'), '-af', 'loudnorm=I=-16:TP=-2:LRA=7'])
with ThreadPoolExecutor(4) as ex: rec = dict(zip(range(1, 7), ex.map(part, range(1, 7))))
for s in range(1, 7):
    x = rec[s]
    if T.DRAFT: x = np.resize(x, int(T.REC[s] * SR))
    for a, b, at in TL['aud'][s]: lay(voice, soft(x[int(a * SR):int(b * SR)]), TL['off'][s] + at)

# ---------- two places: the diner under the counter pictures, soft air under the film ----------
t = np.arange(n) / SR; seg = 60 * SR; on = np.zeros(n)
for a in TL['shots']:
    if a['kind'] != 'film': on[int(a['t0'] * SR):int(a['t1'] * SR)] = 1
k = int(.10 * SR); c = np.cumsum(np.insert(np.pad(on, (k // 2, k - k // 2 - 1), 'edge'), 0, 0.0)); on = (c[k:] - c[:-k]) / k; on = on[:n]
for i in range(0, n, seg):          # in minute blocks that fade into each other
    m = min(seg + SR, n - i); g = X.fades(m, .5, .5) if i else X.fades(m, .01, .5); fx[i:i + m] += g * (.030 * X.diner(m / SR)[:m] * on[i:i + m] + .017 * X.ship(m / SR)[:m] * (1 - on[i:i + m]))
fx *= np.clip(t / .15, 0, 1) * np.clip((END - t) / 1.2, 0, 1)
ONCE = {k: getattr(X, k) for k in ('doorbell', 'cup', 'pour', 'lamp', 'coin', 'register', 'bell1', 'jet', 'telegraph', 'squawk', 'hatch')}; WITH = {k: getattr(X, k) for k in ('clock', 'pen', 'dot', 'paper', 'letters', 'slide', 'button', 'bells', 'broom', 'sea', 'fire', 'alarm', 'boat', 'wind')}; cache = {}
def snd(name, kw):
    if name in WITH: return WITH[name](**kw)         # each a little different
    if name not in cache: cache[name] = ONCE[name]()
    return cache[name]
for tt, name, gain, kw in TL['fx']: X.place(fx, snd(name, kw), tt, gain)

# ---------- one file: the effects step back a little while somebody speaks ----------
talk = np.abs(voice); e = np.convolve(talk[:len(talk) // 240 * 240].reshape(-1, 240).max(1), np.ones(24) / 24, 'same'); e = np.interp(np.arange(n) / 240, np.arange(len(e)), e); duck = 1 - .28 * np.clip(e / .08, 0, 1); k = int(END * SR)
for name, x, af in (('video12_mix', voice + fx * duck, 'volume=2dB,alimiter=limit=0.75:attack=2:release=80:level=0'), ('voice_only', voice, 'volume=2dB'), ('fx_only', fx, 'volume=2dB')):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-c:a', 'pcm_s16le', os.path.join(B, name + '.wav')], input=x[:k].tobytes(), check=True)
print('audio', B, round(END, 2), 's, loudness', lufs(np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', os.path.join(B, 'video12_mix.wav'), '-f', 'f64le', '-'], capture_output=True).stdout, np.float64)))
