# how loud the sounds are next to the voice: python3 levels.py EDIT_DIR BUILD_DIR
import sys, os, wave, numpy as np
from collections import defaultdict
edit, b = sys.argv[1:3]; sys.path.insert(0, edit); os.chdir(edit)
import timeline11 as T
def wav(p):
    w = wave.open(os.path.join(b, p + '.wav')); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768; return x, w.getframerate()
v, sr = wav('voice_only'); f, _ = wav('fx_only'); r, _ = wav('real_only'); m, _ = wav('video11_mix'); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); pk = lambda x: 20 * np.log10(np.abs(x).max() + 1e-9)
loud = np.abs(v) > .02; print(f'voice rms while speaking {20*np.log10(np.sqrt((v[loud]**2).mean())):.1f} dB, peak {pk(v):.1f}; real {db(r[np.abs(r)>.004]):.1f} peak {pk(r):.1f}; mix peak {pk(m):.1f}')
d = defaultdict(list)
for t, name, g, kw in T.build()['fx']:
    L = kw.get('dur', 1.0) if name in ('sea', 'vent', 'projector') else {'wax': kw.get('dur', .5), 'scratch': .16, 'spray': .42, 'bell': 1.2, 'horn': 3.0, 'wave': 2.5}.get(name, .6); a = f[int(t * sr):int((t + L) * sr)]
    if len(a): d[name].append((db(a), pk(a)))
for k, q in sorted(d.items(), key=lambda q: -np.mean([p for p, _ in q[1]])): print(f'{k:10s} n={len(q):3d}  rms {np.mean([p for p, _ in q]):6.1f}  loudest peak {max(p for _, p in q):6.1f}')
for a, z, n in ((14.2, 27.5, 'A'), (601.9, 618.4, 'B'), (655.1, 665.7, 'C')):
    x = r[int(a * sr):int(z * sr)]; fr = x[:len(x) // 960 * 960].reshape(-1, 960); e = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9); print(n, 'quiet 5%', round(np.percentile(e, 5), 1), 'median', round(np.median(e), 1), 'loud 95%', round(np.percentile(e, 95), 1))
