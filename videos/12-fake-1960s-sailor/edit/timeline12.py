# Video 12 edit decision list. Two worlds take turns: the diner counter (counter12.py) and real film from the U.S. National Archives, both cut on the
# words (word times from data/align_0N.json). After every question there is time to think: silence is put into the reading (THINK). SHOTS are
# the pictures, OVER are paper strips on the film, FX are sounds, counter12.STATE holds lamps, coffee, papers and everything that is written.
# Film windows are checked against data/scenes.json (cuts), NEVER (parts that must not be used) and channel/used_film.json (shown before).
# Also writes subtitles.en.srt and chapters.txt. Usage: python3 timeline12.py        (DRAFT=1: with the made-up reading of data/draft.py)
import os, re, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(VID))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'data'))
from spoken import words as toks
import look12 as L, counter12 as C, props12 as P
C.ART = P.ART

FPS = 24; GAP = 1.30; LEAD = 0.07        # pictures change a moment before the word
DRAFT = os.environ.get('DRAFT') == '1'; DATA = os.path.join(HERE, 'data'); SRC = os.path.join(DATA, 'draft') if DRAFT else DATA
def mp3_len(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
REC = {int(k): v for k, v in json.load(open(os.path.join(SRC, 'dur.json'))).items()} if DRAFT else {s: mp3_len(os.path.join(VID, 'media', 'audio', f'0{s}.mp3')) for s in range(1, 7)}
AL = {s: [list(q) for q in json.load(open(os.path.join(SRC, f'align_0{s}.json')))['align']] for s in range(1, 7)}
SCENES = json.load(open(os.path.join(DATA, 'scenes.json'))); USED = json.load(open(os.path.join(ROOT, 'channel', 'used_film.json')))

# ---------- time to think: so much silence should there be after these words (seconds) ----------
THINK = {1: [('what ship were you on', 2.1)], 2: [('what was your rank', 1.25), ('what time is it', 2.6)], 3: [('sweepers sweepers', 2.3), ('the mail buoy watch', 1.7)], 4: [('would it be left or right', 1.4), ('which way do you run', 2.3), ('the deck is empty', 2.1)],
         5: [('how many buttons and why', 2.5), ('what was your service number', 2.3), ('then he stops', 1.1), ('he looks into his cup', 1.3), ("isn't it", 1.2)], 6: [('who had the rack above yours', 3.4), ("you can't remember everybody", 2.0), ('so who pays for the coffee', 2.2), ('the man on the left', 1.5, 2), ('i guess so', 1.5)]}
AUD, DUR = {}, {}          # AUD: pieces of each recording (from, to, place in the part)
for s in range(1, 7):
    ws = [w for w, _, _ in AL[s]]; cuts = []
    for ph, want, *nth in THINK.get(s, []):
        q = toks(ph); hits = [i for i in range(len(ws)) if ws[i:i + len(q)] == q]; i = hits[(nth or [1])[0] - 1] + len(q) - 1; e, b = AL[s][i][2], AL[s][i + 1][1]
        if want - (b - e) > .03: cuts.append((i, e + min(.34, (b - e) / 2), round(want - (b - e), 3)))
    add_, start, AUD[s] = 0.0, 0.0, []
    for i, cut, more in sorted(cuts):
        AUD[s].append((round(start, 3), round(cut, 3), round(start + add_, 3))); add_ += more; start = cut
        for q_ in AL[s][i + 1:]: q_[1] = round(q_[1] + more, 3); q_[2] = round(q_[2] + more, 3)
    AUD[s].append((round(start, 3), round(REC[s], 3), round(start + add_, 3))); DUR[s] = REC[s] + add_
OFF = {1: 0.30}
for s in range(2, 7): OFF[s] = round(OFF[s - 1] + DUR[s - 1] + GAP, 3)

#        archive number   the two lines on the strip of paper
REELS = {'FR': ('83451', 'USS ENTERPRISE', 'APRIL 1962'), 'F2': ('83455', 'USS ENTERPRISE', '14 APRIL 1962'), 'JT': ('83505', 'USS ENTERPRISE', 'APRIL 1962'), 'DD': ('83612', 'USS JOHN PAUL JONES', '11 APRIL 1962'), 'BT': ('84390', 'USS INTREPID', 'MARCH 1965'),
         'IN': ('84393', 'USS INTREPID', 'MARCH 1965'), 'RP': ('84853', 'USS REPOSE', 'FEBRUARY 1966'), 'MC': ('86624', 'MEKONG RIVER, VIETNAM', 'SEPTEMBER 1968'), 'SK': ('83018', 'USS SKATE', '1959'), 'RG': ('86191', 'USS RANGER', 'JANUARY 1968'),
         'BR': ('87637', 'USS CHARLES E. BRANNON', 'JUNE 1969'), 'RD': ('87016', 'CARRIER OFF VIETNAM', '1967'), 'BL': ('75356', 'USS WILLIAMSBURG', '3 JUNE 1953'), 'SG': ('22813', 'ARMY SURGEONS, KOREA', 'JULY 1951'), 'HT': ('84574', 'USS BRAINE', '23 JULY 1965'),
         'WL': ('40019773', 'VIETNAM VETERANS MEMORIAL', '11 NOVEMBER 1984'), 'E2': ('83452', 'USS ENTERPRISE', '5 APRIL 1962'), 'CH': ('83781', 'CHARLESTON, SOUTH CAROLINA', '1963'), 'VN': ('87091', 'BINH THUY, VIETNAM', '25 MARCH 1969'),
         'PK': ('22992', 'U.S. DESTROYER OFF KOREA', 'SEPTEMBER 1951'), 'S1': ('84759', 'SEABEES, CHU LAI', '1965'), 'S2': ('86050', 'SEABEES, DA NANG', '3 AUGUST 1966'), 'CM': ('86669', 'NAVY CORPSMAN, VIETNAM', '1967')}
HD, TV = {'PK'}, {'WL'}; SMALL = set(REELS) - HD - TV      # small reels: 60 pictures a second; TV: a video tape with 30, shown at four fifths of its speed so that every picture is used once
NEVER = {'HT': [('4:00.3', '4:20.0')], 'PK': []}          # parts that are never shown

PART = 1
def c(phrase, nth=1, w=0, d=0.0, s=None, end=False):
    """time of word w of the nth occurrence of the phrase in the current part; end: when that word is over"""
    s = s or PART; ws = [x[0] for x in AL[s]]; q = toks(phrase); hits = 0
    for i in range(len(ws) - len(q) + 1):
        if ws[i:i + len(q)] == q:
            hits += 1
            if hits == nth: return round(OFF[s] + AL[s][i + w][2 if end else 1] + d, 3)
    raise SystemExit(f'cue not found in part {s}: {phrase!r} ({nth})')
def last(s): return OFF[s] + AL[s][-1][2]

SHOTS, OVER, FX, WARN = [], [], [], []
def fx(t, name, gain, **kw): FX.append([round(t, 3), name, gain, kw])
def mmss(x): return f'{int(x // 60)}:{x % 60:05.2f}'
def m(x):
    """'5:19.2' -> seconds"""
    if isinstance(x, (int, float)): return float(x)
    a, b = x.split(':'); return int(a) * 60 + float(b)

def add(t0, kind, lead=LEAD, **kw):
    sh = dict(t0=round(max(0.0, t0 - (lead if SHOTS else 0)), 3), kind=kind, **kw); SHOTS.append(sh); return sh
def film(t0, reel, tin, z=(1.03, 1.09), x=(.5, .5), y=(.35, .35), speed=None, win=None, dim=0.0, floor=40, lift=74, reuse=False, tag=True, own=False, soft=0, gain=None, night=0, fog=0, lead=LEAD, tagright=False, tagy=None):
    """own: colour balance from the shot itself, not from its reel; soft: part of the original left in; lift: how bright the middle of the picture should at least be; night: day film as night; fog: drifting fog"""
    return add(t0, 'film', lead, reel=reel, tin=m(tin), z=z, x=x, y=y, speed=speed or (.8008 if reel in TV else 1.0), win=[m(q) for q in win] if win else None, dim=dim, floor=floor, lift=lift, reuse=reuse, tag=tag, **{k: v for k, v in dict(own=own, soft=soft, gain=gain, night=night, fog=fog, tagright=tagright, tagy=tagy).items() if v})
def over(name, t0, t1=None, **kw):
    """t1=None: until the end of the picture that is on screen at t0"""
    OVER.append(dict(name=name, t0=round(t0, 3), t1=None if t1 is None else round(t1, 3), kw=kw)); return OVER[-1]


# ---------- the counter ----------
ST = C.STATE
LEFTV, RIGHTV, NL, NR = (-.196, -.020, .305), (.196, -.020, .305), (-.124, -.012), (.124, -.012); NAP = .130; NPX = 1568 / NAP
PHOTO = os.path.exists(os.path.join(VID, 'media', 'mail_buoy_watch_1943.jpg'))
def row_y(i): return C.CKY + .089 - (640 + 245 * (i - .5)) / 20000
def line_view(i, w=.120): return (.0, row_y(i) - .006, w)
def on(t, d=.35, **kw):
    """lamps: on(t, left=1, right=.1, mid=0, amb=.8, alarm=0)"""
    for n, v in kw.items(): ST['lamps'].setdefault(n, []).append((round(t, 3), v, d))
def says(t, who, d=.40):
    """the lamp goes to the man who speaks: 'L', 'R', 'B' both, 'Y' you, '0' nobody"""
    l, r, m = {'L': (1.12, .10, .06), 'R': (.10, 1.12, .06), 'B': (1.0, 1.0, .30), 'Y': (.16, .16, 1.15), '0': (.03, .03, .03)}[who]; on(t, d, left=l, right=r, mid=m, amb={'0': .42}.get(who, .74))
def sip(t, side, v): ST['level'][side].append((round(t, 3), v))
def table(t0, cam, stage=False, lead=LEAD, pool=None):
    """the counter from above. cam: [(time, x, y, width), ...]; pool: film in the coffee: dict(k=1 next shot or -1 shot before, t=when, d=seconds of the fade)"""
    return add(t0, 'table', lead, cam=[(round(q[0], 3), *q[1:]) for q in cam], stage=stage, pool=pool)
def front(t0, name, cam, lead=LEAD):
    """a camera at the counter. cam: [(time, zoom, x, y), ...]"""
    return add(t0, 'low', lead, name=name, cam=[(round(q[0], 3), *q[1:]) for q in cam])
def leader(t0, lead=LEAD): return add(t0, 'leader', lead)
def pool_view(side, t):
    """the camera so deep in the cup that the coffee fills the picture"""
    x, y, r = C.coffee({'L': C.LX, 'R': C.RX, 'Y': 0}[side], C.TY if side == 'Y' else C.CY, C.level(side, t) if side != 'Y' else 1.0); return x, y, 2 * r * .955 / 1.1474
def sheet(name, t, img, size, x, y, rot=0.0, d=.42, stage=False, out=None, z=0, tint=1.0, gain=.15, snd='paper'):
    ST['props'][name] = dict(name=name, img=img, size=size, stage=stage, track=[(round(t, 3), d, x, y, rot)], out=out, z=z, tint=tint, marks=[])
    if d and gain: fx(t + d * .55, snd, gain)
def move(name, t, d, x, y, rot=0.0, gain=.12): ST['props'][name]['track'].append((round(t, 3), d, x, y, rot)); fx(t, 'slide', gain, dur=d)
def mark(name, t, kind, dur, **kw): ST['props'][name]['marks'].append(dict(kind=kind, t=round(t, 3), dur=max(.04, round(dur, 3)), **kw))
def write(name, t, txt, x, y, size, col=L.BLUE, cps=15, bold=2, mid=False, rot=0.0, gain=.060):
    d = len(txt) / cps; mark(name, t, 'text', d, txt=txt, x=x, y=y, size=size, col=col, bold=bold, mid=mid, rot=rot); gain and fx(t, 'pen', gain, dur=round(max(.16, d), 2)); return t + d
def draw(name, t, pts, dur, col=L.BLUE, w=14, x=0, y=0, gain=.060): mark(name, t, 'line', dur, pts=[(round(a, 1), round(b, 1)) for a, b in pts], x=x, y=y, w=w, col=col); gain and fx(t, 'pen', gain, dur=round(max(.12, dur), 2)); return t + dur
def circle(name, t, cx, cy, rx, ry, dur=.55, col=L.RED, w=15, seed=1, gain=.065, tilt=-.06): return draw(name, t, L.ring_pts(cx, cy, rx, ry, seed, tilt=tilt), dur, col, w, gain=gain)
def score(t, i, who, ok, col=None):
    """a tick, a cross or a question mark for a man, in line i of the check"""
    x, y = {'L': 1337, 'R': 1597}[who], 640 + 245 * (i - .5) + 4
    if ok is None: return write('check', t, '?', x - 34, y, 190, bold=4)
    if ok: return draw('check', t, [(a * 1.0, b * 1.0) for a, b in L.TICK], .26, col or L.BLUE, 20, x - 8, y)
    draw('check', t, [(a * 1.15, b * 1.15) for a, b in L.CROSS[0]], .16, col or L.RED, 20, x, y); return draw('check', t + .20, [(a * 1.15, b * 1.15) for a, b in L.CROSS[1]], .16, col or L.RED, 20, x, y)
def ask(t, i, txt, size=168): return write('check', t, txt, 236, 640 + 245 * (i - .5) + 6, size, bold=3, cps=17)
def nap_y(row): return 196 + 152 * row
def nap(side, t, txt, row, size=150, x=150, **kw):
    """one line of a man's answers on his napkin; nine rows"""
    return write('nap' + side, t, txt, x, nap_y(row), min(size, 166), **kw)
def nap_at(side, row, dx=0.0):
    """the place of that line on the counter"""
    x, y = {'L': NL, 'R': NR}[side]; a = {'L': .087, 'R': -.087}[side]; import math; u, v = dx, NAP / 2 - nap_y(row) / NPX; return x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)
def slip(t0, lines, x=960, y=860, t1=None, size=96, gain=.060, cps=24, **kw):
    """a torn slip with handwriting on the film: lines are words or (words, time[, colour])"""
    ls, t = [], t0 + .12
    for l in lines: l = (l,) if isinstance(l, str) else l; t = l[1] if len(l) > 1 and l[1] else t; ls.append((l[0], round(t, 3), l[2] if len(l) > 2 else None)); fx(t, 'pen', gain, dur=round(max(.16, len(l[0]) / cps), 2)); t += len(l[0]) / cps + .05
    fx(t0, 'paper', .10); return over('slip', t0, t1, lines=ls, x=x, y=y, size=size, cps=cps, **kw)

exec(open(os.path.join(HERE, 'shots12.py')).read())        # build(): the shot list itself

def free_window(reel, tin, win):
    a, b = win or next(((p, q) for p, q, _ in SCENES[reel] if p <= tin + .06 < q), (tin - 1, tin + 1)); return a + .04, b - (.13 if reel in SMALL else .06)
def fit(q, sh, i, seen):
    """keeps a shot inside its own scene: starts earlier, or slows down a little; shots with the real voice are never moved"""
    need = sh['t1'] - sh['t0']; a, b = free_window(q['reel'], q['tin'], q['win']); a += sh.get('pre', 0) * q['speed']; b -= sh.get('post', 0) * q['speed']; at = f"{mmss(sh['t0'])} {q['reel']} {mmss(q['tin'])}"; tin, sp = q['tin'], q['speed']
    if not q.get('sync'):
        tin = min(max(tin, a), b)
        if tin + need * sp > b:
            t2 = max(a, b - need * sp)
            if t2 + need * sp > b + .001: sp = (b - a) / need; t2 = a
            if tin - t2 > .25 or sp < q['speed'] - .001: WARN.append(f'{at}: needs {need:.2f}s, starts {tin - t2:.2f}s earlier' + (f', speed {sp:.2f}' if sp < q['speed'] - .001 else ''))
            tin = t2
        if sp < .78 and q['speed'] >= .78: WARN.append(f'{at}: TOO SLOW {sp:.2f}')
    q['tin'], q['speed'] = round(tin, 3), round(sp, 4); q['tout'] = round(tin + need * sp, 3)
    for u, v in NEVER.get(q['reel'], []):
        if q['tout'] + .1 > m(u) and tin < m(v): WARN.append(f"{at}: FORBIDDEN PART {u}-{v}")
    for u, v, vid in USED.get(REELS[q['reel']][0], []):
        if min(q['tout'], v) - max(tin, u) > .05 and str(vid) != '12': WARN.append(f"{at}: SHOWN BEFORE in video {vid} ({mmss(u)}-{mmss(v)})")
    for p0, p1, j, r0 in seen.get(q['reel'], []):
        if min(p1, q['tout']) - max(p0, tin) > .15 and not (q['reuse'] or r0): WARN.append(f"{at}: same film as shot {j} ({mmss(p0)}-{mmss(p1)})")
    seen.setdefault(q['reel'], []).append((tin, q['tout'], i, q['reuse']))
def finish_up(end, te):
    """ends of shots and texts, film windows, strips with the place"""
    for a, b in zip(SHOTS, SHOTS[1:]): a['t1'] = b['t0']
    SHOTS[-1]['t1'] = end; bad = [(mmss(a['t0']), a['kind'], a.get('reel'), round(a['t1'] - a['t0'], 2)) for a in SHOTS if a['t1'] - a['t0'] < .30]
    if bad: raise SystemExit(f'shots out of order or too short: {bad}')
    for o in OVER:
        if o['t1'] is None: o['t1'] = next(a['t1'] for a in SHOTS if a['t0'] <= o['t0'] + .02 < a['t1'])
        if o['t1'] - o['t0'] < .4: WARN.append(f"{mmss(o['t0'])} {o['name']}: only {o['t1'] - o['t0']:.2f}s on screen")
    for i, a in enumerate(SHOTS):
        if a.get('pool'):
            p = a['pool']
            if not p['k']: continue
            n = SHOTS[i + p['k']]
            if n['kind'] != 'film': raise SystemExit(f"{mmss(a['t0'])}: no film for the coffee")
            if p['k'] > 0: n['pre'] = round(a['t1'] - p['t'], 3)
            else: n['post'] = round(p['t'] + p['d'] - a['t0'], 3)
    seen = {}; run = None
    for i, a in enumerate(SHOTS):
        if a['kind'] == 'film': fit(a, a, i, seen)
        elif a.get('pool') and not a['pool']['k']: fit(a['pool']['q'], dict(t0=a['pool']['t'], t1=a['t1']), i, seen)
    for i, a in enumerate(SHOTS):
        l = (a['tag'] if isinstance(a['tag'], tuple) else REELS[a['reel']][1:]) if a.get('tag') else None; r = a.get('tagright', False); py = a.get('tagy')
        if l and run and tuple(run['kw']['lines']) == tuple(l) and run['kw']['right'] == r and run['kw'].get('y') == py and abs(run['t1'] - a['t0']) < .01: run['t1'] = a['t1']
        elif l: run = over('label', a['t0'], a['t1'], lines=list(l), right=r, **(dict(y=py) if py else {}))
        else: run = None
    for p in ST['props'].values(): p['marks'].sort(key=lambda q: q['t'])
    for tr in list(ST['lamps'].values()) + list(ST['level'].values()): tr.sort(key=lambda q: q[0])
    FX.sort(key=lambda q: q[0]); return dict(shots=SHOTS, over=OVER, fx=FX, end=end, off=OFF, aud=AUD, end_card=te, warn=WARN)
def share(): tot = sum(a['t1'] - a['t0'] for a in SHOTS); return sum(a['t1'] - a['t0'] for a in SHOTS if a['kind'] == 'film') / tot

# ---------- subtitles ----------
def srt_time(x): ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
def sentences(txt):
    out = []
    for para in txt.strip().split('\n'):
        para = para.strip()
        if para: out += [x.strip() for x in re.split(r'(?<=[.?!:])\s+(?=[A-Z“"0-9])', para) if x.strip()]
    return out
def chunks_of(sent, maxc=84):
    if len(sent) <= maxc: return [sent]
    cut = [i.end() for i in re.finditer(r'[,;]\s', sent)]; mid = len(sent) / 2; best = min(cut, key=lambda i: abs(i - mid)) if cut else None
    if best and 18 < best < len(sent) - 18: return chunks_of(sent[:best].strip(), maxc) + chunks_of(sent[best:].strip(), maxc)
    ws = sent.split(); n = len(ws) // 2; return chunks_of(' '.join(ws[:n]), maxc) + chunks_of(' '.join(ws[n:]), maxc)
def wrap(s, w=44):
    if len(s) <= w: return [s]
    ws = s.split(); best = min(range(1, len(ws)), key=lambda i: abs(len(' '.join(ws[:i])) - len(' '.join(ws[i:])))); return [' '.join(ws[:best]), ' '.join(ws[best:])]
def subtitles():
    boxes = re.findall(r'```\n(.*?)```', open(os.path.join(VID, 'voiceover.md')).read(), re.S); cues = []
    for s in range(1, 7):
        al = AL[s]; k = 0
        for sent in sentences(boxes[s - 1]):
            for ch in chunks_of(sent):
                n = len(toks(ch))
                if n: cues.append([OFF[s] + al[k][1], OFF[s] + al[min(k + n - 1, len(al) - 1)][2], '\n'.join(wrap(ch))]); k += n
        if k != len(al): raise SystemExit(f'subtitles: part {s} has {len(al)} words, used {k}')
    cues.sort(key=lambda q: q[0])
    for a, b in zip(cues, cues[1:]): a[1] = min(max(a[1] + .25, a[0] + 1.0), b[0] - .05)
    out = os.path.join(SRC if DRAFT else VID, 'subtitles.en.srt')
    with open(out, 'w') as f:
        for i, (a, b, txt) in enumerate(cues, 1): f.write(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')
    return len(cues)

if __name__ == '__main__':
    tl = build(); n = subtitles(); mm = lambda x: f'{int(x // 60)}:{int(x % 60):02d}'; out = os.path.join(SRC if DRAFT else VID, 'chapters.txt')
    with open(out, 'w') as f: f.writelines(f'{mm(t)} {name}\n' for t, name in tl['chapters'])
    d = sorted((round(a['t1'] - a['t0'], 2), mmss(a['t0']), a.get('reel') or a['kind']) for a in SHOTS)
    print(len(SHOTS), 'shots,', len(OVER), 'overlays,', len(FX), 'sounds,', n, 'subtitles, end', mmss(tl['end']), 'end card', mmss(tl['end_card']), f'real film {share():.0%}'); print('shortest', d[:6]); print('longest', d[-10:])
    print('\n'.join(['WARNINGS:'] + WARN)); print(open(out).read())
