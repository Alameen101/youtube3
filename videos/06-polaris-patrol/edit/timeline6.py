# Video 6 edit decision list: real U.S. Navy film (National Archives) and deck-log pages, cut on the words: every shot starts on the word it illustrates (word times from data/align_0N.json).
# Also builds the sound-effect cue list, subtitles (subtitles.en.srt) and chapters (chapters.txt).
# Usage: python3 timeline4.py          (prints a summary and writes the srt and chapters next to the video folder)
import os, re, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'data'))
from spoken import words as toks

def mp3_len(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)
DUR = {s: mp3_len(os.path.join(VID, 'media', 'audio', f'0{s}.mp3')) for s in range(1, 7)}
AL = {s: json.load(open(os.path.join(HERE, 'data', f'align_0{s}.json'))) for s in range(1, 7)}
TITLE, CHAP, TAIL = 3.0, 1.9, 6.0
CHAPTER_NAMES = {1: 'Gone', 2: 'Hiding missiles under the sea', 3: 'Two crews',
                 4: 'Silence', 5: 'A small world', 6: 'Coming home'}

OFF, CH = {1: 0.0}, {}
_t = DUR[1]; T_TITLE = _t; _t += TITLE
for s in range(2, 7):
    CH[s] = _t; _t += CHAP; OFF[s] = _t; _t += DUR[s]
END = round(_t + TAIL, 3)

PART = 1
def c(phrase, nth=1, w=0, d=0.0, s=None):
    """global time of token w of the nth occurrence of phrase in the current part"""
    s = s or PART; ws = [x for x, a, b in AL[s]['align']]; q = toks(phrase); hits = 0
    for i in range(len(ws) - len(q) + 1):
        if ws[i:i + len(q)] == q:
            hits += 1
            if hits == nth: return round(OFF[s] + AL[s]['align'][i + w][1] + d, 3)
    raise SystemExit(f'cue not found in part {s}: {phrase!r}')

SHOTS, FX = [], []
def fx(t, name, gain, **kw): FX.append([round(t, 3), name, gain, kw])
def clicks(t0, text, cps, gain=0.10):
    for i, ch in enumerate(text):
        if ch.strip(): fx(t0 + i / cps, 'click', gain)
def add(t0, kind, **kw):
    sh = dict(t0=round(t0, 3), kind=kind, **kw); SHOTS.append(sh); return sh

def paint(t0, img, z=(1.04, 1.12), x=(0.5, 0.5), y=(0.5, 0.5), grade='warm', flash=(), shake=(), punch=(), snow=False,
          type=(), kin=None, crack=False, zease='in', ring=None, sub=None):
    type = [tuple(tp) + (120, 900, 44, 14)[len(tp) - 2:] for tp in type]      # (lines, t0[, x, y, size, cps])
    for tf, dur, peak in flash:
        fx(tf, 'crack' if crack else 'hit', 0.55 if crack else 0.18 + 0.2 * peak)
    for tp in punch:
        if len(tp) < 3 or tp[2]: fx(tp[0], 'hit', 0.2)
    for lines, tt, *_r in type: clicks(tt, ''.join(lines), _r[3] if len(_r) > 3 else 14)
    if ring is not None: fx(ring, 'ring', 0.30)
    if sub: fx(sub[0], 'hit', 0.2); fx(sub[0] + 1.05, 'click', 0.5)
    return add(t0, 'paint', img=img, z=z, x=x, y=y, grade=grade, flash=list(flash), shake=list(shake),
               punch=[tuple(p[:2]) for p in punch], snow=snow, type=type, kin=kin, zease=zease, sub=sub)

def desk(t0, photo, label=None, angle=-1.6):
    fx(t0, 'slide', 0.16)
    if label: clicks(t0 + 0.75, ''.join(label), 22)
    return add(t0, 'desk', photo=photo, label=label, angle=angle)

def doc(t0, page, focus, hl=(), t_hl=None, hl_dur=2.0, label=None, zoom_t=None):
    fx(t0, 'slide', 0.16)
    if t_hl: fx(t_hl, 'marker', 0.08, dur=hl_dur)
    if label: clicks(t0 + 0.7, ''.join(label), 24)
    return add(t0, 'doc', page=page, focus=focus, hl=list(hl), t_hl=t_hl, hl_dur=hl_dur, label=label, zoom_t=zoom_t)

def file(t0, lines, header=None, stamp=None, stamp_t=None, size=56, cps=18):
    """lines: (text, time) typed from their own word"""
    fx(t0, 'slide', 0.14)
    if header: clicks(t0 + 0.4, header, 24, 0.08)
    for txt, tl in lines: clicks(tl, txt, cps)
    if stamp: fx(stamp_t, 'thud', 0.55)
    return add(t0, 'file', lines=lines, header=header, stamp=stamp, stamp_t=stamp_t, size=size, cps=cps)

def smap(t0, variant, **ev):
    return add(t0, 'map', variant=variant, ev=ev)

def count(t0, mode, **ev):
    n, step = (5, 0.45) if mode == 'count5' else (8, 0.16)
    a = ev.setdefault('appear', t0 + 0.3)
    for i in range(n): fx(a + i * step, 'ping', 0.10 if mode != 'count5' else 0.14, freq=1180 if i < 7 else 1320)
    if 'strike' in ev: fx(ev['strike'], 'thud', 0.45); fx(ev['strike'] + 0.25, 'thud', 0.4)
    return add(t0, 'count', mode=mode, ev=ev)

# ---------------- the shot list ----------------
FILM = {}
def clip(t0, reel, tin, z=(1.0, 1.06), x=(0.5, 0.5), y=(0.5, 0.5), speed=1.0, type=(), kin=None, sub=None, flash=(), color=False):
    type = [tuple(tp) + (120, 880, 40, 22)[len(tp) - 2:] for tp in type]
    for lines, tt, *_r in type: clicks(tt, ''.join(lines), _r[3] if len(_r) > 3 else 22)
    if kin: fx(kin[2], 'hit', 0.22)
    if sub: fx(sub[0], 'hit', 0.2); fx(sub[0] + 1.05, 'click', 0.5)
    for tf, dur, peak in flash: fx(tf, 'hit', 0.16)
    return add(t0, 'clip', reel=str(reel), tin=tin, z=z, x=x, y=y, speed=speed, type=type, kin=kin, sub=sub, flash=list(flash), color=color)

def lr(t0, rows, titles):
    fx(t0, 'slide', 0.16)
    for a, b, tr in rows: clicks(tr, a, 26); clicks(tr + 0.55, b, 26)
    return add(t0, 'lr', rows=rows, titles=titles)

def m(s): return s / 1.0   # film position helper: minutes:seconds written as m(60*mm+ss)

def build():
    global PART
    def chapter(s, title):
        add(CH[s], 'chapter', num=s, title=title); clicks(CH[s] + 0.1, f'FILE {s:02d}', 20, 0.10); fx(CH[s] + 0.35, 'ping', 0.18, freq=1180)

    # ===== PART 1: Gone =====
    PART = 1
    clip(0.0, 83411, 230, z=(1.05, 1.12), type=[(['15 NOVEMBER 1960', 'CHARLESTON, SOUTH CAROLINA'], 0.6)])
    clip(c('an american submarine'), 83411, 297, z=(1.0, 1.08))
    clip(c('on board are sixteen'), 83400, 381, z=(1.05, 1.15), y=(0.4, 0.45))
    clip(c('and more than a hundred'), 83401, 285, z=(1.0, 1.08))
    tsub = c('it will not come up')
    doc(c('for the next sixty six'), 'log_1960_11_16', focus=(0.02, 0.655, 0.90, 0.715),
        hl=[(0.565, 0.673, 0.875, 0.692), (0.03, 0.692, 0.27, 0.712)], t_hl=tsub, hl_dur=1.6,
        label=['DECK LOG, USS GEORGE WASHINGTON', '16 NOVEMBER 1960'], zoom_t=c('for the next sixty six') + 0.4)
    clip(c('it will not send'), 83411, 80, z=(1.06, 1.12))
    smap(c('almost nobody on earth'), 'patrol', chs=c('almost nobody') + 0.2, route=c('almost nobody') + 0.6, txt=c('where it is'))
    fx(c('almost nobody') + 0.2, 'ping', 0.2, freq=880)
    clip(c('not even the families'), 83403, 110, z=(1.04, 1.1))
    doc(c('that was the whole point'), 'log_1960_12_01', focus=(0.02, 0.10, 0.62, 0.24),
        hl=[(0.12, 0.118, 0.34, 0.134), (0.28, 0.211, 0.43, 0.229)], t_hl=c('whole point') - 0.1, hl_dur=1.3,
        label=['DECK LOG, 1 DECEMBER 1960', 'POSITION: CLASSIFIED'], zoom_t=c('that was the whole point') + 0.2)
    clip(c('the submarine was'), 83411, 272, z=(1.02, 1.1), y=(0.68, 0.7), type=[(['USS GEORGE WASHINGTON', 'SSBN-598'], c('george washington') + 0.1)])
    clip(c('over the following decades'), 83410, 25, z=(1.0, 1.08))
    clip(c('so what was it actually like'), 83408, 412, z=(1.04, 1.12))
    clip(c('carrying weapons'), 83408, 33.0, z=(1.02, 1.12))
    clip(c('with no way to call home'), 83396, 130, z=(1.04, 1.1))
    doc(c('the answers come from'), 'log_1960_12_cover', focus=(0.15, 0.69, 0.88, 0.84),
        hl=[(0.20, 0.744, 0.37, 0.763), (0.20, 0.811, 0.37, 0.829)], t_hl=c("navy's own records") - 0.2, hl_dur=1.2,
        zoom_t=c('the answers come from') + 0.9)
    ts = c('subscribe')
    clip(c('if you like cold war'), 83408, 492, z=(1.04, 1.1), sub=(ts - 0.3, c('every week') + 0.6))
    add(T_TITLE, 'title'); fx(T_TITLE + 0.1, 'hit', 0.4); fx(T_TITLE + 0.1, 'ping', 0.18, freq=880)
    clicks(T_TITLE + 0.5, '60 DAYS HIDDEN UNDER THE SEA', 40, 0.07)

    # ===== PART 2: The idea =====
    chapter(2, 'HIDING MISSILES UNDER THE SEA'); PART = 2
    clip(OFF[2], 83026, 45, z=(1.02, 1.1), color=True, type=[(['THE LATE 1950s'], OFF[2] + 0.4)])
    t0 = c('bombers could be caught')
    file(t0, [('BOMBERS: CAUGHT ON THE GROUND', c('bombers could be')), ('FIXED MISSILES: TARGETED', c('missiles in fixed'))],
         header='THE PROBLEM', size=56, cps=24)
    tu = c('under the sea')
    clip(c('the united states navy had'), 83409, 290, z=(1.04, 1.1), kin=('UNDER THE SEA', None, tu + 0.05, 760))
    clip(c('a nuclear powered submarine'), 83410, 142, z=(1.02, 1.1))
    smap(c('if it also carried'), 'hide', ring=c('hide anywhere') - 0.2, txt=c('hide anywhere'))
    fx(c('hide anywhere') - 0.2, 'ping', 0.2, freq=880)
    clip(c('the missile was called'), 83400, 102, z=(1.04, 1.12), type=[(['POLARIS'], c('polaris') + 0.1, 120, 880, 52, 14)])
    clip(c('the first submarine built'), 82964, 45, z=(1.02, 1.1),
         type=[(['COMMISSIONED', '30 DECEMBER 1959'], c('she was commissioned') + 0.2)])
    clip(c('in the middle of the hull'), 83409, 324.0, z=(1.0, 1.1))
    tsf = c('sherwood forest')
    clip(c('sailors gave it'), 83409, 368, z=(1.02, 1.1), kin=('"SHERWOOD FOREST"', None, tsf + 0.05, 760))
    clip(c('on the twentieth of july'), 84109, 12.0, z=(1.0, 1.06), color=True,
         type=[(['A POLARIS LAUNCH FROM UNDER WATER', 'U.S. NAVY FILM, 1964'], c('on the twentieth of july') + 0.5, 120, 880, 36, 26)],
         flash=[(c('fired a polaris'), 0.12, 0.35)])
    clip(c('it was the first time'), 84109, 161.0, z=(1.0, 1.06), color=True)
    t0 = c('her captain sent')
    file(t0, [('"POLARIS. FROM OUT OF THE DEEP', c('polaris from out')), ('TO TARGET. PERFECT."', c('to target'))],
         header='GEORGE WASHINGTON TO PRESIDENT EISENHOWER  //  20 JULY 1960', size=56, cps=20)
    clip(c('four months later'), 83400, 345, z=(1.04, 1.12), type=[(['CHARLESTON', '14 NOVEMBER 1960'], c('four months later') + 0.3)])

    # ===== PART 3: Two crews =====
    chapter(3, 'TWO CREWS'); PART = 3
    clip(OFF[3], 83410, 40, z=(1.02, 1.1))
    tt = c('two complete crews')
    clip(c('so the navy did something'), 83401, 300, z=(1.04, 1.12), kin=('TWO CREWS', 'FOR EVERY SUBMARINE', tt + 0.05, 760))
    lr(c('they were called blue'), [('AT SEA: ON PATROL', 'ASHORE: TRAINING', c('while one crew') + 0.2),
                                    ('ASHORE: FAMILY', 'AT SEA: ON PATROL', c('the crews swapped') - 0.3)], ('BLUE CREW', 'GOLD CREW'))
    clip(c('spending time with their'), 83390, 140, z=(1.06, 1.12))
    clip(c('that way the submarine'), 83401, 400, z=(1.04, 1.12))
    clip(c('for the men'), 83391, 205, z=(1.04, 1.1))
    clip(c('months gone without'), 83391, 230, z=(1.08, 1.14))
    smap(c('within a few months'), 'holy', hl=c('holy loch') - 0.1, route=c('holy loch') + 0.3, txt=c('in scotland'))
    fx(c('holy loch') - 0.1, 'ping', 0.22, freq=880)
    clip(c('a support ship'), 83399, 455, z=(1.02, 1.1), type=[(['SUBMARINE TENDER', 'USS PROTEUS (AS-19)'], c('a support ship') + 0.3)])
    clip(c('to be repaired'), 83399, 62, z=(1.04, 1.12))
    clip(c('it was not as secret'), 83399, 22, z=(1.02, 1.1))
    clip(c('one navy doctor'), 83411, 124.3, z=(1.04, 1.12))
    t0 = c('there was always') - 0.3
    file(t0, [('A SOVIET TRAWLER', c('soviet trawler')), ('NO NETS', c("wouldn't see any")), ('A LOT OF ANTENNAS', c('a lot of antennas'))],
         header='A NAVY DOCTOR REMEMBERS  //  HOLY LOCH, LATE 1960s', size=60, cps=22)
    clip(c('then the submarine reached'), 83411, 345, z=(1.02, 1.1))

    # ===== PART 4: Under the sea =====
    chapter(4, 'SILENCE'); PART = 4
    clip(OFF[4], 83408, 493, z=(1.04, 1.12))
    clip(c('that meant silence'), 83410, 362, z=(1.06, 1.14))
    clip(c('they could listen'), 83409, 482, z=(1.02, 1.1))
    clip(c('messages came in'), 83409, 512, z=(1.04, 1.12))
    clip(c('families could send'), 83390, 322, z=(1.04, 1.1))
    t0 = c('at first a familygram')
    file(t0, [('FAMILYGRAM', t0 + 0.2), ('FIRST LIMIT: 15 WORDS', c('limited to fifteen')), ('LATER: UP TO 50 WORDS', c('as many as fifty'))],
         size=60, cps=22)
    tf = c('fifteen words for')
    clip(tf - 0.1, 83390, 330, z=(1.12, 1.18), kin=('15 WORDS', 'FOR TWO MONTHS', tf + 0.1, 760))
    clip(c('the radio also picked'), 83409, 490.0, z=(1.06, 1.14))
    clip(c('pasting them onto'), 83411, 82, z=(1.06, 1.12))
    clip(c('even the air'), 83409, 435.4, z=(1.04, 1.12))
    clip(c('the carbon dioxide'), 83409, 562, z=(1.04, 1.12))
    clip(c('with a nuclear reactor'), 83412, 92, z=(1.04, 1.12))
    tfo = c('food')
    clip(c('the real limit'), 83408, 363.6, z=(1.06, 1.12), kin=('FOOD', None, tfo + 0.05, 760))

    # ===== PART 5: A small world =====
    chapter(5, 'A SMALL WORLD'); PART = 5
    clip(OFF[5], 83396, 335, z=(1.04, 1.1))
    clip(c('for part of the'), 83409, 22, z=(1.02, 1.1))
    clip(c('the reason was simple'), 83409, 152, z=(1.04, 1.12))
    t0 = c('one of those doctors')
    file(t0, [('HENRY SCHWARTZ', c('henry schwartz')), ('NAVY DOCTOR ON POLARIS', c('later described')), ('SUBMARINES, 1966-1969', c('later described') + 1.2)],
         header='U.S. NAVY MEDICINE ORAL HISTORY, 2022-23', size=58, cps=22)
    clip(c('with two or three weeks'), 83409, 192, z=(1.04, 1.12))
    tsp = c('and stayed on patrol')
    clip(c('they set the leg'), 83409, 63.5, z=(1.08, 1.14), kin=('SET, CAST,', 'AND STAYED ON PATROL', tsp + 0.05, 760))
    clip(c('most days though'), 83408, 300, z=(1.04, 1.12))
    tpc = c('polaris candy')
    clip(c('the crew treated it'), 83409, 172, z=(1.06, 1.12), kin=('"POLARIS CANDY"', None, tpc + 0.05, 760))
    clip(c('to fill the hours'), 83408, 282, z=(1.02, 1.1))
    clip(c('on one patrol'), 83408, 395, z=(1.04, 1.12))
    clip(c('now and then'), 83408, 442, z=(1.04, 1.12))
    clip(c('it was a small'), 83412, 272, z=(1.02, 1.1))
    clip(c('built around sixteen'), 83408, 342.6, z=(1.04, 1.14))

    # ===== PART 6: Coming home =====
    chapter(6, 'COMING HOME'); PART = 6
    clip(OFF[6], 83410, 145, z=(1.02, 1.1), type=[(['21 JANUARY 1961', 'NEW LONDON, CONNECTICUT'], OFF[6] + 0.4)])
    doc(c('she had spent'), 'log_1961_01_21', focus=(0.10, 0.19, 0.95, 0.61),
        hl=[(0.43, 0.205, 0.95, 0.224), (0.55, 0.548, 0.95, 0.566), (0.14, 0.566, 0.95, 0.586), (0.14, 0.586, 0.62, 0.606)],
        t_hl=c('sixty six days') - 0.2, hl_dur=3.2, label=['DECK LOG, 21 JANUARY 1961', 'SURFACED. MOORED, NEW LONDON'], zoom_t=c('she had spent') + 0.3)
    clip(c('the first nuclear missile patrol'), 83403, 455, z=(1.04, 1.12))
    tg = c('by nineteen sixty seven') + 0.2
    add(c('soon there were many'), 'count', mode='grid41', ev=dict(appear=tg, step=0.06))
    for i in range(0, 41, 4): fx(tg + i * 0.06, 'click', 0.12)
    tff = c('forty one for freedom')
    add(c('the navy called them'), 'kincard', text=('"41 FOR FREEDOM"', None), t_k=tff, ev=dict(appear=-100, step=0.06)); fx(tff, 'hit', 0.25)
    clip(c('george washington herself'), 83411, 165, z=(1.04, 1.12), type=[(['USS GEORGE WASHINGTON', '1959-1985'], c('george washington herself') + 0.4)])
    t0 = c('by then a new')
    file(t0, [('THE OHIO CLASS', c('the ohio class')), ('FROM 1981', c('the ohio class') + 0.8)], header='A NEW GENERATION', size=64, cps=18)
    clip(c('and the job never'), 84334, 11.0, z=(1.0, 1.06), color=True,
         type=[(['U.S. NAVY FILM, 1965'], c('and the job never') + 0.4, 120, 900, 32, 26)])
    t4 = c('four thousand')
    clip(c('by twenty fourteen'), 84334, 40, z=(1.04, 1.1), color=True, kin=('4,000+', 'DETERRENT PATROLS BY 2014', t4 + 0.05, 740))
    clip(c('every one of them'), 83411, 380, z=(1.02, 1.08))
    clip(c('and a crew that would'), 83400, 482, z=(1.04, 1.1))
    add(c('on the other side'), 'end'); fx(c('on the other side'), 'ping', 0.14, freq=880)
    for i, sh in enumerate(SHOTS):
        sh['t1'] = SHOTS[i + 1]['t0'] if i + 1 < len(SHOTS) else END
    chapters = [(0.0, CHAPTER_NAMES[1])] + [(CH[s], CHAPTER_NAMES[s]) for s in range(2, 7)]
    return {'shots': SHOTS, 'fx': FX, 'off': OFF, 'dur': DUR, 'end': END, 'chapters': chapters, 'title': T_TITLE}

# ---------- subtitles (helpers as in video 3) ----------
def sentences(text):
    out, cur = [], ''
    for p in re.split(r'(?<=[.?!])\s+', text.strip()):
        cur = (cur + ' ' + p).strip()
        if re.search(r'(?:^|\s)[A-Z]\.$', cur): continue
        out.append(cur); cur = ''
    if cur: out.append(cur)
    return out

def srt_time(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'

def best_break(text, target, window=14):
    gaps = [i for i, ch in enumerate(text) if ch == ' ']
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
    n = -(-len(sent) // maxc)
    if n <= 1: return [sent]
    out, rest = [], sent
    for k in range(n, 1, -1):
        i = best_break(rest, len(rest) / k)
        out.append(rest[:i]); rest = rest[i + 1:]
    out.append(rest)
    return out

def subtitles():
    cues = []
    for s in range(1, 7):
        txt = open(os.path.join(VID, 'voiceover_parts', sorted(os.listdir(os.path.join(VID, 'voiceover_parts')))[s - 1])).read()
        disp = sentences(' '.join(txt.split()))
        al = AL[s]['align']; wi = 0
        for dsp in disp:
            n = len(toks(dsp)); i0, i1 = wi, wi + n - 1; wi += n
            pieces = chunks_of(dsp); total = sum(len(p) for p in pieces); acc = 0
            for p in pieces:
                a = i0 + round((i1 - i0 + 1) * acc / total); acc += len(p)
                b = max(a, min(i0 + round((i1 - i0 + 1) * acc / total) - 1, i1))
                cues.append([OFF[s] + al[a][1], OFF[s] + al[b][2], '\n'.join(wrap(p))])
        assert wi == len(al), (s, wi, len(al))
    for k in range(len(cues) - 1):
        if cues[k + 1][0] - cues[k][1] < 0.6: cues[k][1] = cues[k + 1][0] - 0.02
    with open(os.path.join(VID, 'subtitles.en.srt'), 'w') as f:
        for n, (a, b, txt) in enumerate(cues, 1):
            f.write(f'{n}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')
    return len(cues)

def mmss(x):
    x = int(x); return f'{x // 60}:{x % 60:02d}'

if __name__ == '__main__':
    tl = build()
    n = subtitles()
    open(os.path.join(VID, 'chapters.txt'), 'w').write('\n'.join(f'{mmss(t)} {name}' for t, name in tl['chapters']) + '\n')
    sh = tl['shots']
    bad = [(round(s['t0'], 2), s['kind'], s.get('img') or s.get('variant') or s.get('photo')) for s in sh if s['t1'] - s['t0'] < 1.2]
    lens = sorted(((round(s['t1'] - s['t0'], 1), round(s['t0'], 1), s['kind'], s.get('img') or s.get('variant') or s.get('photo') or s.get('mode') or '') for s in sh), reverse=True)
    print('shots', len(sh), 'fx', len(tl['fx']), 'captions', n, 'end', tl['end'], f"({mmss(tl['end'])})")
    print('order ok', all(sh[i]['t0'] < sh[i + 1]['t0'] for i in range(len(sh) - 1)))
    print('short (<1.2 s)', bad)
    print('longest', lens[:10])
    print(open(os.path.join(VID, 'chapters.txt')).read())
