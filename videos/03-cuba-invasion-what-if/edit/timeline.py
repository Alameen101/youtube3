# Builds the edit decision list for video 3 from the word-level alignment.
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
PHOTO = os.path.join(BUILD, 'photos')   # archive photos framed by photos.py
PLACEHOLDER = {}
REPLACE = {}
RECUE = {(6, 2): 'Veterans of the crisis from the United States',
         (4, 3): 'According to the National Security Archive, the decision',
         (4, 4): 'Out at sea, something else was happening',
         (2, 4): 'It was a sharp remark'}
DROP = set()
# Extra shots: maps and cards (gfx:), archive photos (photo:) and re-used Flow images (img:), each on its cue.
EXTRA = {
    1: [('just ninety miles from Florida', 'gfx:map_ninety', 'mix'),
        ('The Americans would not learn the full truth', 'gfx:map_cuba_warheads', 'mix'),
        ('So what would have happened if President Kennedy', 'photo:p14', 'mix'),
        ('In April 1961, a force of Cuban exiles', 'gfx:map_bay_of_pigs', 'mix'),
        ("Cuba's new leader, Fidel Castro", 'photo:p23', 'mix'),
        ('and for the Soviet leader Nikita Khrushchev', 'photo:p24', 'mix'),
        ('In the summer of 1962, Khrushchev and Castro', 'img:01_007', 'mix'),
        ('fired from just ninety miles away', 'gfx:map_ninety', 'mix'),
        ('carrying soldiers, equipment and missiles', 'gfx:map_anadyr', 'mix'),
        ('American spy flights noticed a military', 'photo:p35', 'mix'),
        ('including bombers', 'photo:p07', 'mix'),
        ('On the fourth of September', 'photo:p34', 'mix'),
        ('Then, on the fourteenth of October', 'gfx:map_u2_sites', 'mix'),
        ('Its cameras photographed sites', 'photo:p06', 'mix'),
        ('On the morning of the sixteenth', 'photo:p05', 'mix')],
    2: [('Kennedy gathered a small group of advisers', 'photo:p13', 'mix'),
        ('McNamara pushed back', 'photo:p19', 'mix'),
        ('They wanted to hit a wide range', 'img:01_002', 'mix'),
        ('involved eight hundred sorties', 'gfx:card_800', 'mix'),
        ('General Curtis LeMay, tells the President', 'photo:p17', 'mix'),
        ('almost as bad as the appeasement at Munich', 'gfx:q_lemay', 'mix'),
        ('Kennedy did not decide that day', 'photo:p15', 'mix'),
        ('The man presenting it was General Walter Sweeney', 'img:04_002', 'mix'),
        ('General Maxwell Taylor, put it plainly', 'photo:p18', 'mix'),
        ('The best we can offer you', 'gfx:q_taylor', 'mix'),
        ('The known missiles were probably', 'gfx:card_60', 'mix'),
        ('an attack by the Soviet Union on the United States', 'gfx:q_jfk', 'mix'),
        ('Then he announced a naval quarantine', 'photo:p29', 'mix'),
        ('He called it a quarantine, not a blockade', 'gfx:map_quarantine', 'mix'),
        ('American forces moved to a higher state', 'photo:p49', 'mix'),
        ('The air strikes had their own plan number', 'photo:p46', 'mix'),
        ('So did the invasion', 'photo:p47', 'mix')],
    3: [('They had found the ballistic missile sites', 'photo:p04', 'mix'),
        ('They had counted launchers, bombers', 'photo:p08', 'mix'),
        ('took thousands of photographs', 'photo:p09', 'mix'),
        ('The first was the size of the Soviet force', 'gfx:card_troops', 'mix'),
        ('A later study puts the figure', 'img:01_004', 'mix'),
        ('did not believe that the nuclear warheads', 'photo:p02', 'mix'),
        ('From the Soviet side, the picture looked', 'gfx:map_mariel', 'mix'),
        ('In its hold were ninety nuclear warheads', 'gfx:card_indigirka', 'mix'),
        ('By the time Kennedy\'s quarantine began, more than', 'gfx:card_150', 'mix'),
        ('Some were for the big missiles', 'photo:p10', 'mix'),
        ('able to reach Washington', 'gfx:map_range', 'mix'),
        ('The Soviet plan included eighty nuclear warheads', 'gfx:card_tactical', 'mix'),
        ('Another was set up in the hills', 'gfx:map_cuba_warheads', 'mix'),
        ('Its job was to stop any landing', 'photo:p48', 'mix'),
        ('there was only one way we could repel', 'gfx:q_beloborodov1', 'mix'),
        ('But that would be the beginning of the end', 'gfx:q_beloborodov2', 'mix')],
    4: [('Khrushchev had sent Kennedy a long', 'photo:p54', 'mix'),
        ('If there is no intention to doom', 'gfx:q_khrushchev', 'mix'),
        ('remove the American Jupiter missiles from Turkey', 'gfx:map_turkey', 'mix'),
        ('Over eastern Cuba, a Soviet surface-to-air missile', 'gfx:map_u2_shootdown', 'mix'),
        ('Its pilot, Major Rudolf Anderson', 'photo:p20', 'mix'),
        ('The Chiefs had earlier insisted', 'img:01_001', 'mix'),
        ('In the White House, Kennedy and his advisers', 'photo:p12', 'mix'),
        ('That evening, the chairman of the Joint Chiefs', 'photo:p18', 'mix'),
        ('The President has a feeling that time', 'gfx:q_time', 'mix'),
        ('four Soviet diesel submarines had left', 'gfx:map_subs', 'mix'),
        ('On every boat, one of them had a nuclear', 'gfx:card_torpedo', 'mix'),
        ('The Americans tracked the submarines', 'photo:p37', 'mix'),
        ('the destroyer U-S-S Beale', 'photo:p38', 'mix'),
        ('the other ships of an American anti-submarine group', 'photo:p32', 'mix')],
    5: [('He told him that the American missiles in Turkey', 'photo:p28', 'mix'),
        ('would be dismantled and taken back', 'photo:p11', 'mix'),
        ('The big missiles left first', 'photo:p50', 'mix'),
        ('take their Ilyushin bombers home', 'photo:p33', 'mix'),
        ('The American Jupiter missiles left Turkey', 'photo:p22', 'mix'),
        ('Soviet nuclear weapons had been in Cuba for fifty-nine', 'gfx:card_59', 'mix')],
    6: [('Then, in January 1992', 'gfx:map_havana_1992', 'mix'),
        ('American intelligence counted around sixteen thousand', 'gfx:card_1992', 'mix'),
        ('Washington believed there were no nuclear warheads', 'gfx:card_1992b', 'mix'),
        ('The air strike might have gone exactly', 'img:02_002', 'mix'),
        ('Kennedy chose the quarantine over the strike', 'photo:p30', 'mix'),
        ('Khrushchev took his missiles home', 'photo:p51', 'mix')],
}

DATES = {
    1: [('Saturday, the twenty-seventh of October, 1962', '27 OCTOBER 1962'),
        ('In the summer of 1962', 'SUMMER 1962'),
        ('On the fourth of September', '4 SEPTEMBER 1962'),
        ('On the morning of the sixteenth', '16 OCTOBER 1962')],
    2: [('On the very first day, the sixteenth', '16 OCTOBER 1962'),
        ('On the seventeenth of October', '17 OCTOBER 1962'),
        ('By the twentieth', '20 OCTOBER 1962'),
        ('The day before, on the nineteenth', 'CABINET ROOM  ·  19 OCTOBER 1962'),
        ('On Sunday, the twenty-first of October', '21 OCTOBER 1962'),
        ('The next evening, the twenty-second', '22 OCTOBER 1962')],
    3: [('As late as November 1962', 'NOVEMBER 1962'),
        ('A second ship arrived on the twenty-third', '23 OCTOBER 1962'),
        ('American planes photographed the Luna launchers', '25 OCTOBER 1962'),
        ('the short-range launchers on the twenty-sixth', '26 OCTOBER 1962')],
    4: [('That morning, at ten', 'THE PENTAGON  ·  27 OCTOBER, 10:00'),
        ('At ten to nine that evening', '27 OCTOBER, 20:50')],
    5: [('The next morning, Sunday the twenty-eighth', '28 OCTOBER 1962'),
        ('The last ship carrying their warheads', '7 NOVEMBER 1962'),
        ('The quarantine ended on the twentieth', '20 NOVEMBER 1962'),
        ('The American Jupiter missiles left Turkey', 'APRIL 1963'),
        ('the last of the warheads left the port', '1 DECEMBER 1962')],
}
CHAPTERS = {2: ('PART TWO', "The generals' plan", '16 – 22 OCTOBER 1962'), 3: ('PART THREE', 'What was waiting', 'OCTOBER 1962'),
            4: ('PART FOUR', 'Saturday, October 27', '27 OCTOBER 1962'), 5: ('PART FIVE', 'The way out', '28 OCTOBER – 1 DECEMBER 1962'),
            6: ('PART SIX', 'What we learned in 1992', 'JANUARY 1992')}
CHAPTER_NAMES = {1: 'The invasion that never happened', 2: "The generals' plan", 3: 'What was waiting',
                 4: 'Saturday, October 27', 5: 'The way out', 6: 'What we learned in 1992'}

LEAD = 0.25      # picture arrives just before its word
MIX = 0.8        # dissolve length
MOVES = ['in', 'pan_lr', 'out', 'up', 'in', 'pan_rl', 'out', 'down']
PMOVES = ['p_in', 'p_lr', 'p_out', 'p_rl']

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
        if kind == 'photo':
            p = os.path.join(PHOTO, name + '.jpg')
            if not os.path.exists(p): continue          # photo not available: the Flow picture stays on screen
            kind, path = 'img', p
        else:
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
            if src.startswith('img:' + PHOTO): move = PMOVES[nmove % len(PMOVES)]
            elif src.startswith('img:'): move = MOVES[nmove % len(MOVES)]
            else: move = 'in_soft' if 'map_' in src else 'still_soft'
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
