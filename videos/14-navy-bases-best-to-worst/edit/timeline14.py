# Video 14 edit decision list. Ten postcards fall on a table (table14.py), real film from the U.S. National Archives plays inside their letters and opens (film14.py),
# between them our own moving drawings (scenes14.py, toys14.py): all cut on the words (word times from data/align_0N.json). Long pauses of the reading are
# shortened, and there is time to think after the questions (THINK). SHOTS are the pictures, OVER lies on top of them, FX are sounds.
# Film windows are checked against data/scenes.json (cuts), NEVER (parts that must not be used) and channel/used_film.json (shown before).
# Also writes subtitles.en.srt and chapters.txt. Usage: python3 timeline14.py      DRAFT=1: word times of data/draft, before the recordings are there
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(VID))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'data'))
from spoken import words as toks
FPS = 24; GAP = .60; LEAD = .07         # pictures change a moment before the word
MAXP = .28                              # longer pauses of the reading are shortened to this, unless THINK says something else
DRAFT = os.environ.get('DRAFT') == '1'; DATA = os.path.join(HERE, 'data'); SRC = os.path.join(DATA, 'draft') if DRAFT else DATA
def mp3_len(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
REC = {int(k): v for k, v in json.load(open(os.path.join(SRC, 'dur.json'))).items()} if DRAFT else {s: mp3_len(os.path.join(VID, 'media', 'audio', f'0{s}.mp3')) for s in range(1, 7)}
AL = {s: [list(q) for q in json.load(open(os.path.join(SRC, f'align_0{s}.json')))['align']] for s in range(1, 7)}
SCENES = json.load(open(os.path.join(DATA, 'scenes.json'))); USED = json.load(open(os.path.join(ROOT, 'channel', 'used_film.json')))

# ---------- so long should the pause after these words be (seconds) ----------
THINK = {
    1: [('would you take it', .80), ('got exactly that', .55), ('he saw the place', .60), ('a saying about it', .40), ('no grass', .45), ('no trees', .45), ('no girls', .75), ('the others yet', .85), ('where tom was standing', .45), ("wasn't done with him", .80),
        ('the mailbox every day', 1.00), ('hear from you', .70), ('write home subscribe', .55), ('need a stamp', .80), ('where we put it', .90), ('number one hawaii', 1.05), ('paid for it', .35), ('who sold the film', .75), ('the plane go back', 1.70), ('you got to stay', .80), ('you lie', .95), ('dear mom', .40), ('send money', .95)],
    2: [('nine to go', .40), ('home for christmas', .60), ('rota in spain', 1.05), ('wonder bread', .80), ('here is the flag', .55), ('he says yes', 1.30), ('dear mom', .40), ("don't tell dad", .90), ('naples in italy', 1.05), ('beans ten', .50), ('your own backyard', .60), ('and round', .70), ('of a volcano', 1.00), ('so far', 1.05), ('watched the mountain', .80),
        ('dear mom', .40, 2), ("don't worry", .90), ('key west in florida', 1.05), ('eleven times', .80), ('president drove by', .90), ('last duty station', .55), ('at nineteen', .80), ('dear mom', .40, 3), ('came to visit', .70)],
    3: [('norfolk virginia', 1.05), ('even this', 1.70), ('up in norfolk', .60), ('only number five', .70), ('because of a sign', .60), ('off the grass', .95), ('comes first', .35), ('the dog', .85), ('there at all', .45), ("didn't find one", .60), ('on which street', 1.50), ('dear mom', .40), ('walk on it', .90), ("or in your dad's", 1.00), ('link is below', .80), ('it goes downhill', 1.10)],
    4: [('in the philippines', 1.05), ('so is she', .75), ('came to visit', .60), ('sent her back', .80), ("couldn't be done", .50), ('into the bay', 1.60), ('dear mom', .40), ('to get fixed', .90), ('number seven china lake', 1.15), ('your fishing rod', .70), ('for the water', 3.00), ('one ship on it', .80), ('navy doing here', .90), ('doing here that', 2.60), ('went to lunch', .85), ('dear mom', .40, 2), ('no fish yet', .80)],
    5: [('number eight midway', 1.15), ('near anything', .50), ('them gooney birds', .85), ('washington state', .50), ('fourteen came back', .45), ('in ten days', .60), ('back to midway', .85), ('home from vietnam', .80), ('you were on midway', .95), ('new boyfriend', .90), ('dear mom', .40), ("it's the birds", 1.50), ('argentia in newfoundland', 1.15), ("won't find it", 1.70), ('canada has more', .50), ('look for russians', .55), ('home was gone', .95), ('dear mom', .40, 2), ('of the view', 1.20)],
    6: [('the geographic area', .80), ('number ten adak', 1.20), ('forty men', .60), ('no grass', .42), ('no trees', .42), ('no girls', .80), ('not quite true', .50), ('adak national forest', 1.00), ('counted sixteen trees', .45), ('every one of them', .70), ("didn't take long", 1.20), ('then the rain', .60), ('more rainy days', .50), ("that's our number one", .95), ('about the rain', .80), ('same rock', .30), ('wife with him', .60), ('talked about it', .80),
        ("he'd made it", .80), ('his next orders', 1.60), ('next orders vietnam', 1.50), ('stayed on it', .95), ("he doesn't say", .45), ('story he wrote', 1.30), ('first card home say', .60), ("we'll wait", 1.60), ('ever stationed you wrote', .60), ('tell us', .80), ('write home subscribe', .90)]}
TIGHT = .66; LONG = {'for the water', 'doing here that', 'the plane go back', 'even this', 'into the bay', 'send money', "don't tell dad", "don't worry", 'walk on it', 'to get fixed', 'no fish yet', 'of the view'}      # all pauses a little shorter, only these stay as they are (a joke needs a moment)
AUD, DUR = {}, {}          # AUD: pieces of each recording (from, to, place in the part)
for s in range(1, 7):
    ws = [w for w, _, _ in AL[s]]; want = {}
    for ph, sec, *nth in THINK.get(s, []):
        q = toks(ph); hits = [i for i in range(len(ws)) if ws[i:i + len(q)] == q]
        if len(hits) < (nth or [1])[0]: raise SystemExit(f'part {s}: {ph!r} is not in the reading')
        want[hits[(nth or [1])[0] - 1] + len(q) - 1] = sec if ph in LONG else max(.30, sec * TIGHT)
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
for s in range(2, 7): OFF[s] = round(OFF[s - 1] + AL[s - 1][-1][2] + GAP - AL[s][0][1] + {2: .30, 3: .25, 5: .25, 6: .45}.get(s, 0), 3)          # every part starts GAP after the last word of the part before, a little later after a joke

#        archive number   place, date: on the paper strip
REELS = {'AD': ('2954', 'THE SAME PLACE', '1943'), 'AC': ('2955', 'THE ALEUTIANS', '1943'), 'AM': ('78850', 'ADAK, ALASKA', '1943'), 'HU': ('85523', 'WAIKIKI, HAWAII', 'DECEMBER 1966'), 'HO': ('32670', 'HONOLULU AIRPORT', 'APRIL 1969'), 'RO': ('84630', 'ROTA, SPAIN', 'AUGUST 1965'),
         'NA': ('84497', 'NAPLES, ITALY', 'JULY 4, 1965'), 'VE': ('85769', 'NAPLES, ITALY', '1967'), 'SY': ('84406', 'USS SYLVANIA, NAPLES', '1965'), 'KW': ('83701', 'KEY WEST, FLORIDA', 'NOVEMBER 1962'), 'NO': ('86825', 'NORFOLK, VIRGINIA', 'OCTOBER 24, 1968'), 'SU': ('83987', 'SUBIC BAY', 'MAY 1964'),
         'CU': ('85387', 'CUBI POINT, SUBIC BAY', 'AUGUST 1966'), 'CM': ('84469', 'CUBI POINT, SUBIC BAY', '1965'), 'CL': ('87961', 'CHINA LAKE, CALIFORNIA', 'JUNE 7, 1963'), 'MB': ('80066', 'MIDWAY', '1945'), 'MN': ('87299', 'MIDWAY', 'JUNE 8, 1969'), 'AR': ('83263', 'ARGENTIA, NEWFOUNDLAND', 'SEPTEMBER 1960'),
         'SD': ('86353', 'SAN DIEGO', 'JUNE 1968'), 'YO': ('85272', 'YOKOSUKA, JAPAN', 'JULY 1966'), 'VN': ('86672', 'VIETNAM', '1967'),
         'OR': ('85461', 'USS ORISKANY', 'OCTOBER 1966')}
SMALL = set(REELS) - {'AD', 'AC'}
STILLS = [('80066', 46.0), ('83263', 281.0)]      # pictures made from one moment of a film (the signs of Gooneyville and Argentia), for channel/used_film.py
NEVER = {'AD': [('0:41.8', '1:56.5'), ('0:00.0', '0:08.0')], 'VN': [('1:39.5', '3:23.7')], 'CL': [('3:31.6', '3:51.7')], 'HO': [('0:00.0', '16:58.0')]}      # bombs, people being searched, fire bombs, film that the Army took elsewhere

PART = 1
def c(phrase, nth=1, w=0, d=0.0, s=None, end=False):
    """time of word w of the nth occurrence of the phrase in the current part; end: when that word is over"""
    s = s or PART; ws = [x[0] for x in AL[s]]; q = toks(phrase); hits = 0
    for i in range(len(ws) - len(q) + 1):
        if ws[i:i + len(q)] == q:
            hits += 1
            if hits == nth: return round(OFF[s] + AL[s][i + w][2 if end else 1] + d, 3)
    raise SystemExit(f'cue not found in part {s}: {phrase!r} ({nth})')
def e(phrase, nth=1, d=0.0, s=None): return c(phrase, nth, w=len(toks(phrase)) - 1, d=d, s=s, end=True)      # the end of the last word
def last(s): return OFF[s] + AL[s][-1][2]
SHOTS, OVER, FX, WARN, TUNES = [], [], [], [], []
def fx(t, name, gain=1.0, **kw): FX.append([round(t, 3), name, gain, kw])
def mmss(x): return f'{int(x // 60)}:{x % 60:05.2f}'
def m(x):
    """'5:19.2' -> seconds"""
    if isinstance(x, (int, float)): return float(x)
    a, b = x.split(':'); return int(a) * 60 + float(b)
def rd(v): return [[round(x, 3) if isinstance(x, float) else x for x in q] for q in v]
def add(t0, kind, lead=LEAD, **kw):
    sh = dict(t0=round(max(0.0, t0 - (lead if SHOTS else 0)), 3), kind=kind, **{k: v for k, v in kw.items() if v is not None}); SHOTS.append(sh); return sh
GRADE = {**{k: dict(own=True, sat=v) for k, v in dict(SU=.8, CL=.75, OR=.85, YO=.75, SD=.8, VN=.7, HO=.85, CU=.75, NO=.7, AR=.8, MB=.7).items()}, 'RO': dict(sat=.85, sky=1.0)}; GRADE['CL']['sky'] = GRADE['AR']['sky'] = 1.0          # these reels look natural only when every scene gets its own levels
def clip(reel, tin, z=(1.03, 1.09), x=.5, y=.40, speed=1.0, win=None, **kw):
    """a piece of archive film: z, x, y = zoom and place of the 16:9 piece in the 4:3 picture, one number or (from, to)"""
    kw = {**GRADE.get(reel, {}), **kw}; return dict(reel=reel, tin=m(tin), speed=speed, win=[m(q) for q in win] if win else None, z=z, x=x, y=y, **{k: v for k, v in kw.items() if v is not None})
def film(t0, reel, tin, z=(1.03, 1.09), x=.5, y=.40, speed=1.0, win=None, tag=True, lead=LEAD, right=False, ly=None, reuse=False, fog=None, rain=None, white=None, pen=None, blur=None, late=None, **kw):
    """archive film in the whole picture; kw: floor, lift, soft, gain, own, sat, dim, turn (film14.py)"""
    return add(t0, 'film', lead, q=clip(reel, tin, z, x, y, speed, win, **kw), tag=tag, right=right or None, ly=ly, late=late, reuse=reuse or None, fog=fog and rd(fog), rain=rain and rd(rain), white=white, pen=pen, blur=blur)
def over(name, t0, t1=None, **kw): OVER.append(dict(name=name, t0=round(t0, 3), t1=None if t1 is None else round(t1, 3), kw=kw)); return OVER[-1]
def says(phrase, nth=1, s=None, early=.05):
    """the words of a sentence with the time when they are spoken, for the handwriting"""
    txt = re.findall(r'[^\s]+', phrase); n = [len(toks(w)) for w in txt]; out = []; k = 0
    for w, q in zip(txt, n): a = c(phrase, nth, w=k, s=s); b = c(phrase, nth, w=k + q - 1, s=s, end=True); out.append((w, round(a - early, 3), round(max(b, a + .12), 3))); k += q
    return out
def pen(font, ink, rows, seed=1, **kw):
    """rows = [(x, y, size, [(word, start, end)])]"""
    return dict(name=font, ink=ink, lines=[[x, y, size, [list(w) for w in ws]] for x, y, size, ws in rows], seed=seed, **kw)
exec(open(os.path.join(HERE, 'shots14.py')).read()) if os.path.exists(os.path.join(HERE, 'shots14.py')) else None        # build(): the shot list itself

def window(q):
    a, b = q['win'] or next(((p, r) for p, r, _ in SCENES[q['reel']] if p <= q['tin'] + .06 < r), (q['tin'] - 1, q['tin'] + 1)); return a + .04, b - (.13 if q['reel'] in SMALL else .06)
def fit(sh, i, seen):
    """keeps a shot inside its own scene: starts earlier, or slows down a little"""
    q = sh['q']; need = sh['t1'] - sh['t0']; a, b = window(q); at = f"{mmss(sh['t0'])} {q['reel']} {mmss(q['tin'])}"; tin, sp = min(max(q['tin'], a), b), q['speed']
    if tin + need * sp > b:
        t2 = max(a, b - need * sp)
        if t2 + need * sp > b + .001: sp = (b - a) / need; t2 = a
        if tin - t2 > .25 or sp < q['speed'] - .001: WARN.append(f'{at}: needs {need:.2f}s, starts {tin - t2:.2f}s earlier' + (f', speed {sp:.2f}' if sp < q['speed'] - .001 else ''))
        tin = t2
    if sp < .70 and q['speed'] >= .70: WARN.append(f'{at}: TOO SLOW {sp:.2f}')
    q['tin'], q['speed'] = round(tin, 3), round(sp, 4); q['tout'] = round(tin + need * sp, 3)
    for u, v in NEVER.get(q['reel'], []):
        if q['tout'] + .1 > m(u) and tin < m(v): WARN.append(f'{at}: FORBIDDEN PART {u}-{v}')
    for u, v, vid in USED.get(REELS[q['reel']][0], []):
        if min(q['tout'], v) - max(tin, u) > .05 and str(vid) != '14': WARN.append(f'{at}: SHOWN BEFORE in video {vid} ({mmss(u)}-{mmss(v)})')
    for p0, p1, j, r0 in seen.get(q['reel'], []):
        if min(p1, q['tout']) - max(p0, tin) > .15 and not (sh.get('reuse') or r0): WARN.append(f'{at}: same film as shot {j} ({mmss(p0)}-{mmss(p1)})')
    seen.setdefault(q['reel'], []).append((tin, q['tout'], i, sh.get('reuse')))
def finish_up(end, te, chapters):
    """ends of shots and texts, film windows, paper strips with place and year"""
    for a, b in zip(SHOTS, SHOTS[1:]): a['t1'] = b['t0']
    SHOTS[-1]['t1'] = round(end, 3); bad = [(mmss(a['t0']), a['kind'], round(a['t1'] - a['t0'], 2)) for a in SHOTS if a['t1'] - a['t0'] < .30]
    if bad: raise SystemExit(f'shots out of order or too short: {bad}')
    for o in OVER:
        if o['t1'] is None: o['t1'] = next(a['t1'] for a in SHOTS if a['t0'] <= o['t0'] + .02 < a['t1'])
        if o['t1'] - o['t0'] < .4: WARN.append(f"{mmss(o['t0'])} {o['name']}: only {o['t1'] - o['t0']:.2f}s on screen")
    seen = {}; run = None
    for i, a in enumerate(SHOTS):
        if a.get('q'): fit(a, i, seen)
    for a in SHOTS:
        t = a.get('tag'); l = (t if isinstance(t, (tuple, list)) else REELS[a['q']['reel']][1:]) if t else None; r, y = a.get('right', False), a.get('ly')
        if l and run and run['kw']['lines'] == list(l) and run['kw']['right'] == r and run['kw'].get('y') == y and abs(run['t1'] - a['t0']) < .01 and not a.get('late'): run['t1'] = a['t1']
        elif l: run = over('label', max(a['t0'], a.get('late') or 0), a['t1'], lines=list(l), right=r, **(dict(y=y) if y else {}))
        else: run = None
    FX.sort(key=lambda q: q[0]); return dict(shots=SHOTS, over=OVER, fx=FX, tunes=TUNES, end=end, off=OFF, aud=AUD, end_card=te, warn=WARN, chapters=chapters)
def share(): tot = sum(a['t1'] - a['t0'] for a in SHOTS); return sum(a['t1'] - max(a['t0'], (a.get('open') or [a['t0']])[-1]) for a in SHOTS if a['kind'] in ('film', 'note') or a.get('open')) / tot

# ---------- subtitles ----------
def srt_time(x): ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
def sentences(txt):
    out = []
    for para in txt.strip().split('\n'):
        if para.strip(): out += [x.strip() for x in re.split(r'(?<=[.?!:])(?<!U\.S\.)\s+(?=[A-Z“"0-9])', para.strip()) if x.strip()]
    return out
def chunks_of(sent, maxc=84):
    if len(sent) <= maxc: return [sent]
    cut = [i.end() for i in re.finditer(r'[,;]\s', sent)]; mid = len(sent) / 2; best = min(cut, key=lambda i: abs(i - mid)) if cut else None
    if best and 18 < best < len(sent) - 18: return chunks_of(sent[:best].strip(), maxc) + chunks_of(sent[best:].strip(), maxc)
    ws = sent.split(); n = len(ws) // 2; return chunks_of(' '.join(ws[:n]), maxc) + chunks_of(' '.join(ws[n:]), maxc)
def wrap(s, w=44):
    if len(s) <= w: return [s]
    ws = s.split(); best = min(range(1, len(ws)), key=lambda i: abs(len(' '.join(ws[:i])) - len(' '.join(ws[i:])))); return [' '.join(ws[:best]), ' '.join(ws[best:])]
def boxes(): return re.findall(r'```\n(.*?)```', open(os.path.join(VID, 'voiceover.md')).read(), re.S)
def subtitles():
    cues = []
    for s, box in enumerate(boxes(), 1):
        al = AL[s]; k = 0
        for sent in sentences(box):
            for ch in chunks_of(sent):
                n = len(toks(ch))
                if n: cues.append([OFF[s] + al[k][1], OFF[s] + al[min(k + n - 1, len(al) - 1)][2], '\n'.join(wrap(ch))]); k += n
        if k != len(al): raise SystemExit(f'subtitles: part {s} has {len(al)} words, used {k}')
    cues.sort(key=lambda q: q[0])
    for a, b in zip(cues, cues[1:]): a[1] = min(max(a[1] + .25, a[0] + 1.0), b[0] - .05)
    cues[-1][1] += .90
    with open(os.path.join(SRC if DRAFT else VID, 'subtitles.en.srt'), 'w') as f:
        for i, (a, b, txt) in enumerate(cues, 1): f.write(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')
    return len(cues)

if __name__ == '__main__':
    if sys.argv[1:] == ['words']:                     # the sentences with their times, for writing the shot list
        for s, box in enumerate(boxes(), 1):
            k = 0; print(f'--- part {s}   {mmss(OFF[s])}')
            for sent in sentences(box): n = len(toks(sent)); a, b = OFF[s] + AL[s][k][1], OFF[s] + AL[s][k + n - 1][2]; nx = OFF[s] + AL[s][k + n][1] if k + n < len(AL[s]) else b + GAP; k += n; print(f'{mmss(a)}  {b - a:4.1f} +{nx - b:.2f}  {sent}')
        sys.exit()
    tl = build(); n = subtitles(); mm = lambda x: f'{int(x // 60)}:{int(x % 60):02d}'; out = os.path.join(SRC if DRAFT else VID, 'chapters.txt')
    with open(out, 'w') as f: f.writelines(f'{mm(t)} {name}\n' for t, name in tl['chapters'])
    d = sorted((round(a['t1'] - a['t0'], 2), mmss(a['t0']), a['q']['reel'] if a.get('q') else a['kind']) for a in SHOTS)
    print(len(SHOTS), 'shots,', len(OVER), 'overlays,', len(FX), 'sounds,', n, 'subtitles, end', mmss(tl['end']), 'end card', mmss(tl['end_card']), f'real film {share():.0%}'); print('shortest', d[:6]); print('longest', d[-12:])
    print('\n'.join(['WARNINGS:'] + WARN)); print(open(out).read())
