# Video 5 edit decision list (built on video 4's timeline4.py): every shot starts on the word it illustrates (word times from data/align_0N.json).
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
TITLE, CHAP, TAIL = 3.0, 1.9, 8.0
CHAPTER_NAMES = {1: 'Christmas Eve at NORAD', 2: 'The Cold War command', 3: 'The legend',
                 4: 'What the 1955 record says', 5: 'Santa on the plotting board', 6: 'Seventy years later'}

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
def lr(t0, rows):
    fx(t0, 'slide', 0.16)
    for a, b, tr in rows: clicks(tr, a, 26); clicks(tr + 0.55, b, 26)
    return add(t0, 'lr', rows=rows)

def build():
    global PART
    def chapter(s, title):
        add(CH[s], 'chapter', num=s, title=title); clicks(CH[s] + 0.1, f'FILE {s:02d}', 20, 0.10); fx(CH[s] + 0.35, 'hit', 0.25)

    # ===== PART 1: Christmas Eve =====
    PART = 1
    paint(0.0, '01_001', z=(1.03, 1.12), y=(0.55, 0.5), type=[(['CHRISTMAS EVE', 'NORAD  //  COLORADO'], 0.6)])
    desk(c('in colorado more than'), 'nts2012', ['U.S. AIR FORCE PHOTO', 'NORAD TRACKS SANTA, 2012'], angle=-1.4)
    th = c('a hundred thousand')
    paint(c('over christmas eve'), '01_002', z=(1.05, 1.14), x=(0.4, 0.6), kin=('100,000+ CALLS', 'ON CHRISTMAS EVE', th + 0.1, 740))
    paint(c('and every one of those'), '01_003', z=(1.04, 1.12), y=(0.45, 0.4))
    paint(c('the command is norad'), '01_004', grade='cold', snow=True,
          type=[(['NORAD', 'NORTH AMERICAN AEROSPACE DEFENSE COMMAND'], c('the command is norad') + 0.4, 120, 860, 38, 30)])
    paint(c('on every other night'), '06_008', z=(1.15, 1.25), x=(0.62, 0.6), y=(0.6, 0.55), grade='cold', snow=True)
    paint(c('so how did a cold war'), '01_001', z=(1.18, 1.28), x=(0.65, 0.5), y=(0.5, 0.45),
          kin=('HOW DID A COLD WAR COMMAND', 'END UP TRACKING SANTA?', c('so how did a cold war') + 0.1, 740))
    paint(c('there is a famous answer'), '02_006', z=(1.05, 1.12), x=(0.45, 0.4))
    paint(c('a red emergency phone') - 0.1, '01_005', z=(1.06, 1.14), punch=[(c('a red emergency phone') + 0.1, 0.05)])
    paint(c('a newspaper misprint') - 0.1, '01_006', z=(1.06, 1.14), punch=[(c('a newspaper misprint') + 0.1, 0.05)])
    paint(c('a stern colonel') - 0.1, '02_007', z=(1.06, 1.16), y=(0.55, 0.5), punch=[(c('a stern colonel') + 0.1, 0.05)])
    paint(c("it's a good story"), '03_004', z=(1.2, 1.1), x=(0.45, 0.5), zease='out')
    t0 = c('but the newspapers')
    file(t0, [('THE NEWSPAPERS OF 1955', c('of nineteen fifty five')), ('TELL IT A LITTLE DIFFERENTLY', c('tell it a little'))],
         header='THE LEGEND  //  THE RECORD', size=58, cps=20)
    paint(c('and the real version'), '02_002', z=(1.04, 1.14), x=(0.6, 0.4), grade='cold', snow=True)
    ts = c('subscribe')
    paint(c('if you like cold war stories'), '04_005', z=(1.1, 1.18), grade='cold', sub=(ts - 0.3, c('every week') + 0.6))
    # title card
    add(T_TITLE, 'title'); fx(T_TITLE + 0.1, 'hit', 0.4); fx(T_TITLE + 0.1, 'ping', 0.16, freq=880)
    clicks(T_TITLE + 0.6, 'THE COLD WAR STORY BEHIND THE LEGEND', 24, 0.08)

    # ===== PART 2: The command =====
    chapter(2, 'THE COLD WAR COMMAND'); PART = 2
    paint(OFF[2], '02_001', z=(1.04, 1.13), x=(0.4, 0.6), grade='cold', snow=True, type=[(['COLORADO SPRINGS', '1955'], OFF[2] + 0.3)])
    paint(c('ten years after'), '02_003', z=(1.04, 1.16), y=(0.55, 0.45), kin=('BOTH SIDES HAVE', 'NUCLEAR WEAPONS', c('both sides have') + 0.1, 740))
    paint(c('and the soviet union is building'), '02_002', z=(1.05, 1.15), x=(0.35, 0.6), grade='cold')
    smap(c('the shortest way'), 'over', ussr=c('the shortest way') + 0.5, usa=c('to the united states'), route=c("it's over the top"),
         pole=c('the north pole'), txt=c("it's over the top"))
    fx(c('to the united states'), 'ping', 0.16, freq=1180); fx(c('the north pole'), 'ping', 0.2, freq=880)
    paint(c('so in colorado springs'), '02_004', z=(1.04, 1.13), x=(0.4, 0.6),
          type=[(['CONTINENTAL AIR DEFENSE COMMAND', 'CONAD'], c('the continental air'), 120, 880, 40, 22)])
    paint(c('its job is to spot'), '06_003', z=(1.04, 1.14), grade='cold', flash=[(c('raise the alarm'), 0.12, 0.35)])
    paint(c('inside its operations centre'), '02_005', z=(1.03, 1.16), y=(0.5, 0.42))
    paint(c('and on the desks'), '02_006', z=(1.04, 1.14), x=(0.35, 0.6))
    paint(c('in a crisis'), '01_005', z=(1.1, 1.2), x=(0.5, 0.55))
    paint(c('one of the officers'), '02_007', z=(1.04, 1.14), y=(0.5, 0.45),
          type=[(['COL. HARRY SHOUP', 'CONAD, 1955'], c('colonel harry shoup'))])
    tr = c('rang')
    paint(c('in late nineteen fifty five'), '02_008', z=(1.06, 1.16), flash=[(tr, 0.14, 0.5)], shake=[(tr, 10)], ring=tr - 0.05)

    # ===== PART 3: The legend =====
    chapter(3, 'THE LEGEND'); PART = 3
    paint(OFF[3], '03_001', z=(1.03, 1.12), x=(0.45, 0.55), type=[(['THE LEGEND', 'AS SHOUP TOLD IT, YEARS LATER'], OFF[3] + 0.4, 120, 860, 40, 20)])
    tg = c('grabbed it')
    paint(c('the phone that rang'), '03_002', z=(1.05, 1.13), punch=[(tg, 0.06)], ring=c('the phone that rang'))
    paint(c('instead he heard'), '03_003', z=(1.08, 1.16), x=(0.35, 0.3), y=(0.45, 0.4))
    paint(c('in nineteen ninety nine'), '03_004', z=(1.04, 1.14), type=[(['SHOUP TO THE ASSOCIATED PRESS', '1999'], c('in nineteen ninety nine') + 0.3, 120, 860, 40, 22)])
    t0 = c("hey you're") - 0.6
    file(t0, [('"HEY, YOU\'RE NOT SANTA."', c("hey you're"))], header='AS SHOUP TOLD IT  //  AP, 1999', size=64, cps=18)
    paint(c('shoup said he decided'), '03_005', z=(1.04, 1.12), x=(0.45, 0.55))
    t0 = c('ho ho ho') - 0.5
    file(t0, [('"HO, HO, HO! YES, I AM SANTA CLAUS.', c('ho ho ho')), ('HAVE YOU BEEN A GOOD BOY?"', c('have you been'))],
         header='AS SHOUP TOLD IT  //  AP, 1999', size=54, cps=18)
    paint(c('according to shoup and his family'), '03_006', z=(1.04, 1.13), x=(0.45, 0.55))
    paint(c('she explained where'), '01_006', z=(1.12, 1.2), x=(0.5, 0.45), type=[(['SEARS ADVERTISEMENT', 'LOCAL NEWSPAPER, 1955'], c('placed by the sears'), 120, 860, 40, 22)])
    paint(c('but the number in the ad'), '03_006', z=(1.25, 1.35), x=(0.7, 0.72), y=(0.45, 0.4), punch=[(c('was wrong'), 0.05)])
    paint(c("instead of santa's"), '02_005', z=(1.08, 1.18), y=(0.45, 0.45), ring=c("instead of santa's line") + 0.8)
    paint(c('and the calls kept coming'), '03_007', z=(1.04, 1.13), ring=c('and the calls kept coming') + 0.1)
    paint(c('so the story goes'), '02_006', z=(1.2, 1.3), x=(0.6, 0.5), y=(0.45, 0.5))
    paint(c("that's the legend"), '03_001', z=(1.2, 1.12), x=(0.7, 0.55), zease='out',
          kin=('THE LEGEND', 'REPEATED ON TV, IN BOOKS, BY NORAD', c("that's the legend") + 0.1, 740))
    paint(c('but the newspapers'), '01_006', z=(1.1, 1.22), y=(0.5, 0.45))

    # ===== PART 4: The record =====
    chapter(4, 'WHAT THE 1955 RECORD SAYS'); PART = 4
    paint(OFF[4], '04_001', z=(1.03, 1.13), grade='cold', type=[(['30 NOVEMBER 1955', 'THE FIRST CALL'], c('the thirtieth'))])
    paint(c('not on christmas eve'), '04_001', z=(1.2, 1.28), x=(0.4, 0.45), grade='cold',
          kin=('NOT CHRISTMAS EVE', 'MORE THAN THREE WEEKS EARLIER', c('not on christmas eve') + 0.1, 740))
    paint(c('the next day'), '04_002', z=(1.04, 1.14), x=(0.6, 0.5),
          type=[(['INTERNATIONAL NEWS SERVICE', '1 DECEMBER 1955'], c('the international news') , 120, 860, 40, 22)])
    paint(c('one of them the pasadena'), '04_003', z=(1.04, 1.13), type=[(['PASADENA INDEPENDENT'], c('pasadena'), 120, 900, 44, 18)])
    paint(c('according to that story'), '04_004', z=(1.04, 1.14), x=(0.55, 0.6),
          kin=('THE CHILD REVERSED', 'TWO DIGITS', c('reversed two digits') + 0.1, 740))
    paint(c("and colonel shoup's answer"), '03_005', z=(1.12, 1.2), x=(0.5, 0.45))
    t0 = c('the child asked whether')
    tq = c('there may be')
    file(t0, [('"THERE MAY BE A GUY CALLED', tq), ('SANTA CLAUS AT THE NORTH POLE,', c('santa claus at the north pole', 2)),
              ("BUT HE'S NOT THE ONE I WORRY", c("but he's not")), ('ABOUT COMING FROM THAT DIRECTION."', c('about coming'))],
         header='INTERNATIONAL NEWS SERVICE  //  1 DECEMBER 1955', size=50, cps=22)
    smap(c("that's a cold war answer"), 'worry', pole=c('from the north pole'), route=c('it was a soviet bomber') - 0.2,
         txt=c("that's a cold war answer") + 0.3)
    fx(c('from the north pole'), 'ping', 0.18, freq=880); fx(c('it was a soviet bomber'), 'hit', 0.3)
    lr(c('so which version'), [('CHRISTMAS EVE', '30 NOVEMBER', c('so which version') + 0.3),
                               ('A MISPRINTED AD', 'TWO DIGITS REVERSED', c('a misprint')),
                               ('"HO, HO, HO"', '"NOT THE ONE I WORRY..."', c('a warm'))])
    paint(c('even now the sources'), '04_006', z=(1.04, 1.14), x=(0.45, 0.55))
    paint(c("shoup's children have said"), '03_006', z=(1.06, 1.14), x=(0.5, 0.55))
    paint(c('the nineteen fifty five news story says'), '04_004', z=(1.2, 1.3), x=(0.6, 0.55))
    paint(c('writers who have dug'), '04_006', z=(1.25, 1.35), x=(0.4, 0.5))
    paint(c('but the basic story'), '03_003', z=(1.04, 1.12), x=(0.4, 0.35))
    paint(c('and what the colonel did next'), '02_004', z=(1.14, 1.24), x=(0.5, 0.55))

    # ===== PART 5: The map =====
    chapter(5, 'SANTA ON THE PLOTTING BOARD'); PART = 5
    paint(OFF[5], '05_001', z=(1.03, 1.12), x=(0.5, 0.45))
    paint(c('on the giant plexiglass'), '02_005', z=(1.06, 1.3), x=(0.45, 0.5), y=(0.45, 0.3))
    ts = c('santa claus and his sleigh')
    paint(ts - 0.1, '05_002', z=(1.04, 1.2), x=(0.55, 0.62), y=(0.45, 0.3), flash=[(ts - 0.1, 0.12, 0.4)])
    paint(c('it stayed'), '05_002', z=(1.3, 1.36), x=(0.66, 0.68), y=(0.3, 0.3), kin=('IT STAYED.', None, c('it stayed') + 0.1, 760))
    paint(c('he had seen an opportunity'), '02_007', z=(1.16, 1.08), y=(0.45, 0.5), zease='out')
    paint(c('shoup was used to'), '05_004', z=(1.04, 1.13), x=(0.45, 0.55))
    paint(c('in nineteen fifty five people'), '05_003', z=(1.04, 1.13))
    paint(c('here was a chance'), '05_001', z=(1.15, 1.25), x=(0.5, 0.4))
    paint(c('so shoup brought in'), '04_002', z=(1.1, 1.2), x=(0.6, 0.55))
    paint(c('on the twenty third'), '05_005', z=(1.04, 1.13),
          type=[(['ASSOCIATED PRESS', 'COLORADO SPRINGS, 23 DECEMBER 1955'], c('the associated press') , 120, 860, 40, 24)])
    t0 = c('note to the kiddies') - 0.4
    file(t0, [('"NOTE TO THE KIDDIES: SANTA CLAUS', c('note to the kiddies')), ('FRIDAY WAS ASSURED SAFE PASSAGE', c('friday was')),
              ('INTO THE UNITED STATES BY THE', c('into the united')), ('CONTINENTAL AIR DEFENSE COMMAND."', c('continental air defense'))],
         header='ASSOCIATED PRESS  //  23 DECEMBER 1955', size=50, cps=24)
    tf = c('from those who')
    paint(c('the command the story said'), '05_006', z=(1.04, 1.14), grade='cold',
          kin=('"FROM THOSE WHO DO NOT', 'BELIEVE IN CHRISTMAS."', tf + 0.05, 740))
    paint(c('nobody needed to ask'), '04_005', z=(1.12, 1.2), x=(0.45, 0.5), grade='cold', snow=True)
    paint(c('it was christmas fun'), '05_007', z=(1.04, 1.13), grade='cold', snow=True)
    paint(c('the skies over north america'), '01_004', z=(1.15, 1.25), x=(0.62, 0.6), y=(0.45, 0.4), grade='cold', snow=True)

    # ===== PART 6: Seventy years =====
    chapter(6, 'SEVENTY YEARS LATER'); PART = 6
    paint(OFF[6], '05_002', z=(1.12, 1.22), x=(0.6, 0.65), y=(0.35, 0.3))
    paint(c('in nineteen fifty eight'), '06_001', z=(1.04, 1.13),
          type=[(['1958', 'NORAD: UNITED STATES + CANADA'], c('in nineteen fifty eight') + 0.3, 120, 860, 40, 22)])
    paint(c('in the nineteen sixties'), '06_002', z=(1.04, 1.13), type=[(['1960s', 'UPDATES TO RADIO STATIONS'], c('in the nineteen sixties') + 0.2, 120, 880, 40, 24)])
    paint(c('in the nineteen seventies'), '06_003', z=(1.04, 1.13), grade='cold', type=[(['1970s', 'FILMS FOR TELEVISION'], c('in the nineteen seventies') + 0.2, 120, 880, 40, 24)])
    paint(c('and fighter jets'), '06_004', z=(1.04, 1.14), x=(0.55, 0.45), grade='cold')
    desk(c('in the nineteen nineties'), 'nts2013', ['U.S. AIR FORCE PHOTO', 'NORAD TRACKS SANTA, 2013'], angle=1.4)
    paint(c('today there are apps'), '06_005', z=(1.04, 1.13), type=[(['TODAY', 'WEBSITE, APPS, PHONE LINE'], c('today there are apps') + 0.2, 120, 880, 40, 24)])
    paint(c('harry shoup retired'), '02_007', z=(1.2, 1.12), y=(0.4, 0.45), zease='out')
    paint(c('for the rest of his life'), '06_006', z=(1.03, 1.12), x=(0.5, 0.45))
    paint(c("he's still remembered"), '06_006', z=(1.2, 1.3), x=(0.35, 0.45),
          type=[(['THE "SANTA COLONEL"', 'DIED 2009'], c("he's still remembered") + 0.4, 120, 860, 44, 20)])
    paint(c('the soviet union is gone'), '06_007', z=(1.03, 1.12), grade='cold', snow=True)
    desk(c('but the command that was'), 'nts2009', ['U.S. DEFENSE DEPT. PHOTO', 'NORAD TRACKS SANTA, 2009'], angle=-1.4)
    paint(c('and once a year'), '06_008', z=(1.03, 1.12), grade='cold', snow=True)
    tw = c('one wrong number')
    paint(c('it all began'), '02_008', z=(1.15, 1.25), x=(0.4, 0.45), kin=('ONE WRONG NUMBER', 'WINTER 1955', tw + 0.1, 740), ring=c('it all began') + 0.05)
    add(c('if you want to see'), 'end'); fx(c('if you want to see'), 'ping', 0.14, freq=880)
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
