# Sound design for video 9 (from video 8's sfx8.py), synthesised here (no music, no outside sounds): typewriter clicks, stamp thud,
# soft hit, paper slide, highlighter, a boxing bell for each round, a small chime for a point, a pen stroke, and a low hum.
import numpy as np
SR = 48000
rng = np.random.default_rng(4)

def env(n, a=0.002, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def lowpass(x, fc):
    # one-pole low-pass, run twice
    a = np.exp(-2 * np.pi * fc / SR)
    for _ in range(2):
        y = np.empty_like(x); acc = 0.0
        for i in range(len(x)):
            acc = (1 - a) * x[i] + a * acc; y[i] = acc
        x = y
    return x

def fast_lowpass(x, fc):
    # FFT brick-ish low-pass with a soft edge (fast for long buffers)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))

def highpass(x, fc):
    return x - fast_lowpass(x, fc)

def ping(freq=1180, dur=2.6):
    n = int(SR * dur); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * freq * t) * env(n, 0.004, 0.55) + 0.35 * np.sin(2 * np.pi * freq * 2.01 * t) * env(n, 0.004, 0.25)
    out = tone.copy()
    for k, g in [(0.36, 0.38), (0.72, 0.16), (1.08, 0.07)]:   # echoes
        s = int(k * SR); out[s:] += g * tone[:n - s]
    return out * 0.5

def crack(dur=1.4):
    n = int(SR * dur); t = np.arange(n) / SR
    noise = rng.normal(0, 1, n)
    # crackle: sparse impulses smeared
    imp = (rng.random(n) > 0.9993).astype(float) * rng.normal(0, 1, n) * 6
    body = fast_lowpass(noise, 2500) * env(n, 0.001, 0.12) + fast_lowpass(imp, 4000) * np.exp(-t / 0.5)
    thump = np.sin(2 * np.pi * 52 * t) * env(n, 0.003, 0.35)
    return 0.6 * body / (np.abs(body).max() + 1e-9) + 0.8 * thump

def click():
    n = int(SR * 0.03)
    x = highpass(rng.normal(0, 1, n), 1800) * env(n, 0.0005, 0.006)
    return x / (np.abs(x).max() + 1e-9) * rng.uniform(0.5, 0.9)

def thud():
    n = int(SR * 0.7); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * (70 - 25 * t) * t) * env(n, 0.002, 0.16)
    slap = highpass(rng.normal(0, 1, n), 900) * env(n, 0.0008, 0.02)
    return 0.9 * low + 0.35 * slap / (np.abs(slap).max() + 1e-9)

def hit():
    n = int(SR * 1.2); t = np.arange(n) / SR
    return 0.7 * np.sin(2 * np.pi * 44 * t) * env(n, 0.004, 0.4) + 0.25 * fast_lowpass(rng.normal(0, 1, n), 600) * env(n, 0.002, 0.25)

def drone(dur, base=55.0):
    n = int(SR * dur); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * base * t) + 0.5 * np.sin(2 * np.pi * base * 1.5 * t + 0.7) + 0.25 * np.sin(2 * np.pi * base * 2.003 * t))
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t) ** 2
    wind = fast_lowpass(rng.normal(0, 1, n), 380); wind /= np.abs(wind).max() + 1e-9
    return 0.5 * x / 1.75 + 0.35 * wind * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t + 1))

def place(buf, snd, t, gain):
    s = int(t * SR); e = min(len(buf), s + len(snd))
    if s < len(buf): buf[s:e] += snd[:e - s] * gain

def slide(dur=0.45):
    """a print or sheet of paper sliding onto the desk"""
    n = int(SR * dur); t = np.arange(n) / SR
    x = fast_lowpass(highpass(rng.normal(0, 1, n), 700), 4200)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    x = x * e; return x / (np.abs(x).max() + 1e-9)

def marker(dur=2.0):
    """a highlighter drawn across paper: soft, slightly rough"""
    n = int(SR * dur); t = np.arange(n) / SR
    x = fast_lowpass(highpass(rng.normal(0, 1, n), 1500), 6000)
    strokes = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.6 * t))
    e = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.08).clip(0)
    x = x * strokes * e; return x / (np.abs(x).max() + 1e-9)

def ring(dur=1.6):
    """a 1950s desk telephone bell: two close tones struck about 20 times a second"""
    n = int(SR * dur); t = np.arange(n) / SR
    bell = np.sin(2 * np.pi * 1180 * t) + 0.8 * np.sin(2 * np.pi * 1420 * t) + 0.3 * np.sin(2 * np.pi * 2760 * t)
    strike = (np.sin(2 * np.pi * 20 * t) > 0).astype(float)
    strike = fast_lowpass(strike, 300)
    e = np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.12).clip(0)
    x = bell * (0.35 + 0.65 * strike) * e
    return x / (np.abs(x).max() + 1e-9) * 0.8


def bell(dur=2.4):
    """one stroke on a boxing ring bell: bright metal partials over a short clapper knock"""
    n = int(SR * dur); t = np.arange(n) / SR; x = np.zeros(n)
    for f, g, d in ((742, 1.0, 0.75), (749, 0.55, 0.7), (1521, 0.62, 0.45), (2243, 0.42, 0.30), (3360, 0.26, 0.18), (4710, 0.14, 0.10)): x += g * np.sin(2 * np.pi * f * t) * env(n, 0.0012, d)
    knock = highpass(rng.normal(0, 1, n), 1500) * env(n, 0.0005, 0.008)
    x = x / np.abs(x).max() + 0.25 * knock / (np.abs(knock).max() + 1e-9); return x / np.abs(x).max()

def ding(dur=1.3):
    """a small bright chime when a point is given"""
    n = int(SR * dur); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 1318.5 * t) * env(n, 0.002, 0.30); k = int(0.09 * SR); y = np.sin(2 * np.pi * 1760 * t) * env(n, 0.002, 0.38); x[k:] += 0.8 * y[:n - k]; return x / np.abs(x).max()

def slash(dur=0.24):
    """a thick pen crossing something out"""
    n = int(SR * dur); t = np.arange(n) / SR; x = fast_lowpass(highpass(rng.normal(0, 1, n), 1100), 7000) * np.minimum(1, t / 0.012) * np.clip((dur - t) / 0.10, 0, 1) * (0.5 + 0.5 * t / dur); return x / (np.abs(x).max() + 1e-9)
