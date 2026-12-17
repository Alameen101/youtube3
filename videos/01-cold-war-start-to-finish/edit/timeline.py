# Builds the edit decision list for video 1 from the word-level alignment.
# Every picture starts on the word it illustrates. Output: BUILD/timeline.json,
# plus subtitles (.srt) and chapter times written next to this file.
# Usage: python3 timeline.py BUILD_DIR
import json, re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(HERE)
BUILD = sys.argv[1] if len(sys.argv) > 1 else 'build'
sys.path.insert(0, os.path.join(HERE, 'data'))
from prompts import P

IMG = os.path.join(VID, 'media', 'images')
AUD = os.path.join(BUILD, 'voice')   # pacing-fixed voice from voicefix.py
GFX = os.path.join(BUILD, 'gfx')
def wav_len(p):
    import wave
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
FIXED = os.path.exists(os.path.join(AUD, '01.wav'))
DUR = {s: wav_len(os.path.join(AUD, f'0{s}.wav')) for s in range(1, 7)} if FIXED else {}

def toks(t):
    t = t.replace('é', 'e').replace('É', 'E')
    out = []
    for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9'\-]*", t):
        for w in m.group(0).lower().split('-'):
            w = w.strip("'")
            if w: out.append(w)
    return out

AL = {}
for s in range(1, 7):
    a = json.load(open(os.path.join(HERE, 'data', f'align_fixed_0{s}.json' if FIXED else f'align_0{s}.json')))
    AL[s] = a

def find(s, phrase, nth=1, after=0):
    ws = AL[s]['words']; q = toks(phrase); hits = 0
    for i in range(after, len(ws) - len(q) + 1):
        if ws[i:i + len(q)] == q:
            hits += 1
            if hits == nth: return i
    raise SystemExit(f'cue not found in section {s}: {phrase!r}')

def wt(s, i): return AL[s]['align'][i][1]

# ---------- picture plan ----------
# Missing images: a graphic stands in, or the image before it simply holds longer.
PLACEHOLDER = {(1, 3): 'card_gorbachev', (2, 6): 'map_1946', (2, 23): 'map_europe49_nato', (2, 26): 'map_europe49_blocs',
               (4, 2): 'card_testban', (4, 6): 'map_vietnam', (4, 11): 'card_china', (4, 14): 'card_moscow72',
               (5, 15): 'card_coup'}
# Some pictures start on a different word than their prompt's cue line.
RECUE = {(1, 5): 'For all that time', (1, 6): 'In October nineteen sixty-two', (2, 6): 'Soviet troops stayed in northern Iran',
         (2, 23): 'signed the North Atlantic Treaty', (3, 4): 'It was meant as a temporary line',
         (3, 31): 'It was a word chosen with care', (4, 6): 'After clashes in the Gulf of Tonkin', (2, 9): 'His ideas reached the public'}
# Extra shots: maps, and quick flashes in the cold open.
EXTRA = {
    1: [('No treaty was signed', 'img:04_008', 'cut'), ('and no army marched', 'img:03_013', 'cut'),
        ('A country that had spent', 'img:03_012', 'mix'),
        ('spies', 'img:03_017', 'cut'), ('rockets', 'img:03_016', 'cut'), ('walls', 'img:03_026', 'cut'),
        ('treaties', 'img:05_008', 'cut'), ('than at any other point', 'img:03_034', 'mix'),
        ('And yet, in the end', 'img:05_011', 'mix')],
    2: [('Berlin was divided the same way', 'gfx:map_germany_zones', 'mix'),
        ("But on the bigger question", 'img:02_004', 'mix'),
        ("The only way into the city's western sectors", 'gfx:map_berlin_routes', 'mix'),
        ('Germany had surrendered', 'img:01_009', 'mix'),
        ('Events through nineteen forty-six', 'gfx:map_1946', 'mix'),
        ('an attack on one member', 'gfx:map_europe49_nato', 'mix')],
    3: [('the thirty-eighth parallel', 'gfx:map_korea', 'mix'),
        ('Europe now had two military blocs', 'gfx:map_europe55', 'mix'),
        ('announced a naval quarantine of Cuba', 'gfx:map_cuba', 'mix'),
        ('But it meant the Soviet Union had got there first', 'img:01_005', 'mix')],
    4: [('they also started making deals', 'img:03_021', 'mix'),
        ('Two years later, in the spring', 'gfx:map_vietnam', 'mix'),
        ('Both were spending enormous sums', 'img:03_010', 'mix'),
        ('A second arms treaty', 'img:04_010', 'mix')],
    5: [('East Germany left the Warsaw Pact', 'gfx:map_germany90', 'mix'),
        ('The Soviet Union itself was now under strain', 'img:01_004', 'mix'),
        ('replace the Soviet Union with a loose Commonwealth', 'gfx:map_ussr91', 'mix')],
}
# (2,4) Brandenburg Gate moves after the zones map; drop its original slot.
DROP = {(2, 4)}

DATES = {
    1: [('On the evening of the twenty-fifth', 'MOSCOW  ·  25 DECEMBER 1991')],
    2: [('In July nineteen forty-five', 'POTSDAM  ·  JULY 1945'),
        ('On the twelfth of March', '12 MARCH 1947'),
        ('on the fifth of June', '5 JUNE 1947'),
        ('On the twenty-fourth of June', 'BERLIN  ·  24 JUNE 1948'),
        ('In September nineteen forty-eight', 'SEPTEMBER 1948'),
        ('In May nineteen forty-nine', 'MAY 1949'),
        ('And on the first of October', '1 OCTOBER 1949')],
    3: [('In April nineteen fifty', 'APRIL 1950'),
        ('Then, in June nineteen fifty', 'KOREA  ·  JUNE 1950'),
        ('In nineteen fifty-three, the two sides', 'ARMISTICE  ·  1953'),
        ('In May nineteen fifty-five', 'MAY 1955'),
        ('On the fourth of October', '4 OCTOBER 1957'),
        ('The United States answered late', '31 JANUARY 1958'),
        ('On the first of May', 'SVERDLOVSK  ·  1 MAY 1960'),
        ('In February nineteen sixty-two', 'BERLIN  ·  FEBRUARY 1962'),
        ('On the morning of the thirteenth of August', 'BERLIN  ·  13 AUGUST 1961'),
        ('On the fourteenth of October', '14 OCTOBER 1962'),
        ('On the twenty-second of October', '22 OCTOBER 1962'),
        ('On the twenty-seventh of October', '27 OCTOBER 1962'),
        ('On the twenty-eighth of October', '28 OCTOBER 1962')],
    4: [('In nineteen sixty-three, they set up', '1963'),
        ('In November nineteen sixty-nine', 'HELSINKI  ·  NOVEMBER 1969'),
        ('A peace agreement was signed in Paris', 'PARIS  ·  JANUARY 1973'),
        ('in the spring of nineteen seventy-five', 'SAIGON  ·  1975'),
        ('on the twenty-sixth of May', 'MOSCOW  ·  26 MAY 1972'),
        ('On the first of August', 'HELSINKI  ·  1 AUGUST 1975'),
        ('was signed in Vienna', 'VIENNA  ·  JUNE 1979'),
        ('In the last days of December', 'DECEMBER 1979')],
    5: [('Ronald Reagan took office', 'JANUARY 1981'),
        ('In March nineteen eighty-five', 'MARCH 1985'),
        ('In October nineteen eighty-six', 'REYKJAVIK  ·  OCTOBER 1986'),
        ('On the eighth of December', 'WASHINGTON  ·  8 DECEMBER 1987'),
        ('On the sixth of February', 'WARSAW  ·  6 FEBRUARY 1989'),
        ('On the ninth of November', 'BERLIN  ·  9 NOVEMBER 1989'),
        ('In September nineteen ninety', 'SEPTEMBER 1990'),
        ('In July nineteen ninety-one', 'JULY 1991'),
        ('in August, hard-line officials', 'MOSCOW  ·  AUGUST 1991'),
        ('On the twenty-fifth of December', '25 DECEMBER 1991')],
}
CHAPTERS = {2: ('PART ONE', 'The line is drawn', '1945 – 1949'), 3: ('PART TWO', 'A global contest', '1950 – 1962'),
            4: ('PART THREE', 'Learning to live with it', '1963 – 1979'), 5: ('PART FOUR', 'The ending', '1980 – 1991'),
            6: ('EPILOGUE', 'What the Cold War was', '')}
CHAPTER_NAMES = {1: 'The last flag', 2: 'The line is drawn, 1945 to 1949', 3: 'A global contest, 1950 to 1962',
                 4: 'Learning to live with it, 1963 to 1979', 5: 'The ending, 1980 to 1991', 6: 'What the Cold War was'}

LEAD = 0.25      # picture arrives just before its word
MIX = 0.8        # dissolve length
MOVES = ['in', 'pan_lr', 'out', 'up', 'in', 'pan_rl', 'out', 'down']

def section_shots(s):
    shots = []; k = 0; pos = 0
    for sec, cue, scene in P:
        if sec != s: continue
        k += 1
        i = find(s, cue, after=pos); pos = i
        if (s, k) in DROP: continue
        if (s, k) in RECUE: i = find(s, RECUE[(s, k)])
        f = os.path.join(IMG, f'{s:02d}_{k:03d}.jpg')
        if os.path.exists(f): src = 'img:' + f
        elif (s, k) in PLACEHOLDER: src = 'gfx:' + PLACEHOLDER[(s, k)]
        else: continue
        shots.append({'w': i, 'src': src, 'trans': 'mix', 'id': f'{s:02d}_{k:03d}'})
    for cue, src, tr in EXTRA.get(s, []):
        kind, name = src.split(':')
        path = os.path.join(IMG, name + '.jpg') if kind == 'img' else name
        shots.append({'w': find(s, cue), 'src': f'{kind}:{path}', 'trans': tr, 'id': name})
    shots.sort(key=lambda x: x['w'])
    return shots

def build():
    items, audio, overlays, booms, chapters = [], [], [], [], []
    t = 0.0; nmove = 0
    def add(b, src, trans, ident, move=None, dur_hint=None):
        nonlocal nmove
        if move is None and ident == '03_015':
            move = 'in'          # added late: fixed move so the moves of all later shots stay as rendered
        elif move is None:
            move = MOVES[nmove % len(MOVES)] if src.startswith('img:') else ('in_soft' if 'map_' in src else 'still_soft')
            nmove += 1
        items.append({'b': round(b, 3), 'src': src, 'trans': trans, 'id': ident, 'move': move})
    for s in range(1, 7):
        if s == 1:
            vstart = 0.0; astart = 0.3
        else:
            vstart = t; astart = t + (1.4 if s == 2 else 1.5)
        audio.append({'file': os.path.join(AUD, f'0{s}.wav'), 'start': round(astart, 3)})
        chapters.append((vstart, CHAPTER_NAMES[s]))
        shots = section_shots(s)
        last_b = None
        for j, sh in enumerate(shots):
            b = vstart if j == 0 else astart + wt(s, sh['w']) - (0.05 if sh['trans'] == 'cut' else LEAD)
            mingap = 0.45 if sh['trans'] == 'cut' else 1.4
            if last_b is not None and b < last_b + mingap:
                b = last_b + mingap
            tr = sh['trans'] if j else 'mix'
            add(b, sh['src'], tr, sh['id'])
            last_b = b
        if s in CHAPTERS:
            overlays.append({'png': os.path.join(GFX, f'ch_{s}.png'), 'x': 40, 'y': 1080 - 330 - 70,
                             't0': round(vstart + 0.5, 3), 't1': round(vstart + 5.5, 3), 'kind': 'chapter'})
            booms.append({'t': round(vstart, 3), 'gain': 0.5})
        busy_until = vstart + 6.0 if s in CHAPTERS else 0
        for n, (cue, text) in enumerate(DATES.get(s, [])):
            t0 = max(astart + wt(s, find(s, cue)) + 0.1, busy_until)
            overlays.append({'png': os.path.join(GFX, f'ov_{s}_{n}.png'), 'text': text, 'x': 50, 'y': 1080 - 110 - 70,
                             't0': round(t0, 3), 't1': round(t0 + 4.2, 3), 'kind': 'date'})
            busy_until = t0 + 4.6
        aend = astart + DUR[s]
        if s == 1:
            tb = aend + 0.6
            add(tb, 'gfx:title_card', 'mix', 'title', move='title')
            booms.append({'t': round(tb, 3), 'gain': 1.0})
            chapters.append(None)
            t = tb + 4.6
        elif s < 6:
            t = aend + 0.9
        else:
            eb = aend + 1.2
            add(eb, 'gfx:end_screen', 'mix', 'end', move='still')
            end = eb + 15.0
    for it in items:
        if it['src'].startswith('gfx:'): it['src'] = 'gfx:' + os.path.join(GFX, it['src'][4:] + '.png')
    chapters = [c for c in chapters if c]
    return {'items': items, 'audio': audio, 'overlays': overlays, 'booms': booms, 'end': round(end, 3),
            'chapters': chapters, 'mix': MIX}

# ---------- subtitles ----------
def sentences(text):
    out, cur = [], ''
    parts = re.split(r'(?<=[.?!])\s+', text.strip())
    for p in parts:
        cur = (cur + ' ' + p).strip()
        # do not end a sentence on an initial such as "H." or "F."
        if re.search(r'(?:^|\s)[A-Z]\.$', cur): continue
        out.append(cur); cur = ''
    if cur: out.append(cur)
    return out

def srt_time(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'

def best_break(text, target, window=14):
    # word gap nearest the target position, preferring one right after punctuation
    gaps = [i for i, c in enumerate(text) if c == ' ']
    if not gaps: return None
    def score(i):
        pen = abs(i - target)
        if text[i - 1] in ',;:' and not text[i + 1:i + 2].isdigit(): pen -= window
        return pen
    return min(gaps, key=score)

def wrap(chunk, width=42):
    if len(chunk) <= width: return [chunk]
    i = best_break(chunk, len(chunk) / 2, 6)
    return [chunk[:i], chunk[i + 1:]]

def chunks_of(sent, maxc=88):
    # split a sentence into near-equal caption pieces, breaking at punctuation where possible
    n = -(-len(sent) // maxc)
    if n <= 1: return [sent]
    out, rest = [], sent
    for k in range(n, 1, -1):
        i = best_break(rest, len(rest) / k)
        out.append(rest[:i]); rest = rest[i + 1:]
    out.append(rest)
    return out

def subtitles(tl):
    vo = open(os.path.join(VID, 'voiceover.md')).read()
    boxes = re.findall(r'```\n(.*?)```', vo, re.S)
    spoken = json.load(open(os.path.join(HERE, 'data', 'vo_sections.json')))
    cues = []
    for s in range(1, 7):
        disp = sentences(' '.join(boxes[s - 1].split()))
        spk = sentences(' '.join(spoken[s - 1][2].split()))
        assert len(disp) == len(spk), (s, len(disp), len(spk))
        al = AL[s]['align']; astart = tl['audio'][s - 1]['start']; wi = 0
        for d, sp in zip(disp, spk):
            n = len(toks(sp)); i0, i1 = wi, wi + n - 1; wi += n
            pieces = chunks_of(d); total = sum(len(p) for p in pieces); acc = 0
            for p in pieces:
                a = i0 + round((i1 - i0 + 1) * acc / total); acc += len(p)
                b = i0 + round((i1 - i0 + 1) * acc / total) - 1
                b = max(a, min(b, i1))
                cues.append([astart + al[a][1], astart + al[b][2], '\n'.join(wrap(p))])
        assert wi == len(al), (s, wi, len(al))
    for k in range(len(cues) - 1):   # hold each caption until the next one, up to a short gap
        if cues[k + 1][0] - cues[k][1] < 0.6: cues[k][1] = cues[k + 1][0] - 0.02
    with open(os.path.join(VID, 'subtitles.en.srt'), 'w') as f:
        for n, (a, b, txt) in enumerate(cues, 1):
            f.write(f'{n}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')
    return len(cues)

def mmss(x):
    x = int(x); return f'{x // 60}:{x % 60:02d}'

if __name__ == '__main__':
    tl = build()
    json.dump(tl, open(os.path.join(BUILD, 'timeline.json'), 'w'), indent=1)
    # date-stamp and chapter graphics
    sys.argv = [sys.argv[0], BUILD]
    import graphics
    for s in range(1, 7):
        for n, (cue, text) in enumerate(DATES.get(s, [])): graphics.overlay_date(f'{s}_{n}', text)
        if s in CHAPTERS: graphics.overlay_chapter(str(s), *CHAPTERS[s])
    n = subtitles(tl)
    ch = '\n'.join(f'{mmss(t)} {name}' for t, name in tl['chapters'])
    open(os.path.join(VID, 'chapters.txt'), 'w').write(ch + '\n')
    its = tl['items']
    lens = [(its[i + 1]['b'] - its[i]['b'], its[i]['id']) for i in range(len(its) - 1)]
    print('items', len(its), 'overlays', len(tl['overlays']), 'captions', n, 'end', tl['end'])
    print('longest shots', [x for x in sorted(lens, reverse=True) if x[0] > 12])
    print('shortest shots', sorted(lens)[:8])
    print(ch)
