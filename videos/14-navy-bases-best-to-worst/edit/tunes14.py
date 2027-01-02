# The short old tunes of video 14, played by own instruments (every string, reed and bell is calculated here; no recordings, no sample library).
# All melodies are free: Aloha 'Oe (Liliuokalani, print of 1884, notes from the music21 corpus, CC0), Hail to the Chief (Sanderson, about 1812, notes from the
# American fife book in the music21 corpus), Home! Sweet Home! (Bishop, 1823), Home on the Range (Kelley, 1870s), The Blue Danube (Strauss, 1866).
# The mandolin, the guitar and the bugle play small figures of our own.
import numpy as np
import loud as L
from sfx14 import SR, T, rng, band, slow, fades, peak, place, room, ring, many, body, saw, lowpass, highpass, drops

def hz(m): return 440 * 2 ** ((m - 69) / 12)
def pluck(m, dur=1.6, tau=.9, soft=1.25, p=.19, glide=0.0, vib=0.0, top=8500, cents=0.0):
    """one string that is plucked: overtones from the place where it is touched, the high ones die first"""
    f = hz(m + cents / 100); t = T(dur); K = int(min(36, top / f)); s = -glide * np.exp(-t / .045) + vib * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .20) / .35, 0, 1); ph = 2 * np.pi * np.cumsum(f * 2 ** (s / 12)) / SR if glide or vib else 2 * np.pi * f * t
    x = sum(np.sin(np.pi * k * p) / k ** soft * np.sin(k * np.sqrt(1 + 7e-5 * k * k) * ph + rng.uniform(0, .6)) * np.exp(-t * (1 + .24 * (k - 1)) / tau) for k in range(1, K + 1)); return (x * np.minimum(1, t / .0012) + .09 * band(len(t), 900, 5200) * np.exp(-t / .004)) * np.clip((dur - t) / .06, 0, 1)
UKE, GUITAR, MANDO = ((395, 110, 1), (560, 170, .8), (1250, 520, .55), (3000, 1500, .40)), ((102, 30, .8), (205, 60, 1), (410, 160, .7), (1150, 600, .45), (2900, 1500, .30)), ((300, 110, .8), (640, 200, 1), (1500, 600, .8), (3400, 1600, .6))
def wood(x, b, dry=.30): return dry * peak(x) + peak(body(x, b))
def strum(ms, dur=1.0, up=False, gap=.013, tau=.55, **kw): q = list(ms)[::-1] if up else list(ms); return many(dur + .2, [(i * gap, pluck(m, dur, tau, **kw), .8 + .2 * rng.random()) for i, m in enumerate(q)])
def tine(m, dur=1.8): f = hz(m); t = T(dur); return (np.sin(2 * np.pi * f * t) * np.exp(-t / .62) + .16 * np.sin(4 * np.pi * f * t + .4) * np.exp(-t / .30) + (.22 * np.sin(2 * np.pi * 6.267 * f * t) * np.exp(-t / .05) if 6.3 * f < 12000 else 0) + .10 * band(len(t), 2500, 8000) * np.exp(-t / .003)) * np.minimum(1, t / .0008) * np.clip((dur - t) / .1, 0, 1)
def env(t, d, a, r): return np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)
def bow(m, d, dark=1.15): t = T(d); return sum(saw(hz(m) * (1 + .0022 * o + .0055 * np.sin(2 * np.pi * (5.2 + .3 * o) * t + o * 2)), 16, dark, 6000) for o in (-1.4, -.3, .8, 1.7)) * env(t, d, .045, .07) * (.75 + .25 * np.exp(-t / .12))
def brass(m, d, a=.030):
    t = T(d); f = hz(m) * (1 + .003 * np.sin(2 * np.pi * 4.9 * t) * np.clip(t / .3, 0, 1)) * (1 - .018 * np.exp(-t / .018)); e = env(t, d, a, .05) * (.80 + .20 * np.exp(-t / .07)); ph = 2 * np.pi * np.cumsum(f) / SR; return sum(k ** -.55 * np.exp(-k / (1.2 + 6.5 * e)) * np.sin(k * ph + .3 * k) for k in range(1, 15) if k * hz(m) < 8000) * e
def record(x):
    """an old record: no low tones, no high tones, the plate is never quite even, dust in the groove"""
    n = len(x); t = np.arange(n) / SR; x = peak(np.interp(t + .0009 * np.sin(2 * np.pi * .9 * t), t, x)); x = np.tanh(1.5 * x); x = lowpass(lowpass(highpass(highpass(x, 260), 260), 3300), 3600); return peak(x) + .020 * peak(drops(n, 26, 700, 6000, 1, 5)) * 8 + .010 * band(n, 800, 5200)

def line(beat, notes, play, start=0.0):
    """notes = (pitch or None, length in beats): a list of (second, sound, strength)"""
    out, b = [], start
    for m, n in notes:
        if m is not None: out.append((b * beat, play(m, n * beat), 1.0))
        b += n
    return out
def done(dur, x, r=.5): n = int(SR * dur); x = np.pad(x, (0, max(0, n - len(x))))[:n]; return x * fades(n, .004, min(r, dur / 3))

# ---------- Hawaii: a steel guitar and a ukulele ----------
F_, C_, G7 = (69, 60, 65, 69), (67, 60, 64, 72), (67, 62, 65, 71)
def _steel(m, d): w = min(2.6, d + .9); return .9 * lowpass(pluck(m, w, 1.5, 1.55, .31, 1.3, .22, 5200) + .6 * pluck(m, w, 1.3, 1.6, .27, 1.3, .22, 5200, 5), 3600)
def _island(beat, mel, chords, start, dur):
    q = [(a, s, .95) for a, s, _ in line(beat, mel, _steel)]; b = start
    for ch in chords:
        for o, up, g in ((0, 0, .50), (1, 0, .30), (1.5, 1, .22), (2, 0, .42), (3, 0, .30), (3.5, 1, .22)): q.append(((b + o) * beat, strum(ch, .55, bool(up), .012, .26, soft=1.15, p=.24), g))
        b += 4
    mel_, uke = many(dur, [x for x in q if x[2] == .95]), many(dur, [x for x in q if x[2] != .95]); return room(wood(mel_, UKE, .6) + .55 * wood(uke, UKE), .9, .14, 250, 3500)
def aloha(dur=7.5):
    """the chorus: Aloha 'oe, aloha 'oe"""
    b = .70; up = [(72, .5), (72, .5), (71, .5)] if dur > 5 else []; s = 1.5 if up else 0; return done(dur, _island(b, up + [(69, 1), (72, 1), (77, .5), (69, .5), (69, .5), (69, .5), (67, 1), (72, 1), (76, 2)], (F_, C_), s, dur + .2), .9)
def until(dur=12.0):
    """the last line of the chorus: until we meet again"""
    b = .66; x = _island(b, [(71, .5), (69, 1), (72, 1), (77, 1.5), (69, .5), (67, .5), (67, .5), (72, .5), (72, .5), (76, 1.5), (72, .5), (71, 1.5), (72, .5), (76, .5), (74, 1), (71, .5), (72, 3)], (F_, C_, G7), .5, dur + .2); place(x, .5 * wood(strum(C_, 2.0, False, .055, 1.0), UKE), 12.5 * b); return done(dur, x, 1.6)


# ---------- an old music box ----------
def home(dur=4.6):
    b = .44; mel = [(74, .5), (76, .5), (78, 1.5), (79, .5), (79, 1), (81, 1), (81, 2), (78, 2)]; low = [(0, 62), (1, 69), (2, 66), (3, 69), (4, 62), (5, 69), (6, 66), (7, 69)]; return done(dur, room(many(dur + .3, [(a, s, .9) for a, s, _ in line(b, mel, lambda m, d: tine(m))] + [((1 + o) * b, tine(m, 1.2), .30) for o, m in low]), .7, .16, 500, 4500), .8)
# ---------- a guitar beside a fire ----------
def range_(dur=4.4):
    b = .345; mel = [(62, 1), (62, 1), (67, 1), (69, 1), (71, 2), (67, .5), (66, .5), (64, 1), (72, 1), (72, 1), (72, 2)]; q = [(a, s, 1.0) for a, s, _ in line(b, mel, lambda m, d: pluck(m, 1.5, .8, 1.3, .16))]
    for k, (bs, ch) in enumerate(((43, (55, 59, 62)), (47, (55, 59, 62)), (48, (55, 60, 64)), (45, (55, 60, 64)))): s = (1 + 3 * k) * b; q += [(s, pluck(bs, 1.3, .7, 1.2, .14), .75), (s + b, strum(ch, .7, False, .010, .35), .26), (s + 2 * b, strum(ch, .7, True, .010, .35), .22)]
    return done(dur, room(wood(many(dur + .3, q), GUITAR, .35), .6, .10, 200, 3000), .6)
# ---------- an old record: the waltz of the birds ----------
def danube(dur=7.9):
    b = .315; q = []
    def phrase(s, three, two): notes = [(three[0], 1), (three[0], 1), (three[1], 1), (three[2], 1), (three[2], 2.2)]; q.extend((a, x, 1.0) for a, x, _ in line(b, notes, bow, s)); [q.append(((s + 6 + o) * b, bow(p, .17), .62)) for o, p in ((0, two[0]), (1, two[0]), (3, two[1]), (4, two[1]))]
    phrase(0, (62, 66, 69), (81, 78)); phrase(12, (62, 66, 69), (81, 79))
    for k in range(8):
        s = (1 + 3 * k) * b; bs, ch = (38, (57, 62, 66)) if k < 6 else (40 if k == 6 else 45, (57, 61, 67)); q.append((s, bow(bs, .26, 1.0), .75)); [q.append((s + o * b, bow(c, .15), .20)) for o in (1, 2) for c in ch]
    return done(dur, room(record(many(dur + .3, q)), .5, .08, 400, 2800), 1.0)
# ---------- the band for the president ----------
def hail(dur=3.2):
    b = .50; mel = [(65, 1), (67, .75), (69, .25), (70, 1), (69, .75), (67, .25), (65, .75), (67, .25), (65, .75), (62, .25), (60, 1)]; q = [(a, s, 1) for a, s, _ in line(b, mel, lambda m, d: brass(m, d * .93))] + [(a, s, .55) for a, s, _ in line(b, [(m - 4 if m in (69, 70) else m - 3 if m != 60 else 57, n) for m, n in mel], lambda m, d: brass(m, d * .93))]
    q += [(i * b, brass(m, b * .8, .02), .8) for i, m in enumerate((46, 41, 46, 41, 46, 41, 41))] + [(i * b + o, band(int(SR * .07), 1200, 6500) * np.exp(-T(.07) / .018) * .5, g) for i in range(7) for o, g in ((0, .25), (b / 2, .12))]; return done(dur, room(record(many(dur + .3, q)), .8, .14, 300, 2600), .6)
def bugle(dur=1.2): q = line(.155, [(67, 1), (72, 1), (76, 1), (79, 3.6)], lambda m, d: brass(m, d * .95, .018)); return done(dur, room(many(dur + .1, q), 1.2, .30, 400, 3000), .35)
# ---------- Naples: mandolins, a small figure of our own ----------
def _trem(m, d): k = max(1, round(d / .070)); return many(d + .5, [(i * d / k, pluck(m, .5, .26, 1.0, .13, cents=c), (.75 + .25 * (i % 2 == 0)) * (1 if i else 1.2)) for i in range(k) for c in (-3, 4)])
def mandolin(dur=4.6):
    b = .142; mel = [(69, 1), (72, 1), (76, 1), (81, 2), (76, 1), (77, 1), (76, 1), (74, 1), (76, 2), (72, 1), (74, 1), (72, 1), (71, 1), (72, 2), (69, 1), (71, 1), (69, 1), (68, 1), (69, 3), (69, 1), (72, 1), (76, 1), (81, 2), (76, 1), (77, 1), (76, 1), (74, 1), (72, 1), (71, 1), (69, 3)]; q = [(a, s, 1) for a, s, _ in line(b, mel, _trem)]
    for k, (bs, ch) in enumerate(((45, (57, 60, 64)), (50, (57, 62, 65)), (52, (56, 59, 64)), (45, (57, 60, 64)), (45, (57, 60, 64)), (52, (56, 59, 64)))): s = 6 * k * b; q += [(s, pluck(bs, .9, .45, 1.2), .8), (s + 2 * b, strum(ch, .35, False, .008, .18), .22), (s + 3 * b, pluck(bs + 7 if bs < 50 else bs - 5, .9, .45, 1.2), .6), (s + 5 * b, strum(ch, .35, True, .008, .18), .20)]
    return done(dur, room(wood(many(dur + .3, q), MANDO, .35), .5, .10, 300, 3500), .5)
# ---------- Spain: one guitar with nylon strings, our own figures ----------
AM, GM, FM, EM = (45, 52, 57, 60, 64), (43, 47, 50, 55, 59, 67), (41, 48, 53, 57, 60, 65), (40, 47, 52, 56, 59, 64)
def guitar(dur=4.6, key=0):
    n_ = dict(soft=1.45, p=.21, top=6500); q = []; tap = lambda: ring(.09, ((165, 1, .018), (310, .8, .012), (620, .4, .006)), .0005, .4, .003, 700, 3500)
    def ras(s, ch, g=1.0): [q.append((s + i * .047, strum(ch, .9, bool(i % 2), .006, .42, **n_), g * (.34 + .13 * i))) for i in range(4)]; q.append((s + .195, strum(ch, 1.2, False, .007, .60, **n_), g))
    if key == 0:
        for k, ch in enumerate((AM, GM, FM, EM)): s = .05 + k * 1.10; ras(s, ch, .9); q += [(s + .55, strum(ch[1:], .5, True, .008, .25, **n_), .45), (s + .73, strum(ch, .5, False, .007, .25, **n_), .60), (s + .73, tap(), 1.1), (s + .92, strum(ch[2:], .4, True, .007, .2, **n_), .40)]
    else:
        run = (76, 77, 76, 74, 72, 71, 72, 74, 72, 71, 69, 68, 69, 71, 69, 68, 65, 64); q += [(0, pluck(40, 2.2, 1.1, **n_), .8)] + [(.06 + i * .118, pluck(m, .8, .42, **n_), .75 + .25 * (i % 3 == 0)) for i, m in enumerate(run)] + [(1.24, pluck(41, 1.6, .9, **n_), .7)]; ras(2.34, EM, .9); ras(3.10, FM, .75); ras(3.82, EM, .85)
    return done(dur, room(wood(many(dur + .3, q), GUITAR, .30), .7, .12, 250, 3000), .5)

LEVEL = dict(bugle=-27, home=-28, danube=-28, hail=-28, guitar=-27); ALIAS = {'range': 'range_', 'funiculi': 'mandolin'}
def get(name, dur, **kw): x = globals()[ALIAS.get(name, name)](dur, **kw); x = x - x.mean(); return x * 10 ** ((LEVEL.get(name, -27.5) - L.loud(x)) / 20)
