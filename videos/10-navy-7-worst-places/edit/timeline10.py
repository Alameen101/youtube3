# Video 10 edit decision list: real film from the U.S. National Archives, cut on the words (word times from data/align_0N.json).
# SHOTS are the pictures, OVER are texts and graphics that may run across cuts, FX are sounds. Every shot carries a small label with what
# the film really shows. Film windows are checked against data/scenes.json (cuts) and NEVER (parts of the reels that must not be used).
# Also writes subtitles.en.srt and chapters.txt. Usage: python3 timeline10.py
import os, re, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'data'))
from spoken import words as toks

FPS = 24; GAP = 1.0; LEAD = 0.07        # pictures change a moment before the word
def mp3_len(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
DUR = {s: mp3_len(os.path.join(VID, 'media', 'audio', f'0{s}.mp3')) for s in range(1, 7)}
AL = {s: json.load(open(os.path.join(HERE, 'data', f'align_0{s}.json'))) for s in range(1, 7)}
SCENES = json.load(open(os.path.join(HERE, 'data', 'scenes.json')))
OFF = {1: 0.4}
for s in range(2, 7): OFF[s] = round(OFF[s - 1] + DUR[s - 1] + GAP, 3)

#        archive number   label shown on the film
REELS = {'RC': ('102047299', 'ARMY RECRUITS, FORT ORD, 1970'), 'BI': ('82366', 'USS BURTON ISLAND, ANTARCTICA, DECEMBER 1961'), 'ED': ('82477', 'USS EDISTO, ANTARCTICA, 1963'),
         'SP': ('86900', 'SOUTH POLE STATION, DECEMBER 1968'), 'KH': ('85596', 'USS KITTY HAWK, MARCH 1967'), 'K8': ('86228', 'USS KITTY HAWK, MARCH 1968'),
         'HE': ('84581', 'USS HENDERSON, OFF VIETNAM, AUGUST 1965'), 'SD': ('85518a', 'OPERATION SEA DRAGON, OCTOBER 1966'),
         'D1': ('85068', 'DA NANG, FEBRUARY 1966'), 'D2': ('85069', 'DA NANG, FEBRUARY 1966'), 'D3': ('85080', 'DA NANG, FEBRUARY 1966'),
         'SB': ('86280', 'NAVY SUPPLY BOATS, CUA VIET RIVER, 16 MARCH 1968'), 'CL': ('84759', 'SEABEE CAMP, CHU LAI, 30 NOVEMBER 1965'),
         'R1': ('86672', 'NAVY RIVER PATROL, 1967'), 'R2': ('85982', 'NAVY RIVER BOAT, SEPTEMBER 1967'), 'R3': ('87012', 'NAVY RIVER BOATS, MARCH 1966'),
         'MV': ('542324113', 'MARINES, VIETNAM, DECEMBER 1965'), 'MF': ('542324999', 'MARINES IN THE FIELD, JULY 1966'), 'MC': ('542324154', 'MEDICAL VISIT, FEBRUARY 1966'),
         'IT': ('127-r-3411', 'MARINE TRAINING, CAMP GEIGER, 1962')}
XMAS, K68, SHORE = 'SOUTH POLE STATION, CHRISTMAS 1968', 'USS KITTY HAWK, 1968', 'SHELLS FROM A U.S. SHIP, OCTOBER 1966'
SMALL = set(REELS) - {'RC', 'MV', 'MF', 'MC', 'IT'}       # 60 pictures a second: the start may move a few hundredths, so these need a little more room at the end
# parts that are never shown: wounded men, a calendar on a wall, scribbles, prisoners, slates of other events
NEVER = {'R2': [('3:43.8', '5:33.0')], 'MV': [('0:07.0', '6:29.2'), ('9:02.0', '9:15.0'), ('10:24.0', '10:54.0')], 'MF': [('5:15.0', '7:21.0'), ('7:24.0', '7:33.9'), ('7:41.0', '8:13.8'), ('8:18.0', '9:05.0')],
         'MC': [('6:39.8', '8:31.0')], 'SP': [('7:23.0', '7:33.0'), ('8:50.9', '9:10.0')], 'ED': [('0:06.0', '0:08.0'), ('4:06.0', '4:07.0')], 'CL': [('11:09.0', '11:14.0')], 'R3': [('5:02.0', '6:44.9')]}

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
def m(x):
    """'5:19.2' -> seconds"""
    if isinstance(x, (int, float)): return float(x)
    a, b = x.split(':'); return int(a) * 60 + float(b)

def add(t0, kind, lead=LEAD, **kw):
    sh = dict(t0=round(max(0.0, t0 - (lead if SHOTS else 0)), 3), kind=kind, **kw); SHOTS.append(sh); return sh
def film(t0, reel, tin, z=(1.03, 1.09), x=(.5, .5), y=(.35, .35), speed=1.0, win=None, dim=0.0, blur=0, floor=40, lift=74, reuse=False, tag=True, own=False, soft=0, gain=None):
    """own: colour balance from the shot itself, not from its reel; soft: part of the original left in; gain: red, green, blue a little up or down; lift: how bright the middle of the picture should at least be"""
    return add(t0, 'film', reel=reel, tin=m(tin), z=z, x=x, y=y, speed=speed, win=[m(q) for q in win] if win else None, dim=dim, blur=blur, floor=floor, lift=lift, reuse=reuse, tag=tag, **({'own': True} if own else {}), **({'soft': soft} if soft else {}), **({'gain': gain} if gain else {}))
def still(t0, pic, reel, tin, z, x, y, dim=0.0, floor=40, lift=74, tag=True):
    """a clean still made from many pictures of the same shot (media/stills), with a camera move; colours come from the shot at tin"""
    return add(t0, 'still', pic=pic, reel=reel, tin=m(tin), z=z, x=x, y=y, dim=dim, blur=0, floor=floor, lift=lift, tag=tag)
def split(t0, l, r, slide=True, reuse=False):
    """l and r: (reel, time in, horizontal centre 0..1, size, vertical place 0..1)"""
    mk = lambda q: dict(reel=q[0], tin=m(q[1]), x=q[2], z=q[3] if len(q) > 3 else 1.04, y=q[4] if len(q) > 4 else .35, speed=1.0, win=None, floor=40, lift=74, reuse=reuse)
    if slide: fx(t0 - LEAD, 'slide', 0.10)
    return add(t0, 'split', left=mk(l), right=mk(r), slide=slide)
def over(what, t0, t1=None, **kw):
    """t1=None: until the end of the picture that is on screen at t0"""
    OVER.append(dict(name=what, t0=round(t0, 3), t1=None if t1 is None else round(t1, 3), kw=kw)); return OVER[-1]

# ---- shortcuts that also place the sound ----
def typed(t0, lines, t1=None, **kw): clicks(t0, ''.join(lines), kw.get('cps', 24)); return over('typed', t0, t1, lines=lines, **kw)
def big(t0, l1, l2=None, t2=None, t1=None, gain=.22, **kw): fx(t0, 'hit', gain); return over('big', t0, t1, l1=l1, l2=l2, t2=t2, **kw)
def change(t0, l1, tb, l2, sub=None, t1=None, **kw): fx(t0, 'hit', 0.18); fx(tb, 'slash', 0.16); fx(tb + 0.05, 'hit', 0.24); return over('change', t0, t1, l1=l1, tb=tb, l2=l2, sub=sub, **kw)
def stack(items, t1, gain=.2, **kw):
    for _, tt, _, mark in items: fx(tt, 'slash' if mark == 'x' else 'hit', 0.14 if mark == 'x' else gain)
    return over('stack', items[0][1], t1, items=items, **kw)
def label(t0, txt, col, half, t1=None, **kw): fx(t0, 'hit', 0.16); return over('side_label', t0, t1, txt=txt, col=col, half=half, **kw)
RANKS = []          # (time, number)
def rank(t0, n, name, tn, tk, t1):
    fx(t0, 'thud', .34); RANKS.append((t0 - LEAD, n))
    if tn < tk: fx(tn, 'hit', .22)
    return over('rank', t0 - LEAD, t1, n=n, name=name, tn=round(tn, 3), tk=round(tk, 3))
# places on the map: number, longitude, latitude, side of the label
SPOT = {6: (108.5, 17.5, 'r'), 5: (109.55, 14.6, 'd'), 4: (108.22, 16.07, 'l'), 3: (108.70, 15.41, 'r'), 2: (105.8, 10.0, 'd'), 1: (107.0, 16.75, 'l')}
def spots(new, t, label, old=()):
    """map points: older numbers are there from the start without a name, the new one comes in at t"""
    return [(n, SPOT[n][0], SPOT[n][1], '', 0, SPOT[n][2]) for n in old] + [(new, SPOT[new][0], SPOT[new][1], label, round(t, 3), SPOT[new][2])]
def vmap(t0, t1, pts, **kw):
    fx(t0, 'slide', .09); [fx(p[4], 'hit', .15) for p in pts if p[4]]; return over('vmap', t0, t1, pts=pts, **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in kw.items()})
WHITE_, GOLD_, SILVER_, RED_ = (245, 242, 236), (255, 206, 38), (224, 228, 232), (232, 62, 50)
ICE, SEA = (150, 208, 238), (182, 218, 214)

def build():
    global PART
    for q in (SHOTS, OVER, FX, WARN, RANKS): q.clear()
    # ===================================================== PART 1: the safe choice =====================================================
    PART = 1
    film(0.0, 'RC', '0:19.05', z=(2.2, 2.2), x=(0, .84), y=(.14, .14))                       # clippers and hair, no face
    big(c('beaten the draft'), 'BEAT THE DRAFT?', size=150, y=118, panel=True, t1=c('he was a farm boy') - LEAD)
    film(c('he was a farm boy'), 'RC', '0:13.15', win=('0:13.12', '0:17.0'), z=(1.04, 1.10), y=(.25, .3))
    typed(c('with a brand') - .1, ['AGE 19. LICENSED BARBER.'])
    film(c('the army was about'), 'RC', '0:06.6', z=(1.04, 1.16), y=(.55, .45))
    film(c('so he made the safe'), 'KH', '4:11.0', z=(1.03, 1.10), y=(.55, .55))
    big(c('the safe choice', w=1), 'THE SAFE CHOICE', size=150, y=770)
    film(c('the navy always'), 'RC', '0:24.2', win=('0:13.12', '0:27.4'), z=(1.05, 1.11), y=(.45, .45))
    film(c("he thought that he'd"), 'RC', '0:29.6', z=(1.12, 1.2), x=(.7, .8), y=(.9, 1))
    film(c('instead the navy'), 'MV', '10:14.6', z=(1.03, 1.14), y=(.4, .4))
    fx(c('instead the navy') - .02, 'thud', .36); big(c('to vietnam', w=1), 'VIETNAM', size=210, y=720)
    film(c('and not on a ship'), 'MF', '3:35.3', y=(.45, .45))
    big(c('and not on a ship', w=1), 'NOT ON A SHIP', size=150, y=770)
    film(c('where he ended up'), 'MV', '10:55.2', z=(1.03, 1.10), y=(.35, .35))
    over('ladder', c('where he ended up') + .35, c("he wasn't the only") - LEAD, lit={1: c('number one')}); fx(c('where he ended up') + .35, 'slide', .12); fx(c('number one'), 'thud', .34)
    film(c("he wasn't the only"), 'RC', '0:09.86', y=(.45, .45))
    film(c('in nineteen sixty six alone'), 'RC', '2:17.4', y=(.2, .2))
    film(c('the draft took'), 'RC', '2:32.8', y=(.35, .5))
    t = c('three hundred and eighty'); over('counter', t - .1, None, n=382010, tdone=c('eighty two thousand', w=2), text='MEN DRAFTED IN 1966', t2=c('two thousand men', w=1), size=210, y=640); fx(t - .1, 'hit', .22); fx(c('eighty two thousand', w=2), 'thud', .24)
    film(c("and the navy's own"), 'SD', '1:10.6', y=(.3, .3))
    film(c('as many as one'), 'SD', '1:32.0', y=(.35, .35))
    t = c('one in three'); over('figures', c('as many as one'), None, men=[('hat', t, GOLD_), ('hat', None, GOLD_), ('hat', None, GOLD_)], text='AS MANY AS 1 IN 3', tt=t, sub='NEW SAILORS WHO JOINED BECAUSE OF THE DRAFT', y=210, one=1.75); fx(c('as many as one'), 'slide', .10); fx(t, 'thud', .28)
    film(c('it looked like a good'), 'KH', '5:19.0', y=(.5, .5))
    split(c('the army could put'), ('MF', '2:57.0', .5, 1.06, .3), ('KH', '3:21.6', .62, 1.06, .4))
    label(c('in the jungle') + .1, 'THE JUNGLE', WHITE_, 0); label(c('the navy had ships', w=3), 'THE SHIP', GOLD_, 1)
    film(c("and ships don't go"), 'KH', '1:19.0', y=(.5, .5))
    film(c('for most men it worked'), 'HE', '8:02.0', y=(.45, .45), soft=.2)
    film(c("but you didn't get"), 'D3', '2:36.4', y=(.3, .3))
    film(c('you could fill in'), 'D3', '2:41.5', blur=14, dim=.15, tag=False, reuse=True)
    t = c('you could fill in'); q = [t + .75, t + 1.35, t + 1.95]; over('dream', t + .05, None, times=q, tn=c('the dream sheet', w=1)); fx(t + .05, 'slide', .26); [fx(k, 'click', .22) for k in q]; fx(c('the dream sheet', w=1) + .12, 'thud', .34)
    t = c('so here are seven'); te = c('one of them has a bear'); k = (te - t) / 7
    FAST = [('ED', '1:42.0', .35, 1.05), ('KH', '6:12.2', .45, 1.05), ('HE', '5:04.42', .45, 1.03), ('D2', '7:06.0', .5, 1.05), ('CL', '0:58.2', .6, 1.05), ('R2', '7:57.0', .4, 1.05), ('MV', '10:21.6', .4, 1.05)]
    for i, (r, a, y, z) in enumerate(FAST): film(t + i * k, r, a, z=(z, z + .03), y=(y, y), reuse=True, tag=False); fx(t + i * k - .02, 'hit', .17 + .015 * i)
    over('ladder', t - LEAD, te - LEAD, lit={7 - i: round(t + i * k - .02, 3) for i in range(7)})
    film(te, 'CL', '10:09.6', y=(.35, .35))
    film(c('but every one takes'), 'R2', '3:33.0', y=(.35, .35))
    film(c('to the war that you'), 'SB', '5:15.0', y=(.35, .35))

    # ===================================================== PART 2: 7, Antarctica =====================================================
    PART = 2
    film(c('we ranked them'), 'SD', '1:47.5', y=(.35, .35))
    film(c('how long you were'), 'SP', '9:18.5', y=(.45, .45))
    film(c('and how likely'), 'SB', '10:03.0', z=(1.02, 1.05), y=(.03, .03))
    stack([('HOW HARD', c('how hard the work'), WHITE_, None), ('HOW LONG', c('how long you were'), WHITE_, None), ('HOW DANGEROUS', c('how likely you were', w=1), GOLD_, None)], c('number seven') - LEAD, y=360, size=110)
    t = c('number seven'); film(t, 'SP', '0:43.2', z=(1.04, 1.14), y=(.78, .72))
    rank(t, 7, 'ANTARCTICA', c('antarctica'), c('the navy ran the') + .1, c('the next place') - LEAD)
    film(c('the navy ran the'), 'ED', '1:41.0', y=(.4, .4))
    film(c('for the american'), 'ED', '2:39.3', z=(1.16, 1.22), y=(.85, .85))
    film(c('this is the south pole'), 'SP', '2:17.6', win=('2:16.9', '2:23.2'), z=(1.0, 1.04), y=(.5, .5), tag=XMAS)
    film(c('on christmas morning'), 'SP', '2:29.4', y=(.22, .22), tag=XMAS)
    film(c('there are stockings'), 'SP', '2:39.3', y=(.45, .45), tag=XMAS)
    film(c('and a whole roast'), 'SP', '6:06.5', y=(.55, .55), tag=XMAS)
    film(c('but christmas is the'), 'SP', '8:35.0', y=(.35, .35))
    film(c('when the summer ended'), 'ED', '3:38.0', y=(.5, .5))
    film(c('and the planes went'), 'SP', '10:36.0', y=(.4, .4))
    film(c('and two or three'), 'SP', '8:06.6', y=(.4, .4))
    big(c('and two or three', w=1), '200 TO 300 MEN', 'STAYED FOR THE WINTER', t2=c('stayed behind'))
    film(c('the coldest station'), 'ED', '2:52.0', y=(.45, .45))
    big(c('was called plateau', w=2), 'PLATEAU STATION', size=150, y=770, t1=c('eight men lived') - LEAD, col=ICE)
    film(c('eight men lived'), 'BI', '0:28.0', y=(.5, .5), soft=.25)
    t = c('eight men lived'); a, b = c('four scientists', w=1), c('and four sailors', w=2)
    over('figures', t, c('in july') - LEAD, men=[('parka', a, WHITE_)] * 4 + [('hat', b, GOLD_)] * 4, labels=[('4 SCIENTISTS', 0, 3, a, WHITE_), ('4 SAILORS', 4, 7, b, GOLD_)], y=330, dark=.62); fx(t, 'slide', .10); fx(a, 'hit', .2); fx(b, 'hit', .22)
    film(c('in july'), 'ED', '0:51.4', y=(.35, .35))
    over('thermo', c('it went down') - .1, None, tdone=c('hundred and twenty three', w=3, d=.25), tl=c('degrees below zero'), cap='PLATEAU STATION, 20 JULY 1968'); fx(c('it went down') - .1, 'slide', .12); fx(c('hundred and twenty three', w=3, d=.25), 'thud', .28)
    film(c('for six months of'), 'BI', '5:20.6', y=(.3, .3), soft=.25)
    big(c('for six months of', w=1), '6 MONTHS', 'NO PLANE COULD REACH THEM', t2=c('no plane could'))
    film(c('one officer who had'), 'SP', '8:15.4', y=(.45, .45))
    big(c('about fire', w=1), 'FIRE', size=230, y=700, col=RED_)
    film(c('all they had were'), 'SP', '8:01.2', y=(.35, .35))
    film(c('and there was nowhere'), 'BI', '0:12.0', y=(.5, .5), soft=.25)
    film(c('so why is it only'), 'SP', '7:16.4', y=(.3, .3), tag=XMAS)
    film(c('because most of those'), 'SP', '1:30.0', y=(.04, .04))
    film(c('and because nobody'), 'ED', '2:03.0', y=(.4, .4))
    film(c('if you wanted to miss'), 'BI', '1:43.0', y=(.5, .5), soft=.25)
    film(c('if you like true'), 'ED', '0:28.5', y=(.62, .62))
    t = c('film subscribe', w=1); over('subscribe', t - .95, c('there are two new') - LEAD - .3); fx(t - .95, 'slide', .12); fx(t + .05, 'click', .30)
    film(c('there are two new'), 'ED', '0:40.2', y=(.35, .35), gain=(1.02, .97, 1.05))
    film(c('the next place'), 'KH', '0:52.0', y=(.45, .45))
    film(c('and a lot louder'), 'KH', '9:06.1', y=(.45, .45))
    fx(c('and a lot louder') - .25, 'jet', .25, dur=3.2)

    # ===================================================== PART 3: 6, the flight deck; 5, the gun line =====================================================
    PART = 3
    t = c('number six'); film(t, 'KH', '6:09.8', y=(.4, .4)); rank(t, 6, 'THE FLIGHT DECK', c('the flight deck'), c('in the busiest') + .1, c('number five') - LEAD)
    film(c('in the busiest'), 'KH', '3:36.0', x=(.3, .3), y=(.45, .45))
    vmap(c('in the busiest') + .2, c('each one flew') - LEAD, spots(6, c('three of them'), 'CARRIERS'))
    film(c('each one flew'), 'KH', '0:12.0', y=(.45, .45))
    film(c('then the crew spent'), 'K8', '0:41.0', y=(.35, .35))
    film(c('fueling them'), 'KH', '7:07.5', y=(.3, .3), lift=95)
    film(c('and getting ready'), 'KH', '7:36.4', y=(.45, .45))
    over('daybar', c('each one flew') + .15, c('there were jets') - LEAD, ta=c('for twelve hours', s=3), tb=c('the next twelve'), te=c('to do it all again', w=3)); fx(c('for twelve hours'), 'hit', .2); fx(c('the next twelve'), 'hit', .2)
    film(c('there were jets'), 'K8', '1:28.4', y=(.35, .35))
    film(c('jets behind you'), 'KH', '9:11.05', y=(.35, .35))
    film(c('and bombs at your'), 'KH', '7:54.0', y=(.5, .5))
    film(c('to this day'), 'KH', '5:59.5', y=(.3, .3))
    film(c('one of the most'), 'KH', '5:47.5', y=(.45, .45))
    t = c('one of the most'); big(t, '“ONE OF THE MOST DANGEROUS', 'PLACES IN THE WORLD”', t2=c('places in the world'), size=104, size2=104, col=WHITE_, col2=GOLD_, y=690)
    film(c('this is the kitty'), 'KH', '4:47.0', y=(.4, .4))
    film(c('in early'), 'K8', '2:26.0', y=(.4, .4))
    t = c('sixty one days'); over('days', c('she finished'), None, n=61, ta=t - .15, tb=c('out there in a row', w=4), text='DAYS IN A ROW', tx=c('out there in a row', w=2)); fx(c('she finished'), 'slide', .10); fx(c('out there in a row', w=4), 'thud', .24)
    film(c('at the time'), 'K8', '3:49.5', y=(.3, .3), tag=K68)
    film(c('but at least you'), 'KH', '5:24.0', y=(.5, .5))
    film(c('for that you needed'), 'HE', '0:23.6', y=(.3, .3))
    t = c('number five'); film(t, 'HE', '3:54.72', y=(.4, .4)); fx(t - .04, 'crack', .48); rank(t, 5, 'THE GUN LINE', c('a destroyer on'), c('that was the water') + .1, c('number four on', s=3) - LEAD)
    film(c('that was the water'), 'HE', '3:28.0', x=(.3, .3), y=(.4, .4))
    vmap(c('that was the water') + .1, c('and fired over') - LEAD, spots(5, c('just off the coast', w=3), 'GUN LINE', old=(6,)), line=c('the water just', w=1))
    film(c('and fired over'), 'HE', '5:04.42', y=(.4, .4)); fx(c('and fired over') - .04, 'crack', .44)
    film(c('for the troops'), 'SD', '7:00.0', y=(.45, .45), tag=SHORE, own=True, soft=.1)
    film(c('day or night'), 'SD', '15:16.0', y=(.45, .45))
    film(c('in june'), 'SD', '3:12.0', y=(.45, .45))
    film(c('fired more than'), 'HE', '2:38.2', y=(.45, .45))
    t = c('thirty two thousand'); over('counter', c('fired more than'), c("that's more than a") + .02, n=32877, tdone=c('thirty two thousand', w=2), text='SHELLS IN JUNE 1966', t2=c('thousand shells', w=1), size=220, y=630); fx(c('fired more than'), 'hit', .2); fx(c('thirty two thousand', w=2), 'thud', .26)
    film(c("that's more than a"), 'SD', '9:37.5', y=(.5, .5), own=True, soft=.1)
    big(c('a thousand a day', w=1), '1,095 A DAY', size=200, y=720, col=GOLD_)
    film(c('and when the guns'), 'HE', '5:10.5', y=(.15, .15))
    film(c('peel the potatoes'), 'HE', '6:24.4', y=(.45, .45))
    film(c('further north'), 'SD', '13:14.0', y=(.45, .45), tag=SHORE)
    film(c('two days before'), 'SD', '8:17.2', y=(.4, .4))
    film(c('the destroyer'), 'SD', '16:00.0', y=(.35, .35), own=True, soft=.1)
    typed(c("the destroyer o'brien", w=2) - .05, ["USS O'BRIEN, 23 DECEMBER 1966", 'HIT THREE TIMES'], c('two of her sailors') - LEAD)
    film(c('two of her sailors'), 'SD', '16:33.0', y=(.45, .45), own=True, soft=.1)
    film(c('they were on a ship'), 'SD', '15:29.0', y=(.45, .45))
    film(c('but at least a ship'), 'SD', '16:52.4', win=('16:51.6', '17:01.0'), y=(.4, .4))
    film(c('from number four'), 'D1', '0:48.5', y=(.45, .45))

    # ===================================================== PART 4: 4, Da Nang; 3, the Seabees =====================================================
    PART = 4
    t = c('number four'); film(t, 'D2', '0:55.6', z=(1.03, 1.12), y=(.15, .1)); rank(t, 4, 'DA NANG', c('da nang'), c("this was the navy's port") + .1, c('number three') - LEAD)
    film(c("this was the navy's port"), 'D2', '7:12.0', x=(.3, .3), y=(.4, .4))
    vmap(c("this was the navy's port") + .15, c('most of what the') - LEAD, spots(4, c('port in the north', w=0), 'DA NANG', old=(6, 5)), line=0.0)
    film(c('most of what the'), 'D1', '1:36.0', y=(.4, .4))
    film(c('drove or fired'), 'D1', '0:24.0', y=(.45, .45))
    film(c('thousands of sailors'), 'D2', '1:20.0', y=(.35, .35))
    film(c("and didn't go to sea"), 'D3', '0:32.0', y=(.4, .4))
    film(c('they drove trucks'), 'D1', '2:14.0', y=(.45, .45))
    film(c('they ran cranes'), 'D1', '8:32.0', y=(.35, .35))
    film(c('they counted boxes'), 'SB', '6:51.2', y=(.5, .5), floor=230, soft=.5)
    film(c('one navy officer'), 'D3', '1:17.6', y=(0, 0))
    stack([('12 HOURS A DAY', c('twelve hours a day'), WHITE_, None), ('7 DAYS A WEEK', c('seven days a week'), GOLD_, None)], c('and those were') - LEAD, y=560, size=130)
    film(c('and those were'), 'D1', '8:07.0', y=(.4, .4))
    film(c('because somebody had'), 'SB', '0:47.0', y=(.45, .45))
    film(c('in slow flat'), 'SB', '1:20.0', y=(.45, .45))
    film(c('in february'), 'SB', '4:19.6', y=(.75, .75))
    film(c('five americans'), 'SB', '9:52.0', y=(.4, .4))
    stack([('34 BOATS HIT', c('thirty four supply'), WHITE_, None), ('5 KILLED', c('five americans'), WHITE_, None), ('37 WOUNDED', c('thirty seven were'), WHITE_, None)], c('one man got the') - LEAD, gain=.14, y=470, size=112)
    typed(c('in february') + .1, ['SUPPLY AND PATROL BOATS, FEBRUARY 1968'], c('one man got the') - LEAD, y=905, size=38, cps=30)
    split(c('one man got the'), ('CL', '5:09.0', .52, 1.12, .55), ('SB', '2:27.0', .5, 1.05, .2), reuse=True)
    label(c('the warehouse', w=1), 'THE WAREHOUSE', WHITE_, 0); label(c('got the boat', w=2), 'THE BOAT', RED_, 1)
    t = c('number three'); film(t, 'CL', '0:52.6', z=(1.02, 1.07), y=(.03, .03)); rank(t, 3, 'THE SEABEES', c('the seabees'), c("these were the navy's builders") + .1, c('number two', s=5) - LEAD)
    film(c("these were the navy's builders"), 'CL', '0:45.4', y=(.4, .4))
    film(c('in may'), 'CL', '1:45.0', win=('1:41.5', '1:50.7'), x=(.3, .3), y=(.45, .45))
    film(c('came ashore at'), 'CL', '2:07.5', x=(.3, .3), y=(.45, .45))
    vmap(c('about six hundred'), c('what they found') - LEAD, spots(3, c('ashore at chu', w=2), 'CHU LAI', old=(6, 5, 4)), line=0.0)
    film(c('what they found'), 'CL', '2:25.0', y=(.6, .6))
    film(c('what the marines needed'), 'CL', '3:46.0', y=(.4, .4))
    film(c('they laid a metal'), 'CL', '0:23.0', y=(.5, .5))
    film(c('around the clock'), 'CL', '1:01.5', y=(.6, .6))
    stack([('AROUND THE CLOCK', c('around the clock'), WHITE_, None), ('OVER 100°F', c('a hundred degrees', w=1), GOLD_, None)], c('in less than a') - LEAD, y=600, size=120)
    film(c('in less than a'), 'CL', '2:39.5', y=(.4, .4))
    big(c('less than a month'), 'LESS THAN A MONTH', 'TO THE FIRST JETS', t2=c('jets were landing'), size=120)
    film(c('this is their camp'), 'CL', '4:02.0', y=(.45, .45))
    film(c('the supply office'), 'CL', '5:44.0', y=(.4, .4))
    film(c('the pay office'), 'CL', '6:33.0', y=(1, 1))
    film(c('and this one is'), 'CL', '6:02.0', y=(.4, .4))
    t = c('look at the sign'); still(t, 'butcher.png', 'CL', '6:20.0', z=(1.05, 2.6), x=(.5, .79), y=(.35, .06))
    fx(c('the butcher shop', w=1), 'thud', .3)
    film(c('so somebody did'), 'CL', '6:15.0', y=(.8, .8))
    film(c('he just had to'), 'CL', '7:16.0', y=(.4, .4))
    film(c("and yes that's a real"), 'CL', '9:12.5', y=(.35, .35))
    film(c('this is booboo'), 'CL', '10:12.5', y=(.35, .35))
    big(c('this is booboo', w=2), 'BOOBOO', "THE BATTALION'S MASCOT", t2=c("the battalion's mascot"))
    film(c('a museum has a'), 'CL', '7:03.0', y=(.4, .4))
    film(c('pulling one of'), 'CL', '10:57.5', y=(.45, .45))
    film(c("but there's one more"), 'CL', '6:47.5', y=(.45, .45))
    film(c('back in june'), 'CL', '8:11.5', x=(.3, .3), y=(.4, .4))
    t = c('far to the south'); vmap(c('nine seabees were'), c('two of them were') - LEAD, spots(3, 0.0, 'CHU LAI') + [(3, 106.9, 11.53, 'DONG XOAI', round(t, 3), 'd')]); fx(t, 'hit', .15)
    film(c('two of them were'), 'SB', '8:39.0', y=(.35, .35))
    film(c('one of the two'), 'SB', '8:49.8', y=(.35, .35))
    big(c('named marvin shields', w=1), 'MARVIN G. SHIELDS', '1939–1965', t2=c('named marvin shields', w=1) + .5, t1=c('so the men at') - LEAD, gain=.12, size=120, y=640, size2=60, col2=WHITE_)
    typed(c('the medal of honor'), ['MEDAL OF HONOR'], c('so the men at') - LEAD, y=900, size=52, cps=20)
    film(c('so the men at'), 'CL', '4:51.0', y=(.45, .45))
    big(c('camp shields'), 'CAMP SHIELDS', size=170, y=750, gain=.2, t1=c('number two', s=5) - LEAD)

    # ===================================================== PART 5: 2, the river boats =====================================================
    PART = 5
    t = c('number two'); film(t, 'R2', '7:55.6', y=(.4, .4)); rank(t, 2, 'THE RIVER BOATS', c('the river boats'), c('and from here the') + .1, c('number one', s=6) - LEAD)
    film(c('and from here the'), 'R2', '6:28.0', y=(.3, .3))
    film(c('thirty one feet'), 'R3', '7:55.0', y=(.45, .45))
    stack([('31 FEET', c('thirty one feet'), WHITE_, None), ('FIBERGLASS', c('made of fiberglass', w=2), WHITE_, None), ('4 MEN', c('four men on'), GOLD_, None)], c('their job was the') - LEAD, y=480, size=112)
    film(c('their job was the'), 'R1', '5:56.0', x=(.3, .3), y=(.45, .45))
    t = c('the mekong delta', w=1); vmap(c('their job was the') + .1, c('they went out in') - LEAD, spots(2, t, 'MEKONG DELTA', old=(6, 5, 4, 3)), line=0.0, region=(105.9, 10.0, 1.15, .95, round(t, 3), (244, 108, 44)))
    film(c('they went out in'), 'R1', '5:03.0', y=(.45, .45))
    film(c('stopped the boats'), 'R1', '2:50.0', y=(.4, .4))
    film(c('and searched them'), 'R2', '3:01.0', y=(.4, .4), own=True, soft=.15)
    film(c('most of the people'), 'R1', '3:17.4', y=(.3, .3))
    film(c('some were carrying'), 'R2', '2:17.0', y=(.45, .45), own=True, soft=.15)
    film(c("and you couldn't tell"), 'R1', '3:06.0', y=(.35, .35))
    film(c('you had speed'), 'R2', '7:33.0', y=(.45, .45))
    film(c('and you had machine'), 'R3', '9:01.0', y=(.4, .4))
    film(c("what you didn't have"), 'KH', '3:28.5', y=(.45, .45))
    film(c("fiberglass doesn't stop"), 'R1', '11:36.5', y=(.4, .4))
    film(c('in nineteen seventy a navy'), 'R1', '9:17.0', y=(.4, .4))
    film(c('one in three'), 'R1', '11:08.0', y=(.45, .45))
    t = c('one in three'); over('figures', t - .05, c('and then he wrote') - LEAD, men=[('helmet', t + .35, RED_), ('helmet', None, RED_), ('helmet', None, RED_)], text='1 IN 3 WOUNDED', tt=c('sailors was wounded', w=2) - .05, y=230, one=1.75, col=RED_); fx(t, 'slide', .08); fx(t + .35, 'hit', .16)
    film(c('and then he wrote'), 'R2', '5:49.0', y=(.3, .3), own=True, soft=.1)
    film(c('one in five of them'), 'R1', '4:02.0', y=(.45, .45))
    t = c('one in five of them'); over('figures', t - .05, c('maybe it was') - LEAD, men=[('helmet', t + .35, GOLD_)] + [('helmet', None, GOLD_)] * 4, text='1 IN 5 ASKED TO STAY', tt=c('asked to stay'), sub='FOR SIX MORE MONTHS', y=230); fx(t, 'slide', .08); fx(t + .35, 'hit', .2)
    film(c('maybe it was'), 'R2', '1:22.5', z=(1.38, 1.44), x=(0, 0), y=(.40, .40))
    film(c('under our last navy'), 'R3', '3:28.8', win=('3:15.8', '3:32.3'), y=(.45, .45))
    film(c('told us that their'), 'R3', '3:39.0', win=('3:32.6', '3:52.9'), blur=10, y=(.45, .45), tag=False)
    t = c('told us that their'); LINES = ['My dad was on a Mark 2 would you', 'call him a fiberglass sailor?']
    over('comment', t, c('you could', 2) - LEAD, lines=LINES, tq=t + .5, head='COMMENT UNDER OUR DESTROYER VIDEO', ty=c('yes'), reply='YES.'); fx(t, 'slide', .16); clicks(t + .5, ''.join(LINES), 30, .08); fx(c('yes'), 'ding', .10); fx(c('yes'), 'hit', .2)
    film(c('you could', 2), 'R3', '10:02.0', y=(.3, .3), lift=96, soft=.15)
    film(c("and it's a name"), 'R3', '10:18.0', y=(.3, .3), lift=96, soft=.15)
    film(c('so what could be'), 'R2', '6:58.0', y=(.45, .45), soft=.35)
    film(c('at number one you'), 'R2', '3:21.0', y=(.35, .35), own=True, soft=.1)
    film(c('but there was no'), 'MV', '9:24.8', z=(1.2, 1.3), y=(.5, .5), lift=96, soft=.15)
    film(c("and you weren't even"), 'MV', '10:18.0', y=(.4, .4))

    # ===================================================== PART 6: 1, the corpsman =====================================================
    PART = 6
    t = c('number one'); film(t, 'MV', '7:28.0', y=(.35, .35)); rank(t, 1, 'CORPSMAN', c('for hospital corpsmen', w=2), c('and this is where') + .05, c('he made it home') - LEAD)
    film(c('and this is where'), 'RC', '0:19.9', z=(2.2, 2.2), x=(.12, .86), y=(.14, .14), reuse=True)
    film(c("the navy didn't let"), 'RC', '0:29.6', z=(1.02, 1.08), x=(1, 1), y=(.45, .5), reuse=True)
    film(c('it sent him to its'), 'MC', '3:36.5', y=(.45, .45))
    change(c('let him cut hair', w=2), 'BARBER', c('for hospital corpsmen', w=2), 'CORPSMAN', sub="THE NAVY'S PLAN FOR MAX", t1=c('after a while at') - LEAD, size=140)
    film(c('after a while at'), 'RC', '2:42.0', y=(.35, .35))
    film(c('vietnam'), 'MF', '10:47.5', y=(.35, .35))
    film(c('with the marines'), 'MV', '7:34.0', y=(.3, .3))
    film(c('you see the marine'), 'MC', '1:05.5', y=(.35, .35))
    film(c('it borrows them'), 'MC', '1:26.0', y=(.35, .35))
    film(c("the navy's own history"), 'MF', '0:16.4', y=(.35, .35))
    film(c('some new corpsmen'), 'MF', '0:36.0', y=(.3, .3))
    big(c('much to their'), '“MUCH TO THEIR', 'SHOCK AND DISMAY”', t2=c('shock and dismay'), size=84, size2=84, y=735, col=WHITE_, col2=GOLD_)
    film(c('first came a few'), 'IT', '4:04.2', win=('3:37.4', '4:11.4'), y=(1, 1), lift=84)
    big(c('a mini marine boot'), '“MINI MARINE BOOT CAMP”', size=112, y=838)
    film(c('then a green marine'), 'MF', '11:02.4', y=(.3, .3))
    film(c('then the jungle'), 'MV', '10:59.5', y=(.35, .35), own=True)
    film(c('there were one or two'), 'MF', '10:25.2', y=(.4, .4))
    t = c('there were one or two'); over('crowd', t, c('and when somebody') - LEAD, n=40, tl=c('one or two corpsmen'), also=c('one or two corpsmen', w=2), tx=c('one or two corpsmen', w=3), text='1 OR 2 CORPSMEN', per=14, kind='helmet', lit='helmet', top=None, tt=None); fx(t, 'slide', .10); fx(c('one or two corpsmen', w=2), 'hit', .22)
    film(c('and when somebody'), 'MF', '7:34.3', y=(.3, .3))
    film(c('and everyone else'), 'MF', '11:23.5', y=(.4, .4))
    film(c('the corpsman was'), 'MF', '3:22.0', y=(.4, .4))
    film(c('marines have a lot'), 'MF', '2:16.0', y=(.35, .35))
    film(c('but this one they'), 'MF', '8:14.4', y=(.3, .3))
    big(c('they called doc', w=2), '“DOC”', size=230, y=700, col=GOLD_)
    film(c("the navy's medical"), 'MC', '2:04.0', y=(.35, .35))
    film(c('more than ten thousand'), 'MV', '6:33.2', y=(.4, .4))
    film(c('six hundred and forty'), 'MV', '6:45.8', y=(.4, .4))
    stack([('10,000+ SERVED', c('more than ten thousand'), WHITE_, None), ('645 KILLED', c('six hundred and forty'), WHITE_, None), ('3,300+ WOUNDED', c('more than three thousand'), WHITE_, None)], c("that's more than one") - LEAD, gain=.14, y=470, size=112)
    typed(c('more than ten thousand') + .3, ['NAVY CORPSMEN WITH THE MARINES IN VIETNAM'], c("that's more than one") - LEAD, y=905, size=38, cps=30)
    film(c("that's more than one"), 'MV', '6:52.0', y=(.4, .4))
    big(c('more than one in three', w=0), 'MORE THAN 1 IN 3', size=170, y=730, col=GOLD_, t1=c('max went with') - LEAD)
    film(c('max went with'), 'MV', '6:59.4', y=(.4, .4))
    typed(c('bravo company'), ["MAX'S UNIT: BRAVO COMPANY,", '1ST BATTALION, 1ST MARINES'], c('he had joined the navy') - LEAD, cps=20)
    film(c('he had joined the navy'), 'KH', '1:31.0', y=(.5, .5))
    film(c('and he spent his'), 'MV', '7:10.0', y=(.4, .4))
    film(c('he made it home'), 'SD', '17:03.0', win=('17:01.0', '17:10.4'), y=(.35, .35), own=True, soft=.1)
    film(c('so was the navy the'), 'HE', '9:53.0', y=(.25, .25))
    big(c('so was the navy the', w=1), 'WAS THE NAVY', 'THE SAFE CHOICE?', t2=c('the safe choice', w=1), size=120, size2=150, col=WHITE_, col2=GOLD_, y=650)
    film(c('for most men yes'), 'HE', '8:38.5', win=('8:33.5', '8:53.5'), z=(1.16, 1.18), x=(0, .05), y=(.35, .35))
    film(c('more than fifty eight'), 'SB', '9:00.3', y=(.35, .35))
    over('counter', c('more than fifty eight'), c("that's one in twenty") - LEAD, n=58220, tdone=c('fifty eight thousand', w=2), text='AMERICANS DIED IN THE WAR', t2=c('americans died'), n2=2559, text2='OF THEM IN THE NAVY', t3=c('two and a half thousand'), size=210, y=640); fx(c('more than fifty eight'), 'hit', .14); fx(c('two and a half thousand'), 'hit', .14)
    film(c("that's one in twenty"), 'SB', '8:45.0', win=('8:38.3', '8:49.2'), y=(.35, .35))
    t = c("that's one in twenty"); over('crowd', t, c('but about one in four') - LEAD, n=23, tl=c('one in twenty three', w=2), text='1 IN 23 WAS NAVY', per=12, kind='helmet', lit='hat'); fx(t, 'slide', .08); fx(c('one in twenty three', w=2), 'hit', .16)
    film(c('but about one in four'), 'MF', '9:30.0', y=(.35, .35))
    t = c('one in four of', w=0); over('figures', c('but about one in four'), None, men=[('helmet', t + .3, GOLD_), ('hat', None, GOLD_), ('hat', None, GOLD_), ('hat', None, GOLD_)], text='1 IN 4 WAS A CORPSMAN', tt=c('was a corpsman', w=2), y=240, one=1.5); fx(c('but about one in four'), 'slide', .08); fx(t + .3, 'hit', .16)
    film(c('in the end it all'), 'HE', '1:16.0', x=(.2, .2), y=(.45, .45))
    t = c('in the end it all'); q = (c('where the navy sent') - t - .35) / 6; T = lambda i: round(t + .35 + i * q, 3)
    vmap(t + .02, c('where did it send') - LEAD, [(n, SPOT[n][0], SPOT[n][1], lab, T(7 - n), SPOT[n][2]) for n, lab in ((6, 'CARRIERS'), (5, 'GUN LINE'), (4, 'DA NANG'), (3, 'SEABEES'), (2, 'RIVER BOATS'), (1, 'MARINES'))], arrow=T(0), line=T(2), region=(105.9, 10.0, 1.15, .95, T(5), (244, 108, 44)))
    big(c('where the navy sent'), 'WHERE THE NAVY', 'SENT YOU', t2=c('the navy sent you', w=2), size=112, size2=112, y=690, maxw=1130, t1=c('where did it send') - LEAD)
    film(c('where did it send'), 'R1', '8:54.8', z=(1.02, 1.06), y=(.25, .25))
    stack([('WHERE DID IT', c('where did it send'), WHITE_, None), ('SEND YOU?', c('where did it send you', w=3), WHITE_, None), ('OR YOUR DAD?', c('or your dad'), GOLD_, None)], c('and what would you') - LEAD, y=430, size=128)
    film(c('and what would you'), 'HE', '0:40.0', y=(.4, .4), own=True, soft=.1)
    over('ladder', c('and what would you'), c('and if you want') - LEAD, lit={1: c('put at number one', w=2)}); fx(c('and what would you'), 'slide', .10); fx(c('put at number one', w=2), 'thud', .28)
    film(c('and if you want'), 'HE', '6:44.0', y=(.45, .45))
    te = c('that story is on'); end = round(max(OFF[6] + DUR[6] + 3.0, te + 16.0), 3)
    film(te, 'HE', '9:19.5', win=('9:18.8', '9:41.3'), y=(.4, .4), tag=False); over('end_card', te - LEAD, end); clicks(te + .3, 'NEXT: WHY SAILORS CALLED THEM TIN CANS', 26, .07)

    # ---------- quiet beds under the film: wind on the ice, sea around the ships ----------
    fx(0.0, 'clippers', .07, dur=round(c('he was a farm boy', s=1) - LEAD + .15, 2)); a = c('and this is where', s=6) - LEAD; fx(a, 'clippers', .06, dur=round(c("the navy didn't let", s=6) - LEAD + .1 - a, 2))
    a = c('number seven', s=2) - .2; fx(a, 'wind', .058, dur=round(c('if you like true', s=2) - a, 2)); a = c('number five', s=3); fx(a, 'sea', .055, dur=round(c('from number four', s=3) - a, 2)); a = c('and he spent his', s=6) + 3.0; fx(a, 'sea', .055, dur=round(c('so was the navy the', s=6) - a, 2))

    # ---------- ends, film windows, labels ----------
    for a, b in zip(SHOTS, SHOTS[1:]): a['t1'] = b['t0']
    grid = lambda t: int(round(t * 24) / 24 * 1e4) / 1e4      # the exact picture where the render cuts
    for o in OVER:                                          # these darken the whole film: when they start or end together with a shot, the darkness goes with the cut
        if o['name'] not in ('figures', 'crowd', 'dream', 'comment'): continue
        a = next(a for a in SHOTS if a['t0'] - .12 <= o['t0'] < a.get('t1', end) - .12); e = a.get('t1', end); i, x = o['t0'] < a['t0'] + .12, o['t1'] is None or abs(o['t1'] - e) < .12
        if i: o['t0'] = grid(a['t0'])
        if x: o['t1'] = grid(e)
        o['kw']['hold'] = [i, x]
    SHOTS[-1]['t1'] = end; bad = [(mmss(a['t0']), a['kind']) for a in SHOTS if a['t1'] - a['t0'] < .35]
    if bad: raise SystemExit(f'shots out of order or too short: {bad}')
    for o in OVER:
        if o['t1'] is None: o['t1'] = next(a['t1'] for a in SHOTS if a['t0'] <= o['t0'] + .02 < a['t1'])
    seen = {}
    for i, a in enumerate(SHOTS):
        for q in ([a] if a['kind'] == 'film' else [a['left'], a['right']] if a['kind'] == 'split' else []): fit(q, a, i, seen)
    num = lambda t: next((n for t0, n in sorted(RANKS, reverse=True) if t >= t0 - .01), 0) if t < c('he made it home', s=6) - LEAD - .01 else 0
    run = None
    for a in SHOTS:
        txt = (a['tag'] if isinstance(a['tag'], str) else REELS[a['reel']][1]) if a['kind'] in ('film', 'still') and a['tag'] else None
        if txt and run and run['kw']['text'] == txt and run['kw']['rank'] == num(a['t0']) and abs(run['t1'] - a['t0']) < .01: run['t1'] = a['t1']
        elif txt: run = over('tag', a['t0'], a['t1'], text=txt, rank=num(a['t0']), typing=True)
        else: run = None
        if a['kind'] == 'split':
            for h, q in ((0, a['left']), (1, a['right'])): over('tag', a['t0'] + .25, a['t1'], text=REELS[q['reel']][1], rank=num(a['t0']), half=h)
    FX.sort(key=lambda q: q[0])
    return dict(shots=SHOTS, over=OVER, fx=FX, end=end, off=OFF, end_card=te, warn=WARN, ranks=list(RANKS))

def free_window(reel, tin, win):
    a, b = win or next(((p, q) for p, q, _ in SCENES[reel] if p <= tin + .06 < q), (tin - 1, tin + 1)); return a + .04, b - (.13 if reel in SMALL else .06)
def fit(q, sh, i, seen):
    """keeps a shot inside its own scene: starts earlier, or slows down a little"""
    need = sh['t1'] - sh['t0']; a, b = free_window(q['reel'], q['tin'], q['win']); at = f"{mmss(sh['t0'])} {q['reel']} {mmss(q['tin'])}"
    tin = min(max(q['tin'], a), b); sp = q['speed']
    if tin + need * sp > b:
        t2 = max(a, b - need * sp)
        if t2 + need * sp > b + .001: sp = (b - a) / need; t2 = a
        if tin - t2 > .25 or sp < q['speed'] - .001: WARN.append(f'{at}: needs {need:.2f}s, starts {tin - t2:.2f}s earlier' + (f', speed {sp:.2f}' if sp < q['speed'] - .001 else ''))
        tin = t2
    if sp < .78: WARN.append(f'{at}: TOO SLOW {sp:.2f}')
    q['tin'], q['speed'] = round(tin, 3), round(sp, 4); q['tout'] = round(tin + need * sp, 3)
    for u, v in NEVER.get(q['reel'], []):
        if q['tout'] + .1 > m(u) and tin < m(v): WARN.append(f"{at}: FORBIDDEN PART {u}-{v}")
    for p0, p1, j, r0 in seen.get(q['reel'], []):
        if min(p1, q['tout']) - max(p0, tin) > .15 and not (q['reuse'] or r0): WARN.append(f"{at}: same film as shot {j} ({mmss(p0)}-{mmss(p1)})")
    seen.setdefault(q['reel'], []).append((tin, q['tout'], i, q['reuse']))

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
NAMES = {7: '7: Antarctica', 6: '6: The flight deck', 5: '5: The gun line', 4: '4: Da Nang', 3: '3: The Seabees (and a bear)', 2: '2: The river boats', 1: '1: Where the Navy sent Max'}

if __name__ == '__main__':
    tl = build(); n = subtitles(); mm = lambda x: f'{int(x // 60)}:{int(x % 60):02d}'
    with open(os.path.join(VID, 'chapters.txt'), 'w') as f:
        f.write('0:00 The barber who joined the Navy\n'); f.writelines(f'{mm(t)} {NAMES[k]}\n' for t, k in tl['ranks']); f.write(f"{mm(c('so was the navy the', s=6) - LEAD)} Was the Navy the safe choice?\n")
    d = sorted((round(a['t1'] - a['t0'], 2), mmss(a['t0']), a['kind']) for a in SHOTS)
    print(len(SHOTS), 'shots,', len(OVER), 'overlays,', len(FX), 'sounds,', n, 'subtitles, end', mmss(tl['end']), 'end card', mmss(tl['end_card'])); print('shortest', d[:6]); print('longest', d[-10:])
    print('\n'.join(['WARNINGS:'] + WARN)); print(open(os.path.join(VID, 'chapters.txt')).read())
