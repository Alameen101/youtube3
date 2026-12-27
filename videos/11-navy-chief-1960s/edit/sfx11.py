# Sound design for video 11, synthesised here (no music, no outside recordings): the sounds of a ship and of a hand at work. Ship's bell,
# bosun's pipe, wax pencil, paint spray, film projector, steel door, knocks, boots on a ladder, flag halyard, foghorn, open sea, the air in the
# ship's vents, a hammer going into the water, a card falling into a steel box. The small helpers come from video 10; none of its sounds do.
import numpy as np
SR = 48000
rng = np.random.default_rng(1960)

def T(dur): return np.arange(int(SR * dur)) / SR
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
def place(buf, snd, t, gain):
    s = int(t * SR)
    if s < 0: snd = snd[-s:]; s = 0
    e = min(len(buf), s + len(snd))
    if e > s: buf[s:e] += snd[:e - s] * gain
def room(x, dur=.5, wet=.25, lo=200, hi=3200):
    """a short echo from steel walls"""
    n = int(SR * dur); r = band(n, lo, hi) * np.exp(-np.arange(n) / SR / (dur / 4)); m = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(r, m), m); out = np.zeros(m); out[:len(x)] = x; return out + wet * peak(y) * np.abs(x).max()

# ---------- metal ----------
def strike(dur=2.6, f=622):
    """one stroke on the ship's bell"""
    t = T(dur); x = sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t / d) for r, a, d, p in ((.5, .30, 1.5, 0), (1.0, .85, 1.1, .4), (1.003, .35, 1.0, 1.3), (1.19, .45, .75, 2.1), (1.52, .30, .55, .9), (2.0, .42, .60, .2), (2.68, .22, .30, 1.7), (3.01, .17, .24, .5), (4.2, .10, .12, 2.6)))
    return peak(x * np.minimum(1, t / .0012) + .20 * band(len(t), 2500, 9000) * np.exp(-t / .010)) * np.clip((dur - t) / .3, 0, 1)
def bell(n=2):
    """strokes in pairs, as on watch: n strokes"""
    at, t = [], 0.0
    for i in range(n): at.append(t); t += .36 if i % 2 == 0 else .74
    out = np.zeros(int(SR * (at[-1] + 2.6)) + 10); [place(out, strike(), a, 1 if i % 2 else .92) for i, a in enumerate(at)]; return peak(out)
def clank():
    """a steel door closes and the handles turn"""
    t = T(1.1); x = sum(a * np.sin(2 * np.pi * f * t + p) * np.exp(-t / d) for f, a, d, p in ((92, .9, .16, 0), (187, .6, .20, 1), (311, .45, .17, 2), (523, .35, .13, .3), (871, .28, .10, 1.4), (1430, .20, .07, 2.2), (2290, .12, .05, .8))); return room(peak(x * np.minimum(1, t / .001) + .5 * band(len(t), 300, 4000) * np.exp(-t / .018)), .7, .30)
def dogs():
    """two handles are knocked over on the door"""
    out = np.zeros(int(SR * 1.4)); one = lambda f: peak(sum(a * np.sin(2 * np.pi * f * r * T(.4)) * np.exp(-T(.4) / d) for r, a, d in ((1, .8, .05), (1.7, .5, .04), (2.9, .3, .025))) + .4 * band(int(SR * .4), 800, 6000)[:len(T(.4))] * np.exp(-T(.4) / .008)); [place(out, one(f), a, g) for f, a, g in ((420, 0, .8), (365, .34, 1), (510, .66, .7))]; return room(out, .5, .22)
def knock():
    """three knocks on a steel door"""
    out = np.zeros(int(SR * 1.5)); t = T(.35); one = peak(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((138, .9, .050), (246, .55, .042), (402, .35, .030), (690, .18, .02))) + .30 * band(len(t), 500, 3500) * np.exp(-t / .007)); [place(out, one, a, g) for a, g in ((0, .9), (.30, 1), (.60, .95))]; return room(peak(out), .6, .26)
def steps(n=6, gap=.33):
    """boots coming down a steel ladder"""
    out = np.zeros(int(SR * (n * gap + .9))); t = T(.3)
    for i in range(n): f = 128 * (1 + .10 * ((i * 7) % 3 - 1)); one = np.sin(2 * np.pi * f * t) * np.exp(-t / .045) + .5 * np.sin(2 * np.pi * f * 3.1 * t) * np.exp(-t / .035) + .22 * np.sin(2 * np.pi * f * 7.3 * t) * np.exp(-t / .05) + .35 * band(len(t), 300, 2600) * np.exp(-t / .014); place(out, peak(one), i * gap + .015 * ((i * 5) % 3), .62 + .38 * i / n)
    return room(peak(out), .6, .30)
def drop():
    """a small card falls into a steel box"""
    out = np.zeros(int(SR * .8)); t = T(.12); place(out, peak(highpass(band(len(t), 900, 6000) * np.exp(-t / .020), 700)), 0, .35); u = T(.35); place(out, peak(np.sin(2 * np.pi * 212 * u) * np.exp(-u / .045) + .5 * np.sin(2 * np.pi * 538 * u) * np.exp(-u / .03)), .10, .8); place(out, peak(np.sin(2 * np.pi * 238 * u) * np.exp(-u / .03)), .19, .28); return room(peak(out), .35, .2)
def boom():
    """something heavy against a steel wall"""
    t = T(1.3); return room(peak(np.sin(2 * np.pi * (62 * t - 9 * t * t)) * np.exp(-t / .20) + .5 * np.sin(2 * np.pi * 148 * t) * np.exp(-t / .12) + .35 * band(len(t), 80, 900) * np.exp(-t / .05)), .9, .3, 90, 1400)

# ---------- the hand at work ----------
def wax(dur=.5):
    """a wax pencil on film: scratchy strokes, a little up and down"""
    n = int(SR * dur); t = np.arange(n) / SR; x = highpass(fast_lowpass(rng.normal(0, 1, n), 5200), 900); g = (.55 + .45 * np.abs(np.sin(2 * np.pi * 5.2 * t + .4))) * slow(n, .035, .35, 1); return peak(x * g * fades(n, .02, .05))
def spray(dur=.42):
    """a burst from a paint can"""
    n = int(SR * (dur + .12)); t = np.arange(n) / SR; x = band(n, 2600, 11000) * np.minimum(1, t / .018) * np.clip((dur + .10 - t) / .12, 0, 1) * slow(n, .02, .85, 1); return peak(x + .5 * band(n, 600, 2400) * np.exp(-t / .03))
def scratch(dur=.16):
    """one quick stroke"""
    n = int(SR * dur); t = np.arange(n) / SR; return peak(highpass(fast_lowpass(rng.normal(0, 1, n), 6000), 1100) * np.sin(np.pi * t / dur) ** .8)

# ---------- pictures ----------
def projector(dur):
    """a film projector: the claw clicks 24 times a second over a small motor"""
    n = int(SR * dur); t = np.arange(n) / SR; out = .16 * band(n, 90, 420) + .10 * np.sin(2 * np.pi * 118 * t) + .05 * np.sin(2 * np.pi * 236 * t); m = int(SR * .012); c = [peak(band(m, 1200, 6500) * np.exp(-np.arange(m) / SR / .0022)) for _ in range(6)]
    for i in range(int(dur * 24)): place(out, c[i % 6], i / 24 + .0007 * ((i * 7) % 5), .55 if i % 2 else .42)
    return peak(out) * fades(n, .25, .30)
def screen_on():
    """the lamp comes on: a switch and the first turns of the reel"""
    out = np.zeros(int(SR * .5)); t = T(.05); place(out, peak(band(len(t), 700, 5000) * np.exp(-t / .004)), 0, .9); place(out, peak(np.sin(2 * np.pi * 160 * t) * np.exp(-t / .012)), .012, .6); return out

# ---------- the ship and the sea ----------
def pipe():
    """the bosun's pipe: low, up, low again"""
    t = T(2.1); f = 2150 + 760 / (1 + np.exp(-(t - .55) / .035)) - 760 / (1 + np.exp(-(t - 1.45) / .05)); f = f * (1 + .006 * np.sin(2 * np.pi * 21 * t) * (t > .6) * (t < 1.4)); ph = 2 * np.pi * np.cumsum(f) / SR; return peak((np.sin(ph) + .13 * np.sin(2 * ph) + .05 * band(len(t), 1800, 4200)) * fades(len(t), .05, .30) * (.7 + .3 * (t > .55) * (t < 1.45)))
def halyard(dur=1.5):
    """flags run up on a wire: a squeaky block and cloth in the wind"""
    n = int(SR * dur); t = np.arange(n) / SR; x = np.zeros(n)
    for i in range(int(dur * 9)): m = int(SR * .10); place(x, band(m, 240, 1500) * np.sin(np.pi * np.arange(m) / m) ** 2, i / 9 + .02 * rng.random(), .20 + .16 * rng.random())
    for i in range(3): m = int(SR * .09); u = np.arange(m) / SR; place(x, np.sin(2 * np.pi * (1050 + 90 * i + 900 * u) * u) * np.sin(np.pi * u / .09) ** 2, .05 + .17 * i, .20)
    return peak(x) * fades(n, .03, .4)
def horn(dur=3.6):
    """a foghorn far away"""
    t = T(dur); x = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((98, 1, 0), (98.7, .6, 1), (196, .5, .3), (294, .26, 1.1), (392, .12, .2))); return peak(room(peak(np.tanh(1.5 * x / 2.4)) * fades(len(t), .35, 1.1), 1.6, .5, 60, 700))
def sea(dur):
    """open sea: long swells, the hiss of the foam on top"""
    n = int(SR * dur); a = slow(n, 3.1, .35, 1.0); b = slow(n, 1.7, 0, 1) ** 2; return peak(band(n, 50, 380) * a + .42 * band(n, 500, 3200) * a * b) * fades(n, min(1.2, dur / 3), min(1.2, dur / 3))
def wave():
    """one wave comes over the deck"""
    t = T(3.4); up = np.minimum(1, t / .9) ** 2; return peak((band(len(t), 60, 520) + .8 * band(len(t), 500, 5200) * np.clip((t - .4) / .6, 0, 1)) * up * np.exp(-np.clip(t - .95, 0, 9) / .75)) * np.clip((3.4 - t) / .6, 0, 1)
def splash():
    """a hammer goes into the water: the slap, then the bubble"""
    t = T(1.0); g = 330 + 520 * np.clip((t - .08) / .22, 0, 1); x = .8 * band(len(t), 350, 5200) * np.exp(-t / .055) + .7 * np.sin(2 * np.pi * np.cumsum(g) / SR) * np.exp(-np.clip(t - .08, 0, 9) / .06) * (t > .08) + .28 * band(len(t), 700, 3800) * np.exp(-t / .24); return peak(x)
def vent(dur, base=60.0):
    """the air in the ship: fans far away, a little throb of the engines"""
    n = int(SR * dur); t = np.arange(n) / SR; x = .55 * peak(band(n, 70, 330)) * slow(n, 4.3, .75, 1) + .30 * np.sin(2 * np.pi * base * t) * (.75 + .25 * np.sin(2 * np.pi * 1.9 * t)) + .10 * np.sin(2 * np.pi * base * 2 * t + .6); return x * fades(n, .5, .5)
