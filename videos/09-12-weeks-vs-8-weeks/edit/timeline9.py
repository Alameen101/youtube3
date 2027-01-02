# Video 9 edit decision list: real U.S. Marine Corps film and two archive cards, cut on the words (word times from
# data/align_0N.json). SHOTS are the pictures, OVER are texts and graphics that may run across cuts, FX are sounds.
# The 12-week side is always black and white, the 8-week side is colour. Every film shot carries a small label with its real
# place and date. Film windows are checked against data/scenes.json (cuts) and data/v7_used.json (film used in Video 7).
# Also writes subtitles.en.srt and chapters.txt. Usage: python3 timeline9.py
import os, re, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'data'))
from spoken import words as toks

FPS = 24; GAP = 1.0; LEAD = 0.07        # pictures change a moment before the word
def mp3_len(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
DUR = {s: mp3_len(os.path.join(VID, 'media', 'audio', f'0{s}.mp3')) for s in range(1, 7)}
AL = {s: json.load(open(os.path.join(HERE, 'data', f'align_0{s}.json'))) for s in range(1, 7)}
SCENES = json.load(open(os.path.join(HERE, 'data', 'scenes.json'))); USED = json.load(open(os.path.join(HERE, 'data', 'v7_used.json')))
CHAPTER_NAMES = {1: 'The log', 2: 'The cut', 3: 'The man in the hat', 4: 'The door', 5: 'Same job, less time', 6: 'The score'}
OFF = {1: 0.4}
for s in range(2, 7): OFF[s] = round(OFF[s - 1] + DUR[s - 1] + GAP, 3)

#        file name             side (12 = black and white)  label shown on the film
REELS = {'A': ('127-r-3261', 12, 'PARRIS ISLAND, BEFORE THE CUT'), 'B': ('330-dimoc-23489dn', 8, 'SAN DIEGO, 1969'),
         'P1': ('127-r-3644', 0, 'PARRIS ISLAND, 1965'), 'P2': ('127-r-3645', 0, 'PARRIS ISLAND, 1965'),
         'I1': ('127-r-3410', 0, 'CAMP GEIGER, 1962'), 'I2': ('127-r-3411', 0, 'CAMP GEIGER, 1962'),
         'VN': ('428-npc-35938', 0, 'VIETNAM, 1965'), 'LC': ('111-lc-48887', 0, 'NEAR DA NANG, APRIL 1965')}
MONO = {'A', 'LC'}

PART = 1
def c(phrase, nth=1, w=0, d=0.0, s=None):
    """time of word w of the nth occurrence of the phrase in the current part"""
    s = s or PART; ws = [x for x, a, b in AL[s]['align']]; q = toks(phrase); hits = 0
    for i in range(len(ws) - len(q) + 1):
        if ws[i:i + len(q)] == q:
            hits += 1
            if hits == nth: return round(OFF[s] + AL[s]['align'][i + w][1] + d, 3)
    raise SystemExit(f'cue not found in part {s}: {phrase!r} ({nth})')

SHOTS, OVER, FX, WARN = [], [], [], []
def fx(t, name, gain, **kw): FX.append([round(t, 3), name, gain, kw])
def clicks(t0, text, cps, gain=0.10):
    for i, ch in enumerate(text):
        if ch.strip(): fx(t0 + i / cps, 'click', gain)
def mmss(x): return f'{int(x // 60)}:{x % 60:05.2f}'

def add(t0, kind, lead=LEAD, **kw):
    sh = dict(t0=round(max(0.0, t0 - (lead if SHOTS else 0)), 3), kind=kind, **kw); SHOTS.append(sh); return sh
def m(x):
    """'5:19.2' -> seconds"""
    if isinstance(x, (int, float)): return float(x)
    a, b = x.split(':'); return int(a) * 60 + float(b)
def film(t0, reel, tin, z=(1.03, 1.09), x=(.5, .5), y=(.35, .35), speed=1.0, win=None, dim=0.0, blur=0, floor=40, lift=74, night=False, reuse=False, tag=True, own=False):
    """own: colour balance from the shot itself, not from its reel"""
    return add(t0, 'film', reel=reel, tin=m(tin), z=z, x=x, y=y, speed=speed, win=[m(q) for q in win] if win else None, dim=dim, blur=blur, floor=floor, lift=lift, night=night, reuse=reuse, tag=tag, **({'own': True} if own else {}))
def split(t0, l, r, slide=True, reuse=False):
    """l and r: (reel, time in, horizontal centre 0..1, size, night scene)"""
    mk = lambda q: dict(reel=q[0], tin=m(q[1]), x=q[2], z=q[3] if len(q) > 3 else 1.04, speed=1.0, win=None, floor=40, lift=74, night=len(q) > 4 and q[4], reuse=reuse)
    if slide: fx(t0 - LEAD, 'slide', 0.10)
    return add(t0, 'split', left=mk(l), right=mk(r), slide=slide)
def card(t0, name, cam, hl=()):
    for box, th, dur in hl: fx(th, 'marker', 0.10, dur=round(dur, 2))
    return add(t0, 'card', name=name, cam=list(cam), hl=list(hl))
def over(what, t0, t1=None, **kw):
    """t1=None: until the end of the picture that is on screen at t0"""
    OVER.append(dict(name=what, t0=round(t0, 3), t1=None if t1 is None else round(t1, 3), kw=kw)); return OVER[-1]

# ---- shortcuts that also place the sound ----
def typed(t0, lines, t1=None, **kw): clicks(t0, ''.join(lines), kw.get('cps', 24)); return over('typed', t0, t1, lines=lines, **kw)
def big(t0, l1, l2=None, t2=None, t1=None, **kw): fx(t0, 'hit', 0.22); return over('big', t0, t1, l1=l1, l2=l2, t2=t2, **kw)
def change(t0, l1, tb, l2, sub=None, t1=None, **kw): fx(t0, 'hit', 0.18); fx(tb, 'slash', 0.16); fx(tb + 0.05, 'hit', 0.24); return over('change', t0, t1, l1=l1, tb=tb, l2=l2, sub=sub, **kw)
def stack(items, t1, **kw):
    for _, tt, _, mark in items: fx(tt, 'slash' if mark == 'x' else 'hit', 0.14 if mark == 'x' else 0.2)
    return over('stack', items[0][1], t1, items=items, **kw)
def label(t0, txt, side, half, t1=None, strike=None):
    fx(t0, 'hit', 0.16)
    if strike: fx(strike, 'slash', 0.2)
    return over('side_label', t0, t1, txt=txt, side=side, half=half, strike=strike)
WINNERS = [12, 8, 12, 8, 8]
def round_title(t0, t1, n, name, tn):
    for k in range(3): fx(t0 + 0.02 + k * 0.30, 'bell', 0.15 if k else 0.17)
    fx(tn, 'hit', 0.26); return over('round_title', t0, t1, n=n, name=name, tn=tn, winners=WINNERS)
SCORE = []      # (time, 12-week points, 8-week points) for the small counter
def point(t0, t1, a, b, side, tf, note=None):
    fx(t0, 'slide', 0.12); fx(tf, 'thud' if side else 'hit', 0.32 if side else 0.2)
    if side: fx(tf + 0.05, 'ding', 0.10)
    SCORE.append((t0, t1, a + (side == 12), b + (side == 8))); return over('score_pop', t0, t1, a=a, b=b, side=side, tf=tf, note=note)

CARDS = {'log': '8039_05.jpg', 'title': '8039_01.jpg', 'grad': '8039_03.jpg', 'visit': '5122_01.jpg', 'signs': '5122_07.jpg', 'gym': '5122_08.jpg'}
PAGE, PAGE_CAP = (0.0, 0.0, 1.0, 1.0), (0.0, -0.02, 1.0, 1.15)       # PAGE_CAP leaves room under the card for a caption

def build():
    global PART
    for q in (SHOTS, OVER, FX, WARN, SCORE): q.clear()
    # ===================================================== PART 1: The log =====================================================
    PART = 1
    film(0.0, 'P2', '10:28.6', z=(1.10, 1.17), x=(.35, .4), y=(.75, .7))
    film(c('august'), 'P2', '0:50.3', z=(1.55, 1.8), x=(.56, .58), y=(.42, .42))
    LINE = (.162, .768, .829, .802); LOG = (.445, .768, .583, .802); CONF = (.643, .768, .829, .802); AFR = (.162, .768, .370, .802)
    t = c('high on the confidence course')
    card(t, 'log', [(t, 0, CONF, .52), (c('a young recruit') - .2, 1.7, LOG, .44), (c('we know about him') - .1, 1.8, PAGE_CAP, .94), (c('it says that the recruit') - .1, 1.5, AFR, .52)],
         [(LOG, c('clinging') - .05, .7), ((.162, .768, .448, .802), c('one typed line'), .7), ((.580, .768, .829, .802), c('one typed line') + .75, .6)])
    typed(c('on this card') + .1, ['U.S. NATIONAL ARCHIVES, CARD 127-R-8039'], c('it says that the recruit') - .15, y=968, size=38, cps=30)
    typed(c('appears to be'), ['(ATB) = APPEARS TO BE'], y=900)
    film(c("the card doesn't give his name"), 'A', '8:56.5')
    typed(c("doesn't give his name"), ['NAME: NOT GIVEN'])
    t = c('but it does give the name'); ty = c('your first eighty days')
    card(t, 'title', [(t, 0, (.15, .13, .93, .43), .95), (ty - .9, 1.3, (.159, .350, .347, .382), .40)], [((.159, .350, .347, .382), ty, 1.0)])
    film(c('eighty days', 2), 'A', '5:19.2')
    big(c('eighty days', 2), '80 DAYS', 'ABOUT 12 WEEKS', t2=c('twelve weeks near'))
    film(c('that was how long'), 'A', '7:39.35', z=(1.03, 1.10), y=(.25, .25))
    t = c('the card is dated')
    card(t, 'title', [(t, 0, (.315, .10, .92, .26), .95), (c('the twenty third') - .5, 1.0, (.808, .160, .903, .190), .27)], [((.808, .160, .903, .190), c('the twenty third'), .9)])
    film(c('nine days later'), 'A', '3:11.1', y=(.4, .4))
    big(c('nine days later'), '9 DAYS LATER')
    film(c('marine boot camp was cut'), 'B', '1:09.3', z=(1.03, 1.08), y=(.55, .7))
    change(c('from twelve weeks'), '12 WEEKS', c('to eight', w=1), '8 WEEKS', sub='SEPTEMBER 1, 1965')
    t = c('when the film came out')
    card(t, 'title', [(t, 0, (.10, .30, .62, .43), .9), (t + .4, 4.6, (.159, .350, .347, .382), .36)], [((.159, .350, .347, .382), t - 1, .3)])
    big(c('it still had the old name'), 'STILL “80 DAYS”', 'WHEN IT CAME OUT IN 1966', t2=c('it still had the old name') + .5, size=112, y=770, panel=True)
    split(c('so two kinds of marines'), ('A', '6:43.6', .42), ('B', '7:41.0', .5))
    split(c('the twelve week men'), ('A', '4:26.75', .5), ('B', '4:56.3', .5), slide=False)
    label(c('the twelve week men'), '12 WEEKS', 12, 0); label(c('and the eight week men', w=1), '8 WEEKS', 8, 1)
    film(c('and both will tell you'), 'B', '15:36.5', y=(.55, .55))
    film(c('today we settle it'), 'A', '11:48.2', z=(1.12, 1.18), y=(.5, .5))
    film(c('five rounds'), 'A', '11:43.4', z=(1.05, 1.10), y=(.45, .45))
    point(c('five rounds') - .05, c('with the marine corps own film') + .35, 0, 0, None, c('one point each'), note='5 ROUNDS, 1 POINT EACH')
    film(c('with the marine corps own film'), 'B', '0:35.3', z=(1.03, 1.07), y=(.45, .45))
    t = c('and its own records')
    card(t, 'signs', [(t, 0, PAGE, .74), (t, 2.0, PAGE, .86)])
    film(c('in the middle'), 'B', '10:37.2', win=('10:36.9', '10:43.2'), night=True, y=(.85, .85))
    film(c("there's a door"), 'B', '10:48.3', win=('10:48.2', '10:54.8'), night=True)
    film(c('behind it the weeks'), 'B', '10:39.1', win=('10:36.9', '10:43.2'), night=True, y=(.85, .85))
    t = c('and at the end')
    card(t, 'log', [(t, 0, LINE, .92), (c('the man on the log') - .7, 1.6, LOG, .40)], [(LOG, t - 2, .3)])

    # ===================================================== PART 2: The cut =====================================================
    PART = 2
    film(c('why cut it'), 'LC', '0:21.15', y=(.45, .45))
    film(c('the marine corps was allowed'), 'B', '7:28.85', y=(.5, .5))
    big(c('thirty thousand men'), '+30,000 MEN')
    film(c('it was not given'), 'A', '4:33.1', y=(.2, .2))
    film(c('or more buildings'), 'A', '2:26.45', y=(.35, .35))
    stack([('MORE INSTRUCTORS', c('drill instructors'), WHITE_, 'x'), ('MORE BUILDINGS', c('more buildings'), WHITE_, 'x')], c('so it gave up') - LEAD, y=640, size=92)
    film(c('so it gave up'), 'B', '7:45.5', y=(.35, .35))
    big(c('time', 1), 'TIME', size=190, y=690)
    film(c('officials said'), 'A', '10:38.3', y=(.3, .3))
    film(c("we'll meet a man"), 'B', '8:39.05', y=(.2, .2))
    split(c('so which one were you'), ('A', '5:31.0', .5), ('B', '1:38.0', .5))
    big(c('which one were you'), 'WHICH ONE WERE YOU?', size=132, y=800)
    film(c("there's a quick way"), 'A', '0:25.7', y=(.45, .45), tag='YEMASSEE, BEFORE THE CUT', lift=100)      # the receiving station, 25 miles from the island
    film(c('you were a twelve week man'), 'A', '0:39.9', y=(.5, .5), tag='YEMASSEE, BEFORE THE CUT', lift=100)
    big(c('you were a twelve week man', w=3), '12-WEEK MAN', col=SILVER_, y=790, t1=c('the marines closed it') - LEAD)
    film(c('the marines closed it'), 'A', '0:18.5', speed=.8, y=(.45, .45), tag='YEMASSEE, BEFORE THE CUT', lift=100)
    film(c('two months before the cut'), 'A', '0:33.3', y=(.5, .5), tag='YEMASSEE, BEFORE THE CUT', lift=100)
    typed(c('the marines closed it') + .2, ['YEMASSEE RECEIVING STATION', 'CLOSED JUNE 30, 1965'], c('and if you were drafted') - LEAD, y=850, cps=32)
    film(c('and if you were drafted'), 'B', '1:59.6', y=(.3, .3))
    film(c('you were almost certainly'), 'B', '2:05.3', win=('2:05.05', '2:10.7'), y=(.3, .3))
    big(c('almost certainly an eight week man', w=3), '8-WEEK MAN', col=GOLD_, y=790)
    film(c('the first draft call'), 'B', '1:32.1', y=(.25, .25))
    typed(c('the first draft call') + .1, ['FIRST DRAFT CALL: NOVEMBER 1965'])
    film(c("it didn't matter"), 'B', '0:07.5', y=(.6, .6))
    split(c('by then'), ('A', '7:08.1', .55), ('B', '9:52.0', .5))
    label(c('parris island and san diego'), 'PARRIS ISLAND', 12, 0); label(c('parris island and san diego', w=3), 'SAN DIEGO', 8, 1)
    film(c('which of those two'), 'A', '12:15.45', z=(1.05, 1.10), y=(.45, .45))
    film(c('round one'), 'A', '10:59.0', z=(1.05, 1.1), y=(.45, .45))
    round_title(c('round one'), c('the twelve week men had') - LEAD, 1, 'TIME', c('time', 2))
    film(c('the twelve week men had'), 'A', '6:49.2', y=(.25, .25))
    big(c('four more weeks'), '+4 WEEKS')
    film(c('four more weeks of early'), 'A', '6:07.5', y=(.5, .5))
    film(c('sore feet'), 'A', '5:11.4', z=(1.7, 1.8), x=(.55, .55), y=(.95, .95))
    film(c('and a man in a hat'), 'A', '8:36.0', y=(.2, .2))
    film(c('one point to the twelve week'), 'A', '11:03.6', y=(.45, .45))
    point(c('one point to the twelve week') - .05, c('if you want more') + .3, 0, 0, 12, c('to the twelve week men', w=2), 'ROUND 1: TIME')
    film(c('if you want more'), 'P2', '10:32.3', z=(1.05, 1.14), x=(.35, .4), y=(.7, .7))
    film(c('there are two new ones'), 'B', '13:32.6', win=('13:32.4', '13:37.9'), y=(.45, .45))
    ts = c('subscribe'); over('subscribe', ts - .1, min(ts + 4.4, c('round two') - LEAD - .32));      # gone before the next title
    fx(ts - .1, 'hit', .2); fx(ts + .95, 'click', .5)
    film(c('round two'), 'B', '15:02.1', y=(.4, .4))
    round_title(c('round two'), c('all those extra men') - LEAD, 2, 'THE CROWD', c('the crowd'))
    film(c('all those extra men'), 'B', '5:31.95', y=(.4, .4), floor=70)
    film(c('in march nineteen'), 'P2', '10:56.0', z=(1.04, 1.24), y=(.6, .6))
    tn, td = c('ten thousand nine'), c('and seventy nine', d=.5)
    over('counter', tn, None, n=10979, tdone=td, text='RECRUITS AT ONE TIME', t2=c('recruits on parris island'))
    for k in range(int((td - tn) * 14)): fx(tn + k / 14, 'click', .12)
    film(c('san diego ran out'), 'B', '6:04.4', y=(.35, .35))
    film(c('so the depot put up tents'), 'B', '6:07.0', y=(.35, .35))
    ta = c('a hundred of them'); over('tents', c('put up tents', w=2), None, tn=ta, tdone=ta + .95)
    for k in range(16): fx(ta + k * .06, 'click', .22)
    fx(ta + .95, 'thud', .22)
    film(c('one point to the eight week'), 'B', '11:13.3', win=('11:12.9', '11:21.6'), y=(.45, .45))
    point(c('one point to the eight week') - .05, c('and the next round') + .3, 1, 0, 8, c('to the eight week men', w=2), 'ROUND 2: THE CROWD')
    film(c('and the next round'), 'B', '8:02.4', y=(.15, .15))

    # ================================================ PART 3: The man in the hat ================================================
    PART = 3
    film(c('round three'), 'A', '4:39.1', y=(.1, .1))
    round_title(c('round three'), c('on paper') - LEAD, 3, 'THE DRILL INSTRUCTOR', c('the drill instructor'))
    film(c('on paper'), 'B', '5:05.3', win=('5:05.1', '5:13.2'), y=(.25, .25))
    film(c('when the crowds came'), 'A', '2:11.8', y=(.4, .4))
    film(c('it made the platoons'), 'A', '6:27.0', y=(.5, .5))
    film(c('and the instructors were'), 'A', '4:45.0', y=(.2, .2))
    stack([('NO NEW BATTALIONS', c("didn't open new"), WHITE_, 'x'), ('BIGGER PLATOONS', c('the platoons bigger', w=1), WHITE_, '+'), ('INSTRUCTORS STRETCHED THIN', c('stretched thin'), GOLD_, None)], c('in san diego according') - LEAD, y=560, size=84)
    film(c('in san diego according'), 'B', '0:27.6', y=(.4, .4))
    film(c('even the school'), 'B', '7:51.1', y=(.3, .3))
    film(c('for part of the war'), 'B', '7:55.75', y=(.3, .3))
    change(c('from eight weeks'), '8 WEEKS', c('to five', w=1), '5 WEEKS', sub='SCHOOL FOR DRILL INSTRUCTORS', panel=True)
    film(c('you may know two'), 'B', '8:28.1', y=(.25, .25))
    film(c('one was in san diego'), 'B', '6:08.2', z=(1.03, 1.16), y=(.3, .3), tag='ANOTHER INSTRUCTOR, SAN DIEGO, 1969')
    big(c('r lee ermey'), 'R. LEE ERMEY', 'DRILL INSTRUCTOR, SAN DIEGO, 1965 TO 1967', t2=c('r lee ermey') + .35, size=112, size2=44, panel=True)
    film(c('twenty years later'), 'B', '8:31.7', y=(.25, .25))
    typed(c('in the movie'), ['“FULL METAL JACKET” (1987)'], cps=30)
    film(c('the other was at'), 'A', '10:15.9', y=(.5, .5))
    big(c('chuck taliano'), 'CHUCK TALIANO', 'DRILL INSTRUCTOR, PARRIS ISLAND, FROM 1966', t2=c('chuck taliano') + .35, size=112, size2=44, panel=True)
    film(c('his face inches from'), 'A', '9:55.6', y=(.12, .12), tag='ANOTHER INSTRUCTOR, BEFORE THE CUT')     # the film shows somebody else: the label says so
    film(c('ended up on one of'), 'B', '2:12.25', win=('2:12.1', '2:19.9'), y=(.3, .3))
    over('slogan', c("we don't promise"), None, lines=['WE DON’T PROMISE YOU', 'A ROSE GARDEN'], t2=c('a rose garden')); fx(c("we don't promise"), 'hit', .22); fx(c('a rose garden'), 'thud', .2)
    split(c('taliano is the best'), ('A', '6:53.0', .5), ('B', '7:12.6', .5))
    label(c('he saw both sides'), '12 WEEKS', 12, 0); label(c('he saw both sides') + .45, '8 WEEKS', 8, 1)
    film(c('he joined in'), 'A', '3:20.0', y=(.35, .35))
    big(c('nineteen sixty three'), '1963', 'TRAINED FOR 12 WEEKS', t2=c('under the old'), col2=SILVER_)
    film(c('then from nineteen'), 'B', '10:03.0', y=(.35, .35))
    big(c('nineteen sixty six'), '1966', 'TRAINING THE 8-WEEK MEN', t2=c('he trained the'))
    film(c("and he's the one"), 'A', '10:20.4', y=(.5, .5))
    film(c('years later he said'), 'B', '11:08.1', win=('11:07.9', '11:12.6'), y=(.5, .5), own=True)
    big(c('was not enough', w=1), 'NOT ENOUGH', 'HIS VIEW OF THE EIGHT WEEKS', t2=c('was not enough', w=1) + .4)
    film(c('but now look at it'), 'A', '5:41.0', y=(.15, .15))
    film(c('a bigger platoon'), 'B', '3:44.55', y=(.35, .35))
    film(c('a tired instructor'), 'B', '4:48.0', y=(.3, .3))
    film(c('for a recruit that means'), 'B', '10:59.4', win=('10:59.0', '11:07.8'), y=(.3, .3))
    big(c('more places to hide'), 'MORE PLACES TO HIDE', size=120)
    film(c('the twelve week man had'), 'A', '7:30.75', y=(.1, .1))
    big(c('nowhere'), 'NOWHERE', t1=c('his platoon was smaller') - LEAD)
    film(c('his platoon was smaller'), 'A', '11:09.0', y=(.25, .25))
    film(c('and in boot camp'), 'B', '5:09.0', win=('5:05.1', '5:13.2'), y=(.25, .25))
    film(c('one point to the twelve week'), 'A', '9:46.0', y=(.4, .4))
    point(c('one point to the twelve week') - .05, c('but there was one thing') + .3, 1, 1, 12, c('to the twelve week men', w=2), 'ROUND 3: THE DRILL INSTRUCTOR')
    film(c('but there was one thing'), 'A', '7:16.7', y=(.45, .45))
    film(c('and that was being left'), 'B', '10:44.0', win=('10:43.9', '10:48.1'), night=True, z=(1.12, 1.03), x=(.3, .4), y=(.85, .85))

    # ===================================================== PART 4: The door =====================================================
    PART = 4
    D8, CMC = (.839, .154, .934, .182), (.202, .324, .453, .350); t = c('in april nineteen')
    card(t, 'visit', [(t, 0, PAGE, .80), (t + .1, 1.3, D8, .30), (c('the head of the marine') - .1, 1.6, (.19, .14, .94, .36), .92), (c('came to visit') - .4, 1.3, CMC, .42), (c('a cameraman') - .1, 1.6, PAGE_CAP, .94)],
         [(D8, c('april nineteen'), .7), (CMC, c('came to visit'), .9)])
    typed(c('a cameraman') + .1, ['U.S. NATIONAL ARCHIVES, CARD 127-R-5122'], c('and the archive card') - LEAD, y=968, size=38, cps=32)
    STB = (.515, .745, .789, .772); t = c('and the archive card')
    N = [((.798, .745, .883, .772), 'physical conditioning'), ((.432, .778, .619, .805), 'motivation'), ((.641, .778, .843, .805), 'proficiency'), ((.201, .812, .415, .839), 'correctional'), ((.432, .812, .602, .839), 'hospital')]
    hl = [(STB, c('special training branch'), 1.0)]
    for box, w_ in N: hl.append((box, c(w_), .45))
    hl.insert(2, ((.201, .778, .415, .805), c('conditioning'), .45))
    card(t, 'signs', [(t, 0, (.18, .05, .95, .45), .95), (t + .2, 4.6, (.18, .45, .95, .84), .95), (c('one of those signs') - .1, 1.5, (.50, .742, .89, .775), .72), (c('below it were') - .1, 1.6, (.19, .742, .89, .842), .93),
                      (c('correctional') - .3, 5.0, (.19, .765, .65, .842), .93)], hl)
    film(c('this was the door'), 'B', '10:51.0', win=('10:48.2', '10:54.8'), night=True)
    film(c("it's where a recruit"), 'B', '15:25.6', y=(.5, .5))
    film(c('some were too heavy'), 'B', '16:25.2', y=(.4, .4))
    film(c('some were too weak'), 'B', '6:40.2', y=(.3, .3))
    film(c('some were hurt'), 'B', '4:28.65', y=(.35, .35))
    film(c("and some just couldn't"), 'B', '4:36.95', y=(.35, .35))
    film(c("here's what made it"), 'B', '2:52.0', y=(.25, .25))
    film(c("your own platoon didn't"), 'B', '10:26.9', win=('10:26.4', '10:35.1'), y=(.4, .4))
    film(c('and they graduated'), 'B', '1:01.65', y=(.6, .6))
    film(c('and your weeks stopped'), 'B', '5:24.0', win=('5:23.95', '5:26.5'), y=(.15, .15))
    film(c('only when you were ready'), 'B', '3:19.0', z=(1.03, 1.12), y=(.45, .45))
    film(c('full of strangers'), 'B', '4:03.55', y=(.25, .25))
    film(c('and pick up where'), 'B', '9:57.0', y=(.35, .35))
    t0 = c("didn't wait for you"); ev = dict(go=c('marched on'), grad=c('graduated without', w=0), stop=c('stopped counting'), new=c('a new platoon'), on=c('pick up where'))
    over('weeks', t0, c('there was another sign') - LEAD, ev=ev); fx(t0, 'slide', .1)
    for k in range(5): fx(ev['go'] + (k + 1) * (ev['grad'] - ev['go']) / 5, 'click', .5)
    fx(ev['grad'], 'ding', .1); fx(ev['stop'], 'thud', .34)
    for k in range(5): fx(ev['on'] + k * .33, 'click', .5)
    G1, GP, GL = (.202, .296, .682, .323), (.695, .296, .935, .323), (.202, .330, .517, .357); t = c('there was another sign')
    card(t, 'gym', [(t, 0, PAGE, .85), (t + .1, 1.7, (.19, .285, .945, .365), .93), (c('eight thousand') - .5, 1.6, (.60, .285, .945, .365), .62), (c('it sounds like a joke') - .1, 1.8, PAGE, .82)],
         [(G1, c('at the gym', w=2) - .2, 1.0), ((.695, .296, .822, .323), c('eight thousand'), .9), (GL, c('were lost in that gym'), 1.0), ((.830, .296, .935, .323), c('four point four tons'), .8)])
    big(c('eight thousand'), '8,820 POUNDS', 'LOST IN ONE GYM, IN 1965', t2=c('were lost in that gym'), t1=c("that's four point") - .05, y=770, size=118, panel=True)
    big(c('four point four tons'), '4.4 TONS', t1=c('it sounds like a joke') - LEAD, y=810, panel=True)
    film(c('but every one of those'), 'B', '16:26.9', y=(.4, .4))
    film(c('a young man who wanted'), 'B', '5:26.95', y=(.1, .1))
    film(c("and this wasn't a handful"), 'P1', '0:17.3', win=('0:06.3', '0:28.3'), y=(.55, .55))
    film(c('one marine corps history'), 'P1', '1:10.0', win=('1:08.0', '1:18.5'), y=(.55, .55))
    film(c('more than fifteen percent'), 'P1', '0:20.5', win=('0:06.3', '0:28.3'), z=(1.12, 1.18), y=(.55, .55))
    big(c('more than fifteen percent'), 'MORE THAN 15%', 'OF ALL RECRUITS, SUMMER 1965', t2=c('of all recruits'))
    film(c("that's more than one man"), 'P2', '11:07.0', z=(1.05, 1.1), y=(.55, .55))
    over('seven', c("that's more than one man") + .1, None, tm=c('one man in every seven')); fx(c('one man in every seven'), 'thud', .26)
    split(c('so forget twelve weeks'), ('A', '5:24.1', .55), ('B', '17:54.0', .45))
    label(c('so forget twelve weeks') + .1, '12 WEEKS', 12, 0, strike=c('forget twelve weeks', w=1) + .15); label(c('forget eight') - .15, '8 WEEKS', 8, 1, strike=c('forget eight', w=1) + .12)
    film(c('no point for this one'), 'B', '10:53.0', win=('10:48.2', '10:54.8'), night=True)
    point(c('no point for this one') - .05, c('both sides had men') + .4, 2, 1, None, c('no point for this one'), 'NO POINT')
    split(c('both sides had men'), ('A', '4:55.9', .5), ('B', '10:48.3', .5, 1.04, True), reuse=True)
    film(c('and if you were one of them'), 'B', '17:26.5', y=(.45, .45))
    film(c('and you still graduated'), 'B', '18:06.8', z=(1.1, 1.18), y=(.55, .55))
    film(c('then maybe you had'), 'B', '17:34.2', y=(.2, .2))

    # =============================================== PART 5: Same job, less time ================================================
    PART = 5
    film(c('round four'), 'B', '16:38.0', win=('16:37.95', '16:41.6'), y=(.35, .35))
    round_title(c('round four'), c("the job hadn't changed") - LEAD, 4, 'THE TRAINING', c('the training'))
    film(c("the job hadn't changed"), 'B', '16:42.1', win=('16:41.8', '16:45.4'), y=(.6, .6))
    film(c('you still had to march'), 'B', '11:04.8', win=('10:59.0', '11:07.8'), y=(.3, .3))
    film(c('swim climb', w=0), 'B', '14:32.8', y=(.5, .5), own=True)
    film(c('swim climb', w=1), 'B', '13:46.6', y=(.4, .4))
    film(c('and shoot'), 'B', '12:59.5', y=(.45, .45), tag='EDSON RANGE, CAMP PENDLETON, 1969')      # the San Diego recruits shot at Camp Pendleton from 1964
    film(c('you just had less time'), 'B', '16:47.3', y=(.35, .35))
    film(c('take the rifle range'), 'B', '13:22.85', win=('13:22.75', '13:31.2'), y=(.35, .35), tag='EDSON RANGE, CAMP PENDLETON, 1969')
    film(c('in the early sixties'), 'A', '7:43.0', y=(.35, .35))
    film(c('after the cut he got two'), 'B', '12:36.0', y=(.3, .3), tag='EDSON RANGE, CAMP PENDLETON, 1969')
    change(c('about three weeks'), '3 WEEKS', c('he got two', w=2), '2 WEEKS', sub='ON THE RIFLE RANGE', t1=c('this film was made') - LEAD)
    film(c('this film was made'), 'B', '0:39.25', z=(1.03, 1.06), y=(.45, .45))
    film(c('the voice on it'), 'B', '0:45.4', z=(1.03, 1.06), y=(.5, .5))
    film(c('he had trained as'), 'B', '0:12.0', y=(.6, .6))
    typed(c('he had trained as') + .2, ['GLENN FORD', 'TRAINED HERE AS A MARINE, 1943'], cps=28, y=850)
    film(c('and the film says it'), 'B', '7:18.0', y=(.25, .25))
    big(c('eight weeks is a short'), '8 WEEKS', 'IS A SHORT TIME', t2=c('is a short time'))
    film(c('it was the same story'), 'B', '18:01.0', y=(.5, .5))
    film(c('infantry training came'), 'I1', '5:29.3', y=(.4, .4))
    film(c('and for every marine'), 'I2', '1:10.15', y=(.4, .4))
    film(c('four weeks became two'), 'I1', '1:52.0', y=(.4, .4))
    change(c('four weeks became two'), '4 WEEKS', c('became two', w=1), '2 WEEKS', sub='INFANTRY TRAINING')
    film(c('the same job in less'), 'I2', '0:42.6', y=(.4, .4))
    film(c('one point to the eight week'), 'B', '16:55.4', y=(.35, .35))
    point(c('one point to the eight week') - .05, c('so it all comes down') + .3, 2, 1, 8, c('to the eight week men', w=2), 'ROUND 4: THE TRAINING')
    film(c('so it all comes down'), 'B', '15:40.2', y=(.55, .55))
    film(c("and this one wasn't on"), 'B', '12:06.35', y=(.5, .5), tag='SAN DIEGO RECRUITS, 1969')
    film(c('round five'), 'VN', '0:30.7', y=(.35, .35))
    round_title(c('round five'), c('before the cut a new') - LEAD, 5, 'WHAT WAS WAITING', c('what was waiting'))
    film(c('before the cut a new'), 'A', '3:43.0', win=('3:42.9', '4:01.8'), y=(.5, .5))
    film(c('after the cut it was four'), 'B', '12:17.0', y=(.5, .5), tag='SAN DIEGO RECRUITS, 1969')
    change(c('more than six months'), 'OVER 6 MONTHS', c('it was four months', w=2), '4 MONTHS', sub='FROM FIRST DAY TO OVERSEAS', t1=c('so a man could stand') - LEAD, size=104)
    film(c('so a man could stand'), 'B', '1:19.8', win=('1:19.75', '1:21.75'), y=(.8, .8))
    film(c('footprints in january', w=0, d=-.25), 'B', '1:21.85', win=('1:21.8', '1:23.95'), y=(.4, .4))
    film(c('and be on his way'), 'VN', '1:21.3', y=(.45, .45))
    over('months', c('so a man could stand') + .3, c('to be fair') - LEAD, ta=c('in january', w=1), tb=c('in may', w=1), tc=c('to vietnam', w=1)); fx(c('in january', w=1), 'hit', .2); fx(c('in may', w=1), 'thud', .26)
    film(c('to be fair'), 'LC', '1:51.6', y=(.45, .45))
    film(c('when the marines came ashore'), 'LC', '1:26.95', y=(.45, .45))
    film(c('the young ones had'), 'LC', '1:46.9', y=(.4, .4))
    film(c('but most of them'), 'A', '1:12.5', y=(.2, .2))
    film(c('when the eight week man'), 'B', '12:24.8', y=(.55, .55), tag='SAN DIEGO RECRUITS, 1969')
    film(c('the war was already'), 'VN', '1:44.45', y=(.3, .3))
    film(c('so the last point'), 'VN', '2:32.9', y=(.4, .4))
    point(c('so the last point') - .05, c("so here's the final", s=6) - LEAD, 2, 2, 8, c('to the eight week men', w=2), 'ROUND 5: WHAT WAS WAITING')

    # ==================================================== PART 6: The score ====================================================
    PART = 6
    t = c("so here's the final")
    film(t, 'B', '11:37.1', win=('11:36.9', '11:45.8'), blur=10, y=(.5, .5), tag=False)
    over('full_board', t, None, rows=[('TIME', 12), ('THE CROWD', 8), ('THE DRILL INSTRUCTOR', 12), ('THE TRAINING', 8), ('WHAT WAS WAITING', 8)], ts=c('three to two'), tw=c('men win it', w=1))
    for k in range(5): fx(t + .12 + k * .26, 'slide', .07)
    fx(c('three to two'), 'thud', .34); fx(c('men win it', w=1), 'ding', .12)
    film(c('not because anyone'), 'B', '3:48.05', y=(.2, .2))
    film(c('because they had to'), 'B', '13:04.0', y=(.35, .35), tag='EDSON RANGE, CAMP PENDLETON, 1969')
    film(c('in a bigger crowd'), 'B', '15:20.4', y=(.55, .55))
    film(c('with a war waiting'), 'VN', '0:35.0', y=(.35, .35))
    film(c('but look how close'), 'A', '12:20.3', z=(1.05, 1.1), y=(.45, .45))
    film(c('if you did the full'), 'A', '7:47.55', y=(.3, .3))
    film(c('you have every right'), 'A', '12:39.3', win=('12:31.55', '12:50.4'), y=(.25, .25))
    big(c('so tell us which one'), 'WHICH ROUND', 'DID WE GET WRONG?', t2=c('so tell us which one') + .35, col=GOLD_, col2=WHITE_, size2=92)
    film(c('and what did the marine'), 'A', '10:32.3', y=(.3, .3))
    film(c('in april nineteen'), 'B', '11:21.9', win=('11:21.75', '11:36.6'), y=(.4, .4))
    typed(c('the commandant gave'), ['THE COMMANDANT, APRIL 1968'])
    film(c("it wasn't twelve weeks"), 'B', '11:28.0', win=('11:21.75', '11:36.6'), y=(.4, .4))
    stack([('12 WEEKS', c("it wasn't twelve", w=2), SILVER_, 'x'), ('8 WEEKS', c("and it wasn't eight", w=3), SILVER_, 'x')], c('it was ten', w=2) - .03, y=430, size=130)
    big(c('it was ten', w=2), '10 WEEKS', 'HIS IDEA OF THE RIGHT LENGTH', t2=c('it was ten', w=2) + .35, size=200, size2=56, y=440, col=GOLD_, col2=WHITE_, panel=True)
    t = c("even the records don't")
    recs = [('OFFICIAL CHRONOLOGY', '12', '8', c('the official chronology')), ('PARRIS ISLAND BOOK', '11', '8', c('one page from')), ('PARRIS ISLAND PAGE', '12', '10', c('another says'))]
    own = (c('so what year was it') - .1, [('YEAR', c('what year', w=1)), ('DEPOT', c('which depot', w=1)), ('WEEKS', c('how many weeks', w=2))], c('write it in the comments'))
    add(t, 'records', cards=recs, title="THREE RECORDS, THREE ANSWERS", own=own)
    clicks(t + .1, 'THREE RECORDS, THREE ANSWERS', 30)
    for i_, r_ in enumerate(recs): fx(t + .1 + i_ * .22, 'slide', .26); fx(r_[3], 'thud', .26)
    fx(own[0], 'slide', .32)
    for lab, tt in own[1]: clicks(tt, lab, 22, .2)
    fx(own[2], 'hit', .22)
    film(c('you may be the best'), 'A', '5:31.2', y=(.2, .2), reuse=True)
    t = c('and the recruit on the log')
    card(t, 'log', [(t, 0, LOG, .40), (t + .2, 1.6, LINE, .90), (c('the card never says') + .3, 3.2, PAGE, .86)], [(LINE, t - 2, .3)])
    GR = (.159, .527, .894, .554); t = c('but the same reel')
    card(t, 'grad', [(t, 0, PAGE, .86), (t + .2, 1.8, GR, .94)], [(GR, c('graduation day'), 2.6)])
    film(c('standing with a couple', d=.35), 'B', '19:09.2', win=('19:09.15', '19:15.4'), y=(.25, .25))
    film(c('but we like to think'), 'B', '19:18.05', win=('19:18.0', '19:21.75'), z=(1.03, 1.06), y=(.15, .15))
    film(c('if you want to see how'), 'A', '1:29.5', y=(.45, .45))
    te = c('that story is on screen'); end = round(max(OFF[6] + DUR[6] + 3.0, te + 16.0), 3)
    film(te, 'A', '1:51.1', win=('1:51.05', '2:11.4'), y=(.45, .45), tag=False); over('end_card', te - LEAD, end); clicks(te + .3, 'NEXT: THE FIRST NIGHT OFF THE TRAIN', 26, .07)

    # ---------- ends, film windows, labels, the small counter ----------
    for a, b in zip(SHOTS, SHOTS[1:]): a['t1'] = b['t0']
    SHOTS[-1]['t1'] = end; bad = [(mmss(a['t0']), a['kind']) for a in SHOTS if a['t1'] - a['t0'] < .35]
    if bad: raise SystemExit(f'shots out of order or too short: {bad}')
    for o in OVER:
        if o['t1'] is None: o['t1'] = next(a['t1'] for a in SHOTS if a['t0'] <= o['t0'] + .02 < a['t1'])
    seen = {}
    for i, a in enumerate(SHOTS):
        for q in ([a] if a['kind'] == 'film' else [a['left'], a['right']] if a['kind'] == 'split' else []): fit(q, a, i, seen)
    run = None
    for a in SHOTS:
        txt = (a['tag'] if isinstance(a['tag'], str) else REELS[a['reel']][2]) if a['kind'] == 'film' and a['tag'] else None
        if txt and run and run['kw']['text'] == txt and abs(run['t1'] - a['t0']) < .01: run['t1'] = a['t1']
        elif txt: run = over('tag', a['t0'], a['t1'], text=txt, side=REELS[a['reel']][1], typing=True)
        else: run = None
        if a['kind'] == 'split':
            for h, q in ((0, a['left']), (1, a['right'])): over('tag', a['t0'] + .25, a['t1'], text=REELS[q['reel']][2], side=REELS[q['reel']][1], half=h)
    stops = {4: OFF[4] - .1}      # the counter goes away for the door and comes back with "no point"
    for i, (t0, t1, a, b) in enumerate(SCORE):
        nx = SCORE[i + 1][0] if i + 1 < len(SCORE) else None
        if a + b == 3 and nx and t1 < stops[4]: nx = stops[4]
        if nx and nx > t1: over('bug', t1, nx, a=a, b=b)
    over('bug', c('but look how close', s=6), c('and what did the marine', s=6) - LEAD, a=2, b=3)
    FX.sort(key=lambda q: q[0])
    return dict(shots=SHOTS, over=OVER, fx=FX, end=end, off=OFF, end_card=te, warn=WARN)

def free_windows(reel, tin, win):
    a, b = win or next(((p, q) for p, q, _ in SCENES[reel] if p <= tin + .06 < q), (tin - 1, tin + 1)); a, b = a + .04, b - .05; out = [[a, b]]
    for u0, u1 in USED.get(REELS[reel][0], []):
        nxt = []
        for p, q in out:
            if u1 <= p or u0 >= q: nxt.append([p, q]); continue
            if u0 - p > .3: nxt.append([p, u0])
            if q - u1 > .3: nxt.append([u1, q])
        out = nxt
    return out
def fit(q, sh, i, seen):
    """keeps a shot inside its own scene and out of Video 7's film: starts earlier, or slows down a little"""
    need = sh['t1'] - sh['t0']; fw = free_windows(q['reel'], q['tin'], q['win']); at = f"{mmss(sh['t0'])} {q['reel']} {mmss(q['tin'])}"
    if not fw: WARN.append(f'{at}: no free film here'); return
    a, b = min(fw, key=lambda w: 0 if w[0] - .02 <= q['tin'] <= w[1] else min(abs(w[0] - q['tin']), abs(w[1] - q['tin'])))
    tin = min(max(q['tin'], a), b); sp = q['speed']
    if tin + need * sp > b:
        t2 = max(a, b - need * sp)
        if t2 + need * sp > b + .001: sp = (b - a) / need; t2 = a
        if tin - t2 > .25 or sp < q['speed'] - .001: WARN.append(f'{at}: needs {need:.2f}s, starts {tin - t2:.2f}s earlier' + (f', speed {sp:.2f}' if sp < q['speed'] - .001 else ''))
        tin = t2
    if sp < .78: WARN.append(f'{at}: TOO SLOW {sp:.2f}')
    q['tin'], q['speed'] = round(tin, 3), round(sp, 4); q['tout'] = round(tin + need * sp, 3)
    for p0, p1, j, r0 in seen.get(q['reel'], []):
        if min(p1, q['tout']) - max(p0, tin) > .15 and not (q['reuse'] or r0): WARN.append(f"{at}: same film as shot {j} ({mmss(p0)}-{mmss(p1)})")
    seen.setdefault(q['reel'], []).append((tin, q['tout'], i, q['reuse']))

WHITE_, GOLD_, SILVER_ = (245, 242, 236), (255, 206, 38), (224, 228, 232)

# ---------- subtitles ----------
def srt_time(x): ms = int(round(x * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
def sentences(txt):
    out = []
    for para in txt.strip().split('\n'):
        para = para.strip()
        if para: out += [x.strip() for x in re.split(r'(?<=[.?!:])\s+(?=[A-Z“"0-9])', para) if x.strip()]
    fixed = []          # keep "R. Lee Ermey" together
    for x in out:
        if fixed and re.search(r'\bR\.$', fixed[-1]): fixed[-1] += ' ' + x
        else: fixed.append(x)
    return fixed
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
        al = AL[s]['align']; k = 0
        for sent in sentences(boxes[s - 1]):
            for ch in chunks_of(sent):
                n = len(toks(ch))
                if n: cues.append([OFF[s] + al[k][1], OFF[s] + al[min(k + n - 1, len(al) - 1)][2], '\n'.join(wrap(ch))]); k += n
        if k != len(al): raise SystemExit(f'subtitles: part {s} has {len(al)} words, used {k}')
    for a, b in zip(cues, cues[1:]): a[1] = min(max(a[1] + .25, a[0] + 1.0), b[0] - .05)
    with open(os.path.join(VID, 'subtitles.en.srt'), 'w') as f:
        for i, (a, b, txt) in enumerate(cues, 1): f.write(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')
    return len(cues)

if __name__ == '__main__':
    tl = build(); n = subtitles(); mm = lambda x: f'{int(x // 60)}:{int(x % 60):02d}'
    with open(os.path.join(VID, 'chapters.txt'), 'w') as f:
        for s in range(1, 7): f.write(f"{'0:00' if s == 1 else mm(OFF[s])} {CHAPTER_NAMES[s]}\n")
    d = sorted((round(a['t1'] - a['t0'], 2), mmss(a['t0']), a['kind']) for a in SHOTS)
    print(len(SHOTS), 'shots,', len(OVER), 'overlays,', len(FX), 'sounds,', n, 'subtitles, end', mmss(tl['end']), 'end card', mmss(tl['end_card'])); print('shortest', d[:6]); print('longest', d[-8:])
    print('\n'.join(['WARNINGS:'] + WARN)); print(open(os.path.join(VID, 'chapters.txt')).read())
