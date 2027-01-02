# Sound for video 11: the six recordings, cut at the places where the admiral speaks, his real voice from the Navy film of 1972 (lightly
# cleaned, brought to the same loudness), and the sounds made in sfx11.py. No music.
# Usage: python3 audio11.py BUILD_DIR   (FILM_DIR: folder with 75243.mp4; DRAFT=1: other recordings stand in for the voice, only to test the levels)
import os, sys, json, subprocess
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); sys.path.insert(0, HERE)
import sfx11 as X, timeline11 as T
B = sys.argv[1]; FILM = os.environ['FILM_DIR']; TL = T.build(); SR = X.SR; END = TL['end']; n = int(END * SR) + SR; voice, real, fx = np.zeros(n), np.zeros(n), np.zeros(n)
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

# ---------- the admiral ----------
CLEAN = 'highpass=f=95,afftdn=nr=9:nf=-34:tn=1,equalizer=f=260:t=q:w=1.0:g=-2,equalizer=f=3000:t=q:w=1.1:g=2.5,lowpass=f=9500,acompressor=threshold=-24dB:ratio=2.2:attack=8:release=160:makeup=1'
for k, v in TL['clip'].items():
    ps = [(run(['-ss', f'{a - .5:.3f}', '-t', f'{b - a + 1.0:.3f}', '-i', os.path.join(FILM, '75243.mp4'), '-af', CLEAN]), a, b, at) for a, b, at in v['pieces']]; xs = [x[int(.5 * SR):int((.5 + b - a) * SR)] for x, a, b, _ in ps]; g = 10 ** ((-15.6 - lufs(np.concatenate(xs))) / 20)
    for x, (_, a, b, at) in zip(xs, ps): lay(real, soft(x, .03, .04) * g, at)
    print(f'clip {k}: {20 * np.log10(g):+.1f} dB')

# ---------- the ship: very quiet air under everything, then the sounds of the shot list ----------
t = np.arange(n) / SR; seg = 60 * SR
for i in range(0, n, seg):          # in minute blocks that fade into each other
    p = X.vent(min(seg + SR, n - i) / SR); m = min(len(p), n - i); fx[i:i + m] += .017 * p[:m]
fx *= np.clip(t / 1.5, 0, 1) * np.clip((END - t) / 1.5, 0, 1)
ONCE = {k: getattr(X, k) for k in ('clank', 'dogs', 'knock', 'drop', 'boom', 'screen_on', 'pipe', 'halyard', 'horn', 'wave', 'splash')}; WITH = {k: getattr(X, k) for k in ('wax', 'spray', 'scratch', 'bell', 'steps', 'projector', 'sea', 'vent')}; cache = {}
def snd(name, kw):
    if name in WITH: return WITH[name](**kw)         # each a little different
    if name not in cache: cache[name] = ONCE[name]()
    return cache[name]
for tt, name, gain, kw in TL['fx']: X.place(fx, snd(name, kw), tt, gain)

# ---------- one file: the effects step back a little while somebody speaks ----------
talk = np.abs(voice + real); w = int(.05 * SR); e = np.convolve(talk[:len(talk) // 240 * 240].reshape(-1, 240).max(1), np.ones(24) / 24, 'same'); e = np.interp(np.arange(n) / 240, np.arange(len(e)), e); duck = 1 - .22 * np.clip(e / .08, 0, 1); k = int(END * SR)
for name, x, af in (('video11_mix', voice + real + fx * duck, 'volume=2dB,alimiter=limit=0.75:attack=2:release=80:level=0'), ('voice_only', voice, 'volume=2dB'), ('real_only', real, 'volume=2dB'), ('fx_only', fx, 'volume=2dB')):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-c:a', 'pcm_s16le', os.path.join(B, name + '.wav')], input=x[:k].tobytes(), check=True)
print('audio', B, round(END, 2), 's, loudness', lufs(np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', os.path.join(B, 'video11_mix.wav'), '-f', 'f64le', '-'], capture_output=True).stdout, np.float64)))
