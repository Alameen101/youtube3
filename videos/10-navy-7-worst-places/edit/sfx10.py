# Sound design for video 10, synthesised here (the archive film is silent; no music, no outside recordings): typewriter clicks, stamp thud,
# soft hit, paper slide, pen stroke, a small chime, plus the places: polar wind, open sea, a jet leaving the deck, a ship's gun, hair clippers.
# Click, thud, hit, slide, slash, ding and the low hum come from video 9's sfx9.py.
import numpy as np
SR = 48000
rng = np.random.default_rng(10)

def env(n, a=0.002, d=0.3): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def fast_lowpass(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def highpass(x, fc): return x - fast_lowpass(x, fc)
def band(n, lo, hi):
    """noise between two pitches, soft edges, even loudness (rms 1)"""
    X = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR); X *= (1 / (1 + (f / hi) ** 4)) * (1 - 1 / (1 + (f / lo) ** 4)); x = np.fft.irfft(X, n); return x / (x.std() + 1e-9)
def slow(n, step, lo, hi):
    """a slowly wandering value between lo and hi, a new target every `step` seconds"""
    m = int(n / SR / step) + 3; p = rng.uniform(lo, hi, m); u = np.arange(n) / SR / step; i = u.astype(int); w = (1 - np.cos(np.pi * (u - i))) / 2; return p[i] * (1 - w) + p[i + 1] * w
def fades(n, a, b): t = np.arange(n) / SR; d = n / SR; return np.sin(np.pi / 2 * np.clip(t / a, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((d - t) / b, 0, 1)) ** 2
def peak(x): return x / (np.abs(x).max() + 1e-9)
def place(buf, snd, t, gain): s = int(t * SR); e = min(len(buf), s + len(snd)); buf[s:e] += snd[:e - s] * gain

def click(): n = int(SR * 0.03); return peak(highpass(rng.normal(0, 1, n), 1800) * env(n, 0.0005, 0.006)) * rng.uniform(0.5, 0.9)
def thud(): n = int(SR * 0.7); t = np.arange(n) / SR; return 0.9 * np.sin(2 * np.pi * (70 - 25 * t) * t) * env(n, 0.002, 0.16) + 0.35 * peak(highpass(rng.normal(0, 1, n), 900) * env(n, 0.0008, 0.02))
def hit(): n = int(SR * 1.2); t = np.arange(n) / SR; return 0.7 * np.sin(2 * np.pi * 44 * t) * env(n, 0.004, 0.4) + 0.25 * fast_lowpass(rng.normal(0, 1, n), 600) * env(n, 0.002, 0.25)
def slide(dur=0.45): n = int(SR * dur); t = np.arange(n) / SR; return peak(fast_lowpass(highpass(rng.normal(0, 1, n), 700), 4200) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5)
def slash(dur=0.24): n = int(SR * dur); t = np.arange(n) / SR; return peak(fast_lowpass(highpass(rng.normal(0, 1, n), 1100), 7000) * np.minimum(1, t / 0.012) * np.clip((dur - t) / 0.10, 0, 1) * (0.5 + 0.5 * t / dur))
def ding(dur=1.3): n = int(SR * dur); t = np.arange(n) / SR; x = np.sin(2 * np.pi * 1318.5 * t) * env(n, 0.002, 0.30); k = int(0.09 * SR); y = np.sin(2 * np.pi * 1760 * t) * env(n, 0.002, 0.38); x[k:] += 0.8 * y[:n - k]; return peak(x)
def drone(dur, base=55.0):
    n = int(SR * dur); t = np.arange(n) / SR; x = np.sin(2 * np.pi * base * t) + 0.5 * np.sin(2 * np.pi * base * 1.5 * t + 0.7) + 0.25 * np.sin(2 * np.pi * base * 2.003 * t); x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t) ** 2
    return 0.5 * x / 1.75 + 0.35 * peak(fast_lowpass(rng.normal(0, 1, n), 380)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t + 1))

def gun(dur=2.8):
    """a ship's gun heard from its own deck: a sharp crack, a deep boom and a long roll over the water"""
    n = int(SR * dur); t = np.arange(n) / SR; x = 0.55 * peak(band(n, 400, 5000) * env(n, 0.0006, 0.022)) + 0.75 * peak(band(n, 60, 900) * env(n, 0.002, 0.16)) + 0.9 * np.sin(2 * np.pi * (36 * t + 14 * 0.25 * (1 - np.exp(-t / 0.25)))) * env(n, 0.003, 0.33)
    return peak(x + 0.30 * peak(band(n, 40, 260) * np.minimum(1, t / 0.12) * np.exp(-t / 0.75))) * np.clip((dur - t) / 0.5, 0, 1)
def jet(dur=3.2):
    """a jet leaving the deck: swells up, goes past and falls away, darker as it leaves"""
    n = int(SR * dur); t = np.arange(n) / SR; p = 0.36 * dur; s = lambda up, down, c=0.0: np.where(t < p + c, np.exp(-((t - p - c) / up) ** 2), np.exp(-(t - p - c) / down)); x = 0.9 * band(n, 45, 240) * s(0.62, 0.95, .10) + 0.75 * band(n, 220, 1100) * s(0.48, 0.55, .04) + 0.38 * band(n, 1000, 5200) * s(0.34, 0.26)
    f = 760 - 260 / (1 + np.exp(-(t - p) / 0.10)); x += 0.10 * np.sin(2 * np.pi * np.cumsum(f) / SR) * s(0.35, 0.30); return peak(x * fades(n, 0.25, 0.6))
def wind(dur):
    """polar wind: a low bed with gusts, and a thin howl that wanders"""
    n = int(SR * dur); g = slow(n, 2.6, 0.35, 1.0); x = 0.75 * band(n, 60, 420) * (0.55 + 0.45 * g) + 0.42 * band(n, 350, 1300) * g ** 1.6 + 0.10 * band(n, 1500, 5200) * g ** 2.4
    f = slow(n, 1.9, 380, 620); ph = 2 * np.pi * np.cumsum(f) / SR; m = fast_lowpass(rng.normal(0, 1, n), 14); q = fast_lowpass(rng.normal(0, 1, n), 14); x += 0.22 * (np.sin(ph) * m / m.std() + np.cos(ph) * q / q.std()) * np.clip(g - 0.45, 0, 1); return x / (3.2 * x.std()) * fades(n, 1.6, 2.2)
def sea(dur):
    """open water along a hull: slow swells that rise and wash out"""
    n = int(SR * dur); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(slow(n, 4.0, 1 / 8.5, 1 / 5.5)) / SR; w = (0.5 + 0.5 * np.sin(ph - 1.2)) ** 2; late = (0.5 + 0.5 * np.sin(ph - 2.0)) ** 3
    x = 0.8 * band(n, 50, 300) * (0.55 + 0.45 * w) + 0.45 * band(n, 280, 1500) * (0.20 + 0.80 * w) + 0.16 * band(n, 1500, 6500) * (0.10 + 0.90 * late); return x / (3.2 * x.std()) * fades(n, 1.4, 2.0)
def clippers(dur):
    """barber's clippers: a 120-a-second buzz that gets lower and rougher when they go through hair"""
    n = int(SR * dur); load = slow(n, 0.55, 0.0, 1.0); f = 120 * (1 - 0.012 * load); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.zeros(n)
    for k in range(1, 34): x += np.sin(k * ph + rng.uniform(0, 6.28)) * k ** -0.85 / (1 + (k * 120 / 3000) ** 2) * (1.25 if k % 2 else 0.8)
    x = peak(x) * (0.80 + 0.20 * load) + 0.05 * band(n, 1800, 6000) * (0.35 + 0.65 * load); return peak(x) * fades(n, 0.12, 0.35)
