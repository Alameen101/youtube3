# Sound design for video 13, synthesised here (no music, no outside recordings): a pier at night (water at the piles, ropes, boots on planks, the
# relay of a lamp, the shutter of a signal lamp, a fog horn), plates and cap ribbons, and the places the film shows (fuel pumps, a heavy sea, a hull that
# groans, landing boats, the ramp, a fire bell, a winch, bombs on deck, a hotel bell, neon, a thump under water, a helicopter, snow).
# The small helpers are the ones of the earlier videos; none of their sounds is used again.
import numpy as np
SR = 48000
rng = np.random.default_rng(1968)

def T(dur): return np.arange(int(SR * dur)) / SR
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
    """a short echo"""
    n = int(SR * dur); r = band(n, lo, hi) * np.exp(-np.arange(n) / SR / (dur / 4)); m = len(x) + n; y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(r, m), m); out = np.zeros(m); out[:len(x)] = x; return out + wet * peak(y) * np.abs(x).max()
def ring(dur, parts, a=.001, noise=0, nd=.006, lo=2000, hi=9000):
    """something that rings when it is touched: parts = (pitch, strength, seconds it lasts)"""
    t = T(dur); x = sum(g * np.sin(2 * np.pi * f * t + i * 1.7) * np.exp(-t / d) for i, (f, g, d) in enumerate(parts)); return peak(x * np.minimum(1, t / a) + noise * band(len(t), lo, hi) * np.exp(-t / nd)) * np.clip((dur - t) / min(.05, dur / 4), 0, 1)
def many(dur, hits):
    """several sounds in one: (seconds, sound, strength)"""
    out = np.zeros(int(SR * dur)); [place(out, s, a, g) for a, s, g in hits]; return peak(out)
def tones(t, f, parts, wob=0.0):
    """a steady horn or motor: f may change with time, parts = strength of its overtones"""
    ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape) * (1 + wob * np.sin(2 * np.pi * 5.1 * t))) / SR; return sum(g * np.sin((k + 1) * ph + k * .9) for k, g in enumerate(parts))
def body(x, tones_):
    """sends a rough sound through something hollow: tones_ = (pitch, width, strength)"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X * sum(g / (1 + ((f - p) / w) ** 2) for p, w, g in tones_), len(x))

# ---------- two places ----------
def quay(dur):
    """the pier at night: water between the piles, far away the machines of other ships"""
    n = int(SR * dur); t = np.arange(n) / SR; x = .16 * peak(band(n, 120, 700)) * slow(n, 1.9, .25, 1) + .10 * peak(sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((47.6, 1, 0), (95.2, .5, 1), (142.9, .2, 2)))) * slow(n, 4.3, .6, 1); a = .3
    while a < dur - .6:       # small slaps of water: a hollow gulp that goes up a little
        d = rng.uniform(.10, .24); m = int(SR * d); q = np.arange(m) / SR; f0 = rng.uniform(190, 420); s = np.sin(2 * np.pi * (f0 * q + f0 * 1.1 * q * q / d)) * np.sin(np.pi * q / d) ** 2 + .5 * band(m, 300, 1500) * np.sin(np.pi * q / d) ** 3 * .4; place(x, s, a, rng.uniform(.03, .16)); a += rng.uniform(.12, .75)
    return x
def hull(dur):
    """under the film: soft air and the slow beat of a ship's machine, lower than the pier"""
    n = int(SR * dur); t = np.arange(n) / SR; return .42 * peak(band(n, 80, 500)) * slow(n, 5.3, .7, 1) + .16 * np.sin(2 * np.pi * 41.3 * t) * (1 + .4 * np.sin(2 * np.pi * 1.7 * t))

# ---------- the pier ----------
def foghorn():
    """far out, one long low note that ends with a grunt"""
    t = T(2.7); f = np.where(t < 2.25, 97.0, 97.0 - 26 * (t - 2.25)); x = tones(t, f, (1, .85, .55, .42, .22, .12, .07)) * np.clip(t / .22, 0, 1) * np.clip((2.7 - t) / .28, 0, 1); return peak(fast_lowpass(room(x, 2.6, .55, 60, 600), 620))
def boot():
    """a heavy step on planks: heel, then sole"""
    k = rng.uniform(.93, 1.07); heel = ring(.20, ((88 * k, 1, .045), (171 * k, .8, .030), (262 * k, .45, .018)), .0015, .22, .006, 500, 2600); sole = ring(.16, ((118 * k, 1, .024), (301 * k, .7, .014), (520 * k, .4, .008)), .003, .45, .016, 700, 3600); return room(many(.42, [(0, heel, 1), (.072 * k, sole, .42)]), .4, .16, 100, 1500)
def relay():
    """the big switch of a lamp, then the lamp hums for a moment"""
    c = lambda f: ring(.07, ((f, 1, .007), (f * 2.3, .5, .004), (f * .31, .8, .013)), .0003, .5, .003, 900, 6000); t = T(.9); h = sum(g * np.sin(2 * np.pi * f * t) for f, g in ((120, 1), (240, .7), (360, .4), (600, .2))) * np.clip(t / .03, 0, 1) * np.exp(-t / .26); return room(many(1.0, [(0, c(760), 1), (.024, c(540), .75), (.03, peak(h), .10)]), .7, .20, 150, 2600)
def shutter():
    """the blinds of the signal lamp: a small dry clack of thin metal"""
    k = rng.uniform(.95, 1.05); return many(.09, [(0, ring(.05, ((1180 * k, 1, .006), (2050 * k, .7, .004), (640 * k, .7, .008)), .0003, .45, .002, 1500, 6500), 1), (.011, ring(.04, ((980 * k, 1, .004), (1730 * k, .5, .003)), .0003, .4, .002), .45)])
def creak(dur=2.2):
    """a thick wet rope pulls tight around a post: it sticks and slips"""
    n = int(SR * dur); t = np.arange(n) / SR; rate = 17 + 24 * np.sin(np.pi * t / dur) ** 2 + slow(n, .23, -5, 5); ph = np.cumsum(rate) / SR; saw = (ph % 1.0); hit = np.exp(-saw * 7) * slow(n, .16, .2, 1); x = body(hit * band(n, 120, 2400), ((310, 60, 1), (560, 90, .7), (890, 130, .35))); return peak(x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5)
def canvas(): 
    """wet canvas jumps tight"""
    n = int(SR * .42); t = np.arange(n) / SR; x = band(n, 90, 1100) * np.exp(-t / .035); [place(x, band(int(SR * .1), 140, 1500) * np.exp(-T(.1) / .02), a, g) for a, g in ((.075, .42), (.135, .24), (.20, .12))]; return room(peak(x), .3, .12, 100, 1200)
def brush(dur=1.5):
    """a broad brush with thick paint, three strokes"""
    n = int(SR * dur); t = np.arange(n) / SR; k = 3; u = (t / dur * k) % 1; x = band(n, 900, 5200) * np.sin(np.pi * np.clip(u / .82, 0, 1)) ** .7 * (1 - .35 * u) + .35 * band(n, 200, 800) * np.sin(np.pi * np.clip(u / .82, 0, 1)) ** 2; return peak(x)
def neon(dur=2.2):
    """a sign flickers on and buzzes"""
    n = int(SR * dur); t = np.arange(n) / SR; on = np.where((t < .10) | ((t > .28) & (t < .40)) | (t > .54), 1.0, .06); on = np.convolve(on, np.ones(96) / 96, 'same'); x = sum(np.sin(2 * np.pi * 120 * k * t + k) / k ** .75 for k in range(1, 22)); return peak(x * on * slow(n, .11, .8, 1)) * fades(n, .004, min(.9, dur / 3))
def knock():
    """knuckles on a wooden hull, hollow behind"""
    k = rng.uniform(.98, 1.02); return room(ring(.26, ((147 * k, 1, .050), (268 * k, .85, .034), (431 * k, .55, .020), (702 * k, .25, .010)), .0008, .30, .004, 900, 4200), .55, .24, 90, 900)
# ---------- plates, ribbons, photos ----------
def plate():
    """an enamel plate drops on its brass hook and swings once"""
    k = rng.uniform(.96, 1.05); tick = lambda f: ring(.22, ((f, 1, .040), (f * 1.53, .55, .028), (f * 2.21, .3, .016)), .0003, .30, .002, 3000, 9000); tin = ring(.25, ((420 * k, 1, .045), (735 * k, .7, .030), (1210 * k, .4, .018)), .001); return room(many(.5, [(0, tick(2650 * k), .8), (.003, tin, .8), (.085, tick(2380 * k), .30), (.155, tick(2500 * k), .13)]), .35, .10, 400, 4500)
def silk(dur=.55):
    """ribbon runs through a hand"""
    n = int(SR * dur); t = np.arange(n) / SR; return peak(band(n, 2200, 7800) * slow(n, .045, .15, 1) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** .8 + .3 * band(n, 500, 1800) * np.sin(np.pi * t / dur) ** 2)
def glint():
    """light runs along a blade"""
    return ring(1.0, ((5230, 1, .20), (7410, .6, .14), (9060, .35, .09), (3490, .25, .12)), .004)
def paper():
    """a photograph is picked up"""
    n = int(SR * .34); t = np.arange(n) / SR; return peak(band(n, 1300, 6200) * (np.exp(-((t - .06) / .025) ** 2) + .7 * np.exp(-((t - .19) / .05) ** 2)) + .5 * band(n, 180, 700) * np.exp(-((t - .10) / .05) ** 2))
def page():
    """one page of a book"""
    n = int(SR * .5); t = np.arange(n) / SR; return peak(band(n, 900, 5000) * np.exp(-((t - .20) / .085) ** 2) * slow(n, .02, .3, 1) + .8 * band(n, 1500, 7000) * np.exp(-((t - .37) / .018) ** 2))
def thud():
    """a low blow, for one word"""
    t = T(.6); return peak(np.sin(2 * np.pi * (52 * t + 14 * .05 * (1 - np.exp(-t / .05)))) * np.exp(-t / .16) + .50 * np.sin(2 * np.pi * 121 * t + .6) * np.exp(-t / .08) + .28 * band(len(t), 90, 600) * np.exp(-t / .04))

# ---------- what the film shows ----------
def pump(dur=4.0):
    """fuel is pumped through a thick hose"""
    n = int(SR * dur); t = np.arange(n) / SR; u = (t * 6.2) % 1; return peak(np.sin(2 * np.pi * 63 * t) * np.exp(-u * 4) + .30 * band(n, 180, 900) * (.55 + .45 * np.sin(2 * np.pi * 6.2 * t)) + .25 * np.sin(2 * np.pi * 126 * t)) * fades(n, .5, .8)
def waves(dur=4.0):
    """a ship puts her bow into the sea: heavy water, then spray"""
    n = int(SR * dur); t = np.arange(n) / SR; s = .5 + .5 * np.sin(2 * np.pi * t / 2.9 - .6 + .5 * np.sin(t * .7)); return peak(band(n, 45, 380) * (.35 + .65 * s ** 2) + .42 * band(n, 700, 4200) * np.roll(s, int(.35 * SR)) ** 5) * fades(n, min(.6, dur / 4), min(1.0, dur / 3))
def horn():
    """a big ship says hello: three pipes and steam"""
    t = T(1.9); x = sum(tones(t, f, (1, .7, .5, .3, .15, .08)) * g for f, g in ((111, 1), (139, .8), (166, .7))) + .8 * band(len(t), 400, 2400) * .5; return peak(room(fast_lowpass(x, 1100) * np.clip(t / .10, 0, 1) * np.clip((1.9 - t) / .22, 0, 1), 1.8, .35, 80, 900))
def diesel(dur=4.0):
    """a landing boat: the engine beats, water at the side"""
    n = int(SR * dur); t = np.arange(n) / SR; ph = np.cumsum(23.5 + slow(n, .6, -1.2, 1.2)) / SR; u = ph % 1; x = np.exp(-u * 6) * np.sin(2 * np.pi * 78 * u / 23.5 * 4) + .35 * np.exp(-u * 9) * band(n, 150, 1300); return peak(x + .30 * band(n, 300, 2000) * slow(n, .5, .2, 1)) * fades(n, .5, .8)
def swab(dur=2.3):
    """a wet mop on a steel deck"""
    n = int(SR * dur); t = np.arange(n) / SR; u = (t % .74) / .74; x = band(n, 260, 2600) * np.sin(np.pi * np.clip(u / .7, 0, 1)) ** 1.3; [place(x, band(int(SR * .09), 120, 1600) * np.exp(-T(.09) / .018), a, 1.6) for a in np.arange(0, dur - .1, .74)]; return peak(x) * fades(n, .02, .3)
def ramp():
    """chains run, the steel ramp hits the sand"""
    link = lambda: ring(.05, ((rng.uniform(1300, 2700), 1, .008), (rng.uniform(3000, 4600), .6, .005)), .0004, .5, .003); q = [(i * .034 + rng.uniform(0, .012), link(), rng.uniform(.15, .40)) for i in range(16)]; n = int(SR * .5); splash = band(n, 300, 3200) * np.exp(-T(.5) / .13); return room(many(1.5, q + [(.60, ring(.8, ((61, 1, .16), (117, .8, .12), (233, .5, .09), (391, .3, .06)), .002, .3, .02, 200, 1500), 1), (.64, peak(splash), .28)]), .8, .18, 100, 1500)
def groan(dur=1.7):
    """the whole hull works in the sea"""
    n = int(SR * dur); t = np.arange(n) / SR; f = 71 - 19 * t / dur + slow(n, .19, -4, 4); ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1; x = body(saw * slow(n, .09, .3, 1) + .10 * band(n, 100, 900), ((142, 16, 1), (213, 22, .9), (347, 30, .7), (520, 40, .35))); return peak(room(x * np.sin(np.pi * t / dur) ** 1.2, 1.2, .30, 80, 900))
def bugs(dur=6.0):
    """a river in the morning: insects on both banks"""
    n = int(SR * dur); t = np.arange(n) / SR; a = np.sin(2 * np.pi * 4350 * t) * np.clip(np.sin(2 * np.pi * 31 * t), 0, 1) ** 2 * np.clip(slow(n, .45, -.4, 1), 0, 1); b = np.sin(2 * np.pi * 5120 * t + 1) * np.clip(np.sin(2 * np.pi * 47 * t), 0, 1) ** 3 * np.clip(slow(n, .8, -.6, 1), 0, 1); return peak(a + .7 * b + .18 * band(n, 250, 1100) * slow(n, 1.7, .4, 1)) * fades(n, min(1.4, dur / 3), min(1.4, dur / 3))
def firebell(dur=3.3):
    """the ship's bell is rung as fast as a hand can"""
    s = lambda k: ring(.9, ((1115 * k, 1, .26), (1690 * k, .6, .17), (2790 * k, .5, .11), (3980 * k, .3, .06), (558 * k, .35, .30)), .0005, .25, .003); q, a = [], 0.0; one, two = s(1), s(1.004)
    while a < dur - .06: q.append((a, one if len(q) % 2 else two, rng.uniform(.75, 1))); a += .131 + rng.uniform(-.006, .006)
    return room(many(dur + .9, q), .7, .16, 400, 4000)
def winch(dur=5.0):
    """an electric winch with its gears"""
    n = int(SR * dur); t = np.arange(n) / SR; f = 176 + slow(n, 1.1, -14, 14); ph = np.cumsum(f) / SR; x = sum(np.sin(2 * np.pi * k * ph) / k for k in (1, 2, 3, 5)) + .5 * band(n, 500, 2200) * np.exp(-((t * 19) % 1) * 5); return peak(x) * fades(n, .5, .7)
def roll(dur=3.0):
    """steel bombs are rolled over the deck by hand"""
    n = int(SR * dur); t = np.arange(n) / SR; x = band(n, 38, 210) * (.45 + .55 * np.clip(np.sin(2 * np.pi * 2.3 * t), 0, 1)) + .22 * band(n, 400, 1500) * np.clip(np.sin(2 * np.pi * 2.3 * t + .6), 0, 1) ** 3; [place(x, ring(.25, ((203, 1, .05), (377, .6, .03), (811, .3, .02)), .001, .3, .004), a, 2.2) for a in (.35, 1.45, 2.2) if a < dur - .3]; return peak(x) * fades(n, .15, .5)
def steps(dur=3.9):
    """somebody else walks along the pier, further away"""
    q = int(dur / .56); return fast_lowpass(many(dur + .4, [(i * .56 + rng.uniform(-.012, .012), boot(), .55 + .45 * i / q) for i in range(q)]), 1700)
def mallet(n=3):
    """a shipyard mallet drives a wooden peg"""
    k = lambda: ring(.13, ((495 * rng.uniform(.98, 1.03), 1, .022), (872, .7, .014), (1490, .35, .008), (192, .6, .030)), .0005, .30, .003); return room(many(n * .40 + .5, [(i * .40, k(), .8 + .2 * i / max(1, n - 1)) for i in range(n)]), .9, .26, 200, 2600)
def desk():
    """the bell on the desk of a hotel, touched once"""
    return ring(2.4, ((2093, 1, .75), (4270, .5, .42), (6480, .28, .20), (8990, .14, .10), (2099, .5, .70)), .0006, .10, .002)
def mess(dur=4.8):
    """many men eat: voices without words, forks and trays"""
    n = int(SR * dur); x = peak(sum(band(n, lo, hi) * np.clip(slow(n, st, -.3, 1), 0, 1) for lo, hi, st in ((180, 520, .13), (240, 700, .17), (300, 900, .11))))
    for a in np.arange(.1, dur - .2, .21): f = rng.uniform(2100, 4300); place(x, ring(.16, ((f, 1, .022), (f * 1.62, .6, .014)), .0004, .2, .002), a + rng.uniform(0, .16), rng.uniform(.04, .26))
    return peak(x) * fades(n, .4, .8)
def rotor(dur=4.0):
    """a helicopter comes in: the blades slap, the turbine sings a little"""
    n = int(SR * dur); t = np.arange(n) / SR; u = (t * 10.8) % 1; x = np.exp(-((u - .2) / .11) ** 2) * (band(n, 45, 260) + .4 * band(n, 300, 1100)) + .10 * band(n, 1500, 4500) + .05 * np.sin(2 * np.pi * 1870 * t); return peak(x) * fades(n, min(1.1, dur / 3), min(1.0, dur / 3))
def thump():
    """a grenade under water, heard through the hull: a deep blow, the steel answers, something small rattles"""
    t = T(1.9); x = np.sin(2 * np.pi * (36 * t + 30 * .07 * (1 - np.exp(-t / .07)))) * np.exp(-t / .34) * np.minimum(1, t / .004) + .55 * np.sin(2 * np.pi * 108 * t + 1) * np.exp(-t / .17) + .34 * np.sin(2 * np.pi * 171 * t) * np.exp(-t / .09) + .30 * band(len(t), 60, 420) * np.exp(-t / .08); h = body(band(len(t), 60, 600) * np.exp(-t / .22), ((93, 7, 1), (151, 9, .6), (236, 12, .35))); x = peak(x) + .42 * peak(h)
    for a in (.16, .23, .29, .37, .46, .58): place(x, ring(.09, ((1540, 1, .010), (2470, .6, .007)), .0005, .3, .002), a, .055 * (1 - a))
    return peak(room(x, 1.2, .15, 50, 400))
def snow(dur=6.5):
    """a cold day: wind over a bridge, boots in the snow"""
    n = int(SR * dur); t = np.arange(n) / SR; w = body(band(n, 200, 2400), ((430, 70, 1), (690, 90, .6))); x = .5 * peak(w) * slow(n, 1.6, .4, 1)
    for a in np.arange(.3, dur - .5, .61): m = int(SR * .24); q = np.arange(m) / SR; place(x, peak(band(m, 1100, 5200) * slow(m, .012, .1, 1) * np.sin(np.pi * q / .24) ** .8), a + rng.uniform(-.02, .02), .30)
    return peak(x) * fades(n, .7, 1.2)
