# Sound design for video 14, synthesised here (no outside recordings): cards on a wooden table, stamps, handwriting, a mailbox in three seasons, and the
# weather and the life of ten places. The short old tunes are in tunes14.py. The small helpers are the ones of the earlier videos; none of their sounds is used again.
# Every sound is brought to its own loudness in get() (LUFS of its loudest 400 ms), so that all of them sit well under the voice.
import numpy as np
import loud as L
SR = 48000
rng = np.random.default_rng(1966)

def T(dur): return np.arange(int(SR * dur)) / SR
def lowpass(x, fc): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def highpass(x, fc): return x - lowpass(x, fc)
def band(n, lo, hi): X = np.fft.rfft(rng.normal(0, 1, n)); f = np.fft.rfftfreq(n, 1 / SR); X *= (1 / (1 + (f / hi) ** 4)) * (1 - 1 / (1 + (f / lo) ** 4)); x = np.fft.irfft(X, n); return x / (x.std() + 1e-9)
def slow(n, step, lo, hi): m = int(n / SR / step) + 3; p = rng.uniform(lo, hi, m); u = np.arange(n) / SR / step; i = u.astype(int); w = (1 - np.cos(np.pi * (u - i))) / 2; return p[i] * (1 - w) + p[i + 1] * w
def fades(n, a, b): t = np.arange(n) / SR; d = n / SR; return np.sin(np.pi / 2 * np.clip(t / a, 0, 1)) ** 2 * np.sin(np.pi / 2 * np.clip((d - t) / b, 0, 1)) ** 2
def peak(x): return x / (np.abs(x).max() + 1e-9)
def place(buf, snd, t, gain=1.0):
    s = int(t * SR)
    if s < 0: snd = snd[-s:]; s = 0
    e = min(len(buf), s + len(snd))
    if e > s: buf[s:e] += snd[:e - s] * gain
def room(x, dur=.5, wet=.25, lo=200, hi=3200): n = int(SR * dur); r = band(n, lo, hi) * np.exp(-np.arange(n) / SR / (dur / 4)); m = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(r, m), m); out = np.zeros(m); out[:len(x)] = x; return out + wet * peak(y) * np.abs(x).max()
def ring(dur, parts, a=.001, noise=0, nd=.006, lo=2000, hi=9000): t = T(dur); x = sum(g * np.sin(2 * np.pi * f * t + i * 1.7) * np.exp(-t / d) for i, (f, g, d) in enumerate(parts)); return peak(x * np.minimum(1, t / a) + noise * band(len(t), lo, hi) * np.exp(-t / nd)) * np.clip((dur - t) / min(.05, dur / 4), 0, 1)
def many(dur, hits): out = np.zeros(int(SR * dur)); [place(out, s, a, g) for a, s, g in hits]; return out
def body(x, tones_): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X * sum(g / (1 + ((f - p) / w) ** 2) for p, w, g in tones_), len(x))
def saw(f, k=18, p=1.0, top=9000):
    """a buzzing tone with a pitch that may move: k overtones, each weaker by its number to the power p"""
    ph = 2 * np.pi * np.cumsum(f) / SR; fm = float(np.max(f)); return sum(np.sin(j * ph + j * .7) / j ** p for j in range(1, k + 1) if j * fm < top)
def through(x, fc, w, N=2048):
    """a sound through something hollow whose pitch fc wanders, w = how wide it is"""
    H = N // 2; n = len(x); m = n // H + 2; xx = np.pad(x, (H, 2 * N)); at = np.arange(m) * H; F = xx[at[:, None] + np.arange(N)] * np.hanning(N + 1)[:N]; f = np.fft.rfftfreq(N, 1 / SR); i = np.clip(at, 0, n - 1); c = np.broadcast_to(fc, n)[i][:, None]; q = np.broadcast_to(w, n)[i][:, None]
    Y = np.fft.irfft(np.fft.rfft(F) / (1 + ((f - c) / q) ** 2), N); y = np.zeros(len(xx) + N); [np.add(y[a:a + N], r, out=y[a:a + N]) for a, r in zip(at, Y)]; return y[H:H + n]
def hump(n, at=.4, a=2.0, b=2.0): u = np.linspace(0, 1, n); return np.where(u < at, np.sin(np.pi / 2 * np.clip(u / at, 0, 1)) ** a, np.cos(np.pi / 2 * np.clip((u - at) / (1 - at), 0, 1)) ** b)
def drops(n, rate, lo, hi, env=1.0, sharp=3.0):
    """very many tiny clicks: rain, leaves, foam"""
    x = np.zeros(n); k = rng.random(n) < np.broadcast_to(rate * np.asarray(env), n) / SR; x[k] = rng.choice((-1, 1), k.sum()) * rng.random(k.sum()) ** sharp; X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); return np.fft.irfft(X * (1 / (1 + (f / hi) ** 4)) * (1 - 1 / (1 + (f / lo) ** 4)), n)

# ---------- two places ----------
def den(dur):
    """the room with the table: still air, the house works a little"""
    n = int(SR * dur); x = .5 * peak(band(n, 70, 420)) * slow(n, 4.1, .7, 1) + .12 * peak(band(n, 1200, 5000)) * slow(n, 3.1, .5, 1); a = rng.uniform(2, 6)
    while a < dur - 1: place(x, ring(.16, ((rng.uniform(210, 330), 1, .028), (rng.uniform(480, 760), .5, .014)), .002, .2, .004, 800, 3000), a, .10); a += rng.uniform(5, 13)
    return x
def far(dur):
    """under the film: open air"""
    n = int(SR * dur); return .5 * peak(band(n, 110, 700)) * slow(n, 2.3, .5, 1) + .10 * peak(band(n, 1500, 6000)) * slow(n, 1.7, .2, 1)

# ---------- cards on the table ----------
def card(): 
    k = rng.uniform(.9, 1.1); n = int(SR * .28); t = np.arange(n) / SR; x = band(n, 700 * k, 4300 * k) * np.exp(-t / .008) + .30 * band(n, 300, 1500) * np.exp(-t / .03); return many(.34, [(0, peak(band(int(SR * .035), 500, 2500) * np.linspace(0, 1, int(SR * .035)) ** 3), .16), (.034, peak(x), 1), (.034, ring(.2, ((128 * k, 1, .040), (243 * k, .7, .026), (402 * k, .35, .015)), .0015), .75), (.052, peak(x), .22)])
def slide():
    dur = rng.uniform(.30, .40); n = int(SR * dur); u = np.linspace(0, 1, n); return (band(n, 1000, 4600) * slow(n, .012, .35, 1) + .55 * body(band(n, 150, 1400), ((230, 60, 1), (410, 90, .6)))) * np.clip(u / .10, 0, 1) * (1 - u) ** 1.5
def thump(): return many(.55, [(0, card(), .8), (.028, card(), .7), (.060, card(), .9), (.064, ring(.42, ((86, 1, .085), (151, .8, .050), (262, .4, .030)), .002, .2, .01, 200, 900), 1.1)])
def swish(): n = int(SR * .50); u = np.linspace(0, 1, n); return through(band(n, 250, 5000), 480 + 1250 * np.sin(np.pi * u) ** 1.4, 330) * hump(n, .48, 2.2, 2.4)
def opening():
    """the letters of a card open and the film comes out: air that grows and lets go"""
    n = int(SR * 1.15); u = np.linspace(0, 1, n); return (through(band(n, 120, 7000), 240 + 2500 * u ** 1.8, 200 + 500 * u) * 1.2 + .30 * peak(band(n, 60, 260))) * hump(n, .74, 1.9, 1.6)
def flip(): n = int(SR * .30); u = np.linspace(0, 1, n); return many(.55, [(0, ring(.06, ((1480, 1, .006), (2600, .6, .004)), .0004, .9, .004, 1500, 6000), .30), (.02, peak(through(band(n, 300, 5000), 600 + 1200 * u, 420) * hump(n, .6, 1.5, 2)), .42), (.25, card(), 1)])
def seal():
    """a round sticker is pressed on with the thumb"""
    n = int(SR * .30); t = np.arange(n) / SR; return .95 * peak(band(n, 160, 1100) * np.exp(-t / .018)) + .32 * peak(band(n, 2400, 7800) * slow(n, .006, 0, 1) ** 3 * np.exp(-((t - .11) / .055) ** 2)) + .55 * ring(.3, ((141, 1, .035), (255, .5, .02)), .002)
def rubber():
    """a rubber stamp comes down on the card, and lets go again"""
    k = rng.uniform(.95, 1.05); return many(.42, [(0, ring(.30, ((104 * k, 1, .052), (196 * k, .85, .034), (358 * k, .55, .019), (640 * k, .30, .010)), .0012, .40, .007, 350, 2400), 1), (.13, peak(band(int(SR * .035), 1500, 5200) * np.hanning(int(SR * .035))), .12), (.15, ring(.10, ((820 * k, 1, .007), (1310 * k, .6, .005)), .0004, .3, .002), .10)])
def stamp():
    """a postage stamp: put on, and smoothed once"""
    n = int(SR * .46); t = np.arange(n) / SR; return .9 * peak(band(n, 220, 1700) * np.exp(-t / .013)) + .38 * peak(band(n, 1700, 6200) * slow(n, .014, .2, 1) * np.exp(-((t - .24) / .075) ** 2)) + .4 * ring(.46, ((150, 1, .03), (290, .5, .018)), .002)
def postmark():
    """the heavy hand stamp of a post office"""
    k = rng.uniform(.97, 1.03); return many(.5, [(0, ring(.40, ((79 * k, 1, .060), (163 * k, .9, .042), (297 * k, .5, .024), (1180 * k, .20, .030), (2290 * k, .13, .020)), .0008, .50, .006, 500, 3600), 1), (.016, ring(.12, ((1620 * k, 1, .012), (2980 * k, .6, .008)), .0003, .4, .002), .22)])
def pen(dur=2.0):
    """handwriting: short strokes, the pen is lifted, the table answers"""
    n = int(SR * dur); x = np.zeros(n); a = 0.0; w = 0
    while a < dur - .05:
        d = min(rng.uniform(.05, .15), dur - a); m = int(SR * d); q = np.arange(m) / SR; s = np.sin(np.pi * q / d) ** .7; x[int(a * SR):int(a * SR) + m] += ((band(m, 2100, 7200) * slow(m, .009, .3, 1) + .7 * body(band(m, 150, 1600), ((240, 50, 1), (520, 90, .6)))) * s * rng.uniform(.5, 1))[:n - int(a * SR)]
        place(x, ring(.03, ((rng.uniform(1900, 2700), 1, .003), (310, .9, .008)), .0003, .4, .002), a, 1.3 * rng.uniform(.3, 1)); w += 1; a += d + (rng.uniform(.10, .18) if w % 5 == 0 else rng.uniform(.01, .05))
    return x
def chalk(dur=.45): n = int(SR * dur); u = np.linspace(0, 1, n); return (band(n, 2300, 7600) * slow(n, .007, .1, 1) + .6 * band(n, 500, 1500) * slow(n, .010, .1, 1)) * np.clip(u / .08, 0, 1) * np.clip((1 - u) / .2, 0, 1) * (.6 + .4 * np.sin(np.pi * u))
def pencil(dur=.9): n = int(SR * dur); u = np.linspace(0, 1, n); return (band(n, 900, 4800) * slow(n, .012, .25, 1) + .6 * body(band(n, 150, 1400), ((280, 60, 1), (610, 110, .5)))) * np.sin(np.pi * np.clip(u * 1.02, 0, 1)) ** .6
def paper(): n = int(SR * .46); t = np.arange(n) / SR; return peak(through(band(n, 500, 7000), 900 + 2600 * t / .46, 900) * np.exp(-((t - .15) / .09) ** 2)) + .8 * peak(band(n, 300, 2400) * np.exp(-np.clip(t - .31, 0, 1) / .014) * (t > .31))
def tape():
    """a strip of paper tape is torn off: it sticks and lets go, faster and faster"""
    dur = .62; n = int(SR * dur); t = np.arange(n) / SR; ph = np.cumsum(70 + 190 * (t / dur) ** 2 + slow(n, .02, -18, 18)) / SR; return band(n, 1100, 7600) * np.exp(-(ph % 1) * 5) * np.clip(t / .03, 0, 1) * (.45 + .55 * t / dur) * np.clip((dur - t) / .012, 0, 1) + .3 * band(n, 300, 900) * np.exp(-(ph % 1) * 7) * np.clip((dur - t) / .02, 0, 1)
def flap(dur=2.5):
    """the card beats in the wind"""
    n = int(SR * dur); f = 13.5 + slow(n, .22, -5, 5); u = (np.cumsum(f) / SR) % 1; g = slow(n, .17, .25, 1); return (band(n, 420, 3000) * np.exp(-u * 8) + .8 * band(n, 110, 420) * np.exp(-u * 5)) * g * fades(n, .2, .25)
def flutter(): dur = .9; n = int(SR * dur); u = (np.cumsum(np.linspace(19, 9, n)) / SR) % 1; return (band(n, 500, 3600) * np.exp(-u * 7) + .6 * band(n, 130, 450) * np.exp(-u * 5)) * np.linspace(1, .15, n) * fades(n, .03, .1)
def gust(): dur = 1.7; n = int(SR * dur); h = hump(n, .38, 1.6, 1.5); u = (np.cumsum(9 + 11 * h) / SR) % 1; return peak(through(band(n, 120, 4200), 330 + 820 * h, 190) * h) + .30 * peak(band(n, 420, 2800) * np.exp(-u * 8) * h ** 2)

# ---------- wind and weather ----------
def wind(dur=8.0):
    """a storm that does not stop: the air howls around a corner"""
    n = int(SR * dur); g = slow(n, 1.0, .25, 1) ** 1.3; return (peak(through(band(n, 150, 2600), slow(n, .8, 310, 720), 38)) * g + .55 * peak(through(band(n, 300, 4000), slow(n, .6, 720, 1500), 60)) * g * slow(n, .45, .1, 1) + .55 * peak(band(n, 60, 480)) * g) * fades(n, .15, .9)
def lowwind(dur=4.0): n = int(SR * dur); g = slow(n, 1.3, .35, 1); return (peak(through(band(n, 90, 1500), slow(n, 1.0, 190, 430), 46)) * g + .7 * peak(band(n, 55, 330)) * g) * fades(n, .5, .9)
def winter(dur=3.4):
    """cold air between the houses, and a crow far away"""
    n = int(SR * dur); x = .8 * peak(through(band(n, 200, 2400), slow(n, .9, 420, 760), 42)) * slow(n, .8, .4, 1); m = int(SR * .24); q = np.arange(m) / SR; c = peak(body(saw(560 - 260 * q / .24 * .5 + slow(m, .008, -26, 26), 14, .55), ((1250, 260, 1), (2100, 350, .6))) * np.sin(np.pi * q / .24) ** .5)
    for a in (.62, 1.02, 1.44): place(x, room(c, 1.1, .5, 300, 2500), a, .30)
    return x * fades(n, .4, .7)
def moor(dur=6.0):
    """open land without one tree: wind in long grass, a raven"""
    n = int(SR * dur); g = slow(n, 1.1, .3, 1); x = .8 * peak(band(n, 90, 620)) * g + .22 * peak(band(n, 2600, 7500)) * g ** 2 * slow(n, .12, .5, 1); m = int(SR * .34); q = np.arange(m) / SR; c = peak(body(saw(212 + slow(m, .006, -24, 24) - 50 * q, 22, .35), ((900, 180, 1), (1600, 260, .7))) * np.sin(np.pi * q / .34) ** .6)
    for a in (1.3, 1.78): place(x, room(c, 1.0, .4, 200, 2200), a, .26)
    return x * fades(n, .6, .9)
def night(dur=7.0): n = int(SR * dur); return (.9 * peak(band(n, 55, 300)) * slow(n, 1.9, .5, 1) + .5 * peak(through(band(n, 150, 1400), slow(n, 1.4, 260, 480), 40)) * slow(n, 1.2, .2, 1) + .10 * peak(band(n, 2500, 7000)) * slow(n, 2.0, .2, 1)) * fades(n, .5, 1.0)
def rain(dur=8.0):
    """rain on a hood and on wet ground"""
    n = int(SR * dur); x = .55 * peak(band(n, 700, 6500)) * slow(n, 1.3, .7, 1) + 1.0 * peak(drops(n, 1500, 1400, 8000)) + .8 * peak(drops(n, 24, 500, 2600, 1, 1)); return x * fades(n, .25, 1.0)
def surf(dur=7.0):
    """long waves run up a beach"""
    n = int(SR * dur); t = np.arange(n) / SR; u = ((t + .9) / 4.6) % 1; w = np.where(u < .30, (u / .30) ** 2, np.exp(-(u - .30) * 4.2)); q = np.where(u < .36, 0, np.sin(np.pi * np.clip((u - .36) / .6, 0, 1)) ** 1.5); return (peak(band(n, 70, 900)) * (.15 + .85 * w) + .55 * peak(band(n, 900, 5200)) * w ** 1.6 + .30 * peak(band(n, 2600, 8000)) * q + .15 * peak(drops(n, 1800, 2500, 9000, q))) * fades(n, .5, .9)
def desert(dur=12.0): n = int(SR * dur); g = slow(n, 1.7, .25, 1); return (.8 * peak(through(band(n, 120, 2200), slow(n, 1.5, 240, 560), 70)) * g + .20 * peak(band(n, 3200, 8500)) * g ** 2 * slow(n, .2, .4, 1) + .3 * peak(band(n, 60, 260)) * g) * fades(n, .6, 1.2)
def leaves(dur=1.9): n = int(SR * dur); g = hump(n, .45, 1.2, 1.3) * slow(n, .16, .3, 1); return (peak(drops(n, 1300, 1800, 7800, g)) + .35 * peak(band(n, 1500, 6000)) * g + .30 * peak(band(n, 120, 700)) * g) * fades(n, .1, .3)
def hiss(): dur = 1.3; n = int(SR * dur); t = np.arange(n) / SR; return band(n, 2300, 9000) * np.clip(t / .05, 0, 1) * np.exp(-t / .38) + .5 * through(band(n, 500, 4000), 900 + 900 * t, 300) * np.exp(-t / .3)

# ---------- birds and other animals ----------
def note_(f0, f1, d, bend=0.0, p=1.3): n = int(SR * d); u = np.linspace(0, 1, n); f = f0 + (f1 - f0) * u + bend * np.sin(np.pi * u); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .12 * np.sin(2 * ph)) * np.sin(np.pi * u) ** p
def songbird(dur):
    """a small bird on a fence: three or four short whistles, a rest"""
    n = int(SR * dur); x = np.zeros(n + SR); a = rng.uniform(.1, .5)
    while a < dur - .3:
        for _ in range(rng.integers(3, 6)): f = rng.uniform(2300, 3700); d = rng.uniform(.07, .15); place(x, note_(f, f * rng.uniform(.8, 1.25), d, rng.uniform(-500, 500)), a, rng.uniform(.5, 1)); a += d + rng.uniform(.02, .07)
        a += rng.uniform(.5, 1.1)
    return x[:n]
def yard(dur=3.0): n = int(SR * dur); return (room(songbird(dur), .8, .18, 900, 5000)[:n] + .30 * room(songbird(dur), 1.1, .6, 900, 4000)[:n] + .20 * peak(band(n, 150, 1100)) * slow(n, .9, .4, 1)) * fades(n, .25, .5)
def crickets(n, f=4450, rate=2.1, seed=0.0): t = np.arange(n) / SR; u = ((t + seed) * rate) % 1; return np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * 27 * (t + seed)), 0, 1) ** 1.5 * np.clip(np.sin(np.pi * np.clip(u / .55, 0, 1)), 0, 1) ** .6
def evening(dur=3.3): n = int(SR * dur); return (crickets(n) + .5 * crickets(n, 4830, 1.7, .31) + .3 * crickets(n, 4160, 1.9, .66) + .5 * peak(band(n, 100, 600)) * slow(n, 1.2, .5, 1)) * fades(n, .4, .8)
def meadow(dur=5.0):
    """a summer day in the south: cicadas"""
    n = int(SR * dur); t = np.arange(n) / SR; x = 0
    for f, r, s in ((4700, 7.3, 0), (5600, 6.1, .4), (6500, 8.2, .8)): u = ((t + s) * r) % 1; x = x + peak(band(n, f - 500, f + 500)) * (.25 + .75 * np.exp(-u * 3.2)) * slow(n, .9, .4, 1)
    return (x + .5 * peak(band(n, 120, 700)) * slow(n, 1.1, .4, 1)) * fades(n, .4, .8)
def gull(): d = rng.uniform(.22, .36); n = int(SR * d); u = np.linspace(0, 1, n); f = rng.uniform(.9, 1.12) * (1050 + 720 * np.sin(np.pi * u ** .7) - 260 * u); return body(saw(f, 7, .9), ((1500, 420, 1), (2900, 600, .7))) * np.sin(np.pi * u) ** .6
def gulls(dur):
    n = int(SR * dur); x = np.zeros(n + SR); a = rng.uniform(.1, .6)
    while a < dur - .4:
        for _ in range(rng.integers(2, 6)): g = gull(); place(x, peak(g), a, rng.uniform(.4, 1)); a += len(g) / SR + rng.uniform(.02, .10)
        a += rng.uniform(.8, 1.9)
    return x[:n]
def water(n):
    """small water against something solid"""
    x = .25 * peak(band(n, 180, 1100)) * slow(n, .7, .2, 1); a = .1
    while a < n / SR - .3: d = rng.uniform(.06, .16); m = int(SR * d); q = np.arange(m) / SR; f0 = rng.uniform(260, 620); place(x, np.sin(2 * np.pi * (f0 * q + f0 * .9 * q * q / d)) * np.sin(np.pi * q / d) ** 2, a, rng.uniform(.1, .35)); a += rng.uniform(.10, .45)
    return x
def harbor(dur=6.0): n = int(SR * dur); t = np.arange(n) / SR; return (.55 * room(gulls(dur), 1.2, .30, 500, 3500)[:n] + .7 * peak(water(n)) + .20 * np.sin(2 * np.pi * 58 * t) * slow(n, 1.1, .5, 1)) * fades(n, .4, .9)
def bay(dur=6.0):
    """a warm bay: a small boat far out, insects on the shore"""
    n = int(SR * dur); u = (np.cumsum(11.5 + slow(n, .8, -.5, .5)) / SR) % 1; b = body(np.exp(-u * 7) * band(n, 90, 1400), ((190, 45, 1), (430, 90, .6), (800, 160, .3))); return (.55 * lowpass(peak(b), 1500) * slow(n, 2.1, .5, 1) + .7 * peak(water(n)) + .16 * crickets(n, 5100, 3.3) + .10 * crickets(n, 5700, 2.6, .4)) * fades(n, .4, .9)
def lake(dur=4.0):
    """a quiet lake: somebody throws a line out"""
    n = int(SR * dur); x = .7 * peak(water(n)); m = int(SR * .95); q = np.arange(m) / SR; u = (np.cumsum(np.linspace(74, 26, m)) / SR) % 1; place(x, peak(np.exp(-u * 9) * band(m, 1800, 6800)) * hump(m, .15, 1, 1.3), 1.15, .55); p = int(SR * .16); w = np.arange(p) / SR
    place(x, np.sin(2 * np.pi * (330 * w + 1500 * w * w)) * np.exp(-w / .045), 2.15, .9); place(x, peak(band(int(SR * .22), 500, 3200) * np.exp(-T(.22) / .05)), 2.17, .35); return x * fades(n, .3, .7)
def dog():
    """one dog, two houses away"""
    def bark(k): d = .17; n = int(SR * d); u = np.linspace(0, 1, n); f = k * (300 + 330 * np.sin(np.pi * u ** .55) ** 2); return peak(body(saw(f, 16, .5) + 1.1 * band(n, 300, 3000), ((720, 170, 1), (1350, 260, .8), (2500, 400, .35))) * np.clip(u / .08, 0, 1) * (1 - u) ** .9)
    return lowpass(room(many(1.1, [(0, bark(1), 1), (.30, bark(.94), .9), (.80, bark(1.05), .8)]), 1.0, .28, 250, 2600), 3600)
def gooney(dur=3.0):
    """a gooney bird: it claps with its bill, whinnies, and ends with a moo"""
    n = int(SR * dur); x = .22 * peak(band(n, 150, 1400)) * slow(n, .8, .4, 1); a = .12; k = 0
    def nasal(f, d, p=.6): m = int(SR * d); return peak(body(saw(np.broadcast_to(f, m) * (1 + .012 * np.sin(2 * np.pi * 23 * np.arange(m) / SR)), 20, .45), ((950, 190, 1), (1650, 260, .8), (2700, 420, .3))) * np.hanning(m) ** p)
    while a < dur - .35:
        if k % 3 == 0:
            for _ in range(rng.integers(8, 13)): place(x, ring(.035, ((rng.uniform(1050, 1250), 1, .005), (2150, .7, .003), (640, .5, .006)), .0003, .5, .002), a, rng.uniform(.6, 1)); a += rng.uniform(.040, .052)
        elif k % 3 == 1:
            for j in range(rng.integers(5, 8)): place(x, nasal(430 - 9 * j, .075), a, .55); a += .105
        else: m = int(SR * .55); place(x, nasal(np.linspace(300, 545, m), .55, .8), a, .6); a += .55
        k += 1; a += rng.uniform(.10, .28)
    return x * fades(n, .1, .4)
def flock(dur=3.3):
    """big birds sail past, close over the head"""
    n = int(SR * dur); x = .35 * peak(band(n, 120, 900)) * slow(n, .9, .4, 1); a = .05
    while a < dur - .4: m = int(SR * rng.uniform(.45, .75)); place(x, peak(through(band(m, 250, 4200), 520 + 700 * hump(m, .5), 260) * hump(m, rng.uniform(.4, .6), 2, 2)), a, rng.uniform(.4, .9)); a += rng.uniform(.26, .55)
    return (x + .28 * lowpass(room(gooney(dur), 1.0, .4, 300, 2500), 2400)[:n]) * fades(n, .2, .6)

# ---------- people ----------
_talk = {}
def voices(dur, m=12):
    """many people far away: the melody of talking, no words"""
    if m not in _talk:
        n = int(SR * 16); x = np.zeros(n)
        for j in range(m): f = rng.uniform(95, 235) * (1 + slow(n, .22, -.10, .12)); e = np.clip(slow(n, rng.uniform(.085, .13), -.45, 1), 0, 1) * np.clip(slow(n, rng.uniform(.8, 1.6), -.4, 1.2), 0, 1); s = saw(f, 16, .8, 4200) + .15 * band(n, 1200, 5000); x += rng.uniform(.4, 1) * e * (through(s, slow(n, .12, 330, 760), 90) + .55 * through(s, slow(n, .12, 1050, 2150), 170))
        _talk[m] = peak(x)
    b = _talk[m]; n = int(SR * dur); s = rng.integers(0, max(1, len(b) - n)); return b[s:s + n]
def picnic(dur=12.0):
    """the Fourth of July: people, plates, children far off, a fire that smokes"""
    n = int(SR * dur); x = .8 * room(voices(dur), .9, .35, 250, 3000)[:n] + .10 * peak(drops(n, 60, 800, 6000, slow(n, .8, .2, 1))) + .14 * peak(band(n, 150, 1200)) * slow(n, 1.2, .4, 1)
    for a in np.arange(.5, dur - .6, .83): f = rng.uniform(2300, 4100); place(x, ring(.14, ((f, 1, .018), (f * 1.71, .6, .011)), .0004, .2, .002), a + rng.uniform(0, .5), rng.uniform(.03, .12))
    for a in np.arange(1.0, dur - 1, 2.7): place(x, room(note_(rng.uniform(900, 1150), rng.uniform(1200, 1500), rng.uniform(.18, .32), 160, .7), 1.0, .6, 500, 3000), a + rng.uniform(0, 1.2), rng.uniform(.05, .11))
    return x * fades(n, .5, 1.0)
def clap(): return peak(band(int(SR * .05), 850, 3800) * np.exp(-T(.05) / .0055))
def applause(dur=1.6):
    n = int(SR * dur); x = np.zeros(n); C = [clap() for _ in range(9)]
    for _ in range(46):
        a = rng.uniform(0, .3); r = rng.uniform(.23, .33); g = rng.uniform(.15, 1)
        while a < dur - .05: place(x, C[rng.integers(9)], a, g * rng.uniform(.7, 1)); a += r * rng.uniform(.9, 1.1)
    return room(x, .5, .15, 500, 3500)[:n] * fades(n, .18, .7)
def crowd(dur=8.0): n = int(SR * dur); return (room(voices(dur), 1.1, .35, 250, 2600)[:n] + .22 * peak(band(n, 90, 800)) * slow(n, 1.0, .4, 1)) * fades(n, .5, 1.0)
def hangar(dur=12.0):
    """a hall of steel full of sailors: everything echoes"""
    n = int(SR * dur); x = .55 * voices(dur); t = np.arange(n) / SR
    for a in np.arange(.9, dur - 1.2, 2.3): f = rng.uniform(520, 900); place(x, ring(.5, ((f, 1, .12), (f * 1.58, .7, .09), (f * 2.44, .5, .06), (f * .42, .5, .10)), .0006, .3, .004), a + rng.uniform(0, 1), rng.uniform(.10, .26))
    return (room(x, 2.6, .8, 120, 2300)[:n] + .10 * np.sin(2 * np.pi * 60 * t) + .05 * np.sin(2 * np.pi * 120 * t)) * fades(n, .5, 1.1)
def lunch(dur=1.9): n = int(SR * dur); x = .5 * voices(dur); [place(x, ring(.2, ((f, 1, .035), (f * 1.53, .6, .02), (f * 2.3, .3, .012)), .0004, .25, .002), a, g) for a, f, g in ((.12, 2900, .4), (.44, 3560, .28), (.55, 3100, .22), (1.02, 2650, .36), (1.33, 3900, .2))]; return room(x, .7, .25, 300, 3200)[:n] * fades(n, .15, .5)
def step(): k = rng.uniform(.85, 1.15); n = int(SR * .26); t = np.arange(n) / SR; return peak(band(n, 180 * k, 1300 * k) * np.exp(-((t - .035) / .024) ** 2)) + .55 * peak(band(n, 1800, 6500) * slow(n, .008, .1, 1) * np.exp(-((t - .075) / .05) ** 2)) + .6 * ring(.26, ((74 * k, 1, .035),), .004)

# ---------- machines ----------
def ramp(dur=4.2):
    """beside a plane that is being loaded: an engine whistles far away, sacks fall"""
    n = int(SR * dur); t = np.arange(n) / SR; x = .30 * np.sin(2 * np.pi * np.cumsum(2240 + slow(n, .5, -12, 12)) / SR) * slow(n, .6, .5, 1) + .16 * np.sin(2 * np.pi * 3390 * t) + .8 * peak(band(n, 70, 620)) * slow(n, .9, .6, 1) + .25 * peak(band(n, 1500, 5500)) * slow(n, .5, .4, 1); s = lambda: peak(band(int(SR * .3), 90, 900) * np.exp(-T(.3) / .045))
    [place(x, s(), a, .8) for a in (.7, 1.9, 3.0) if a < dur - .4]; return x * fades(n, .3, .7)
def jetroll(dur=3.0): n = int(SR * dur); h = hump(n, .5, 1.2, 1.2); f = np.linspace(1.05, .93, n); w = lambda q: np.sin(2 * np.pi * np.cumsum(q * f) / SR); return (.34 * w(2650) + .18 * w(3970) + .12 * w(1325) + 1.2 * peak(band(n, 70, 1300)) + .25 * peak(band(n, 2500, 8000))) * (.25 + .75 * h) * fades(n, .3, .7)
def jet(dur=5.3):
    """a jet takes off over the fence"""
    n = int(SR * dur); u = np.linspace(0, 1, n); h = hump(n, .55, 2.2, 1.4); x = peak(band(n, 38, 240)) + .8 * peak(through(band(n, 120, 5000), 1500 - 1050 * u, 520)); return x * (1 + .5 * np.clip(slow(n, .018, -1.2, 1), 0, 1)) * (.10 + .90 * h) * fades(n, .5, 1.0)
def jetstart(dur=4.7): n = int(SR * dur); u = np.linspace(0, 1, n); f = 260 + 2050 * u ** .7; return (.42 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .22 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) + (.25 + .9 * u) * peak(band(n, 70, 1100)) + .22 * u * peak(band(n, 2000, 7000))) * (.35 + .65 * u) * fades(n, .3, .9)
def prop(dur=4.0):
    """a big patrol plane with four engines: they never run exactly the same"""
    n = int(SR * dur); t = np.arange(n) / SR; x = 0
    for f in (57.0, 57.6, 58.5, 59.1): x = x + saw(np.full(n, f) * (1 + .004 * np.sin(2 * np.pi * .7 * t + f)), 24, .75, 2600)
    return (peak(lowpass(x, 950)) + .45 * peak(band(n, 90, 900)) * (.6 + .4 * np.sin(2 * np.pi * 57.9 * t))) * fades(n, .4, .8)
def car(dur=2.4): n = int(SR * dur); h = hump(n, .42, 1.3, 1.2); f = np.linspace(64, 52, n); return (peak(lowpass(saw(f, 20, .7, 1600) + .6 * saw(f / 2, 20, .7, 1600), 420)) + .5 * peak(band(n, 180, 1600)) * h) * (.2 + .8 * h) * fades(n, .2, .5)
def dozer(dur=6.0):
    """a bulldozer: slow diesel, steel tracks"""
    n = int(SR * dur); u = (np.cumsum(14.2 + slow(n, .7, -1.6, 1.6)) / SR) % 1; x = peak(body(np.exp(-u * 6) * band(n, 60, 1600), ((92, 26, 1), (210, 50, .7), (560, 120, .3)))); a = .1
    while a < dur - .2: f = rng.uniform(900, 1700); place(x, ring(.12, ((f, 1, .018), (f * 1.63, .7, .012), (f * .47, .6, .020)), .0004, .4, .003), a, rng.uniform(.10, .30)); a += rng.uniform(.11, .19)
    return (x + .25 * peak(drops(n, 260, 400, 3000, slow(n, .5, .1, 1)))) * fades(n, .3, .8)
def horn():
    """the horn on a foggy coast: two tones, the second one falls"""
    t = T(2.3); f = np.where(t < 1.35, 174.0, np.where(t < 1.50, 174 - 55 * (t - 1.35) / .15, 119.0)); x = saw(f, 12, .8, 1800) * np.clip(t / .07, 0, 1) * np.clip((2.3 - t) / .22, 0, 1); return lowpass(room(x, 3.0, .5, 90, 800), 900)
def shiphorn(): t = T(2.2); x = saw(np.full(len(t), 92.5), 10, .75, 1500) + .8 * saw(np.full(len(t), 123.5), 9, .75, 1500) + .5 * band(len(t), 300, 1800); return lowpass(room(x * np.clip(t / .16, 0, 1) * np.clip((2.2 - t) / .35, 0, 1), 2.6, .5, 80, 900), 1000)
def rivet():
    """a rivet hammer: five quick blows"""
    k = rng.uniform(.95, 1.06); h = ring(.09, ((640 * k, 1, .016), (1130 * k, .8, .012), (2270 * k, .5, .008), (3600 * k, .3, .005)), .0003, .5, .002); return room(many(.34, [(i * .036, h, .7 + .3 * (i == 4)) for i in range(5)]), .5, .15, 300, 3000)
def punch():
    """something goes through thick paper"""
    k = rng.uniform(.9, 1.1); n = int(SR * .22); t = np.arange(n) / SR; return peak(band(n, 250 * k, 3200) * np.exp(-t / .010)) + .7 * ring(.22, ((118 * k, 1, .032), (232 * k, .6, .018)), .001) + .28 * peak(band(n, 2000, 7000) * slow(n, .004, 0, 1) * np.exp(-((t - .045) / .03) ** 2))
def shutter():
    """a tourist's camera: the click, then the thumb winds the film on"""
    c = lambda f: ring(.03, ((f, 1, .004), (f * 1.9, .7, .003), (f * .33, .7, .006)), .0003, .6, .002, 1500, 7000); return many(.75, [(0, c(1900), 1), (.019, c(2500), .7), (.052, c(1500), .8)] + [(.34 + i * .021, c(3300 + 40 * i), .16) for i in range(13)])
def torch(): return many(.2, [(0, ring(.06, ((2250, 1, .004), (3600, .7, .003), (610, .8, .010)), .0003, .5, .002), .5), (.045, ring(.09, ((1750, 1, .005), (2900, .7, .004), (430, .9, .014)), .0003, .5, .002), 1)])
def bell():
    """a small ring of metal, touched once"""
    return ring(1.1, ((3340, 1, .24), (5610, .55, .15), (8180, .30, .08), (3352, .5, .22)), .0005, .15, .002)
def balloon(): n = int(SR * .5); t = np.arange(n) / SR; return room(peak(band(n, 120, 7500) * np.exp(-t / .011)) + .7 * ring(.5, ((138, 1, .03), (260, .6, .018)), .0005), .5, .10, 300, 2500)
def pop(k=0): f = 430 * 2 ** ((0, 2, 4, 7, 9)[k % 5] / 12 + k // 5 * .5); d = .11; t = T(d); return np.sin(2 * np.pi * (f * t + f * 2.2 * t * t / d * .5)) * np.exp(-t / .024) * np.minimum(1, t / .0015) + .18 * band(len(t), 900, 4000) * np.exp(-t / .004)
def bang():
    """an explosion on the range, and the hills answer"""
    n = int(SR * 2.8); t = np.arange(n) / SR; x = peak(band(n, 30, 260) * np.exp(-t / .30)) + .55 * peak(band(n, 200, 2600) * np.exp(-t / .07)) + .8 * np.sin(2 * np.pi * (34 * t + 22 * .09 * (1 - np.exp(-t / .09)))) * np.exp(-t / .38); y = x.copy(); [place(y, lowpass(x, c), a, g) for a, g, c in ((.42, .30, 500), (.81, .20, 380), (1.30, .11, 280))]; return y * np.minimum(1, t / .004) * np.clip((2.8 - t) / .8, 0, 1)
def rumble(dur=5.0):
    """deep under a volcano"""
    n = int(SR * dur); return (peak(band(n, 32, 120)) * slow(n, .5, .35, 1) + .25 * peak(drops(n, 30, 250, 1500, slow(n, .7, 0, 1), 1.5)) + .5 * peak(band(n, 90, 300)) * slow(n, .35, .1, 1)) * fades(n, .9, 1.2)
def crack():
    """a mountain is cut: rock breaks, stones roll"""
    n = int(SR * 1.5); t = np.arange(n) / SR; return peak(band(n, 250, 5000) * np.exp(-t / .020)) + .9 * peak(band(n, 40, 260) * np.exp(-t / .16)) + .55 * peak(drops(n, 420, 250, 2600, np.exp(-((t - .35) / .30) ** 2), 1.5))
def splash():
    """half a mountain goes into the sea"""
    n = int(SR * 2.1); t = np.arange(n) / SR; return peak(band(n, 45, 420) * np.exp(-((t - .12) / .12) ** 2)) + .75 * peak(band(n, 500, 5200) * np.clip(t / .09, 0, 1) * np.exp(-t / .42)) + .35 * peak(drops(n, 900, 900, 6000, np.exp(-((t - .9) / .45) ** 2), 2))
def drain(dur=2.4):
    """a lake runs out like a bath"""
    n = int(SR * dur); x = .25 * peak(band(n, 200, 1800)) * slow(n, .1, .2, 1) * np.linspace(1, .3, n); a = .02
    while a < dur - .12: v = a / dur; d = rng.uniform(.035, .075); m = int(SR * d); q = np.arange(m) / SR; f = rng.uniform(180, 330) * (1 + 1.2 * v); place(x, np.sin(2 * np.pi * (f * q + f * 1.3 * q * q / d)) * np.sin(np.pi * q / d) ** 1.4, a, rng.uniform(.5, 1)); a += rng.uniform(.035, .075) * (1.15 - .45 * v)
    m = int(SR * .45); place(x, peak(through(band(m, 250, 5000), np.linspace(500, 1500, m), 160) * np.hanning(m)), dur - .45, .8); return x * fades(n, .05, .08)
def puffs(dur=2.2):
    """fog fills one day after the other"""
    n = int(SR * dur); x = np.zeros(n); a = .02
    while a < dur - .12: m = int(SR * .10); f = rng.uniform(300, 620); place(x, peak(through(band(m, 120, 2500), np.linspace(f * 1.4, f, m), 190) * np.hanning(m) ** .8), a, rng.uniform(.35, 1)); a += .075 - .030 * a / dur + rng.uniform(-.01, .01)
    return x

# ---------- small things ----------
def tin(k=1.0, d=.30): return ring(d, ((318 * k, 1, .050), (655 * k, .8, .040), (1135 * k, .6, .028), (1890 * k, .4, .018), (2960 * k, .2, .010)), .0006, .40, .003, 1200, 6000)
def squeak(f0, f1, d, r=34): n = int(SR * d); u = np.linspace(0, 1, n); return body(saw(np.linspace(f0, f1, n) * (1 + .03 * np.sin(2 * np.pi * r * np.arange(n) / SR)), 6, 1.1), ((1300, 500, 1), (2600, 700, .7))) * np.sin(np.pi * u) ** .5
def door(): return room(many(.9, [(0, peak(squeak(820, 1260, .24)), .42), (.25, tin(.92), 1), (.34, tin(1.06), .30)]), .3, .10, 400, 3000)
def flag(): return room(many(.6, [(0, peak(squeak(1450, 1900, .11, 51)), .30), (.12, tin(1.9, .2), 1), (.17, tin(2.1, .15), .35)]), .3, .10, 400, 3500)
def brush(dur=1.0): n = int(SR * dur); u = (np.arange(n) / SR / dur * 2) % 1; e = np.sin(np.pi * np.clip(u / .86, 0, 1)) ** .8; return band(n, 1500, 6800) * e * (1 - .4 * u) + .8 * body(band(n, 250, 2400), ((430, 60, 1), (980, 120, .6))) * e
def knock():
    """a post is driven into the lawn"""
    return ring(.34, ((118, 1, .055), (236, .9, .036), (415, .6, .020), (760, .3, .010)), .0008, .35, .004, 500, 3200)
def hoist(dur=1.05):
    """a flag goes up: the small wheel at the top of the pole turns, the rope slaps"""
    n = int(SR * dur); x = .25 * peak(band(n, 300, 1800)) * slow(n, .1, .3, 1); [place(x, peak(squeak(1720, 2050, .075, 60)), a, .5) for a in np.arange(.04, dur - .1, .215)]; [place(x, ring(.25, ((1390, 1, .05), (2210, .6, .035), (3470, .4, .02)), .0005, .2, .002), a, g) for a, g in ((.30, .5), (.52, .25), (.86, .6))]; return x * fades(n, .03, .12)
def cloth(dur=4.0):
    """two big flags in a good wind"""
    n = int(SR * dur); x = .5 * peak(band(n, 90, 700)) * slow(n, .6, .4, 1)
    for s in (0, 1):
        a = rng.uniform(.05, .3)
        while a < dur - .2: m = int(SR * rng.uniform(.10, .19)); q = np.arange(m) / SR; place(x, peak(band(m, 110, 1000) * np.exp(-q / .035)) * np.minimum(1, q / .006), a, rng.uniform(.25, .9)); a += rng.uniform(.16, .36)
    return x * fades(n, .3, .6)
def lid():
    """the lid of a shoebox: it sticks a little, then the box breathes"""
    n = int(SR * .36); t = np.arange(n) / SR; return many(.62, [(0, peak(body(band(n, 180, 3600) * slow(n, .010, .1, 1) * np.sin(np.pi * t / .36) ** .8, ((420, 130, 1), (1100, 300, .5), (2600, 700, .3)))), .6), (.33, ring(.26, ((121, 1, .045), (207, .8, .030), (388, .4, .016)), .003, .3, .010, 200, 1500), 1)])
def leaf(k=1.0): n = int(SR * .55); t = np.arange(n) / SR; return peak(through(band(n, 500, 8000), (900 + 3000 * np.sin(np.pi * t / .55)) * k, 1100) * np.exp(-((t - .21) / .10) ** 2) * slow(n, .012, .4, 1)) + .7 * peak(band(n, 900, 5200) * np.exp(-((t - .41) / .016) ** 2))
def pages(dur=3.0, at=(.75, 1.02, 1.125, 1.23, 1.335, 1.44, 1.545, 1.65, 1.80)):
    """the cover and eight pages of our book turn, at the moments of the animation"""
    return many(dur, [(a, leaf(.8 if k == 0 else rng.uniform(.9, 1.2)), 1 if k in (0, len(at) - 1) else rng.uniform(.45, .7)) for k, a in enumerate(at)])
def needle():
    """the needle of the barometer falls and trembles"""
    t = T(.9); f = 196 * (1 + .30 * np.exp(-t / .05) + .03 * np.sin(2 * np.pi * 11 * t) * np.exp(-t / .3)); ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .55 * np.sin(2.76 * ph) * np.exp(-t / .10) + .3 * np.sin(5.4 * ph) * np.exp(-t / .04)) * np.exp(-t / .22) * np.minimum(1, t / .002) + .35 * np.pad(ring(.1, ((2700, 1, .008), (4300, .6, .005)), .0004), (0, len(t) - int(SR * .1)))
def glass(): return many(.6, [(0, ring(.5, ((1870, 1, .09), (3190, .7, .06), (5070, .4, .03), (1882, .4, .10)), .0006, .2, .002), .7), (.003, ring(.2, ((165, 1, .035), (320, .6, .02)), .002), .9)])
def sleigh():
    """a hand full of small bells"""
    q = []; [q.append((s + rng.uniform(0, .035), ring(.3, ((rng.uniform(3600, 6900), 1, .05), (rng.uniform(7000, 9500), .5, .025)), .0005, .1, .002), rng.uniform(.3, 1) * g)) for s, g in ((0, 1), (.19, .6), (.38, 1), (.57, .6), (.76, .8)) for _ in range(9)]; return many(1.2, q)
def clock(dur=1.0): a, b = (ring(.07, ((f, 1, .006), (f * 1.7, .6, .004), (f * .28, .9, .012)), .0003, .5, .002) for f in (2050, 1650)); return many(dur + .1, [(i * .5, (a, b)[i % 2], 1) for i in range(int(dur / .5) + 1)])
def low():
    """one deep stroke, nothing else"""
    t = T(2.6); return np.sin(2 * np.pi * (39 * t + 24 * .08 * (1 - np.exp(-t / .08)))) * np.exp(-t / .62) * np.minimum(1, t / .006) + .45 * np.sin(2 * np.pi * 78.6 * t + .5) * np.exp(-t / .35) + .25 * band(len(t), 50, 420) * np.exp(-t / .10)

# ---------- the right loudness ----------
NAMES = {'open': 'opening'}
AIR = -34.0          # LUFS of the places that play under everything; single sounds: HIT
HIT = -26.0
LEVEL = dict(wind=-29, lowwind=-31, yard=-34, leaves=-32, winter=-33, ramp=-33, surf=-31, jetroll=-29, jet=-26, cloth=-32, picnic=-33, meadow=-36, rumble=-27, car=-30, harbor=-33, hangar=-32, bay=-34, prop=-30, dozer=-30, lake=-31, desert=-34, jetstart=-29,
             lunch=-33, gooney=-29, flock=-31, crowd=-33, applause=-31, puffs=-30, moor=-33, night=-33, rain=-31, evening=-37, pen=-30, chalk=-29, pencil=-29, card=-29, slide=-32, swish=-32, open=-31, seal=-27, stamp=-28, postmark=-25, rubber=-24, flip=-28, paper=-29,
             tape=-26, flap=-29, flutter=-30, gust=-27, hoist=-30, pages=-30, step=-31, torch=-29, pop=-29, bell=-31, sleigh=-31, clock=-34, glass=-31, shutter=-29, brush=-31, hiss=-29, dog=-29, horn=-28, shiphorn=-28, low=-23, bang=-23, balloon=-24, crack=-25, splash=-25, needle=-28)
def get(name, **kw): x = globals()[NAMES.get(name, name)](**kw); x = x - x.mean(); x[:20] *= np.linspace(0, 1, 20); x = x * 10 ** ((LEVEL.get(name, HIT) - L.loud(x)) / 20); return x * min(1, .26 / np.abs(x).max())          # very short clicks: never higher than a quarter of full
