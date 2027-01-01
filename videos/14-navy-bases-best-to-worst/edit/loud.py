# loudness of short sounds: K-weighting of ITU-R BS.1770, mono, 48 kHz. loud(x) = loudest 400 ms in LUFS, mean(x) = the whole sound
import numpy as np
from scipy.signal import lfilter
B1, A1 = (1.53512485958697, -2.69169618940638, 1.19839281085285), (1.0, -1.69065929318241, 0.73248077421585); B2, A2 = (1.0, -2.0, 1.0), (1.0, -1.99004745483398, 0.99007225036621)
def k(x): return lfilter(B2, A2, lfilter(B1, A1, x))
def db(p): return -0.691 + 10 * np.log10(max(p, 1e-12))
def loud(x, win=.4, sr=48000): y = k(np.pad(x, (0, int(.1 * sr)))) ** 2; n = int(win * sr); c = np.cumsum(np.insert(np.pad(y, (n, 0)), 0, 0.0)); return db((c[n:] - c[:-n]).max() / n)
def mean(x): return db((k(x) ** 2).mean())
