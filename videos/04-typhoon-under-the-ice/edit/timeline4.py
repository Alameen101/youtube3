# Video 4 edit decision list: every shot starts on the word it illustrates (word times from data/align_0N.json).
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
CHAPTER_NAMES = {1: 'Three submarines at the Pole', 2: 'The problem', 3: 'Building the giant',
                 4: 'What the CIA saw', 5: 'What happened', 6: 'The verdict'}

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

def paint(t0, img, z=(1.04, 1.12), x=(0.5, 0.5), y=(0.5, 0.5), grade='cold', flash=(), shake=(), punch=(), snow=False,
          type=(), kin=None, crack=False, zease='in'):
    type = [tuple(tp) + (120, 900, 44, 14)[len(tp) - 2:] for tp in type]      # (lines, t0[, x, y, size, cps])
    for tf, dur, peak in flash:
        fx(tf, 'crack' if crack else 'hit', 0.55 if crack else 0.18 + 0.2 * peak)
    for tp in punch:
        if len(tp) < 3 or tp[2]: fx(tp[0], 'hit', 0.2)
    for lines, tt, *_r in type: clicks(tt, ''.join(lines), _r[3] if len(_r) > 3 else 14)
    return add(t0, 'paint', img=img, z=z, x=x, y=y, grade=grade, flash=list(flash), shake=list(shake),
               punch=[tuple(p[:2]) for p in punch], snow=snow, type=type, kin=kin, zease=zease)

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
def build():
    global PART
    # ===== PART 1 (the first 60 s are the approved style sample) =====
    PART = 1
    paint(0.0, '01_001', z=(1.03, 1.13), y=(0.55, 0.55), type=[(['06 MAY 1986', 'NORTH POLE  90°N'], 0.5)])
    tc = c('cracks')
    paint(c('then the ice') - 0.05, '01_002', z=(1.06, 1.12), y=(0.42, 0.42), flash=[(tc - 0.02, 0.2, 0.85)],
          shake=[(tc, 16)], punch=[(tc, 0.07, False)], crack=True)
    paint(c('second') - 0.1, '01_003', z=(1.10, 1.06), x=(0.25, 0.75), flash=[(c('second') - 0.12, 0.12, 0.5)],
          punch=[(c('third'), 0.05)])
    smap(c('three american') - 0.15, 'pole3', three=c('three american') - 0.1, ray=c('ray') - 0.1,
         arch=c('archerfish') - 0.1, hawk=c('hawkbill') - 0.1, surf=c('surfaced'))
    for k in ('ray', 'archerfish', 'hawkbill'): fx(c(k) - 0.1, 'ping', 0.20, freq=1180)
    desk(c('it looks like') - 0.3, 'icex1986', ['U.S. NAVY PHOTO', '6 MAY 1986'], angle=-1.8)
    paint(c('because somewhere') - 0.1, '01_004', z=(1.04, 1.14), y=(0.35, 0.6), grade='teal', snow=True)
    tl = c('largest')
    paint(tl - 0.08, '01_005', z=(1.14, 1.06), zease='out', flash=[(tl - 0.08, 0.14, 0.6)],
          kin=('THE LARGEST SUBMARINE', 'EVER BUILT', tl + 0.1, 740))
    tw = c('twenty nuclear')
    smap(tw - 0.1, 'range', r0=tw + 0.3, r1=c('states', 2) + 0.3, bar=tw, wash=c('states', 2) + 0.2,
         text='20 MISSILES  //  RANGE ~8,300 KM (WESTERN ESTIMATE)', txt_t=tw + 0.2)
    fx(tw, 'ping', 0.22, freq=880); fx(c('states', 2) + 0.2, 'ping', 0.20, freq=1180)
    t0 = c('the soviets called') - 0.2
    file(t0, [('PROJECT 941', t0 + 0.4), ('NATO NAME:', t0 + 0.4 + 11 / 12)], stamp='TYPHOON', stamp_t=c('typhoon') - 0.05, cps=12)
    SHOTS[-1]['sub'] = 'SOVIET BALLISTIC MISSILE SUBMARINE'; SHOTS[-1]['size'] = 64
    paint(c('for years american'), '01_006', z=(1.05, 1.16), x=(0.4, 0.6), y=(0.5, 0.4))
    paint(c('the c i a studied'), '01_007', z=(1.04, 1.12), punch=[(c('counted'), 0.05)])
    doc(c('many of those reports'), 'nie85_cover', focus=(0.12, 0.71, 0.60, 0.85),
        hl=[(0.146, 0.733, 0.551, 0.765), (0.212, 0.765, 0.482, 0.794), (0.308, 0.794, 0.382, 0.821)],
        t_hl=c('declassified'), hl_dur=1.4, zoom_t=c('many of those reports') + 0.9)
    t0 = c('so today')
    file(t0, [('WHAT DID U.S. INTELLIGENCE SAY?', c('what', 2)), ('WHAT DID IT GET RIGHT?', c('what', 3)),
              ('WHAT DID IT GET WRONG?', c('what', 4))], size=58, cps=20)
    paint(c('to find out'), '01_001', z=(1.15, 1.25), x=(0.3, 0.6))
    # title card
    add(T_TITLE, 'title'); fx(T_TITLE + 0.1, 'hit', 0.4); fx(T_TITLE + 0.1, 'ping', 0.16, freq=880)
    clicks(T_TITLE + 0.6, 'WHAT THE CIA SAW UNDER THE ICE', 24, 0.08)

    def chapter(s, title):
        add(CH[s], 'chapter', num=s, title=title); clicks(CH[s] + 0.1, f'FILE {s:02d}', 20, 0.10); fx(CH[s] + 0.35, 'hit', 0.25)

    # ===== PART 2 =====
    chapter(2, 'THE PROBLEM'); PART = 2
    paint(OFF[2], '02_001', x=(0.6, 0.4), type=[(['THE 1960s'], OFF[2] + 0.4)])
    desk(c('but those early missiles'), 'yankee1977', ['U.S. NAVY PHOTO, 1977', 'SOVIET YANKEE CLASS'], angle=1.5)
    paint(c('to threaten american cities'), '02_002', z=(1.05, 1.15))
    smap(c('and to reach the atlantic'), 'giuk', fleet=c('northern fleet'), route=c('had to pass'), gre=c('greenland'),
         ice=c('iceland'), bri=c('britain'), gap=c('g i u k'), sosus=c('laid lines'))
    fx(c('northern fleet'), 'ping', 0.2, freq=880); fx(c('g i u k'), 'hit', 0.22)
    for k in ('greenland', 'iceland', 'britain'): fx(c(k), 'ping', 0.12, freq=1320)
    fx(c('laid lines'), 'ping', 0.16, freq=1180)
    paint(c('a secret network'), '02_003', grade='teal', snow=True, type=[(['SOSUS'], c('sosus'), 120, 900, 54, 10)])
    paint(c('early soviet submarines were noisy'), '02_004', z=(1.04, 1.13), x=(0.3, 0.6))
    paint(c('american attack submarines quieter'), '02_005', z=(1.04, 1.15), x=(0.3, 0.7), grade='teal', snow=True)
    paint(c('for the soviet navy it was'), '02_002', z=(1.22, 1.32), x=(0.7, 0.5), y=(0.4, 0.5))
    paint(c('the answer was not'), '03_004', z=(1.25, 1.15), x=(0.6, 0.5), kin=('A MISSILE THAT DID NOT', 'NEED TO CROSS IT', c('it was a missile') + 0.1, 740))
    smap(c('from the early'), 'bastion', usa=c('reach the united states', w=3), bar=c('the barents sea'), okh=c('okhotsk'),
         delta=c('the delta class'), arc=c('okhotsk') + 0.9)
    for k in ('the barents sea', 'okhotsk'): fx(c(k), 'ping', 0.2, freq=880)
    fx(c('reach the united states', w=3), 'ping', 0.16, freq=1180)
    paint(c('instead of sailing'), '02_006', z=(1.03, 1.12), x=(0.4, 0.6))
    desk(c('inside waters guarded'), 'bastion_dia1986', ['DEFENSE INTELLIGENCE AGENCY', 'ILLUSTRATION, 1986'], angle=-1.2)
    smap(c('western analysts called'), 'bastion2', word=c('bastions')); fx(c('bastions'), 'hit', 0.3)
    smap(c('and north of the barents'), 'polarice', ice=c('the arctic ocean'))
    fx(c('and north of the barents'), 'ping', 0.18, freq=880)
    paint(c('under the ice no aircraft'), '02_007', z=(1.04, 1.14), x=(0.3, 0.6))
    paint(c('and the ice itself'), '02_008', shake=[(c('cracking'), 9)], flash=[(c('cracking') - 0.02, 0.1, 0.3)], crack=True)
    paint(c('what the soviet navy needed'), '01_004', z=(1.2, 1.1), x=(0.65, 0.4), grade='teal', snow=True)

    # ===== PART 3 =====
    chapter(3, 'BUILDING THE GIANT'); PART = 3
    paint(OFF[3], '03_001', type=[(['SEVERODVINSK', 'WHITE SEA'], c('severodvinsk'))])
    desk(c('its giant building halls'), 'severodvinsk1984', ['U.S. DEFENSE PHOTO', 'SEVERODVINSK, MAY 1984'], angle=1.4)
    paint(c('in june nineteen seventy six'), '03_002', flash=[(c('keel'), 0.12, 0.4)],
          type=[(['JUNE 1976', 'KEEL LAID'], c('in june nineteen seventy six') + 0.3)])
    smap(c('the finished boat'), 'compare', ty=c('about one hundred'), ohio=c('the ohio class'), ohw=c('thirteen'),
         tyw=c('twenty three'), twice=c('nearly twice'))
    fx(c('about one hundred'), 'ping', 0.16, freq=880); fx(c('the ohio class'), 'ping', 0.16, freq=1180)
    fx(c('twenty three'), 'hit', 0.28); fx(c('nearly twice'), 'thud', 0.3)
    paint(c('the reason was inside'), '03_003', z=(1.03, 1.15), punch=[(c('two main hulls'), 0.05), (c('wrapped inside'), 0.05)])
    paint(c('it needed the room'), '03_004', type=[(['SS-N-20'], c('s s n twenty'), 120, 900, 54, 12)])
    te = c('eight thousand')
    smap(c('western estimates put'), 'range', r0=te, r1=c('washington') + 0.4, bar=c('western estimates put') + 0.3,
         wash=c('washington'), text='SS-N-20  //  RANGE ~8,300 KM (WESTERN ESTIMATE)', txt_t=c('western estimates put') + 0.4)
    fx(te, 'ping', 0.22, freq=880); fx(c('washington'), 'ping', 0.2, freq=1180)
    desk(c('the typhoon carried twenty'), 'typhoon1985', ['U.S. NAVY PHOTO', 'TYPHOON CLASS, 1985'], angle=-1.4)
    tb = c('break up')
    paint(c('and it was built for the ice'), '03_005', flash=[(tb - 0.02, 0.18, 0.8)], shake=[(tb, 14)],
          punch=[(tb, 0.06, False)], crack=True)
    desk(c('its crew of around'), 'typhoon1985stern', ['STERN VIEW, 1985'], angle=1.8)
    paint(c('a sauna'), '03_006', z=(1.04, 1.12), kin=('A SAUNA', 'AND A SMALL SWIMMING POOL', c('a sauna') + 0.1, 740))
    paint(c('in nineteen eighty the first'), '03_007', type=[(['1980  LAUNCHED'], c('in nineteen eighty the first') + 0.2, 120, 850, 40, 16),
                                                           (['1981  SEA TRIALS'], c('in nineteen eighty one'), 120, 935, 40, 16)])
    paint(c('it was the largest submarine the world'), '01_005', z=(1.22, 1.12), x=(0.35, 0.6))
    paint(c('and the americans were watching'), '01_006', z=(1.28, 1.16), x=(0.6, 0.4))

    # ===== PART 4 =====
    chapter(4, 'WHAT THE CIA SAW'); PART = 4
    paint(OFF[4], '04_001', z=(1.02, 1.22))
    paint(c('c i a analysts studied'), '04_002', z=(1.04, 1.14), x=(0.4, 0.6))
    t0 = c('one of their reports')
    file(t0, [('TYPHOON SSBN UNIT 5 PROBABLY', c('typhoon s s b n')), ('IN EARLY STAGE OF CONSTRUCTION', c('in early stage')),
              ('AT SEVERODVINSK SHIPYARD 402', c('at severodvinsk shipyard'))],
         header='TITLE OF A CIA REPORT', stamp='DECLASSIFIED', stamp_t=c('now declassified', w=1), size=54, cps=16)
    count(c('unit five meant'), 'count5')
    t0 = c('in april nineteen eighty four')
    file(t0, [('LAUNCHED: 1980', c('launched in nineteen')), ('SEA TRIALS: 1981', c('tested in the white')),
              ('REACTORS: 2', c('two reactors')), ('MISSILES: 20', c('twenty missiles')),
              ('WARHEADS: SEVERAL PER MISSILE', c('each carrying'))], header='CIA SPECIAL REPORT  //  APRIL 1984', cps=20)
    paint(c('but the bigger question'), '04_003', z=(1.04, 1.14), x=(0.6, 0.4))
    t0 = c('in nineteen eighty five a national')
    doc(t0, 'nie85_cover', focus=(0.24, 0.26, 0.76, 0.48),
        hl=[(0.273, 0.284, 0.640, 0.317), (0.273, 0.316, 0.705, 0.347), (0.273, 0.346, 0.665, 0.377), (0.270, 0.435, 0.595, 0.452)],
        t_hl=c('national intelligence estimate'), hl_dur=2.0, label=['NIE 11-3/8-84/85', '25 APRIL 1985'], zoom_t=t0 + 0.6)
    ys = [975 + 25.45 * i for i in range(10)]
    hl = [(683 / 1290, (y - 13) / 1662, (890 if i == 9 else 1106) / 1290, (y + 12) / 1662) for i, y in enumerate(ys)]
    t0 = c('it judged that')
    doc(t0, 'nie85_p48', focus=(0.49, 0.565, 0.89, 0.75), hl=hl, t_hl=c('operate under the arctic'),
        hl_dur=max(2.0, c('protect them') - c('operate under the arctic') + 0.6), label=['CIA ESTIMATE, APRIL 1985', 'PAGE 48'], zoom_t=t0 + 0.4)
    paint(c('by nineteen eighty seven'), '04_004', grade='teal', snow=True, type=[(['1987 ESTIMATE'], c('by nineteen eighty seven') + 0.4)])
    count(c('and it made a prediction'), 'expect8', appear=c('a total of eight') - 0.3, head='CIA ESTIMATE, 1987')
    paint(c('for the us navy this was'), '04_005', z=(1.04, 1.14), x=(0.3, 0.6), grade='teal', snow=True)
    desk(c('in january nineteen eighty six'), 'watkins', ['ADM. JAMES D. WATKINS', 'JANUARY 1986: THE MARITIME STRATEGY'], angle=-1.2)
    smap(c('it said that in a war'), 'strategy', go=c('would go after'), even=c('even in the protected'))
    fx(c('would go after'), 'ping', 0.18, freq=1180); fx(c('even in the protected'), 'hit', 0.22)
    paint(c('to do that they would'), '04_006', z=(1.04, 1.13), x=(0.4, 0.6))
    desk(c('which brings us back'), 'icex1986', ['6 MAY 1986', 'NORTH POLE'], angle=1.6)
    paint(c('the message was clear'), '04_007', z=(1.04, 1.12), kin=('THE ICE WOULD NOT BE', 'A SAFE HIDING PLACE', c('the ice would not') + 0.1, 740))

    # ===== PART 5 =====
    chapter(5, 'WHAT HAPPENED'); PART = 5
    count(OFF[5], 'eight6', appear=OFF[5] + 0.2, strike=c('built six'), head='CIA ESTIMATE: 8', foot='EXPECTED 8  //  BUILT 6')
    paint(c('they joined the northern fleet'), '05_001', punch=[(c('plans for a seventh'), 0.05)],
          type=[(['KOLA PENINSULA', 'NORTHERN FLEET'], c('kola'))])
    t0 = c('then the country that built')
    file(t0, [('DECEMBER 1991', c('in december nineteen')), ('THE SOVIET UNION ENDS', c('the soviet union came'))], size=64, cps=16)
    paint(c('russia inherited'), '05_002', z=(1.04, 1.14), x=(0.4, 0.6))
    paint(c('through the nineteen nineties'), '05_003', z=(1.04, 1.12))
    paint(c('and then came one of'), '05_002', z=(1.25, 1.35), x=(0.3, 0.5), punch=[(c('strangest'), 0.05)])
    t0 = c('in nineteen ninety one the united')
    file(t0, [('COOPERATIVE THREAT REDUCTION', c('a programme')), ('SECURE AND DESTROY', c('secure and destroy')),
              ('WEAPONS OF MASS DESTRUCTION', c('weapons of mass'))], header='U.S. CONGRESS  //  1991',
         stamp='NUNN-LUGAR', stamp_t=c('nunn lugar'), size=54, cps=20)
    t0 = c('after the two senators')
    if os.path.exists(os.path.join(VID, 'media', 'photos', 'nunn.jpg')) and os.path.exists(os.path.join(VID, 'media', 'photos', 'lugar.jpg')):
        add(t0, 'multi', items=[('nunn', 640, 480, -2.5, c('sam nunn') - t0 - 0.3, 'SEN. SAM NUNN'),
                                ('lugar', 1280, 470, 2.0, c('richard lugar') - t0 - 0.3, 'SEN. RICHARD LUGAR')])
        fx(c('sam nunn') - 0.3, 'slide', 0.16); fx(c('richard lugar') - 0.3, 'slide', 0.16)
        clicks(c('sam nunn') + 0.4, 'SEN. SAM NUNN', 22); clicks(c('richard lugar') + 0.4, 'SEN. RICHARD LUGAR', 22)
    else:
        file(t0, [('SEN. SAM NUNN', c('sam nunn')), ('SEN. RICHARD LUGAR', c('richard lugar'))], size=64, cps=16)
    desk(c('in nineteen ninety nine the us'), 'typhoon1999', ['U.S. DEFENSE DEPT. PHOTO, 1999', 'BEFORE DISMANTLING'], angle=-1.5)
    paint(c('that summer one of the giants'), '05_004', z=(1.04, 1.13), x=(0.6, 0.4))
    paint(c('the country whose navy'), '05_005', punch=[(c('helping to pay'), 0.05)])
    paint(c('more typhoons followed'), '05_005', z=(1.3, 1.2), x=(0.2, 0.4))
    paint(c('the very first now named'), '05_006', type=[(['DMITRY DONSKOY'], c('dmitry'))])
    paint(c('in december twenty oh five'), '05_006', z=(1.22, 1.32), x=(0.6, 0.4),
          kin=('DECEMBER 2005', 'FIRST BULAVA FIRED FROM UNDER WATER', c('in december twenty oh five') + 0.1, 740))
    paint(c('in february twenty twenty three'), '05_007', z=(1.03, 1.12),
          type=[(['FEBRUARY 2023', 'RETIRED'], c('in february twenty twenty three') + 0.3)])

    # ===== PART 6 =====
    chapter(6, 'THE VERDICT'); PART = 6
    paint(OFF[6], '04_003', z=(1.2, 1.3), x=(0.3, 0.5))
    paint(c('on the machine itself'), '06_001', type=[(['THE MACHINE:  CLOSE'], c('on the machine itself') + 0.5, 120, 900, 50, 14)])
    paint(c('satellites tracked the boats'), '01_006', z=(1.2, 1.3), x=(0.7, 0.5))
    desk(c('analysts counted them'), 'typhoon1985', None, angle=1.8)
    smap(c('on the plan they were'), 'plan', word=c('right too')); fx(c('right too'), 'hit', 0.25)
    count(c('where they were wrong'), 'eight6', appear=c('where they were wrong') + 0.2, strike=c('only six'),
          head='THE FUTURE:  WRONG', foot='EXPECTED 8  //  BUILT 6')
    desk(c('in the mid nineteen eighties'), 'typhoon1999', None, angle=1.5)
    paint(c('and that american money'), '05_005', z=(1.12, 1.22), x=(0.7, 0.5))
    paint(c('not one typhoon'), '06_002', z=(1.03, 1.12))
    paint(c('the hunt under the ice that both'), '04_005', z=(1.2, 1.1), x=(0.6, 0.4), grade='teal', snow=True)
    paint(c('the ice is still there'), '06_003', z=(1.02, 1.1))
    paint(c('and submarines still move'), '06_004', z=(1.04, 1.12), grade='teal', snow=True)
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
