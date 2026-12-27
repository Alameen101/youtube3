# Video 11 edit decision list: real film from the U.S. National Archives, cut on the words (word times from data/align_0N.json), with the
# admiral's own voice from the Navy film of 1972 set into the reading three times (data/clips.json). SHOTS are the pictures, OVER are texts and
# drawings that may run across cuts, FX are sounds. Every shot carries a yellow plate with what the film really shows. Film windows are checked
# against data/scenes.json (cuts), NEVER (parts that must not be used) and channel/used_film.json (scenes shown in earlier videos).
# Also writes subtitles.en.srt and chapters.txt. Usage: python3 timeline11.py        (DRAFT=1: with the made-up reading of data/draft.py)
import os, re, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(VID))
sys.path.insert(0, os.path.join(HERE, 'data'))
from spoken import words as toks

FPS = 24; GAP = 1.55; LEAD = 0.07        # pictures change a moment before the word
DRAFT = os.environ.get('DRAFT') == '1'; DATA = os.path.join(HERE, 'data'); SRC = os.path.join(DATA, 'draft') if DRAFT else DATA
def mp3_len(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
REC = {int(k): v for k, v in json.load(open(os.path.join(SRC, 'dur.json'))).items()} if DRAFT else {s: mp3_len(os.path.join(VID, 'media', 'audio', f'0{s}.mp3')) for s in range(1, 7)}
AL = {s: [list(q) for q in json.load(open(os.path.join(SRC, f'align_0{s}.json')))['align']] for s in range(1, 7)}
SCENES = json.load(open(os.path.join(DATA, 'scenes.json'))); USED = json.load(open(os.path.join(ROOT, 'channel', 'used_film.json')))

# ---------- the admiral's real voice: where it is set into the reading ----------
CL = json.load(open(os.path.join(DATA, 'clips.json'))); CUES = {1: [('he met his chief', 'A')], 6: [('has to say to them', 'B'), ('his story about chief harrison', 'C')]}
BEFORE, AFTER = .18, .22
AUD, CLIP, DUR = {}, {}, {}          # AUD: pieces of each recording (from, to, place in the part); CLIP: place of every piece of film sound in the part
for s in range(1, 7):
    ws = [w for w, _, _ in AL[s]]; add_, start, AUD[s] = 0.0, 0.0, []
    for phrase, k in CUES.get(s, []):
        q = toks(phrase); i = next(i for i in range(len(ws)) if ws[i:i + len(q)] == q) + len(q) - 1; e, b = AL[s][i][2] - add_, (AL[s][i + 1][1] - add_ if i + 1 < len(ws) else REC[s]); cut = e + min(.32, (b - e) / 2); AUD[s].append((round(start, 3), round(cut, 3), round(start + add_, 3))); t = cut + add_ + BEFORE; ps = []
        for p in CL[k]: ps.append((p['a'], p['b'], round(t, 3))); t += p['b'] - p['a']
        CLIP[k] = dict(part=s, pieces=ps, end=round(t, 3)); more = t + AFTER - (cut + add_)
        for q_ in AL[s][i + 1:]: q_[1] = round(q_[1] + more, 3); q_[2] = round(q_[2] + more, 3)
        add_ += more; start = cut
    AUD[s].append((round(start, 3), round(REC[s], 3), round(start + add_, 3))); DUR[s] = REC[s] + add_
# a sentence of the recording that is left out (27 December): it promises two videos a week, and the channel brings one every two days. The text, and by how much the part gets shorter (84 whole pictures)
LEFT = {} if DRAFT else {2: ('There are two new videos every week, all told with real film.', 3.5)}
for s, (txt, less) in LEFT.items():
    ws = [w for w, _, _ in AL[s]]; q = toks(txt); i = next(i for i in range(len(ws)) if ws[i:i + len(q)] == q); j = i + len(q); a, b = AL[s][i - 1][2] + .20, AL[s][j][1] - .24
    AUD[s] = [(0.0, round(a, 3), 0.0), (round(b, 3), round(REC[s], 3), round(b - less, 3))]; AL[s] = AL[s][:i] + [[w, round(x - less, 3), round(y - less, 3)] for w, x, y in AL[s][j:]]; DUR[s] -= less
OFF = {1: 0.25}
for s in range(2, 7): OFF[s] = round(OFF[s - 1] + DUR[s - 1] + GAP, 3)
for k, v in CLIP.items(): v['pieces'] = [(a, b, round(OFF[v['part']] + t, 3)) for a, b, t in v['pieces']]; v['end'] = round(OFF[v['part']] + v['end'], 3)

#        archive number   the two lines on the plate
REELS = {'TR': ('83185', 'USS TRITON', '10 MAY 1960'), 'TI': ('83179', 'INSIDE USS TRITON', 'APRIL 1960'), 'AD': ('75243', 'NAVY FILM FOR CHIEFS', '1972'), 'WH': ('87955', 'WASHINGTON', 'NOVEMBER 1970'), 'LI': ('86603', 'USS LIND', '1967'),
         'HL': ('85280', 'HIGH LINE AT SEA', 'JULY 1966'), 'HM': ('84431', 'SOUTH CHINA SEA', 'MAY 1965'), 'BA': ('83577', 'USS BAYFIELD', 'NOVEMBER 1961'), 'NK': ('87858', 'NORFOLK, VIRGINIA', '21 JULY 1970'), 'AM': ('84170', 'USS AMERICA', 'JANUARY 1965'),
         'EN': ('85867', 'USS ENTERPRISE', 'MAY 1967'), 'CH': ('84047', 'USS MADDOX', 'STAGED FOR THE CAMERA, 1964'), 'DN': ('86050', 'SEABEES, DA NANG', '3 AUGUST 1966'), 'TJ': ('84044', 'USS TURNER JOY', 'AUGUST 1964'), 'CO': ('87988', 'NAVY CORPSMEN, VIETNAM', 'DECEMBER 1970'),
         'RV': ('86168', 'RIVER BOAT, VIETNAM', 'JANUARY 1968'), 'RW': ('86054', 'RIVER BOATS, VIETNAM', 'DECEMBER 1967'), 'NJ': ('86204', 'USS NEW JERSEY', 'APRIL 1968'), 'NF': ('83682', 'NORFOLK HARBOR', 'NOVEMBER 1962'), 'DO': ('84574', 'USS BRAINE', '23 JULY 1965'),
         'LB': ('84905', 'GOING ON LIBERTY', 'MARCH 1963'), 'HK': ('83619', 'HONG KONG', 'JULY 1962'), 'HP': ('86240', 'USS HALSEY POWELL', 'APRIL 1968'), 'BD': ('83921', 'USS BIDDLE', 'FEBRUARY 1964'), 'BI': ('83920', 'USS BIDDLE', 'FEBRUARY 1964'), 'GO': ('84440', 'ARMY-NAVY GAME', '1944'),
         'FA': ('85696', 'NORFOLK, VIRGINIA', '1967'), 'SU': ('83290', 'U.S. SUBMARINE', '3 MARCH 1961'), 'BG': ('83560', 'USS BLUEGILL', '1 APRIL 1962'), 'VN': ('83563', 'PATROL OFF VIETNAM', 'FEBRUARY 1962'), 'CS': ('84407', 'USS CORAL SEA', 'MAY 1965'),
         'ST': ('85961', 'STORM AT SEA', 'NOVEMBER 1967'), 'DS': ('85681', 'NEWPORT, RHODE ISLAND', '25 APRIL 1967'), 'HU': ('86610', 'USS RANDOLPH', '1967')}
HD = {'AD', 'WH'}; SMALL = set(REELS) - HD      # small reels: 60 pictures a second, the start may move a few hundredths, so these need a little more room at the end
# parts that are never shown: a staged explosion, naked children, a man who has collapsed, explosions in the water, an officer who is not a chief
NEVER = {'BA': [('1:31.0', '2:04.0')], 'CO': [('1:15.0', '1:36.5')], 'CH': [('7:22.6', '99:00.0')], 'SU': [('6:46.0', '7:12.0'), ('10:18.0', '10:46.0')]}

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
def film(t0, reel, tin, z=(1.03, 1.09), x=(.5, .5), y=(.35, .35), speed=1.0, win=None, dim=0.0, floor=40, lift=74, reuse=False, tag=True, own=False, soft=0, gain=None, night=0, fog=0, lead=LEAD, tagright=False, tagy=None):
    """own: colour balance from the shot itself, not from its reel; soft: part of the original left in; lift: how bright the middle of the picture should at least be; night: day film as night; fog: drifting fog"""
    return add(t0, 'film', lead, reel=reel, tin=m(tin), z=z, x=x, y=y, speed=speed, win=[m(q) for q in win] if win else None, dim=dim, floor=floor, lift=lift, reuse=reuse, tag=tag, **{k: v for k, v in dict(own=own, soft=soft, gain=gain, night=night, fog=fog, tagright=tagright, tagy=tagy).items() if v})
def still(t0, pic, reel, tin, z, x, y, dim=0.0, floor=40, lift=74, tag=True, tagright=False, tagy=None):
    """a clean still made from many pictures of the same shot (media/stills), with a camera move; colours come from the shot at tin"""
    return add(t0, 'still', pic=pic, reel=reel, tin=m(tin), z=z, x=x, y=y, dim=dim, floor=floor, lift=lift, tag=tag, **{k: v for k, v in dict(tagright=tagright, tagy=tagy).items() if v})
def over(name, t0, t1=None, **kw):
    """t1=None: until the end of the picture that is on screen at t0"""
    OVER.append(dict(name=name, t0=round(t0, 3), t1=None if t1 is None else round(t1, 3), kw=kw)); return OVER[-1]

# ---------- shortcuts that also place the sound ----------
WAX_, PAINT_, RED_ = (255, 212, 48), (240, 238, 230), (226, 62, 40)
def paint(lines, t1=None, x=110, y=640, size=120, gain=.105, **kw):
    """painted words: (text, time[, colour])"""
    ls = [(l[0], round(l[1], 3), l[2] if len(l) > 2 else None) for l in lines]; [fx(l[1], 'spray', gain) for l in ls]; return over('painted', ls[0][1], t1, lines=ls, x=x, y=y, size=size, **kw)
def note(t0, lines, t1=None, x=110, y=780, size=92, cps=20, gain=.075, **kw):
    """handwriting; every line is a text or (text, time)"""
    ls = [(l, None, None) if isinstance(l, str) else (l[0], round(l[1], 3), None) for l in lines]; t = t0
    for a, tt, _ in ls: t = tt or t; fx(t, 'wax', gain, dur=round(max(.18, len(a) / cps), 2)); t += len(a) / cps
    return over('written', t0, t1, lines=ls, x=x, y=y, size=size, cps=cps, **kw)
def ring(t0, cx, cy, rx, ry, t1=None, gain=.085, **kw): fx(t0, 'wax', gain, dur=.55); return over('ring', t0, t1, cx=cx, cy=cy, rx=rx, ry=ry, **kw)
def art(t0, what, x, y, t1=None, dur=.8, gain=.075, **kw): fx(t0, 'wax', gain, dur=dur); return over('art', t0, t1, what=what, x=x, y=y, **kw)
def point(t0, x0, y0, x1, y1, t1=None, gain=.075, **kw): fx(t0, 'wax', gain, dur=.5); return over('point', t0, t1, x0=x0, y0=y0, x1=x1, y1=y1, **kw)
def follow(t0, sh, what, keys, t1=None, dur=.8, gain=.075, **kw):
    """a drawing that stays on something in the film. keys: (second of the reel, x, y in 1/100 of the film picture, size in film pixels)"""
    fx(t0, 'wax', gain, dur=dur); o = over('art', t0, t1, what=what, **kw); o['keys'] = (sh, keys); return o
def flags(s, word, x=1560):
    """between part s and the next one: the bell rings and four flags go up"""
    t = last(s) + .62; b = OFF[s + 1] + AL[s + 1][0][1]; fx(t, 'halyard', .11); fx(t + .12, 'bell', .15, n=2); return over('flags', t, max(t + 1.9, b + .25), word=word, x=x)
def screen(t0, at, z=(1.0, 1.0), x=(.5, .5), y=(.5, .5), full=False, sync=True, first=False):
    """the film of 1972 on the projector screen, or filling the whole picture (full); at: second of the reel at t0. The picture follows the voice exactly."""
    sh = add(t0, 'film' if full else 'screen', reel='AD', tin=round(m(at) - (LEAD if SHOTS else 0), 3), z=z, x=x, y=y, speed=1.0, win=None, dim=0.0, floor=40, lift=74, reuse=True, tag=False, own=True, soft=.35); sh['sync'] = sync; sh['first'] = first; return sh
def words_of(k, chunks):
    """the words the admiral says, in lines for the screen: [(start, end, [(word, time), ...]), ...]"""
    al = [(w, a - p['a'] + t0, b - p['a'] + t0) for p, (_, _, t0) in zip(CL[k], CLIP[k]['pieces']) for w, a, b in p['align']]; i, out = 0, []
    for ch in chunks:
        row, i0 = [], i
        for tk in ch.split():
            n = len(toks(tk)); row.append([tk, round(al[min(i, len(al) - 1)][1], 3)]); i += n
        out.append([round(al[i0][1], 3), round(al[i - 1][2] + .45, 3), row])
    if i != len(al): raise SystemExit(f'clip {k}: {len(al)} words, {i} used')
    for a, b in zip(out, out[1:]): a[1] = min(a[1], round(b[0] - .06, 3))
    return out
SAID = {'A': ['Chief Electrician’s Mate Harrison stepped up …', '… and said: “Ensign Zumwalt,', 'there’s only two times', 'that I want to see you.', 'One is at morning quarters,', 'and the other is when I bring someone around', 'for you to put on report.”'],
        'B': ['There’s been much concern', 'about whether or not you fellows have the authority', 'to nail someone who’s obviously wearing disreputable dungarees,', 'or who has gone beyond the limits of the to-and-from rule.', 'And you certainly have', 'all the authority in the world.'],
        'C': ['He then proceeded to take me under his wing', 'and educate me …', '… And I’ll always be very grateful to him', 'for the fact that he did help me get started right.']}
SAID = {k: [q.replace('’', "'") for q in v] for k, v in SAID.items()}
def voice(k, t1=None, wave=True):
    """lamp sign, moving sound wave and the words under the screen, for one stretch of the real voice"""
    ps = CLIP[k]['pieces']; t0, e = ps[0][2], CLIP[k]['end']; env = [q for p in CL[k] for q in p['env']]; fx(t0 - .16, 'screen_on', .22); fx(t0 - .10, 'projector', .062, dur=round(e - t0 + .25, 2))
    over('lamp', t0 - .02, t1 or e + .1); over('spoken', t0 - .1, e + .3, lines=words_of(k, SAID[k]))
    if wave: over('wave', t0, t1 or e, env=env)

exec(open(os.path.join(HERE, 'shots11.py')).read())        # build(): the shot list itself

def free_window(reel, tin, win):
    a, b = win or next(((p, q) for p, q, _ in SCENES[reel] if p <= tin + .06 < q), (tin - 1, tin + 1)); return a + .04, b - (.13 if reel in SMALL else .06)
def fit(q, sh, i, seen):
    """keeps a shot inside its own scene: starts earlier, or slows down a little; shots with the real voice are never moved"""
    need = sh['t1'] - sh['t0']; a, b = free_window(q['reel'], q['tin'], q['win']); at = f"{mmss(sh['t0'])} {q['reel']} {mmss(q['tin'])}"; tin, sp = q['tin'], q['speed']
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
        if min(q['tout'], v) - max(tin, u) > .05 and str(vid) != '11': WARN.append(f"{at}: SHOWN BEFORE in video {vid} ({mmss(u)}-{mmss(v)})")
    for p0, p1, j, r0 in seen.get(q['reel'], []):
        if min(p1, q['tout']) - max(p0, tin) > .15 and not (q['reuse'] or r0): WARN.append(f"{at}: same film as shot {j} ({mmss(p0)}-{mmss(p1)})")
    seen.setdefault(q['reel'], []).append((tin, q['tout'], i, q['reuse']))
def finish_up(end, te):
    """ends of shots and texts, film windows, plates"""
    for a, b in zip(SHOTS, SHOTS[1:]): a['t1'] = b['t0']
    SHOTS[-1]['t1'] = end; bad = [(mmss(a['t0']), a['reel'], mmss(a['tin']), round(a['t1'] - a['t0'], 2)) for a in SHOTS if a['t1'] - a['t0'] < .35]
    if bad: raise SystemExit(f'shots out of order or too short: {bad}')
    for o in OVER:
        if o['t1'] is None: o['t1'] = next(a['t1'] for a in SHOTS if a['t0'] <= o['t0'] + .02 < a['t1'])
        if o['t1'] - o['t0'] < .4: WARN.append(f"{mmss(o['t0'])} {o['name']}: only {o['t1'] - o['t0']:.2f}s on screen")
    seen = {}; run = None
    for i, a in enumerate(SHOTS):
        if a['kind'] in ('film', 'screen'): fit(a, a, i, seen)
    for o in OVER:
        if o['name'] == 'spoken': o['kw']['full_pic'] = [(s['t0'], s['t1']) for s in SHOTS if s['kind'] == 'film' and s['t0'] < o['t1'] and s['t1'] > o['t0']]
        if 'keys' not in o: continue
        sh, ks = o.pop('keys'); tr = []
        for r, x, y, s in ks:
            tt = sh['t0'] + (m(r) - sh['tin']) / sh['speed']; u = min(1, max(0, (tt - sh['t0']) / (sh['t1'] - sh['t0']))); z, vx, vy = (sh[k][0] + (sh[k][1] - sh[k][0]) * u for k in ('z', 'x', 'y')); cw, ch = 1440 / z, 810 / z; k = 1920 / cw; tr.append((round(tt, 3), round((x * 14.4 - (1440 - cw) * vx) * k, 1), round((y * 10.8 - (1080 - ch) * vy) * k, 1), round(s * k, 4)))
        o['kw']['track'] = tr
    for i, a in enumerate(SHOTS):
        l = (a['tag'] if isinstance(a['tag'], tuple) else REELS[a['reel']][1:]) if a['tag'] else None; r = a.get('tagright', False); py = a.get('tagy')
        if l and run and tuple(run['kw']['lines']) == tuple(l) and run['kw']['right'] == r and run['kw'].get('y') == py and abs(run['t1'] - a['t0']) < .01: run['t1'] = a['t1']
        elif l: run = over('plate', a['t0'], a['t1'], lines=list(l), right=r, **(dict(y=py) if py else {}))
        else: run = None
    for o in [o for o in OVER if o['name'] == 'through']:        # walking through the door: its own plate stays until we are in the room
        ps = [q for q in OVER if q['name'] == 'plate']; before = [q for q in ps if abs(q['t1'] - o['t0']) < .1]; after = [q for q in ps if abs(q['t0'] - o['t0']) < .1]
        for q in before: q['t1'] = round(o['t1'] - .15, 3)
        for q in after: q['t0'] = round(o['t1'] - .03, 3)
    FX.sort(key=lambda q: q[0]); return dict(shots=SHOTS, over=OVER, fx=FX, end=end, off=OFF, aud=AUD, clip=CLIP, end_card=te, warn=WARN)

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
    for s, (txt, _) in LEFT.items(): assert boxes[s - 1].count(txt) == 1; boxes[s - 1] = boxes[s - 1].replace(txt, '')
    for s in range(1, 7):
        al = AL[s]; k = 0
        for sent in sentences(boxes[s - 1]):
            for ch in chunks_of(sent):
                n = len(toks(ch))
                if n: cues.append([OFF[s] + al[k][1], OFF[s] + al[min(k + n - 1, len(al) - 1)][2], '\n'.join(wrap(ch))]); k += n
        if k != len(al): raise SystemExit(f'subtitles: part {s} has {len(al)} words, used {k}')
    for k in CLIP:
        for i, (a, b, row) in enumerate(words_of(k, SAID[k])): cues.append([a, b - .3, '\n'.join(wrap(('[Admiral Zumwalt, 1972] ' if i == 0 else '') + ' '.join(w for w, _ in row), 52))])
    cues.sort(key=lambda q: q[0])
    for a, b in zip(cues, cues[1:]): a[1] = min(max(a[1] + .25, a[0] + 1.0), b[0] - .05)
    out = os.path.join(SRC if DRAFT else VID, 'subtitles.en.srt')
    with open(out, 'w') as f:
        for i, (a, b, txt) in enumerate(cues, 1): f.write(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')
    return len(cues)

if __name__ == '__main__':
    tl = build(); n = subtitles(); mm = lambda x: f'{int(x // 60)}:{int(x % 60):02d}'; out = os.path.join(SRC if DRAFT else VID, 'chapters.txt')
    with open(out, 'w') as f: f.writelines(f'{mm(t)} {name}\n' for t, name in tl['chapters'])
    d = sorted((round(a['t1'] - a['t0'], 2), mmss(a['t0']), a['reel']) for a in SHOTS)
    print(len(SHOTS), 'shots,', len(OVER), 'overlays,', len(FX), 'sounds,', n, 'subtitles, end', mmss(tl['end']), 'end card', mmss(tl['end_card'])); print('shortest', d[:6]); print('longest', d[-10:])
    print('\n'.join(['WARNINGS:'] + WARN)); print(open(out).read())
