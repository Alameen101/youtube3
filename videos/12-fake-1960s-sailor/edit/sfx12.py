# Sound design for video 12, synthesised here (no music, no outside recordings): a diner at night (refrigerator, door bell, cups, a switch, a
# wall clock, pen and paper, coins, the cash register) and the places the film shows (sea, fire room, broom, general alarm, hatch, jet, river boat,
# wind at the Wall). The small helpers are the ones of the earlier videos; none of their sounds is used again.
import numpy as np
SR = 48000
rng = np.random.default_rng(1964)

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

def ring(dur, parts, a=.001, noise=0, nd=.006, lo=2000, hi=9000):
    """something that rings when it is touched: parts = (pitch, strength, seconds it lasts)"""
    t = T(dur); x = sum(g * np.sin(2 * np.pi * f * t + i * 1.7) * np.exp(-t / d) for i, (f, g, d) in enumerate(parts)); return peak(x * np.minimum(1, t / a) + noise * band(len(t), lo, hi) * np.exp(-t / nd)) * np.clip((dur - t) / min(.05, dur / 4), 0, 1)
def many(dur, hits):
    """several sounds in one: (seconds, sound, strength)"""
    out = np.zeros(int(SR * dur)); [place(out, s, a, g) for a, s, g in hits]; return peak(out)

# ---------- the diner ----------
def diner(dur):
    """a diner late at night: the refrigerator hums and shakes a little, air, far away a car"""
    n = int(SR * dur); t = np.arange(n) / SR; hum = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((59.8, 1, 0), (119.6, .55, 1), (179.4, .20, 2), (239.2, .16, .4), (358.8, .07, 1.2))) * slow(n, 2.7, .7, 1); far = band(n, 60, 260) * np.clip(slow(n, 6.5, -.6, 1), 0, 1); return .34 * peak(hum) + .30 * peak(band(n, 180, 1500)) * slow(n, 3.9, .7, 1) + .22 * peak(far)
def ship(dur):
    """under the film: soft air, lower than the diner"""
    n = int(SR * dur); return .5 * peak(band(n, 70, 420)) * slow(n, 4.7, .7, 1)
def doorbell():
    """the little bell on a spring above the door"""
    one = lambda f: ring(1.1, ((f, 1, .34), (f * 1.51, .55, .22), (f * 2.42, .35, .13), (f * 3.3, .16, .07)), .0006, .10); a = one(2090); b = one(2140); return room(many(2.0, [(0, a, .8), (.085, b, 1), (.19, a, .75), (.31, b, .55), (.47, a, .36), (.68, b, .20), (.95, a, .10)]), .5, .16, 600, 6000)
def cup():
    """a cup is set down on its saucer"""
    k = lambda f: ring(.22, ((f, 1, .030), (f * 1.37, .7, .022), (f * 1.92, .5, .016), (f * 2.71, .3, .010)), .0004, .25, .003); th = ring(.18, ((178, 1, .028), (312, .5, .018)), .001); return room(many(.55, [(0, k(1760), .75), (.004, th, .55), (.055, k(1910), .42), (.092, k(1690), .22)]), .3, .15, 500, 5000)
def pour():
    """coffee runs into a cup: bubbles, the tone goes up as it fills"""
    n = int(SR * 1.75); t = np.arange(n) / SR; u = t / 1.75; x = .30 * band(n, 500, 3800) * slow(n, .05, .55, 1)
    for i in range(120): f = 430 + 720 * (i / 120) + rng.uniform(-90, 160); m = int(SR * .045); q = np.arange(m) / SR; place(x, np.sin(2 * np.pi * (f + 900 * q) * q) * np.exp(-q / .012) * np.minimum(1, q / .002), i / 120 * 1.62 + rng.uniform(0, .02), rng.uniform(.10, .42))
    return peak(x * np.minimum(1, u / .06) * np.clip((1 - u) / .10, 0, 1))
def lamp():
    """the switch of a hanging lamp, and its glass"""
    c = lambda f: ring(.06, ((f, 1, .006), (f * 1.8, .6, .004)), .0003, .6, .0025, 1500, 8000); return room(many(.6, [(0, c(1450), 1), (.031, c(980), .7), (.036, ring(.4, ((3240, 1, .06), (4870, .4, .04)), .001), .07)]), .35, .14, 300, 4000)
def clock(dur):
    """the clock on the wall, two ticks a second"""
    k = lambda f: ring(.09, ((f, 1, .009), (f * 1.62, .55, .006), (f * .42, .6, .012)), .0004, .35, .002); a, b = k(2380), k(1930); return many(dur + .1, [(i * .5, (a, b)[i % 2], .55 + .45 * min(1, i / 5)) for i in range(int(dur / .5 + .02))])

# ---------- pen, paper, small things on the counter ----------
def pen(dur=.5):
    """a ball pen on paper on a hard counter: quick soft strokes, each begins with a small tap"""
    n = int(SR * (dur + .06)); t = np.arange(n) / SR; x = .55 * band(n, 2100, 7600) + .35 * band(n, 700, 1900); g = np.zeros(n); a = 0.0
    while a < dur: b = rng.uniform(.055, .125); i, j = int(a * SR), int(min(dur, a + b) * SR); u = np.linspace(0, 1, max(2, j - i)); g[i:i + len(u)] += rng.uniform(.5, 1) * np.sin(np.pi * u) ** .7; x[i:i + 90] += rng.uniform(1.0, 2.2) * np.exp(-np.arange(len(x[i:i + 90])) / 22); a += b + rng.uniform(.004, .040)
    return peak(x * g[:n])
def dot(): return ring(.07, ((640, 1, .008), (1730, .4, .005)), .0005, .45, .003, 1500, 7000)
def paper():
    """a sheet is laid down: a rustle, then flat"""
    n = int(SR * .46); t = np.arange(n) / SR; x = .7 * band(n, 1300, 9000) * np.exp(-((t - .10) / .055) ** 2) * slow(n, .009, .2, 1) + .8 * band(n, 240, 2300) * np.exp(-np.clip(t - .20, 0, 9) / .030) * (t > .195)
    for _ in range(9): place(x, highpass(band(200, 2500, 9000), 1800) * np.exp(-np.arange(200) / 30), rng.uniform(.02, .19), rng.uniform(.3, .9))
    return peak(x)
def letters():
    """envelopes in a hand"""
    n = int(SR * .5); t = np.arange(n) / SR; x = band(n, 1500, 8000) * slow(n, .014, 0, 1) ** 2 * np.sin(np.pi * t / .5) ** .5; return peak(x)
def slide(dur=.6):
    """something is pushed over the counter"""
    n = int(SR * dur); t = np.arange(n) / SR; u = t / dur; return peak((band(n, 160, 850) + .45 * band(n, 1200, 4200)) * np.sin(np.pi * u) ** .6 * slow(n, .03, .6, 1))
def coin():
    """a coin falls on the counter and comes to rest"""
    k = ring(.5, ((3650, 1, .075), (5480, .7, .050), (7920, .4, .030)), .0004, .3, .002); return many(.95, [(0, k, 1), (.13, k, .6), (.225, k, .42), (.29, k, .30), (.335, k, .22), (.37, k, .16), (.40, k, .11)])
def button(): k = 1 + rng.uniform(-.09, .09); return ring(.12, ((2850 * k, 1, .011), (4210 * k, .55, .008), (560, .7, .010)), .0004, .4, .0025)
def register():
    """the cash register: the lever, the bell, the drawer"""
    lev = ring(.25, ((210, 1, .030), (520, .6, .022), (1180, .4, .012)), .001, .5, .010, 500, 5000); b = ring(1.3, ((2480, 1, .42), (2492, .5, .40), (4030, .45, .22), (6250, .22, .10)), .0005, .15, .003); dr = band(int(SR * .26), 250, 2600) * np.sin(np.pi * np.linspace(0, 1, int(SR * .26))) ** .6; return room(many(1.9, [(0, lev, .8), (.10, lev, .5), (.19, b, .85), (.20, peak(dr), .35), (.44, lev, .75)]), .45, .15, 300, 5000)

# ---------- what the film shows ----------
def stroke(dur=3.0, f=466):
    """one stroke on an old ship's bell"""
    t = T(dur); x = sum(a * np.sin(2 * np.pi * f * r * t + p) * np.exp(-t / d) for r, a, d, p in ((.498, .34, 1.7, 0), (1.0, .80, 1.2, .8), (1.0045, .45, 1.1, 2.0), (1.21, .50, .80, 1.1), (1.49, .26, .60, .3), (2.0, .55, .62, 2.6), (2.52, .24, .34, .9), (3.03, .20, .24, 1.9), (4.08, .13, .13, .5), (5.4, .08, .08, 1.2))); return peak(x * np.minimum(1, t / .0010) + .26 * band(len(t), 2200, 8500) * np.exp(-t / .008)) * np.clip((dur - t) / .3, 0, 1)
def bells(n=2):
    """strokes in pairs, as on watch"""
    at, t = [], 0.0
    for i in range(n): at.append(t); t += .31 if i % 2 == 0 else .63
    out = np.zeros(int(SR * (at[-1] + 3.0)) + 10); [place(out, stroke(), a, 1 if i % 2 else .9) for i, a in enumerate(at)]; return peak(out)
def bell1(): return bells(1)
def broom(dur):
    """a broom on a steel deck"""
    n = int(SR * dur); x = np.zeros(n); a = 0.0
    while a < dur: b = min(rng.uniform(.42, .56), dur - a); m = int(SR * b); u = np.linspace(0, 1, max(m, 4)); place(x, band(len(u), 1300, 7200) * (np.sin(np.pi * u ** .7) ** 1.4) + .30 * band(len(u), 300, 1100) * np.sin(np.pi * u), a, rng.uniform(.75, 1)); a += b + rng.uniform(.16, .30)
    return peak(x) * fades(n, .02, min(.25, dur / 3))
def sea(dur):
    """close to the water, at speed: the bow wave comes and goes"""
    n = int(SR * dur); a = slow(n, 1.9, .30, 1.0) ** 1.3; return peak(.8 * band(n, 90, 620) * slow(n, 3.3, .5, 1) + .75 * band(n, 700, 5200) * a) * fades(n, min(.5, dur / 4), min(.6, dur / 4))
def jet():
    """a jet leaves the deck"""
    t = T(3.4); g = np.exp(-((t - 1.15) / .55) ** 2) * (t < 1.15) + np.exp(-np.clip(t - 1.15, 0, 9) / .75) * (t >= 1.15); return peak((band(len(t), 70, 900) + .55 * band(len(t), 900, 6500) * np.exp(-((t - 1.1) / .6) ** 2)) * g) * np.clip((3.4 - t) / .5, 0, 1)
def fire(dur):
    """the fire room: the burners roar, a blower sings, the pumps beat"""
    n = int(SR * dur); t = np.arange(n) / SR; f = 296 + 3 * np.sin(2 * np.pi * .21 * t); x = .9 * peak(band(n, 45, 420)) * slow(n, .35, .75, 1) + .34 * peak(band(n, 420, 2600)) * slow(n, .5, .7, 1) + .07 * np.sin(2 * np.pi * np.cumsum(f) / SR) + .16 * np.sin(2 * np.pi * 47 * t) * (.5 + .5 * np.sin(2 * np.pi * 3.1 * t)); return peak(x) * fades(n, min(.9, dur / 4), min(1.1, dur / 4))
def telegraph():
    """the engine telegraph: the handle runs over its teeth, two strokes of its gong"""
    c = ring(.05, ((1320, 1, .006), (2700, .5, .004)), .0003, .6, .003, 900, 6000); g = ring(1.1, ((1245, 1, .24), (1874, .45, .16), (3110, .28, .09), (622, .3, .3)), .0006, .16); return room(many(1.7, [*((i * .045, c, .45) for i in range(5)), (.25, g, .9), (.45, g, 1)]), .5, .22, 200, 3500)
def squawk():
    """somebody presses the key of the ship's speaker"""
    n = int(SR * .42); t = np.arange(n) / SR; x = np.tanh(3 * fast_lowpass(highpass(rng.normal(0, 1, n), 420), 2700)) * np.exp(-((t - .16) / .15) ** 4) * .5; place(x, ring(.08, ((900, 1, .010), (2100, .6, .006)), .0004, .7, .004, 600, 4000), .01, 1.0); place(x, ring(.08, ((760, 1, .010),), .0004, .7, .004, 600, 4000), .33, .7); return room(peak(x), .4, .3, 300, 2600)
def alarm(dur):
    """general quarters: the gong of the ship's alarm, over and over, in a steel passage"""
    g = ring(.5, ((587, 1, .16), (592, .5, .15), (1174, .5, .09), (1773, .34, .06), (2360, .18, .04)), .0012, .10, .006); n = int(dur / .235); x = np.zeros(int(SR * (dur + .4))); [place(x, g, i * .235, .8 + .2 * (i % 2)) for i in range(n)]; y = room(peak(np.tanh(1.7 * peak(x))), .7, .30, 200, 2800); return y[:int(SR * (dur + .35))] * fades(min(len(y), int(SR * (dur + .35))), .01, .30)
def hatch():
    """a steel lid falls shut and the wheel locks it"""
    lid = ring(1.3, ((96, 1, .20), (163, .7, .26), (268, .5, .24), (431, .42, .19), (707, .33, .14), (1130, .2, .09), (1820, .12, .05)), .0012, .45, .016, 250, 3500); w = ring(.12, ((820, 1, .012), (1530, .6, .008)), .0005, .5, .004, 700, 5000); return room(many(1.7, [(0, lid, 1), (.27, w, .16), (.34, w, .19), (.41, w, .15), (.50, w, .22)]), .8, .30, 90, 2200)
def boat(dur):
    """a river patrol boat: two diesels and the wake"""
    n = int(SR * dur); t = np.arange(n) / SR; ph = lambda f, w: 2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * w * t))) / SR; p, q = ph(43, .6), ph(44.6, .43); x = sum(a * (np.sin(k * p) + np.sin(k * q + .7)) for k, a in ((1, .8), (2, .7), (3, .5), (4, .4), (6, .26), (8, .15), (11, .08))); return peak(np.tanh(.7 * x) + .8 * band(n, 500, 4200) * slow(n, .3, .5, 1)) * fades(n, min(.25, dur / 4), min(.4, dur / 4))
def wind(dur):
    """a quiet place in autumn: wind, and a flag line that touches its pole"""
    n = int(SR * dur); x = peak(band(n, 110, 520) * slow(n, 2.3, .25, 1) + .30 * band(n, 600, 2300) * slow(n, 1.7, 0, 1) ** 2); a = .8
    while a < dur - .7: place(x, ring(.7, ((1420, 1, .16), (2310, .5, .10), (3790, .22, .05)), .0008, .08), a, rng.uniform(.05, .12)); a += rng.uniform(.7, 1.9)
    return peak(x) * fades(n, min(1.0, dur / 4), min(1.3, dur / 4))
