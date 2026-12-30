# The shot list of video 12 (read into timeline12.py, which has the helpers). Every line: when (a word of the reading), what picture.
def question(i, t, txt, tw, te, marks=(), size=168, back=None, hold=0.0):
    """question i on the check: the marks of the one before, then the new question in blue pen; at te (the question is asked) your lamp goes on and the camera goes back to your cup"""
    says(t - .05, 'B', .3); y = line_view(i)
    for k, (j, who, ok) in enumerate(marks): score(t + .18 + .34 * k, j, who, ok)
    ask(max(tw, t + .20 + .34 * len(marks)), i, txt, size); on(te - .10, .6, left=.14, right=.14, mid=1.15, amb=.70); fx(te + .20, 'clock', .13, dur=round((back or c0(te)) - te - .35, 2)) if (back or c0(te)) - te > 1.2 else None
    return table(t, [(t - .1, .0, y[1] + .012, .19), (t + .75, *y), (te - .05, .0, y[1], .112), (te + 1.15, .0, -.036, .455), (te + 6, .0, -.040, .43)])
def c0(t):
    """when the voice goes on after t"""
    return next(OFF[s] + a for s in range(1, 7) for _, a, _ in AL[s] if OFF[s] + a > t + .05)
def memo(reel, tin, **kw): return dict(reel=reel, tin=m(tin), **{**dict(z=(1.0, 1.0), x=(.5, .5), y=(.4, .4), speed=1.0, lift=80, floor=40, dim=0.0, win=None, reuse=False), **kw})
def answer(t, side, row, txt, tw, size=180, mem=None, wide=.322, close=.292, **kw):
    """the lamp goes to one man: his cup and his napkin, the pen writes what he says. mem: real film in his coffee. Only the real sailor ever has any; the coffee of the other man stays black (nobody says so in the video)"""
    says(t - .05, side); txt and nap(side, tw, txt, row, size, **kw); k = -1 if side == 'L' else 1; y = -.022 + (.010 - .0050 * row)
    return table(t, [(t - .1, k * .198, y, wide), (t + 6, k * .197, y - .002, close)], pool=dict(k=0, q=mem, t=round(t - .05, 3), d=.55) if mem else None)
def dive(t0, side, keys, t_go, t_cut, fade=.45, early=None):
    """the camera goes into the cup, and the film that is in the coffee fills the screen and goes on"""
    return table(t0, [*keys, (t_go, *keys[-1][1:]), (t_cut - .02, *pool_view(side, t_cut))], pool=dict(k=1, t=round(t0 - .05 if early is None else t_cut - early, 3), d=fade))
RV = (.198, -.020, .310)

def buoy(t, a, b):
    """the photo the voice speaks about: it lands, we look at the man and his hook, at the mail sack, then at the Navy's own caption"""
    out = round(b - LEAD, 3); on(t - .1, .2, left=0, right=0, mid=1.15, amb=.95); w43 = c('nineteen forty three') if False else a - 2.0
    sheet('mailphoto', t - .30, 'mailphoto', (.1225, .1494), -.064, 0, 2.2, stage=True, d=.4, z=1, out=out); sheet('mailcard', a - .45, 'mailcard', (.1300, .0978), .072, -.004, -2.6, stage=True, d=.45, z=2, out=out)
    table(t, [(t - .1, -.030, .004, .270), (t + 1.3, -.058, .022, .172), (t + 2.3, -.058, .020, .166), (a - .7, -.060, -.026, .160), (a - .25, -.060, -.026, .159), (a + .75, .0, .0, .2890), (b + 2, .004, .0, .272)], stage=True)
    draw('mailcard', c('a learning experience') + .05, [(112, 736), (560, 722), (1020, 738), (1415, 726)], .5, L.RED, 17)

def build():
    global PART
    for q in (SHOTS, OVER, FX, WARN): q.clear()
    ST.update(lamps={}, level={'L': [(0, 1.0)], 'R': [(0, 1.0)]}, props={}, third=None, buttons=None); CHAP = []; Q = []
    A_DD = ('A DESTROYER AT SEA', '11 APRIL 1962')
    # ===================================================== PART 1: two cups =====================================================
    PART = 1; CHAP.append((0.0, 'Two men, one liar')); on(0, 0, left=1, right=1, mid=.05, amb=.8); fx(.02, 'doorbell', .20); fx(c('two old sailors'), 'cup', .10)
    front(0.0, 'open', [(0, 1.0, .5, .5), (c('same navy cap') + .3, 1.12, .5, .46)])
    t = c('same navy cap'); table(t, [(t - .1, -.262, .170, .44), (t + 1.6, -.285, .185, .38)]); t = c('same years') + .35; film(t, 'RP', '4:54.6', win=('4:49.0', '5:05.6'), z=(1.05, 1.12), x=(.6, .6), y=(.55, .5)); film(c('to nineteen sixty eight'), 'RG', '0:59.0', win=('0:50.0', '1:14.0'), z=(1.0, 1.06), y=(.35, .35))
    film(c('both of them take'), 'SK', '5:31.0', win=('5:18.0', '5:39.0'), z=(1.72, 1.86), x=(.98, .98), y=(.42, .52), lift=66); fx(c('coffee black') - .3, 'pour', .15)
    t = c('but one of them'); front(t, 'open', [(t, 1.12, .5, .5), (t + 3.2, 1.30, .5, .55)]); a, b = c('was never'), c('in the navy', w=2); on(a, .10, left=.02); on(b, .10, right=.02); on(b + .1, .5, amb=.36); fx(a, 'lamp', .22); fx(b, 'lamp', .22)
    q = c('you get nine'); e = c('no phone'); n = 5; st = (e - q) / n      # five things that will be asked, half a second each
    for k, (r, s, kw) in enumerate((('BL', '9:16.2', dict(y=(.3, .3), snd='bell1')), ('RP', '8:00.6', dict(z=(1.1, 1.1), y=(.6, .6), snd='broom')), ('MC', '2:56.6', dict(snd='letters')), ('HT', '3:54.3', dict(z=(1.35, 1.35), x=(.45, .45), y=(.55, .55), snd='hatch')), ('VN', '2:35.0', dict(z=(1.2, 1.2), y=(.5, .5), snd='letters')))):
        sd = kw.pop('snd'); film(q + k * st, r, s, reuse=True, tag=False, lift=70, **kw); fx(q + k * st, sd, {'bell1': .16, 'broom': .10, 'letters': .10, 'hatch': .20}[sd], **({'dur': .5} if sd == 'broom' else {}))
    t = c('no phone'); says(t - .1, 'B', .25); fx(t - .05, 'lamp', .16); sheet('check', t - .02, 'check', (.089, .178), 0, C.CKY, 1.2, z=2); sheet('napL', t + .28, 'napkin', (NAP, NAP), *NL, 5.0, z=1); sheet('napR', t + .48, 'napkin', (NAP, NAP), *NR, -5.0, z=1)
    a, g = c('by question eight'), c('but wait for')
    table(t, [(t - .1, 0, .022, .90), (t + 1.7, 0, .012, .62), (t + 5, 0, .012, .56)]); film(a, 'DD', '0:33.0', win=('0:29.5', '0:47.5'), z=(1.0, 1.08), x=(.4, .4), y=(.55, .55), tag=('USS MILLER', '11 APRIL 1962')); fx(a, 'sea', .13, dur=round(g - a, 2))
    table(g, [(g - .1, 0, row_y(7), .20), (c('question nine') + .35, 0, row_y(9) - .002, .124), (g + 8, 0, row_y(9) - .002, .106)]); g = c('question nine')
    circle('check', g + .15, 112, 640 + 245 * 8.5, 84, 92); write('check', c("isn't in any book"), '?', 1062, 640 + 245 * 8.5 + 6, 210, col=L.RED, bold=4)
    t = c('so keep your own'); table(t, [(t - .1, .012, .085, .20), (t + .9, .019, row_y(0), .112), (t + 5, .019, row_y(0) - .002, .104)])
    circle('check', t + .35, 1337, 588, 122, 58, .45, L.BLUE, 12, 3); circle('check', t + .85, 1597, 588, 128, 58, .45, L.BLUE, 12, 4); write('check', c('pays for'), 'the liar', 700, 2965, 215, bold=4, gain=0); film(c("the man who's lying"), 'VN', '3:29.0', win=('3:27.6', '3:39.6'), z=(1.0, 1.06), y=(.55, .55))
    t = c('your cup is on us'); ST['third'] = (round(t - .05, 3), .95); fx(t + .55, 'cup', .20); fx(t + .10, 'slide', .13, dur=.6); on(t - .05, .5, left=.25, right=.25, mid=1.15); sheet('you', t + .95, 'you', (.060, .030), -.118, -.128, 7.0, z=1)
    table(t, [(t - .1, 0, -.03, .50), (t + 1.1, 0, -.112, .33), (t + 6, 0, -.120, .30)]); fx(t + .95, 'pour', .13)
    film(c('but most people'), 'SK', '6:23.0', win=('6:21.4', '6:38.6'), z=(1.04, 1.10), y=(.45, .45)); film(c('walk out without'), 'MC', '1:44.8', win=('1:43.0', '1:49.6'), y=(.25, .25), lift=66)
    t = c("we're looking for"); sheet('goal', t - .02, 'slip', (.156, .104), .160, -.166, -4.0, z=1); on(t - .1, .3, left=.2, right=.2, mid=1.2, amb=.8); G = (.096, -.150, .300)
    table(t, [(t - .1, .06, -.160, .42), (t + 1.0, *G), (t + 8, G[0] + .006, G[1], .285)]); write('goal', c('a thousand', w=1), '1,000', 0, 0, 0, gain=0) if False else None
    write('goal', c('a thousand') - .05, '1,000 who stay', 120, 200, 192, bold=4, cps=17); write('goal', c('by the end of'), 'by January 31', 120, 490, 192, bold=4, cps=15)
    film(c('so if you served'), 'DD', '2:04.0', win=('2:03.9', '2:08.6'), y=(.30, .30), lift=66, tag=('USS JOHN PAUL JONES', '11 APRIL 1962')); film(c('or you love'), 'CH', '2:17.2', win=('2:16.4', '2:43.5'), z=(1.02, 1.09), y=(.30, .30))
    t = c('hit subscribe'); table(t, [(t - .1, *G), (t + .8, G[0] + .022, G[1] - .006, .262), (t + 8, G[0] + .022, G[1] - .006, .25)]); on(t - .1, .3, left=.12, right=.12, mid=1.25); b = write('goal', c('hit subscribe', w=1), 'SUBSCRIBE', 120, 790, 232, col=L.RED, bold=7, cps=14, gain=.08); draw('goal', b + .05, [(130, 938), (720, 918), (1430, 942)], .30, L.RED, 18)
    for p in ('goal',): ST['props'][p]['out'] = round(c('question one') - .06, 3)

    # ---------- question 1 ----------
    t = c('question one'); Q.append(t); CHAP.append((t, '1. The ship')); question(1, t, 'What ship?', c('what ship'), c('were you on', end=True))
    t = c('the man on the left'); says(t - .1, 'L'); front(t, 'lowleft', [(t, 1.0, .5, .5), (t + 4, 1.10, .5, .45)])
    t = c('the enterprise he says'); answer(t, 'L', 0, 'Enterprise,', t + .1, size=142); nap('L', c('c v n'), 'CVN-65', 0, 142, x=885)
    t = c('the man on the right shrugs'); says(t - .1, 'R'); front(t, 'lowright', [(t, 1.0, .5, .5), (t + 4, 1.10, .5, .45)])
    t = c('a tin can he says'); says(t - .1, 'R'); nap('R', t + .15, 'a tin can', 0, 185); cut = round(c("you wouldn't know") + .25, 3); dive(t, 'R', [(t - .1, *RV)], cut - 1.05, cut)
    film(cut, 'DD', '0:10.6', win=('0:07.5', '0:28.0'), z=(1.15, 1.25), x=(.1, .3), y=(.45, .45), tag=A_DD, lead=0); fx(t, 'sea', .13, dur=round(c('everybody knows') - t, 2))
    t = c('everybody knows'); film(t, 'FR', '5:13.0', win=('5:11.0', '5:22.5'), z=(1.0, 1.05), y=(.40, .40))
    film(c("but a man who won't"), 'DD', '1:21.0', win=('1:18.0', '1:41.0'), z=(1.20, 1.12), x=(.4, .5), y=(.40, .40), speed=1.0, tag=A_DD)
    t = c('remember that'); says(t - .1, 'R'); table(t, [(t - .1, .140, .012, .22), (t + 3, .137, .016, .185)]); write('napR', t + .10, '?', 1050, 196, 240, col=L.RED, bold=5)
    t = c('now you'); film(t, 'DD', '1:44.0', win=('1:43.1', '1:49.4'), z=(1.0, 1.12), y=(.45, .55), speed=.82, tag=('USS JOHN PAUL JONES', '11 APRIL 1962'))
    slip(c('your ship') - .05, [('your ship', c('your ship')), ('her number', c('her number')), ('your years', c('your years'))], x=1490, y=770, size=112, rot=2.5)
    t = c('when we asked'); film(t, 'DD', '3:53.0', win=('3:52.5', '3:57.36'), y=(.35, .35)); slip(c('nope') - .04, ['“Nope.”'], x=1450, y=820, size=150, rot=-4)
    t = c('three bird farms'); f2, f3, f4 = c('three bird farms', w=1) + .08, c('three bird farms here', w=3) - .12, c('and one tender') + .14; film(t, 'FR', '0:44.2', win=('0:42.0', '0:52.0'), z=(1.12, 1.15), y=(.45, .45)); film(f2, 'FR', '7:04.6', win=('7:01.0', '7:11.0'), z=(1.22, 1.26), y=(.50, .50), tag=('USS FORRESTAL', 'APRIL 1962')); film(f3, 'FR', '5:01.2', win=('4:59.0', '5:08.8'), z=(1.0, 1.04), y=(.30, .30), tag=('USS LAKE CHAMPLAIN', 'APRIL 1962'))
    film(f4, 'CH', '2:11.7', win=('2:07.0', '2:14.4'), z=(1.22, 1.28), x=(.05, .05), y=(.02, .02), tag=('USS HOWARD W. GILMORE', 'CHARLESTON, 1963'))
    film(c('a tin can is'), 'FR', '4:20.6', win=('4:19.4', '4:24.4'), z=(1.35, 1.42), x=(.6, .55), y=(.30, .30), tag=('USS GYATT', 'APRIL 1962')); film(c('a bird farm is'), 'F2', '0:37.5', win=('0:36.4', '0:43.4'), z=(1.0, 1.06), y=(.55, .55))
    film(c('and if you never'), 'S2', '4:08.2', win=('4:07.8', '4:18.9'), z=(1.06, 1.12), y=(.60, .60)); film(c('the corpsmen with'), 'CM', '0:21.0', win=('0:16.0', '0:58.0'), y=(.35, .35))
    t = c('one more thing'); says(t - .1, 'B')
    table(t, [(t - .1, 0, .0, .72), (c('there was already') + .8, 0, -.008, .475), (t + 9, 0, -.010, .44)]); a = c('one of those two'); on(a, .4, right=.35); on(a + .7, .4, left=.35, right=1.0); film(c('if you were there'), 'IN', '8:03.0', win=('8:01.0', '8:15.0'), z=(1.0, 1.10), y=(.25, .25))

    # ===================================================== PART 2: the trap =====================================================
    PART = 2; sip(OFF[2] - .5, 'L', .72); sip(OFF[2] - .5, 'R', .72)
    t = c('question two') - .55; Q.append(t); CHAP.append((t, '2. The trap')); e = c("what was your rank", end=True); question(2, t, 'Your rank?', c('what was your rank'), e, [(1, 'L', True), (1, 'R', None)], back=c('careful'))
    t = c('operations specialist says'); answer(t, 'L', 1, 'Operations specialist', t + .1, size=134)
    t = c('rank says the man'); says(t - .1, 'R'); front(t, 'lowright', [(t, 1.0, .5, .5), (t + 4, 1.10, .5, .45)]); t = c('i was a b t'); answer(t, 'R', 1, 'BT3', c('b t three'), size=205, mem=memo('BT', '1:20.0'))
    t = c('in the navy an officer'); film(t, 'DD', '6:25.6', win=('6:24.6', '6:34.4'), z=(1.0, 1.05), y=(.20, .20)); slip(c('has a rank', w=2) - .05, ['a rank'], x=1500, y=840, size=140, rot=-3)
    t = c('a sailor has'); film(t, 'BR', '3:41.0', win=('3:38.2', '3:58.6'), z=(1.08, 1.14), x=(.55, .55), y=(.25, .25), lift=70); slip(c('has a rate', w=2) - .05, ['a rate'], x=1500, y=840, size=140, rot=2.5)
    film(c('and if a man tells'), 'BR', '7:54.6', win=('7:53.4', '8:11.0'), z=(1.0, 1.9), x=(.5, .35), y=(.45, .30), lift=66, tag=('THE ENGINE TELEGRAPH', 'JUNE 1969')); fx(c('you can stop'), 'telegraph', .17)
    t = c("he's buying"); says(t - .1, 'B', .2); y = C.CKY + .089 - 3010 / 20000; table(t, [(t - .1, .006, y, .150), (t + 2.6, .006, y, .112)]); draw('check', t + .12, [(690, 3090), (900, 3062), (1180, 3080)], .30, L.RED, 20); fx(t + .1, 'coin', .16)
    t = c("so what's a b t"); says(t - .1, 'R'); cut = c('this is one'); fx(cut - .9, 'fire', .12, dur=round(c("we weren't there") - cut + 1.2, 2))
    dive(t, 'R', [(t - .1, *RV)], cut - 1.1, cut)
    film(cut, 'BT', '0:14.45', win=('0:12.6', '0:18.7'), z=(1.0, 1.05), y=(.35, .35), lift=66, lead=0)
    t = c('the national archives still') + .55; says(t - .1, 'Y'); on(t - .1, .2, left=0, right=0, mid=1.15, amb=.95); a = c('richard anderson'); sheet('record', t + .02, 'record', (.150, .090), 0, 0, -1.4, stage=True, d=.4, z=2, out=round(c('on the carrier intrepid') - LEAD, 3)); table(t, [(t - .1, 0, 0, .225), (a - .1, 0, 0, .200), (a + 1.1, -.010, .003, .158), (t + 9, -.010, .003, .150)], stage=True); draw('record', a + .05, [(122, 768), (700, 756), (1400, 770), (1890, 760)], .55, L.BLUE, 15)
    t = c('on the carrier intrepid'); film(t, 'BT', '0:35.0', win=('0:33.4', '0:45.0'), z=(1.0, 1.05), y=(.35, .35)); film(c("he's cutting in"), 'BT', '0:15.9', win=('0:15.7', '0:18.75'), z=(1.45, 1.55), x=(.92, .80), y=(.30, .42), lift=66, speed=.86, reuse=True)
    t = c('b t was a boilerman'); film(t, 'BT', '1:43.4', win=('1:43.2', '1:55.6'), z=(1.0, 1.05), y=(.20, .20)); slip(c('three meant petty') - .05, ['3 = petty officer, third class'], x=1165, y=880, size=94, rot=-1.2)
    film(c("we weren't there"), 'RP', '5:17.0', win=('5:16.0', '5:32.0'), z=(1.0, 1.06), y=(.40, .40)); film(c('so if you know these'), 'SK', '6:51.0', win=('6:49.8', '7:05.0'), z=(1.0, 1.06), y=(.35, .35)); film(c('and if we get one'), 'MC', '4:00.4', win=('3:57.0', '4:15.0'), z=(1.0, 1.06), y=(.25, .25))

    # ---------- question 3 ----------
    t = c('question three'); Q.append(t); CHAP.append((t, '3. Eight bells')); says(t - .05, 'B', .3); score(t + .15, 2, 'L', True); score(t + .45, 2, 'R', True); ask(c('eight bells what'), 3, 'Eight bells?')
    y = line_view(3); table(t, [(t - .1, 0, y[1] + .012, .19), (t + .75, *y), (t + 5, 0, y[1], .108)])
    t = c('what time is it'); film(t, 'BL', '9:26.6', win=('9:26.2', '9:32.6'), z=(1.0, 1.10), y=(.35, .35), speed=.86); fx(c('eight bells what', w=1, end=True) - .05, 'bells', .17, n=8)
    t = c("four o'clock says"); answer(t, 'L', 2, '4,', t + .1, size=190); nap('L', c('or eight'), '8,', 2, 190, x=330); nap('L', c('or twelve'), 'or 12', 2, 190, x=520)
    t = c('it means that'); answer(t, 'R', 2, 'my relief is late', c('my relief'), size=160, mem=memo('RP', '4:15.0', y=(.5, .5)))
    t = c("they're both right"); says(t - .1, 'B'); score(t + .12, 3, 'L', True); score(t + .50, 3, 'R', True); y = line_view(3); table(t, [(t - .1, .012, y[1], .145), (t + 3, .014, y[1], .118)])
    t = c('the bell rang every'); film(t, 'BL', '9:14.6', win=('9:14.2', '9:26.0'), z=(1.05, 1.16), x=(.5, .55), y=(.10, .08)); fx(c('one bell then', w=1, end=True), 'bells', .13, n=1); fx(c('then two all', w=1, end=True), 'bells', .13, n=2)
    film(c('then your four hours'), 'RD', '9:00.0', win=('8:58.1', '9:14.0'), z=(1.0, 1.08), y=(.45, .45), lift=62); film(c('so eight bells'), 'IN', '3:03.0', win=('2:57.0', '3:12.0'), z=(1.0, 1.08), y=(.30, .30), lift=68)
    t = c("it tells you that you're done"); film(t, 'BR', '9:22.0', win=('9:20.5', '9:32.5'), y=(.30, .30), lift=68)
    t = c("and if you're already"); film(t, 'DD', '5:56.0', win=('5:45.0', '6:00.74'), z=(1.05, 1.14), y=(.40, .40), tag=('U.S. SUBMARINE', '11 APRIL 1962')); film(c('now we know that'), 'DD', '6:45.0', win=('6:42.8', '6:48.7'), y=(.25, .25))

    # ===================================================== PART 3: the speaker =====================================================
    PART = 3; sip(OFF[3] - .5, 'L', .46); sip(OFF[3] - .5, 'R', .46)
    t = c('question four') - .45; Q.append(t); CHAP.append((t, '4. Sweepers')); e = c('sweepers sweepers', w=1, end=True); says(t - .05, 'B', .3); ask(c('sweepers sweepers') - .3, 4, 'Sweepers, …', 175); y = line_view(4); table(t, [(t - .1, 0, y[1] + .012, .19), (t + .8, *y), (t + 9, 0, y[1], .108)])
    film(e + .15, 'RP', '8:10.4', win=('8:09.8', '8:33.0'), z=(1.0, 1.04), y=(.20, .20)); slip(e + .20, ['“Sweepers, sweepers …”'], x=1236, y=850, size=112, rot=-2, cps=40); fx(e + .3, 'clock', .13, dur=round(c('the man on the left') - e - .4, 2))
    t = c('the man on the left'); says(t - .1, 'L'); front(t, 'lowleft', [(t, 1.10, .5, .45), (t + 4, 1.0, .5, .5)])
    t = c('man your brooms'); answer(t, 'L', 3, 'Man your brooms!', t + .05, size=148)
    t = c('fore and aft'); film(t, 'RP', '7:34.0', win=('7:31.0', '7:43.6'), z=(1.0, 1.05), y=(.40, .40)); film(c('sweep down all lower') + .9, 'BR', '9:34.4', win=('9:33.0', '10:02.0'), z=(1.0, 1.06), y=(.30, .30), lift=68)
    t = c("the man on the right doesn't"); says(t - .1, 'R'); nap('R', t + .5, '(says nothing)', 3, 160); cut = c('he just lifts'); fx(t, 'broom', .13, dur=round(c('now watch these') - t, 2)); dive(t, 'R', [(t - .1, *RV)], cut - 1.1, cut)
    film(cut, 'RP', '7:49.0', win=('7:44.6', '8:09.0'), z=(1.0, 1.10), y=(.30, .30), lead=0)

    t = c('now watch these'); film(t, 'IN', '6:38.0', win=('6:15.4', '6:57.4'), z=(1.0, 1.06), y=(.55, .55)); film(c('that speaker on'), 'IN', '7:00.0', win=('6:58.2', '7:21.0'), z=(1.0, 1.10), y=(.45, .45)); slip(c('one m c') - .05, ['1MC'], x=1560, y=800, size=170, rot=-3)
    t = c('it starts to talk'); film(t, 'IN', '6:49.6', win=('6:15.4', '6:57.4'), z=(1.06, 1.12), x=(.6, .6), y=(.62, .62)); fx(t - .25, 'squawk', .10)
    film(c('that voice told'), 'IN', '5:04.0', win=('4:59.0', '5:36.0'), y=(.35, .35)); film(c('when to work'), 'BR', '6:26.0', win=('6:13.6', '7:31.0'), z=(1.15, 1.18), x=(.55, .55), y=(.30, .30), lift=68); film(c('and when to sweep'), 'RP', '8:02.0', win=('7:44.6', '8:09.0'), z=(1.05, 1.05), y=(.60, .60))
    film(c('the words were a'), 'IN', '7:39.0', win=('7:36.0', '7:46.0'), z=(1.0, 1.05), y=(.25, .25)); film(c('but you can still'), 'IN', '7:52.0', win=('7:50.0', '8:00.0'), z=(1.0, 1.06), y=(.25, .25))

    # ---------- question 5 ----------
    t = c('question five'); Q.append(t); CHAP.append((t, '5. The mail buoy')); question(5, t, 'Mail buoy?', c('mail buoy watch'), c('mail buoy watch', end=True), [(4, 'L', True), (4, 'R', True)], back=c("there's no such"))
    t = c("there's no such thing"); answer(t, 'L', 4, 'a joke', t + .5, size=185); film(c("that's a joke on"), 'IN', '3:20.0', win=('3:13.0', '3:52.0'), z=(1.0, 1.08), y=(.25, .25)); t = c('two hours says'); answer(t, 'R', 4, '2 hours.', t + .1, size=165, mem=memo('DD', '0:57.0', z=(1.2, 1.2), y=(.5, .5))); nap('R', c('in january'), 'January.', 4, 165, x=790)
    t = c("so who's lying"); says(t - .1, 'B'); front(t, 'open', [(t, 1.0, .5, .5), (t + 5, 1.14, .5, .5)]); on(c('maybe neither') - .1, .6, left=.7, right=.7)
    t = c('there is no mail buoy'); film(t, 'DD', '8:30.4', win=('8:28.4', '8:41.0'), z=(1.35, 1.5), x=(.55, .5), y=(.55, .5), tag=('IN THE ATLANTIC', '11 APRIL 1962')); fx(t, 'sea', .13, dur=round(c('the old hands') - t + .4, 2))
    film(c('the old hands'), 'MC', '2:57.0', win=('2:52.0', '3:09.0'), z=(1.0, 1.06), y=(.40, .40)); film(c('and sent him all'), 'RP', '4:01.0', win=('3:55.0', '4:13.0'), z=(1.0, 1.05), y=(.30, .30))
    t = c('the navy even has'); buoy(t, c('the caption calls'), c('so both of them')) if PHOTO else film(t, 'BR', '7:33.6', win=('7:32.0', '7:42.0'), z=(1.0, 1.08), y=(.30, .30))
    t = c('so both of them'); film(t, 'RP', '4:24.0', win=('4:14.0', '4:33.0'), z=(1.0, 1.06), y=(.35, .35)); t = c('and one of them says'); says(t - .1, 'R'); front(t, 'lowright', [(t, 1.0, .5, .5), (t + 7, 1.18, .5, .42)])

    # ===================================================== PART 4: the doctor =====================================================
    PART = 4; sip(OFF[4] - .5, 'L', .46); sip(OFF[4] - .5, 'R', .20)
    t = c("that's five") - .45; CHAP.append((t, 'The doctor who fooled a ship')); says(t - .05, 'B', .3); score(t + .3, 5, 'L', True); score(t + .65, 5, 'R', True); a, b = c('would it be left', w=3), c('or right', w=1); e = c('or right', end=True)
    table(t, [(t - .1, 0, row_y(4), .17), (t + 1.3, 0, row_y(3), .20), (c('if you had to') + 1.6, 0, .02, .84), (t + 12, 0, .015, .80)]); on(a - .08, .22, left=1.2, right=.08, mid=.05); on(b - .08, .22, left=.08, right=1.2); on(e + .25, .5, left=.16, right=.16, mid=1.15); fx(a - .06, 'lamp', .14); fx(b - .06, 'lamp', .14)
    film(c("don't be too sure"), 'PK', '1:16.7', win=('1:16.5', '1:22.3'), z=(1.0, 1.06), y=(.55, .55)); film(c('in nineteen fifty one'), 'PK', '0:50.0', win=('0:20.5', '1:13.0'), z=(1.0, 1.10), y=(.50, .50))
    t = c('with a new doctor'); film(t, 'PK', '7:14.0', win=('7:12.0', '7:31.0'), z=(1.0, 1.06), y=(.45, .45)); slip(c('joseph cyr') - .05, ['Dr. Joseph Cyr'], x=1330, y=870, size=130, rot=-2)
    film(c('when wounded men'), 'PK', '4:11.0', win=('4:08.5', '4:32.0'), z=(1.05, 1.12), y=(.55, .55)); film(c('he operated'), 'SG', '8:49.6', win=('8:48.0', '9:03.0'), z=(1.0, 1.06), y=(.40, .40)); film(c('and none of them'), 'SG', '9:30.0', win=('9:28.8', '9:36.4'), z=(1.0, 1.06), y=(.45, .45))
    t = c('the newspapers back'); says(t - .1, 'Y'); on(t - .1, .3, amb=.95, mid=1.0); sheet('news', t + .05, 'news', (.200, .125), 0, .004, -1.6, stage=True, d=.5, gain=.2); a = c('mother of doctor'); nx, ny = .0005, -.0385
    table(t, [(t - .1, 0, 0, .275), (t + 1.6, 0, .0, .245), (a - .4, 0, .0, .24), (a + 1.0, .0, ny + .006, .135), (t + 30, .0, ny + .004, .118)], stage=True); circle('news', c('doctor joseph cyr', w=1), 1200, 1188, 575, 78, .8, L.RED, 13, 5)
    t = c("her son wasn't"); film(t, 'PK', '2:12.0', win=('2:07.0', '2:19.0'), z=(1.10, 1.16), x=(.4, .5), y=(.35, .35)); 
    t = c('he was at home'); table(t, [(t - .1, .0, ny + .004, .135), (t + 12, .0, ny + .002, .118)], stage=True); write('news', c('at home in canada'), 'at home in Canada!', 1240, 1392, 128, L.RED, bold=4, mid=True)
    t = c('the man on the ship'); film(t, 'SG', '9:12.6', win=('9:10.4', '9:28.0'), z=(1.0, 1.05), y=(.40, .40))
    t = c('named ferdinand demara') - .1; table(t, [(t - .1, .0, ny + .002, .150), (t + 9, .0, ny + .002, .122)], stage=True); draw('news', t + .15, [(660, 1190), (1000, 1176), (1400, 1192), (1745, 1180)], .28, L.RED, 17); write('news', c('ferdinand demara'), 'Ferdinand Demara', 1200, 1068, 175, L.BLUE, bold=5, mid=True)
    film(c('when the message'), 'PK', '1:37.0', win=('1:30.4', '1:43.8'), z=(1.0, 1.06), x=(.3, .3), y=(.45, .45)); t = c('ten years later'); sheet('ticket', c('tony curtis') - .12, 'ticket', (.096, .0486), .020, .016, 7.0, stage=True, d=.4, z=3)
    table(t, [(t - .1, 0, .0, .215), (c('tony curtis') + .9, .012, .008, .150), (t + 9, .014, .010, .135)], stage=True); ST['props']['ticket']['out'] = round(c("so it wasn't") - .06, 3)
    film(c("so it wasn't"), 'PK', '4:36.0', win=('4:33.0', '4:59.0'), z=(1.0, 1.06), y=(.55, .55)); t = c('it was a name'); table(t, [(t - .1, .0, ny + .004, .150), (t + .8, .0, ny + .004, .128), (t + 12, .0, ny + .004, .112)], stage=True); draw('news', c('it was a name', w=3), [(700, 1132), (1190, 1118), (1690, 1130)], .35, L.BLUE, 16)

    # ---------- question 6 ----------
    t = c('question six'); Q.append(t); CHAP.append((t, '6. General quarters')); says(t - .05, 'B', .3); ask(c('general quarters') - .3, 6, 'General quarters!', 112); y = line_view(6); table(t, [(t - .1, 0, y[1] + .012, .19), (t + .8, *y), (t + 9, 0, y[1], .108)])
    a = c('the alarm goes off'); b = c('up and forward'); fx(a - .25, 'alarm', .15, dur=round(b - a + .05, 2)); film(a - .25, 'HT', '0:28.0', win=('0:23.6', '0:34.6'), z=(1.0, 1.05), y=(.45, .45)); film(c('which way do'), 'HT', '0:36.9', win=('0:35.6', '0:46.4'), z=(1.0, 1.08), y=(.45, .45)); slip(c('which way do', w=2), ['up? or down?'], x=1340, y=850, size=140, rot=-2.5)
    t = c('up and forward'); sheet('plan', t - .30, 'sheet', (.200, .112), 0, 0, 1.0, stage=True, d=.32); on(t - .1, .3, amb=.95, mid=1.0, left=.0, right=.0); hull = [(1980, 672), (1900, 560), (1700, 470), (1350, 420), (800, 420), (430, 452), (400, 672), (430, 892), (800, 924), (1350, 924), (1700, 874), (1900, 784), (1980, 672)]
    table(t, [(t - .1, 0, 0, .245), (t + 1.2, 0, 0, .215), (t + 12, 0, 0, .205)], stage=True); draw('plan', t - .12, hull, .55, L.BLUE, 15); draw('plan', t + .40, [(1120, 560), (1300, 560), (1300, 784), (1120, 784), (1120, 560)], .22, L.BLUE, 11, gain=0); write('plan', t + .1, 'bow', 2060, 672, 120, gain=0)
    a = c('on the starboard'); draw('plan', t + .55, [(520, 1016), (1100, 1016), (1640, 1016)], .7, L.RED, 22); draw('plan', t + 1.22, [(1560, 956), (1650, 1016), (1560, 1076)], .18, L.RED, 22, gain=0); write('plan', a, 'starboard: up and forward', 540, 1138, 124, L.RED, bold=3)
    a = c('down and aft'); draw('plan', a, [(1640, 328), (1100, 328), (520, 328)], .7, L.BLUE, 22); draw('plan', a + .66, [(600, 268), (510, 328), (600, 388)], .18, L.BLUE, 22, gain=0); write('plan', c('on the port side'), 'port: down and aft', 600, 208, 124, L.BLUE, bold=3); nap('L', a, 'up = starboard', 5, gain=0)
    t = c('down says the man'); answer(t, 'R', 5, 'down', t + .08, size=200, mem=memo('HT', '3:38.1', y=(.5, .5))); t = c('the man on the left has it'); says(t - .1, 'L'); y = line_view(6); score(c('right again') - .05, 6, 'L', True); table(t, [(t - .1, .010, y[1], .155), (t + 5, .014, y[1], .122)])
    film(c('that was the rule'), 'HT', '0:52.4', win=('0:47.0', '0:58.6'), z=(1.0, 1.10), y=(.40, .40), lift=66); film(c("didn't run into"), 'BR', '9:39.4', win=('9:33.0', '10:02.0'), z=(1.0, 1.06), y=(.40, .40), lift=68)
    t = c('but if the man'); says(t - .1, 'R'); score(c("he's right too", w=2) - .05, 6, 'R', True); table(t, [(t - .1, .014, y[1], .150), (t + 6, .018, y[1], .115)])
    film(c('a lot of men ran'), 'DD', '1:02.0', win=('0:52.0', '1:18.0'), z=(1.25, 1.35), x=(.2, .35), y=(.75, .75), tag=('USS MILLER', '11 APRIL 1962')); film(c('the boilermen ran'), 'BT', '0:28.4', win=('0:12.6', '0:33.6'), z=(1.3, 1.4), x=(.6, .6), y=(.4, .45), lift=66)
    t = c('this is a destroyer'); hook = c('he climbs into', w=1); cut = round(t + .35, 3); at = m('3:51.4') - (hook - cut)          # he climbs in on "climbs", the lid shuts on "shut"
    says(t - 1.2, 'R'); s0 = c('the boilermen ran', w=2, end=True) + .10; dive(s0, 'R', [(s0 - .1, C.RX - .01, C.CY, .20)], s0 + .05, cut)
    sh = film(cut, 'HT', at, win=('3:37.8', '4:00.25'), z=(1.0, 1.16), x=(.5, .42), y=(.45, .60), lead=0); sh['sync'] = True; fx(cut - .6, 'sea', .13, dur=round(c("a man who's been") - cut + .8, 2)); fx(c('over his own head', end=True) + .05, 'hatch', .24)
    t = c("a man who's been"); film(t, 'HT', '3:24.0', win=('3:22.9', '3:28.6'), z=(1.15, 1.35), x=(.5, .5), y=(.5, .55)); t = c('his feet still'); says(t - .1, 'R'); front(t, 'lowright', [(t, 1.18, .5, .42), (t + 5, 1.05, .5, .48)])

    # ===================================================== PART 5: the number =====================================================
    PART = 5; sip(OFF[5] - .5, 'L', .20); sip(OFF[5] - .5, 'R', .20)
    t = c('question seven') - .45; Q.append(t); CHAP.append((t, '7. Thirteen buttons')); says(t - .05, 'B', .3); ask(c('question seven') + .2, 7, 'Buttons?', 175); y = line_view(7); table(t, [(t - .1, 0, y[1] + .012, .19), (t + .8, *y), (t + 9, 0, y[1], .108)]); film(c('your dress blue'), 'BR', '2:42.6', win=('2:34.0', '3:00.0'), z=(1.10, 1.20), x=(.5, .5), y=(.45, .55), lift=68)
    t = c('how many buttons'); e = c('and why', end=True); b = c('thirteen says'); gap = round((b - e + .6) / 13.6, 3); ST['buttons'] = (round(e - .5, 3), gap); on(t - .1, .2, left=.0, right=.0, mid=1.1, amb=.95); table(t, [(t - .1, 0, 0, .245), (b + 1, 0, 0, .270)], stage=True); [fx(e - .5 + k * gap, 'button', .15) for k in range(13)]
    t = c('thirteen says the man on the left'); answer(t, 'L', 6, '13.', t + .05, size=190); nap('L', c('and it has nothing') - .2, 'No reason.', 6, 175, x=480); film(c('to do with the thirteen'), 'DD', '2:00.4', win=None, z=(1.35, 1.5), x=(.35, .35), y=(.30, .30)); t = c('thirteen says the man on the right'); answer(t, 'R', 6, '13:', t + .05, size=190, mem=memo('BR', '3:20.0', y=(.3, .3))); nap('R', c('for every colony'), 'colonies', 6, 180, x=480)
    t = c("that's a point"); says(t - .1, 'B', .2); y = line_view(7); score(c('the man on the left', 2) - .05, 7, 'L', True); score(c('the man on the left', 2) + .55, 7, 'R', False); table(t, [(t - .1, .012, y[1], .150), (t + 5, .018, y[1], .115)])
    film(c("the navy's own"), 'BR', '2:46.5', win=('2:34.0', '3:00.0'), z=(1.05, 1.12), x=(.6, .6), y=(.30, .30), lift=68); film(c("but don't feel bad"), 'SK', '6:41.0', win=('6:36.4', '6:49.0'), z=(1.0, 1.06), y=(.35, .35)); film(c('sailors have been'), 'BR', '3:47.0', win=('3:38.2', '3:58.6'), z=(1.0, 1.06), y=(.25, .25), lift=70)

    # ---------- question 8 ----------
    t = c('question eight'); Q.append(t); CHAP.append((t, '8. The number')); e = c('your service number', end=True); question(8, t, 'Service number?', c('service number'), e, size=117, back=c('the man on the left', 3))
    t = c('the man on the left', 3); says(t - .1, 'L'); front(t, 'lowleft', [(t, 1.0, .5, .5), (t + 4, 1.12, .5, .45)])
    t = c('nine digits without'); says(t - .1, 'L'); xs = [160 + 118 * i + (70 if i > 2 else 0) + (70 if i > 4 else 0) for i in range(9)]; y7 = nap_y(7); x, y = nap_at('L', 7); [mark('napL', t + .08 + .135 * k, 'dot', .05, x=x_, y=y7, r=30, col=L.BLUE) for k, x_ in enumerate(xs)]; [fx(t + .08 + .135 * k, 'dot', .11) for k in range(9)]
    table(t, [(t - .1, x, y + .002, .175), (t + 5, x, y + .002, .150)])
    t = c('the man on the right gets'); says(t - .1, 'R'); a = c('three of them'); x, y = nap_at('R', 7); [mark('napR', a + .28 * k, 'dot', .05, x=xs[k], y=y7, r=30, col=L.BLUE) for k in range(3)]; [fx(a + .28 * k, 'dot', .11) for k in range(3)]
    d = c('he looks into'); table(t, [(t - .1, RIGHTV[0], RIGHTV[1], .29), (a - .1, x, y, .19), (d - .5, x - .012, y, .165)])
    says(d - .1, 'R'); b = c('some of you can'); table(d, [(d - .1, C.RX - .030, C.CY + .004, .240), (d + 1.8, C.RX, C.CY, .150), (b + 1, C.RX, C.CY, .128)], pool=dict(k=0, q=memo('CH', '0:52.0', y=(.40, .40), lift=66), t=round(d + .9, 3), d=.8, top=.46, out=round(c('i used to know') + .5, 3), od=1.5)); on(c('i used to know') + .2, 2.0, right=.50, amb=.45)
    film(b, 'VN', '4:06.0', win=('4:05.0', '4:11.0'), z=(1.0, 1.06), y=(.45, .45), lift=66); film(c('so say it now'), 'VN', '4:12.6', win=('4:12.5', '4:18.1'), z=(1.0, 1.08), y=(.40, .40), lift=66)
    t = c("that's eight questions"); says(t - .1, 'B', .3); score(t + .25, 8, 'L', True); score(t + .65, 8, 'R', False); a, b = c('the man on the left has a'), c('the man on the right got'); mid = (row_y(1) + row_y(8)) / 2
    table(t, [(t - .1, .0, row_y(8), .16), (t + 1.3, .0, mid, .285), (a + 1.2, .014, mid + .015, .235), (b + .8, .022, row_y(7) - .003, .135), (t + 30, .022, row_y(7) - .003, .115)]); circle('check', a + .5, 1337, 640 + 245 * 4, 128, 1010, .9, L.BLUE, 13, 6); circle('check', c('got the buttons', w=2), 1597, 640 + 245 * 6.5, 120, 108, .45, L.RED, 15, 7); circle('check', c("can't remember his"), 1597, 640 + 245 * 7.5, 120, 108, .45, L.RED, 15, 8)
    t = c("so it's over"); says(t - .1, 'B'); front(t, 'open', [(t, 1.22, .5, .55), (t + 4, 1.10, .5, .5)])
    t = c('not yet'); says(t - .1, '0', .2); fx(t - .1, 'lamp', .2); a = c('there were three'); table(t, [(t - .1, 0, -.01, .60), (t + 8, 0, -.012, .52)]); film(a, 'IN', '4:01.0', win=('3:53.0', '4:17.6'), z=(1.0, 1.10), y=(.30, .30), lift=66); a = c('and all three of'); on(a - .3, .1, left=.8, right=.8, mid=.3, amb=.7); table(a, [(a - .1, 0, -.012, .50), (a + 9, 0, -.012, .44)]); b = c('the same man'); on(b - .3, .7, left=.42, right=.42, mid=.06, amb=.5); on(b + .7, .5, left=.05, right=.05, mid=.05, amb=.3)

    # ===================================================== PART 6: the rack above =====================================================
    PART = 6
    t = c('question nine') - .45; Q.append(t); CHAP.append((t, '9. The rack above yours')); e = c('the rack above yours', end=True); says(t - .05, 'B', .4); ask(c('who had the rack'), 9, '', 150) if False else None; ask(c('who had the rack'), 9, 'The rack above', 102)
    y = line_view(9); back = c('you slept under'); fx(e + .2, 'clock', .14, dur=round(back - e - .3, 2)); table(t, [(t - .1, 0, y[1] + .012, .19), (t + .9, *y), (t + 9, 0, y[1], .110)]); film(e + .25, 'BR', '2:33.5', win=('2:32.9', '2:39.0'), z=(1.0, 1.12), y=(.35, .30), lift=66)
    film(back, 'VN', '4:23.4', win=('4:22.4', '4:30.2'), z=(1.0, 1.05), y=(.40, .40)); film(c('you knew when he'), 'VN', '4:32.0', win=('4:30.6', '4:41.5'), z=(1.0, 1.05), y=(.45, .45), lift=66)
    t = c('the man on the left takes'); says(t - .1, 'L'); front(t, 'lowleft', [(t, 1.12, .5, .45), (t + 5, 1.0, .5, .5)])
    film(c('there were more than'), 'F2', '0:48.9', win=('0:43.6', '0:53.0'), z=(1.0, 1.06), y=(.55, .55)); film(c("you can't remember"), 'BR', '9:43.4', win=('9:33.0', '10:02.0'), z=(1.0, 1.08), y=(.40, .40), lift=68)
    t = c("the man on the right doesn't"); says(t - .1, 'R'); front(t, 'lowright', [(t, 1.0, .5, .5), (t + 5, 1.14, .5, .44)])
    t = c('tommy he says'); answer(t, 'R', 8, 'Tommy.', t + .03, size=182, bold=4, mem=memo('BR', '3:03.2', y=(.35, .35), lift=86)); nap('R', c('from ohio', w=1), 'Ohio.', 8, 172, x=790); nap('R', c('five dollars') - .05, '$5', 8, 180, x=1200, bold=3, gain=0); film(c('he still owes'), 'VN', '2:34.0', win=('2:33.2', '2:37.4'), z=(1.25, 1.35), x=(.5, .5), y=(.45, .45))
    t = c('so who pays'); e = c('for the coffee', end=True); says(t - .1, 'B', .3); v = c('the man on the left', 2); table(t, [(t - .1, 0, .01, .80), (e + 1.6, 0, .012, .70), (v + .1, -.03, .012, .70), (v + 1.0, -.10, .012, .52), (v + 6, -.11, .012, .48)])
    move('check', v + .05, .70, -.158, .034, 9.0, gain=.20); on(v, .35, left=1.25, right=.06, mid=.05); fx(v + .72, 'register', .22); [on(e + .2 + .55 * k, .4, left=(1.0, .3)[k % 2], right=(.3, 1.0)[k % 2]) for k in range(int((v - e - .4) / .55))]
    ST['props']['napLs'] = dict(ST['props']['napL'], name='napLs', stage=True, track=[(round(v + 1.2, 3), 0, 0, 0, 3.0)], z=1); SV = lambda row, dx=0.0: (lambda x, y: (x - NL[0], y - NL[1]))(*nap_at('L', row, dx)); ON = dict(left=0, right=0, mid=1.15, amb=1.0)
    t = c('c v n sixty five the enterprise'); on(t - .1, .2, **ON); x, y = SV(0, .012); table(t, [(t - .1, 0, .0, .19), (t + .8, x, y, .150), (t + 9, x, y, .135)], stage=True); circle('napL', t + .15, 1132, 196, 292, 72, .5, L.RED, 14, 2); write('napL', c('in nineteen seventy five', w=1), '1975', 1010, 82, 128, L.RED, bold=4)
    t = c('in the sixties she was'); film(t, 'JT', '5:10.4', win=('5:09.5', '5:14.8'), z=(1.0, 1.06), y=(.30, .30)); slip(c('c v a n') - .05, ['CVAN-65'], x=1430, y=840, size=140, rot=-3); fx(t, 'jet', .12)
    t = c('operations specialist that name'); on(t - .1, .2, **ON); x, y = SV(1); table(t, [(t - .1, x, y - .006, .175), (t + 9, x, y - .008, .150)], stage=True); circle('napL', t + .15, 732, nap_y(1), 634, 74, .6, L.RED, 14, 3); write('napL', c('early seventies') - .1, 'early 1970s', 944, nap_y(2) + 8, 106, L.RED, bold=4)
    t = c('in the sixties he was'); film(t, 'RD', '7:36.0', win=('7:24.0', '8:23.0'), z=(1.0, 1.06), y=(.40, .40), lift=62); slip(c('a radarman', w=1) - .05, ['radarman'], x=1410, y=840, size=138, rot=2.5)
    t = c('and nine digits'); on(t - .1, .2, **ON); x, y = SV(7); a = c('until nineteen seventy two', w=1); table(t, [(t - .1, x, y + .004, .175), (t + 2, x, y + .006, .160), (t + 12, x, y + .006, .145)], stage=True); circle('napL', t + .15, 690, y7, 598, 74, .6, L.RED, 14, 4); write('napL', c('social security number'), 'Social Security', 330, 1270, 0, gain=0) if False else None; write('napL', a, '1972', 1310, y7 + 4, 106, L.RED, bold=4)
    t = c('one slip is nothing'); film(t, 'F2', '1:49.0', win=('1:47.0', '1:53.4'), z=(1.0, 1.06), y=(.50, .50)); film(c('plenty of real'), 'BR', '9:03.0', win=('9:01.0', '9:14.0'), y=(.30, .30), lift=68)
    t = c("but this man didn't"); on(t - .1, .2, **ON); a = c('and he knew three'); table(t, [(t - .1, 0, .0, .205), (a - .1, 0, 0, .195), (t + 12, 0, 0, .180)], stage=True); on(c("hadn't happened yet", end=True) + .1, .6, mid=.25, amb=.55)
    t = c('and the real one'); says(t - .1, 'R'); front(t, 'lowright', [(t, 1.0, .5, .5), (t + 4, 1.10, .5, .45)]); film(c("he didn't name his"), 'DD', '1:29.0', win=('1:18.0', '1:41.0'), z=(1.15, 1.05), x=(.5, .5), y=(.40, .40), tag=A_DD)
    t = c('he got the buttons'); says(t - .1, 'R'); b, d = c('but he never lost'), c('never lost tommy', w=2); table(t, [(t - .1, .140, -.040, .215), (b - .1, .138, -.048, .200), (b + .9, .196, -.040, .300), (t + 14, .198, -.040, .275)], pool=dict(k=0, q=memo('BR', '3:06.3', y=(.35, .35), lift=86), t=round(b - .1, 3), d=.9))
    draw('napR', d + .1, [(130, nap_y(8) + 80), (400, nap_y(8) + 72), (640, nap_y(8) + 78)], .35, L.BLUE, 20)

    # ---------- the Wall ----------
    t = c('so be careful with'); CHAP.append((t, 'What happened at the Wall')); film(t, 'WL', '0:06.75', win=('0:06.66', '0:11.55'), z=(1.0, 1.05), y=(.40, .40)); fx(t - .4, 'wind', .13, dur=round(c('four times he said') - t + .5, 2))
    film(c('at the wall'), 'WL', '0:11.75', win=('0:11.62', '0:21.6'), z=(1.0, 1.10), y=(.40, .40)); film(c('four times he said'), 'RG', '1:41.0', win=('1:36.0', '1:52.0'), z=(1.0, 1.06), y=(.40, .40))
    film(c('and the other man'), 'WL', '0:16.8', win=('0:11.62', '0:21.6'), z=(1.30, 1.40), x=(.85, .70), y=(.45, .45)); fx(c('and the other man') - .2, 'wind', .11, dur=round(c('fifty miles offshore') - c('and the other man') + .4, 2))
    t = c('fifty miles offshore'); film(t, 'FR', '7:26.0', win=('7:12.0', '7:31.0'), z=(1.0, 1.06), y=(.55, .55), tag=('CARRIERS AT SEA', 'APRIL 1962')); fx(t, 'sea', .10, dur=round(c("he'd been on the") - t + .2, 2)); t = c("he'd been on the"); film(t, 'CM', '5:56.0', win=('5:50.0', '6:14.0'), z=(1.0, 1.06), y=(.50, .50), tag=('RIVER PATROL BOAT, VIETNAM', '1967')); fx(t, 'boat', .14, dur=round(c("he'd been in da") - t + .2, 2))
    film(c("he'd been in da nang"), 'S2', '2:33.0', win=('2:27.0', '2:46.0'), y=(.40, .40), tag=('DA NANG, VIETNAM', '3 AUGUST 1966')); film(c('he could have said'), 'MC', '10:16.0', win=('10:05.0', '10:33.0'), z=(1.0, 1.06), y=(.40, .40))
    t = c('but he bit his'); a = c('yep he said'); fx(t - .3, 'wind', .12, dur=round(c('but if you want') - t + .6, 2)); film(t, 'WL', '0:26.0', win=('0:25.2', '1:02.0'), z=(1.12, 1.18), x=(.3, .3), y=(.75, .75)); film(a, 'WL', '0:21.8', win=('0:21.72', '0:25.05'), z=(1.0, 1.06), y=(.50, .50)); film(c('nobody who served'), 'WL', '0:33.0', win=('0:25.2', '1:02.0'), z=(1.0, 1.06), y=(.55, .55))
    film(c('but if you want'), 'VN', '4:36.0', win=('4:30.6', '4:41.5'), z=(1.10, 1.0), y=(.45, .45), lift=66, reuse=True); t = c('and how many did'); on(t - .1, .4, left=.35, right=.35, mid=1.2, amb=.8); ST['props']['check']['track'].append((round(t - .3, 3), 0, 0, C.CKY, 1.2)); table(t, [(t - .1, 0, -.02, .52), (t + 2.5, 0, -.040, .43), (t + 14, 0, -.044, .41)])
    a = c('how many did you get'); sheet('nine', a - .2, 'slip2', (.112, .056), .146, -.112, -5.0, z=1); write('nine', c('out of nine', w=2) - .2, '___ of 9', 150, 290, 225, bold=5)
    film(c('if it was your dad'), 'CH', '3:26.0', win=('3:19.0', '3:44.0'), z=(1.10, 1.02), y=(.55, .55), own=True, lift=88); t = c('and tommy if'); on(t - .1, .4, left=.5, right=1.1, mid=.9, amb=.8); front(t, 'end', [(t, 1.18, .66, .55), (t + 6, 1.0, .5, .5)])
    ST['props']['nine']['out'] = round(t, 3); ST['props']['you']['out'] = round(t, 3); [ST['props'][k].update(out=round(t, 3)) for k in ('check', 'napL', 'napR')]
    film(c('if you knew these'), 'IN', '5:42.0', win=('5:36.6', '6:14.0'), z=(1.0, 1.08), y=(.40, .40)); t = c('about you subscribe', w=2) - .15; on(t - .1, .4, left=.45, right=.75, mid=1.2, amb=.9); sheet('five', t - 1, 'five', (.112, .048), .232, -.118, 14.0, d=0, z=1); sip(t - .1, 'L', 0); sip(t - .1, 'R', 0)
    te = c('and the seven worst'); EV = (.124, -.100, .497); table(t, [(t - .1, 0, -.105, .33), (te - .6, .0, -.110, .31), (te + .9, *EV), (te + 60, *EV)]); fx(last(6) + 1.2, 'cup', .10); end = round(max(te + 17.0, last(6) + 6.5), 2); fx(end - 2.6, 'doorbell', .16)
    over('end_card', te + .9, end); r = finish_up(end, te); r['chapters'] = CHAP; r['questions'] = Q; return r
