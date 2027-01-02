# Sound for video 14: the six recordings, opened up where the viewer gets time to look, the sounds of sfx14.py and the short old tunes of tunes14.py.
# Usage: python3 audio14.py BUILD_DIR      (DRAFT=1: no recordings yet, only the sounds)
import os, sys, subprocess, zlib
import numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); sys.path.insert(0, HERE)
import sfx14 as X, tunes14 as U, timeline14 as T, loud as L
B = sys.argv[1]; TL = T.build(); SR = X.SR; END = TL['end']; n = int(END * SR) + SR; voice, fx, tunes = np.zeros(n), np.zeros(n), np.zeros(n)
AUD_DIR = os.path.join(VID, 'media', 'audio')
def run(cmd): return np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', *cmd, '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def soft(x, a=.008, b=.012): return x * X.fades(len(x), a, b)
def lay(buf, x, t): i = int(round(t * SR)); buf[i:i + len(x)] += x[:max(0, n - i)]

# ---------- the reading ----------
def part(s): return run(['-i', os.path.join(AUD_DIR, f'0{s}.mp3'), '-af', 'loudnorm=I=-16:TP=-2:LRA=7'])
if not T.DRAFT:
    with ThreadPoolExecutor(4) as ex: rec = dict(zip(range(1, 7), ex.map(part, range(1, 7))))
    for s in range(1, 7):
        for a, b, at in TL['aud'][s]: lay(voice, soft(rec[s][int(a * SR):int(b * SR)]), TL['off'][s] + at)

# ---------- two places: the room with the table under the cards and drawings, open air under the film ----------
t = np.arange(n) / SR; seg = 60 * SR; on = np.zeros(n)
for a in TL['shots']:
    if a['kind'] != 'film': on[int(a['t0'] * SR):int(a['t1'] * SR)] = 1
k = int(.10 * SR); c = np.cumsum(np.insert(np.pad(on, (k // 2, k - k // 2 - 1), 'edge'), 0, 0.0)); on = ((c[k:] - c[:-k]) / k)[:n]
den, far = X.den(61), X.far(61); den, far = den * 10 ** ((-49.5 - L.mean(den)) / 20), far * 10 ** ((-49.5 - L.mean(far)) / 20)
for i in range(0, n, seg):          # in minute blocks that fade into each other
    m = min(seg + SR, n - i); g = X.fades(m, .5, .5) if i else X.fades(m, .01, .5); r = np.roll(den, i // 7)[:m], np.roll(far, i // 5)[:m]; fx[i:i + m] += g * (r[0] * on[i:i + m] + r[1] * (1 - on[i:i + m]))

# ---------- every sound: made anew each time (the same number every time the program runs), the long ones in several programs at once ----------
SAME = {'thump', 'door', 'flag', 'horn', 'shiphorn', 'low', 'bang', 'crack', 'splash', 'dog', 'lid', 'needle'}
def one(job):
    i, name, kw = job; X.rng = U.rng = np.random.default_rng(1966 + zlib.crc32(name.encode()) % 9973 + (0 if name in SAME else i)); X._talk.clear() if len(X._talk) > 3 else None
    return (U if name == 'guitar' else X).get(name, **(kw or {}))
jobs = [(i, name, kw) for i, (_, name, _, kw) in enumerate(TL['fx'])]
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        made = list(ex.map(one, jobs, chunksize=6)); old = list(ex.map(U.get, [q[1] for q in TL['tunes']], [q[2] for q in TL['tunes']]))
    for (tt, name, gain, _), x in zip(TL['fx'], made): X.place(fx, x, tt, gain)
    for (tt, name, _, gain), x in zip(TL['tunes'], old): X.place(tunes, x, tt, gain)
    edge = np.clip(t / .15, 0, 1) * np.clip((END - t) / 1.2, 0, 1); fx *= edge; tunes *= edge
    # ---------- one file: sounds and tunes step back a little while somebody speaks ----------
    talk = np.abs(voice); e = np.convolve(talk[:len(talk) // 240 * 240].reshape(-1, 240).max(1), np.ones(24) / 24, 'same'); e = np.interp(np.arange(n) / 240, np.arange(len(e)), e); duck = 1 - .28 * np.clip(e / .08, 0, 1); k = int(END * SR); both = fx + tunes
    for name, x, af in (('video14_mix', voice + both * duck, 'volume=2dB,alimiter=limit=0.75:attack=2:release=80:level=0'), ('voice_only', voice, 'volume=2dB'), ('fx_only', fx, 'volume=2dB'), ('tunes_only', tunes, 'volume=2dB')):
        subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-c:a', 'pcm_s16le', os.path.join(B, name + '.wav')], input=x[:k].tobytes(), check=True)
    mix = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', os.path.join(B, 'video14_mix.wav'), '-f', 'f64le', '-'], capture_output=True).stdout, np.float64); print('audio', B, round(END, 2), 's, loudness', round(L.mean(mix), 1), 'highest', round(20 * np.log10(np.abs(mix).max() + 1e-9), 1))
