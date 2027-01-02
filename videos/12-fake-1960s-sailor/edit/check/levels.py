# how loud the sounds are next to the voice: python3 levels.py EDIT_DIR BUILD_DIR
import sys, os, wave, numpy as np
from collections import defaultdict
edit, b = sys.argv[1:3]; sys.path.insert(0, edit); os.chdir(edit)
import timeline12 as T
def wav(p):
    w = wave.open(os.path.join(b, p + '.wav')); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768; return x, w.getframerate()
v, sr = wav('voice_only'); f, _ = wav('fx_only'); m, _ = wav('video12_mix'); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); pk = lambda x: 20 * np.log10(np.abs(x).max() + 1e-9)
loud = np.abs(v) > .02; print(f'voice rms while speaking {20*np.log10(np.sqrt((v[loud]**2).mean())):.1f} dB, peak {pk(v):.1f}; mix peak {pk(m):.1f}')
d = defaultdict(list); LONG = ('sea', 'fire', 'broom', 'alarm', 'boat', 'wind', 'clock', 'pen', 'slide'); ONCE = dict(doorbell=1.2, pour=1.7, bells=1.5, bell1=1.2, register=1.2, telegraph=1.0, jet=2.2, hatch=.8)
for t, name, g, kw in T.build()['fx']:
    L = kw.get('dur', .5) if name in LONG else ONCE.get(name, .4); a = f[int(t * sr):int((t + L) * sr)]
    if len(a): d[name].append((db(a), pk(a)))
for k, q in sorted(d.items(), key=lambda q: -np.mean([p for p, _ in q[1]])): print(f'{k:10s} n={len(q):3d}  rms {np.mean([p for p, _ in q]):6.1f}  loudest peak {max(p for _, p in q):6.1f}')
# only the places: a second in which nothing else sounds
fx = sorted((t, t + (kw.get('dur', .5) if n in LONG else 3.2 if n in ('doorbell', 'bells', 'bell1', 'jet') else 2.0)) for t, n, g, kw in T.build()['fx']); q = {'counter': [], 'film': []}
for a in T.build()['shots']:
    t = a['t0'] + .2
    while t + .5 < a['t1'] - .2:
        if not any(x < t + .5 and y > t for x, y in fx): q['film' if a['kind'] == 'film' else 'counter'].append(db(f[int(t * sr):int((t + .5) * sr)]))
        t += .5
for k, x in q.items(): print('room tone,', k, len(x), 'pieces, median', round(float(np.median(x)), 1), 'dB')
