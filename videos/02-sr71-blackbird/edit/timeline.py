# Builds the edit decision list for video 2 from the word-level alignment.
# Every picture starts on the word it illustrates. Output: BUILD/timeline.json,
# plus subtitles (.srt) and chapter times written next to this file.
# Usage: python3 timeline.py BUILD_DIR
import json, re, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.dirname(HERE)
BUILD = sys.argv[1] if len(sys.argv) > 1 else 'build'
sys.path.insert(0, os.path.join(HERE, 'data'))
from prompts import P
from spoken import words as toks

IMG = os.path.join(VID, 'media', 'images')
AUD = os.path.join(BUILD, 'voice')   # pacing-fixed voice from voicefix.py
GFX = os.path.join(BUILD, 'gfx')
def wav_len(p):
    import wave
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
FIXED = os.path.exists(os.path.join(AUD, '01.wav'))
DUR = {s: wav_len(os.path.join(AUD, f'0{s}.wav')) for s in range(1, 7)} if FIXED else {}

AL = {}
for s in range(1, 7):
    a = json.load(open(os.path.join(HERE, 'data', f'align_fixed_0{s}.json' if FIXED else f'align_0{s}.json')))
    AL[s] = a

def find(s, phrase, nth=1, after=0):
    ws = AL[s]['words']; q = toks(phrase); hits = 0
    for i in range(after, len(ws) - len(q) + 1):
        if ws[i:i + len(q) - 1] == q[:-1] and ws[i + len(q) - 1].split("'")[0] == q[-1]:   # cue may stop before a 's
            hits += 1
            if hits == nth: return i
    raise SystemExit(f'cue not found in section {s}: {phrase!r}')

def wt(s, i): return AL[s]['align'][i][1]

# ---------- picture plan ----------
def have(s, k): return os.path.exists(os.path.join(IMG, f'{s:02d}_{k:03d}.jpg'))
# Stand-ins while images are missing or being redone. A stand-in is used only until the real file exists,
# except where the current file is known to be wrong (REPLACE).
PLACEHOLDER = {(3, 3): 'gfx:card_heat', (3, 11): 'img:01_010', (3, 18): 'img:04_014',
               (6, 12): 'img:06_001', (6, 13): 'img:06_009'}
REPLACE = {}   # (s, k): 'img:NN_NNN' when a delivered picture is wrong and a stand-in must cover it
RECUE = {(2, 3): 'And the American Air Force already understood', (5, 8): 'to photograph the results', (5, 9): 'A Blackbird set world records', (5, 2): 'during the Vietnam War', (5, 7): 'SR-71s flew over the country', (6, 7): 'setting new speed records',
         (6, 14): 'And it answered every missile'}
DROP = set()
EXTRA = {
    2: [('A U-2 flown by Francis Gary Powers', 'gfx:map_u2', 'mix')],
    4: [('But the Blackbird actually got its best', 'img:01_001', 'mix'),
        ('It could cruise at Mach three point two', 'gfx:card_mach', 'mix')],
    5: [('on the Japanese island of Okinawa', 'gfx:map_kadena', 'mix'),
        ('In April 1986', 'gfx:map_libya', 'mix'),
        ('at more than eighty-five thousand feet', 'img:01_002', 'mix')],
    6: [('They flew from Los Angeles', 'gfx:map_record', 'mix'),
        ('It leaked on the ground', 'img:01_010', 'mix'),
        ('Thirty-two were built.', 'gfx:card_32', 'mix')],
}
if have(3, 3):   # the real picture takes the start of the paragraph, the 600 F card comes on its own line
    RECUE[(3, 3)] = 'It is squeezed and rubbed'
    EXTRA.setdefault(3, []).append(('On the Blackbird, outside surfaces reached', 'gfx:card_heat', 'mix'))

DATES = {
    2: [('The A-12 first flew in April', 'APRIL 1962'),
        ('on the thirty-first of May', 'NORTH VIETNAM  ·  31 MAY 1967'),
        ('It first flew on the twenty-second', '22 DECEMBER 1964'),
        ('In 1968, after only', '1968')],
    6: [('In January 1990', 'JANUARY 1990'),
        ('On the sixth of March, 1990', '6 MARCH 1990'),
        ('In 1995, Congress', '1995'),
        ('NASA kept flying Blackbirds', 'NASA  ·  UNTIL 1999')],
}
CHAPTERS = {2: ('PART ONE', 'Why speed', '1950s – 1968'), 3: ('PART TWO', 'Built for heat', ''),
            4: ('PART THREE', 'How it flew', ''), 5: ('PART FOUR', 'On mission', '1968 – 1989'),
            6: ('PART FIVE', 'The last flight', '1990 – 1999')}
CHAPTER_NAMES = {1: 'A missile launch', 2: 'Why speed', 3: 'Built for heat', 4: 'How it flew',
                 5: 'On mission', 6: 'The last flight'}

LEAD = 0.25      # picture arrives just before its word
MIX = 0.8        # dissolve length
MOVES = ['in', 'pan_lr', 'out', 'up', 'in', 'pan_rl', 'out', 'down']

def section_shots(s):
    shots = []; pos = 0
    for k, (cue, scene) in enumerate(P[s], 1):
        i = find(s, cue, after=pos); pos = i
        if (s, k) in DROP: continue
        if (s, k) in RECUE: i = find(s, RECUE[(s, k)])
        if (s, k) in REPLACE: src = REPLACE[(s, k)]
        elif have(s, k): src = 'img:' + os.path.join(IMG, f'{s:02d}_{k:03d}.jpg')
        elif (s, k) in PLACEHOLDER: src = PLACEHOLDER[(s, k)]
        else: continue
        if src.startswith('img:') and not src.startswith('img:/'): src = 'img:' + os.path.join(IMG, src[4:] + '.jpg')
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
        if move is None:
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
    cues = []
    for s in range(1, 7):
        disp = sentences(' '.join(boxes[s - 1].split()))
        al = AL[s]['align']; astart = tl['audio'][s - 1]['start']; wi = 0
        for d in disp:
            n = len(toks(d)); i0, i1 = wi, wi + n - 1; wi += n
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
