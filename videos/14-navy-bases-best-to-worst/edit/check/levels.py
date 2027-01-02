# how loud the sounds and tunes are, next to the voice: python3 levels.py EDIT_DIR BUILD_DIR
import sys, os, wave, numpy as np
from collections import defaultdict
edit, b = sys.argv[1:3]; sys.path.insert(0, edit); os.chdir(edit)
import timeline14 as T, loud as L
def wav(p): w = wave.open(os.path.join(b, p + '.wav')); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
v, f, u = wav('voice_only'), wav('fx_only'), wav('tunes_only'); sr = 48000; TL = T.build(); talk = np.abs(v) > .02
print('voice', round(L.mean(v[talk]), 1) if talk.any() else '(none yet)', ' sounds, every second 10/25/50/75/90 %:', np.round(np.percentile([L.mean(f[i * sr:i * sr + sr]) for i in range(len(f) // sr)], [10, 25, 50, 75, 90]), 1))
d = defaultdict(list)
for t, n, g, kw in TL['fx']: a = f[int(t * sr):int((t + min(5, (kw or {}).get('dur', .6)) + .1) * sr)]; d[n].append(L.loud(a) if len(a) > sr * .3 else -99)
print('  '.join(f'{k} {np.mean(q):.0f}' for k, q in sorted(d.items(), key=lambda q: -np.mean(q[1]))))
print('tunes', [(f'{int(t // 60)}:{t % 60:04.1f}', n, round(L.loud(u[int(t * sr):int((t + q) * sr)]), 1)) for t, n, q, g in TL['tunes']])
z = f + u; e = [L.mean(z[i * sr // 2:(i + 2) * sr // 2]) for i in range(2 * len(f) // sr - 2)]; k = 0
while k < len(e):
    j = k
    while j < len(e) and e[j] > -30: j += 1
    if j - k >= 8: print(f'louder than -30 without a stop: {int(k / 120)}:{k / 2 % 60:04.1f} to {int(j / 120)}:{j / 2 % 60:04.1f}', round(max(e[k:j]), 1))
    k = max(j, k + 1)
