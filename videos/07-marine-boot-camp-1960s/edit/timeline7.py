# Video 7 edit decision list: real U.S. Marine Corps film (National Archives), cut on the words. Every shot starts on
# the word it illustrates (word times from data/align_0N.json). No title card and no chapter cards (channel formula):
# the six voice parts run back to back with a short breath of film between them.
# Also builds the sound-effect cue list, subtitles (subtitles.en.srt) and chapters (chapters.txt).
# Reels: A = 127-R-3261 (Yemassee and Parris Island, undated), P1/P2 = 127-R-3644/3645 (Parris Island, 12 May 1965),
#        B = 330-DIMOC-23489DN "The Beginning" (U.S. Marine Corps, MCRD San Diego, 1969), GW = video 6's reel 83411.
import os, re, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'data'))
from spoken import words as toks

def mp3_len(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)
DUR = {s: mp3_len(os.path.join(VID, 'media', 'audio', f'0{s}.mp3')) for s in range(1, 7)}
AL = {s: json.load(open(os.path.join(HERE, 'data', f'align_0{s}.json'))) for s in range(1, 7)}
GAP = 1.0
CHAPTER_NAMES = {1: 'The train', 2: 'Day one', 3: 'The drill instructor', 4: 'The worst part', 5: 'The rifle', 6: 'Graduation'}
OFF = {1: 0.4}
for s in range(2, 7): OFF[s] = round(OFF[s - 1] + DUR[s - 1] + GAP, 3)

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

REELS = {'A': '127-r-3261', 'P1': '127-r-3644', 'P2': '127-r-3645', 'B': '330-dimoc-23489dn', 'GW': '83411'}
def clip(t0, reel, tin, z=(1.0, 1.07), x=(0.5, 0.5), y=(0.5, 0.5), speed=1.0, type=(), kin=None, sub=None, flash=(), mono=False):
    type = [tuple(tp) + (120, 880, 40, 22)[len(tp) - 2:] for tp in type]
    for lines, tt, *_r in type: clicks(tt, ''.join(lines), _r[3] if len(_r) > 3 else 22)
    if kin: fx(kin[2], 'hit', 0.22)
    if sub: fx(sub[0], 'hit', 0.2); fx(sub[0] + 1.05, 'click', 0.5)
    for tf, dur, peak in flash: fx(tf, 'hit', 0.16)
    return add(t0, 'clip', reel=REELS[reel], tin=tin, z=z, x=x, y=y, speed=speed, type=type, kin=kin, sub=sub,
               flash=list(flash), color=(reel != 'GW' and not mono))

def quote(t0, lines, header, credit, t_credit, reel='A', tin=42.0, speed=0.6):
    """the real words typed over slowed, darkened film"""
    clicks(t0 + 0.3, header, 26, 0.07)
    for txt, tl in lines: clicks(tl, txt, 30)
    return add(t0, 'quote', lines=lines, header=header, credit=credit, t_credit=t_credit, reel=REELS[reel], tin=tin,
               speed=speed, z=(1.0, 1.08), x=(0.5, 0.5), y=(0.5, 0.5), color=True)

def build():
    global PART
    # ===== PART 1: The train =====
    PART = 1
    clip(0.0, 'A', 6.4, z=(1.10, 1.02), type=[(['YEMASSEE, SOUTH CAROLINA'], c('the town is called') + 0.3)])
    clip(c('a train pulls in'), 'A', 35.5, z=(1.0, 1.06))
    clip(c('and a group of young men'), 'B', 76.0, z=(1.04, 1.1))
    clip(c('they are still in their own'), 'B', 109.0, z=(1.06, 1.12))
    clip(c('carrying whatever'), 'A', 291.0, z=(1.02, 1.08))
    clip(c('then the shouting starts'), 'B', 299.5, z=(1.08, 1.16), flash=[(c('then the shouting starts'), 0.12, 0.3)])
    clip(c('from 1915 to 1965'), 'A', 42.0, z=(1.0, 1.05), type=[(['1915 - 1965'], c('from 1915 to 1965') + 0.4)])
    clip(c('on their way to become'), 'A', 86.0, z=(1.0, 1.05))
    tq = c('i remember the chaos')
    quote(c('one of them who arrived'),
          [("I remember the chaos, the screaming, and the", tq),
           ("doe-eyed look on every recruit's face as orders", c("doe eyed look")),
           ("were being yelled out by the young noncommissioned", c('were being yelled')),
           ("officers waiting for us at the station.", c('officers waiting'))],
          'A MARINE WHO ARRIVED AT YEMASSEE, 1964', 'MARK FIGROUL, U.S. MARINE 1964-66 (DVIDS, 2014)', c('officers waiting') + 1.0)
    clip(c('ahead of them was boot camp'), 'A', 70.0, z=(1.0, 1.06))
    clip(c('on an island called'), 'A', 63.0, z=(1.0, 1.05), type=[(['PARRIS ISLAND'], c('parris island', 1) + 0.2)])
    clip(c('so what was it really like'), 'A', 258.5, z=(1.04, 1.14))
    clip(c('what happened to them'), 'B', 157.0, z=(1.06, 1.12))
    clip(c('and in the weeks'), 'B', 395.5, z=(1.04, 1.1))
    clip(c('and how did ordinary'), 'B', 232.5, z=(1.04, 1.1))
    clip(c('the answers are in'), 'B', 52.0, z=(1.0, 1.05), type=[(['U.S. MARINE CORPS FILM'], c('own film') + 0.1)])

    # ===== PART 2: Day one =====
    PART = 2
    clip(c('this was the cold war'), 'B', 585.0, z=(1.0, 1.06))
    clip(c('as the war in vietnam'), 'B', 457.0, z=(1.0, 1.06))
    clip(c('in march 1966'), 'A', 391.0, z=(1.02, 1.08), kin=('10,000+ RECRUITS', 'PARRIS ISLAND, MARCH 1966', c('in march 1966') + 0.2, 760))
    clip(c('two places made marines'), 'A', 141.0, z=(1.0, 1.05), type=[(['PARRIS ISLAND, SOUTH CAROLINA'], c('parris island') + 0.1)])
    clip(c('and san diego'), 'B', 20.0, z=(1.0, 1.06), type=[(['SAN DIEGO, CALIFORNIA'], c('san diego') + 0.1)])
    clip(c("the film you're watching"), 'B', 56.0, z=(1.0, 1.05))
    clip(c('so what happened in those'), 'B', 84.0, z=(1.0, 1.06), type=[(['SAN DIEGO, 1969'], c('so what happened') + 0.3)])
    clip(c('the beginning of boot camp'), 'B', 113.0, z=(1.04, 1.1))
    clip(c('it was made confusing'), 'A', 183.0, z=(1.02, 1.08))
    clip(c('first the hair'), 'B', 140.0, z=(1.06, 1.12))
    clip(c('one pass of the clippers'), 'B', 151.0, z=(1.06, 1.14))
    clip(c('until almost nothing'), 'B', 154.0, z=(1.06, 1.12))
    clip(c('the clothes he arrived'), 'B', 185.0, z=(1.02, 1.1))
    clip(c('in their place came'), 'B', 163.0, z=(1.02, 1.08))
    clip(c('a steel helmet'), 'A', 178.0, z=(1.04, 1.1))
    clip(c('sheets a pillowcase'), 'A', 472.0, z=(1.02, 1.08))
    clip(c("the marine corps' film from"), 'A', 172.0, z=(1.0, 1.06), type=[(['PARRIS ISLAND'], c('from parris island') + 0.4)])
    clip(c('are run into a building'), 'A', 196.0, z=(1.02, 1.1))
    clip(c('then they run back out'), 'A', 213.5, z=(1.0, 1.06))
    clip(c('and then they met the man'), 'A', 555.0, z=(1.06, 1.14), flash=[(c('and then they met the man') , 0.1, 0.25)])

    # ===== PART 3: The drill instructor =====
    PART = 3
    clip(c('he wore a wide'), 'A', 513.0, z=(1.08, 1.14))
    clip(c('marine drill instructors had'), 'B', 212.0, z=(1.04, 1.1), type=[(['CAMPAIGN HAT, BACK SINCE 1956'], c('since 1956') + 0.2)])
    clip(c('from the very first formation'), 'B', 220.0, z=(1.0, 1.06))
    clip(c('how to stand'), 'B', 248.0, z=(1.0, 1.06))
    clip(c('how to march'), 'A', 309.0, z=(1.0, 1.05))
    clip(c('even how to make a bed'), 'A', 497.0, z=(1.02, 1.08))
    clip(c('in one scene'), 'A', 520.0, z=(1.0, 1.06))
    clip(c('then how clothes'), 'A', 567.0, z=(1.02, 1.08))
    clip(c('there was a right way'), 'A', 604.0, z=(1.04, 1.1))
    tsub = c('subscribe')
    clip(c('if you want more true'), 'B', 233.5, z=(1.02, 1.08), sub=(tsub - 0.1, tsub + 4.2))
    clip(c('the days had no free time'), 'A', 316.0, z=(1.0, 1.06))
    clip(c('recruits moved everywhere'), 'A', 337.0, z=(1.04, 1.1))
    clip(c('they drank from outdoor'), 'A', 346.0, z=(1.02, 1.08))
    clip(c('they drilled with rifles'), 'A', 364.0, z=(1.0, 1.06))
    clip(c('in khaki shirts'), 'A', 399.0, z=(1.02, 1.08))
    clip(c('while the drill instructor called'), 'A', 447.5, z=(1.04, 1.1))
    clip(c('and at night'), 'B', 349.0, z=(1.06, 1.12), mono=True)
    clip(c('in a hut with'), 'B', 336.0, z=(1.0, 1.06))
    clip(c('but the hardest part'), 'B', 360.0, z=(1.06, 1.12))

    # ===== PART 4: The worst part =====
    PART = 4
    clip(c('on the twelfth of may'), 'P1', 6.5, z=(1.0, 1.06), type=[(['PARRIS ISLAND, 12 MAY 1965'], c('on the twelfth of may') + 0.8)])
    clip(c('the recruits wear red'), 'P1', 150.0, z=(1.02, 1.08))
    clip(c('they stand in long rows'), 'P1', 40.0, z=(1.0, 1.06))
    clip(c('then the work begins'), 'P1', 378.0, z=(1.02, 1.08))
    clip(c('barbells pressed'), 'P1', 410.0, z=(1.04, 1.1))
    clip(c('squats with the weight'), 'P1', 470.0, z=(1.02, 1.08))
    clip(c('sit ups and leg lifts'), 'P2', 340.0, z=(1.02, 1.08))
    clip(c('then a course laid out'), 'P2', 18.0, z=(1.02, 1.1))
    clip(c('bars to hang from'), 'P2', 420.0, z=(1.0, 1.06))
    clip(c('hurdles to clear'), 'P2', 250.0, z=(1.0, 1.06))
    clip(c('steps to climb'), 'P2', 492.0, z=(1.0, 1.06))
    clip(c('posts to weave'), 'P2', 556.0, z=(1.0, 1.06))
    clip(c("the camera doesn't hide"), 'B', 397.0, z=(1.06, 1.12))
    clip(c('you can see it in their faces'), 'P2', 305.0, z=(1.04, 1.1))
    clip(c("and it didn't stop there"), 'B', 557.0, z=(1.02, 1.08))
    clip(c('recruits fought each other'), 'A', 700.0, z=(1.0, 1.06), type=[(['PARRIS ISLAND'], c('recruits fought') + 0.3)])
    clip(c('long poles padded'), 'A', 712.0, z=(1.02, 1.08))
    clip(c('used to practise'), 'B', 573.0, z=(1.0, 1.06))
    clip(c('in the film an instructor'), 'A', 682.0, z=(1.0, 1.06))
    clip(c('then a recruit charges'), 'A', 749.0, z=(1.0, 1.06))
    clip(c('while the others watch'), 'A', 723.0, z=(1.0, 1.05))
    clip(c('then the war changed'), 'B', 620.0, z=(1.04, 1.1))
    clip(c('in the early 1960s'), 'B', 585.0, z=(1.0, 1.05), kin=('ABOUT 3 MONTHS', 'BOOT CAMP, EARLY 1960s', c('about three months') + 0.1, 760))
    clip(c('once american involvement'), 'B', 993.0, z=(1.0, 1.06), kin=('9 WEEKS', 'DURING THE VIETNAM WAR', c('nine weeks') + 0.1, 760))
    clip(c('the same goal'), 'B', 1021.0, z=(1.0, 1.06))

    # ===== PART 5: The rifle =====
    PART = 5
    clip(c("but boot camp wasn't only"), 'B', 981.0, z=(1.04, 1.1))
    clip(c('every recruit was given'), 'B', 256.0, z=(1.02, 1.08))
    clip(c('in those years it was'), 'B', 776.0, z=(1.06, 1.12), type=[(['M14 RIFLE'], c('m fourteen') + 0.2)])
    clip(c('he learned to carry it'), 'B', 977.0, z=(1.0, 1.06))
    clip(c('to march with it'), 'B', 625.0, z=(1.02, 1.08))
    clip(c('and in the end to shoot'), 'B', 765.0, z=(1.0, 1.06))
    clip(c('out on the rifle range'), 'B', 793.0, z=(1.0, 1.05))
    clip(c('there were other tests'), 'B', 823.0, z=(1.0, 1.06))
    clip(c('the marine corps film shows recruits'), 'B', 853.0, z=(1.0, 1.06))
    clip(c('learning to keep themselves'), 'B', 877.0, z=(1.02, 1.08))
    clip(c('and there was a quieter side'), 'B', 524.0, z=(1.0, 1.06))
    clip(c('rows of recruits at a church'), 'B', 531.0, z=(1.04, 1.1))
    clip(c("at parris island the film's"), 'A', 159.0, z=(1.0, 1.05), speed=0.5)
    clip(c('marines raising the flag'), 'A', 162.0, z=(1.02, 1.1), speed=0.55)
    clip(c('week by week'), 'A', 400.0, z=(1.02, 1.08))
    clip(c('they marched in step'), 'B', 600.0, z=(1.0, 1.06))
    clip(c('the young men who had stepped'), 'A', 262.0, z=(1.06, 1.12))
    clip(c('were becoming something else'), 'B', 1064.0, z=(1.02, 1.08))
    clip(c('all that was left'), 'B', 1101.0, z=(1.0, 1.06))

    # ===== PART 6: Graduation =====
    PART = 6
    clip(c('graduation'), 'B', 1117.0, z=(1.0, 1.05))
    clip(c('the platoons march across'), 'B', 1124.0, z=(1.0, 1.06))
    clip(c('at the edge stand'), 'B', 1132.0, z=(1.0, 1.06))
    clip(c('each one looking'), 'B', 1136.0, z=(1.02, 1.08))
    clip(c("in the marine corps' 1969 film"), 'B', 1139.0, z=(1.04, 1.1))
    clip(c('a small boy'), 'B', 1144.0, z=(1.04, 1.1))
    clip(c('the young man who had stepped'), 'A', 36.5, z=(1.0, 1.05))
    clip(c('was now a united states marine'), 'B', 1104.0, z=(1.02, 1.08))
    clip(c('for many who graduated'), 'B', 1092.0, z=(1.0, 1.06))
    clip(c('the next stop was'), 'B', 733.0, z=(1.0, 1.06))
    clip(c('the station at yemassee'), 'A', 12.0, z=(1.0, 1.05))
    clip(c("today it's a quiet"), 'A', 22.0, z=(1.0, 1.05))
    clip(c('the marine who remembered'), 'A', 43.0, z=(1.0, 1.05))
    tq = c('this train station has')
    quote(c('he said'),
          [("This train station has an impact that unless you", tq),
           ("experienced it yourself you could never fully", c('experienced it yourself')),
           ("understand.", c('understand'))],
          'THE SAME MARINE, AT THE YEMASSEE REUNION, 2014', 'MARK FIGROUL (DVIDS, 2014)', c('understand') + 0.6, tin=13.0)
    clip(c('for fifty years'), 'A', 6.4, z=(1.0, 1.08))
    clip(c('in those same years'), 'GW', 272.0, z=(1.02, 1.1), y=(0.68, 0.7))
    tend = c('you can watch that story')
    add(tend, 'end', reel=REELS['B'], tin=1118.0)
    fx(tend + 0.3, 'slide', 0.14)
    end = max(OFF[6] + DUR[6] + 3.0, tend + 16.0)
    for i, sh in enumerate(SHOTS):
        sh['t1'] = SHOTS[i + 1]['t0'] if i + 1 < len(SHOTS) else end
    return {'shots': SHOTS, 'fx': FX, 'off': OFF, 'dur': DUR, 'end': round(end, 3), 'end_card': tend}

# ---------------- subtitles and chapters ----------------
def sentences(text):
    text = re.sub(r'\s+', ' ', text.strip())
    return [s.strip() for s in re.split(r'(?<=[.!?:])\s+(?=["A-Z0-9])', text) if s.strip()]

def srt_time(x):
    h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
    return f'{h:02d}:{m:02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}'

def wrap(chunk, width=42):
    out, cur = [], ''
    for w in chunk.split():
        if len(cur) + len(w) + 1 > width and cur: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    if cur: out.append(cur)
    return out

def chunks_of(sent, maxc=84):
    if len(sent) <= maxc: return [sent]
    words = sent.split(); out, cur = [], []
    for w in words:
        if len(' '.join(cur + [w])) > maxc and cur: out.append(' '.join(cur)); cur = [w]
        else: cur.append(w)
    if cur: out.append(' '.join(cur))
    return out

def subtitles():
    vo = open(os.path.join(VID, 'voiceover.md')).read(); boxes = re.findall(r'```\n(.*?)```', vo, re.S)
    cues = []
    for s in range(1, 7):
        al = AL[s]['align']; k = 0
        for sent in sentences(boxes[s - 1]):
            for ch in chunks_of(sent):
                n = len(toks(ch))
                if n == 0: continue
                a, b = k, min(k + n - 1, len(al) - 1)
                cues.append([OFF[s] + al[a][1], OFF[s] + al[b][2], '\n'.join(wrap(ch))]); k += n
    for i in range(len(cues) - 1):
        cues[i][1] = min(max(cues[i][1] + 0.25, cues[i][0] + 1.0), cues[i + 1][0] - 0.05)
    with open(os.path.join(VID, 'subtitles.en.srt'), 'w') as f:
        for i, (a, b, txt) in enumerate(cues, 1): f.write(f'{i}\n{srt_time(a)} --> {srt_time(b)}\n{txt}\n\n')
    return len(cues)

def mmss(x): return f'{int(x // 60)}:{int(x % 60):02d}'

if __name__ == '__main__':
    tl = build(); n = subtitles()
    with open(os.path.join(VID, 'chapters.txt'), 'w') as f:
        for s in range(1, 7): f.write(f"{'0:00' if s == 1 else mmss(OFF[s])} {CHAPTER_NAMES[s]}\n")
    sh = tl['shots']; durs = [x['t1'] - x['t0'] for x in sh]
    print('shots', len(sh), 'fx', len(tl['fx']), 'captions', n, 'end', tl['end'], f"({mmss(tl['end'])})", 'end card', mmss(tl['end_card']))
    print('shortest shots', sorted((round(d, 2), i) for i, d in enumerate(durs))[:6])
    print('longest shots', sorted((round(d, 2), i) for i, d in enumerate(durs))[-6:])
    print(open(os.path.join(VID, 'chapters.txt')).read())
