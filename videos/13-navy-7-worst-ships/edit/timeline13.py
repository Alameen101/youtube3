# Video 13 edit decision list. Three worlds take turns: a foggy Navy pier at night with seven berths (pier13.py), a board with number plates and black
# cap ribbons (look13.py), and real film from the U.S. National Archives, all cut on the words (word times from data/align_0N.json). Long pauses of the
# reading are shortened, and after every question there is time to think (THINK). SHOTS are the pictures, OVER lies on top of them, FX are sounds.
# Film windows are checked against data/scenes.json (cuts), NEVER (parts that must not be used) and channel/used_film.json (shown before).
# Also writes subtitles.en.srt and chapters.txt. Usage: python3 timeline13.py
import os, re, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(VID))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'data'))
from spoken import words as toks
import look13 as L
from pier13 import morse

FPS = 24; GAP = .85; LEAD = 0.07        # pictures change a moment before the word
MAXP = .44                              # longer pauses of the reading are shortened to this, unless THINK says something else
DRAFT = os.environ.get('DRAFT') == '1'; DATA = os.path.join(HERE, 'data'); SRC = os.path.join(DATA, 'draft') if DRAFT else DATA
def mp3_len(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
REC = {int(k): v for k, v in json.load(open(os.path.join(SRC, 'dur.json'))).items()} if DRAFT else {s: mp3_len(os.path.join(VID, 'media', 'audio', f'0{s}.mp3')) for s in range(1, 7)}
AL = {s: [list(q) for q in json.load(open(os.path.join(SRC, f'align_0{s}.json')))['align']] for s in range(1, 7)}
SCENES = json.load(open(os.path.join(DATA, 'scenes.json'))); USED = json.load(open(os.path.join(ROOT, 'channel', 'used_film.json')))

# ---------- time to think: so long should the pause after these words be (seconds) ----------
THINK = {1: [('a g e r', .62), ("she's number one", .62), ('for that wait', .5), ('a o', 2.2)], 2: [('a p a', 2.2), ('l s t', 2.2), ('one morning it does', .95), ("it's quiet", 1.05), ('on both sides', .85)],
         3: [('a e', 2.1), ("wasn't a drill", .75), ('nobody ever told them', .85), ('welcome aboard', 1.05), ('that close', .62)], 4: [('m s o', 2.2), ('knock on her side', 1.30), ("that's wood", .75)],
         5: [("this time you've won", .95), ('a p b', 2.2), ('you hear a thump', .50), ('not far from your head', 1.0), ('then another one', 1.25), ('sleep well', .9)], 6: [('a g e r', 1.5), ('for the army', .62), ('that was the message', .85), ('from hawaii', .70), ("and hers isn't", .85)]}
THINK[1] = [q for q in THINK[1] if q[0] != 'for that wait']
AUD, DUR = {}, {}          # AUD: pieces of each recording (from, to, place in the part)
for s in range(1, 7):
    ws = [w for w, _, _ in AL[s]]; want = {}
    for ph, sec, *nth in THINK.get(s, []):
        q = toks(ph); hits = [i for i in range(len(ws)) if ws[i:i + len(q)] == q]
        if not hits: raise SystemExit(f'part {s}: {ph!r} is not in the reading')
        want[hits[(nth or [1])[0] - 1] + len(q) - 1] = sec
    start, AUD[s], shift, new = 0.0, [], 0.0, [list(q) for q in AL[s]]
    for i in range(len(ws) - 1):
        e, b = AL[s][i][2], AL[s][i + 1][1]; gap = b - e; goal = want.get(i, min(gap, MAXP))
        if abs(goal - gap) > .03:
            if goal > gap: u = v = e + min(.34, gap / 2)                                  # silence is put in
            else: u = e + goal * .55; v = b - goal * .45                                  # the middle of the pause is taken out
            AUD[s].append((round(start, 3), round(u, 3), round(start + shift, 3))); shift += goal - gap; start = v
        new[i + 1][1] = round(b + shift, 3); new[i + 1][2] = round(AL[s][i + 1][2] + shift, 3)
    AUD[s].append((round(start, 3), round(REC[s], 3), round(start + shift, 3))); AL[s] = new; DUR[s] = REC[s] + shift
OFF = {1: 0.30}
for s in range(2, 7): OFF[s] = round(OFF[s - 1] + DUR[s - 1] + GAP, 3)

#        archive number   ship or place, date: woven on the ribbon
REELS = {'SK': ('83019', 'USS SKATE', '1959'), 'FO': ('91942', 'OLD SHIPS FOR SCRAP', '1926'), 'MB': ('75544', 'RESERVE FLEET, SAN DIEGO', 'MARCH 1951'), 'PC': ('84767', 'CREW OF USS PYRO', '10 DEC 1965'), 'SB': ('23929', 'U.S. NAVY', '1950'),
         'R2': ('86702', 'USS HARNETT COUNTY', 'VIETNAM, 1967'), 'R3': ('86683', 'USS HARNETT COUNTY', 'VIETNAM, 1967'), 'R1': ('86673', 'RIVER PATROL, VIETNAM', '1967'), 'R0': ('86706', 'USS HARNETT COUNTY', 'VIETNAM, 1967'), 'R8': ('86678', 'RIVER PATROL, VIETNAM', '1967'),
         'BB': ('86521', 'BEANS, BULLETS AND BLACK OIL', '1968'), 'HA': ('84434', 'USS HASSAYAMPA', '25 MAY 1965'), 'TO': ('80601', 'USS TOLOVANA', '1950s'), 'BR': ('86142', 'USS BRADLEY', '1960s'), 'KH': ('85180', 'USS KITTY HAWK', '13 MAY 1966'),
         'BF': ('84619', 'USS BAYFIELD', 'SEPTEMBER 1965'), 'B4': ('87416', 'USS BAYFIELD, UTAH BEACH', 'JUNE 1944'), 'WC': ('87783', 'USS WALDO COUNTY', '1969'), 'LS': ('79357', 'LANDING SHIPS AT SEA', '1945'), 'WA': ('85031', 'USS WASHOE COUNTY', 'MARCH 1966'),
         'BI': ('83920', 'USS BIDDLE', 'FEBRUARY 1964'), 'PY': ('84415', 'USS PYRO', 'MAY 1965'), 'CS': ('84410', 'USS CORAL SEA', '10 MAY 1965'), 'HE': ('84581', 'USS HENDERSON', 'AUGUST 1965'), 'WO': ('80444', 'A NEW MINESWEEPER', 'JULY 1952'),
         'EN': ('85617', 'USS ENTERPRISE', '28 MARCH 1967'), 'LO': ('85118', 'USS LOYALTY', '17 APRIL 1966'), 'PH': ('86839', 'EXERCISE OFF KOREA', 'NOVEMBER 1968'), 'NU': ('86625', 'USS NUECES', 'SEPTEMBER 1968'), 'BE': ('85655', 'USS BENEWAH', '23 APRIL 1967'),
         'K4': ('32934', 'CREW OF USS PUEBLO', '23 DEC 1968'), 'K2': ('32932', 'CREW OF USS PUEBLO', '23 DEC 1968'), 'LI': ('86848', 'CREW OF USS PUEBLO', 'DECEMBER 1968')}
HD, TV = set(), set(); SMALL = set(REELS)
NEVER = {'BF': [('3:46.0', '4:22.5'), ('6:13.0', '6:22.6')], 'R1': [('6:18.0', '9:59.0')], 'NU': [('8:18.0', '12:00.0')], 'CS': [('3:45.0', '3:47.0')]}      # people being searched or held, patients, a spoiled part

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
def film(t0, reel, tin, z=(1.03, 1.09), x=(.5, .5), y=(.40, .40), speed=1.0, win=None, dim=0.0, floor=40, lift=74, reuse=False, tag=True, own=False, soft=0, gain=None, lean=None, shake=None, night=0, lead=LEAD, tagright=False, tagy=None):
    """own: colour balance from the shot itself, not from its reel; soft: part of the original left in; lift: how bright the middle of the picture should at least be; lean: [(time, degrees)] the ship rolls; shake: times of a blow; night: 0..1 darker and bluer"""
    return add(t0, 'film', lead, reel=reel, tin=m(tin), z=z, x=x, y=y, speed=speed, win=[m(q) for q in win] if win else None, dim=dim, floor=floor, lift=lift, reuse=reuse, tag=tag, **{k: v for k, v in dict(own=own, soft=soft, gain=gain, lean=lean, shake=shake, night=night, tagright=tagright, tagy=tagy).items() if v})
def over(name, t0, t1=None, **kw):
    """t1=None: until the end of the picture that is on screen at t0"""
    OVER.append(dict(name=name, t0=round(t0, 3), t1=None if t1 is None else round(t1, 3), kw=kw)); return OVER[-1]
def next_word(t):
    """when the voice goes on after t"""
    return next(OFF[s] + a for s in range(1, 7) for _, a, _ in AL[s] if OFF[s] + a > t + .05)

# ---------- the pier ----------
WALK = 61 / 24          # so long does somebody walk before the last picture of the walk
def state(num, phrase, stop, nth=1, word=None, tw=None, until=None, lamp=None, code=True, gain=1.0, **kw):
    """what happens at a berth: the lamp above the banner, the letters with the voice, the same letters in Morse code from the ship's lamp until the answer comes"""
    n = len(phrase.split()); tl = [c(phrase, nth, w=i) for i in range(n)]; L_ = phrase.upper().split(); s = dict(num=num, n=n, stop=round(stop, 3), lamp=round(lamp if lamp is not None else stop + .06, 3), let=[(round(a - .04, 3), q) for a, q in zip(tl, L_)], **kw); fx(s['lamp'], 'relay', .20 * gain)
    if code:
        room_ = (until or tw or tl[-1] + 2.4) - .30 - tl[0]; one = morse(L_, 1.0)[-1][1]; k = 2 if 2 * one + 7 <= room_ / .095 else 1; u = min(.15, max(.088, room_ / (k * one + 7 * (k - 1)))); s['sig'] = [(round(tl[0] + j * (one + 7) * u + a, 3), round(tl[0] + j * (one + 7) * u + b, 3)) for j in range(k) for a, b in morse(L_, u)]
        for a, b in s['sig']: fx(a, 'shutter', .085 * gain); fx(b, 'shutter', .045 * gain)
    if word: s['word'] = (round(tw, 3), word); fx(tw, 'canvas', .16 * gain)
    return s
def pier(t0, name, s, fn='berth', lead=LEAD):
    """fn: approach (the way there, then the berth), berth, wide, knock, river, gone"""
    sh = add(t0, 'pier', lead, fn=fn, name=name, s=s)
    if fn == 'approach':
        for k in range(5):
            tt = s['stop'] - WALK + k / 1.75
            if tt > sh['t0'] - .06: fx(max(tt, sh['t0']), 'boot', .20 * (.93 ** k))
    return sh

# ---------- the board, the ribbons, the photos ----------
BOARD = {}
def board(t0, cam, lead=LEAD, light=1.0): return add(t0, 'board', lead, cam=[(round(q[0], 3), *q[1:]) for q in cam], rows=BOARD, light=light)
def put(k, key, txt, on, off=None, gain=.20):
    """plates drop on line k of the board (0 = berth 7): key 'let' or 'num', on: a time for every plate"""
    BOARD.setdefault(k, {}).setdefault(key, []).append((txt, [round(a, 3) for a in on]) if key == 'let' else (txt, [round(a, 3) for a in on], None if off is None else round(off, 3))); [fx(a - .01, 'plate', gain) for a in on]
def mark(t0, k, phrase, txt, nth=1, end=None):
    """the mark for a ship: the camera is at the right side of her line, two plates drop with the words, then it goes back a little so that the marks above can be compared"""
    z = L.ROWS[k]; a, b = c(phrase, nth, w=0), c(phrase, nth, w=2); put(k, 'num', txt, [a + .12, b + .10], gain=.24); return board(t0, [(t0 - .1, .56, z + .02, 1.50), (b + .15, .54, z + .05, 1.56), (b + 2.4, .44, z + .16, 2.1)])
def names(t0, rows, lead=LEAD, **kw): fx(t0, 'silk', .10, dur=1.1); return add(t0, 'names', lead, rows=rows, **kw)
def wall(t0, lists, lead=LEAD, **kw): fx(t0, 'silk', .10, dur=1.1); return add(t0, 'wall', lead, lists=lists, **kw)
def photo(t0, name, cam, tag=None, lead=LEAD): return add(t0, 'photo', lead, name=name, cam=[(round(q[0], 3), *q[1:]) for q in cam], tag=tag or False)
def ribbon(t, d=.55, gain=.12): fx(t, 'silk', gain, dur=d)


exec(open(os.path.join(HERE, 'shots13.py')).read())        # build(): the shot list itself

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
        if min(q['tout'], v) - max(tin, u) > .05 and str(vid) != '13': WARN.append(f"{at}: SHOWN BEFORE in video {vid} ({mmss(u)}-{mmss(v)})")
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
    seen = {}; run = None
    for i, a in enumerate(SHOTS):
        if a['kind'] == 'film': fit(a, a, i, seen)
    for i, a in enumerate(SHOTS):
        l = (a['tag'] if isinstance(a['tag'], tuple) else REELS[a['reel']][1:]) if a.get('tag') else None; r = a.get('tagright', False); py = a.get('tagy')
        if l and run and tuple(run['kw']['lines']) == tuple(l) and run['kw']['right'] == r and run['kw'].get('y') == py and abs(run['t1'] - a['t0']) < .01: run['t1'] = a['t1']
        elif l: run = over('label', a['t0'], a['t1'], lines=list(l), right=r, **(dict(y=py) if py else {}))
        else: run = None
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
