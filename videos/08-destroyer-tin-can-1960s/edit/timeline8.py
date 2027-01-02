# Video 8 edit decision list: real U.S. Navy film (National Archives), cut on the words. Every shot starts on
# the word it illustrates (word times from data/align_0N.json). No title card and no chapter cards (channel formula):
# the six voice parts run back to back with a short breath of film between them.
# Also builds the sound-effect cue list, subtitles (subtitles.en.srt) and chapters (chapters.txt).
# Reels (National Archives naIds): BR = 84573 USS Braine 1965, BD = 83921 USS Biddle 1964, UR = 85718 Replenishment at
#        Sea 1967, OZ = 86023 USS Ozbourn 1967, HC = 80461 DesDiv 122 homecoming 1952, GH = "Greyhounds of the Sea" (NPC),
#        GW = video 6's reel 83411.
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
CHAPTER_NAMES = {1: 'Overboard', 2: 'Why tin can?', 3: 'The rack', 4: 'Rough seas', 5: 'Supplies', 6: 'Coming home'}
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

REELS = {'BR': '84573', 'BD': '83921', 'UR': '85718', 'OZ': '86023', 'HC': '80461', 'GH': 'greyhounds', 'GW': '83411'}
MONO = {'HC', 'GH', 'GW'}
def clip(t0, reel, tin, z=(1.0, 1.07), x=(0.5, 0.5), y=(0.5, 0.5), speed=1.0, type=(), kin=None, sub=None, flash=(), mono=False):
    type = [tuple(tp) + (120, 880, 40, 22)[len(tp) - 2:] for tp in type]
    for lines, tt, *_r in type: clicks(tt, ''.join(lines), _r[3] if len(_r) > 3 else 22)
    if kin: fx(kin[2], 'hit', 0.22)
    if sub: fx(sub[0], 'hit', 0.2); fx(sub[0] + 1.05, 'click', 0.5)
    for tf, dur, peak in flash: fx(tf, 'hit', 0.16)
    return add(t0, 'clip', reel=REELS[reel], tin=tin, z=z, x=x, y=y, speed=speed, type=type, kin=kin, sub=sub,
               flash=list(flash), color=(reel not in MONO and not mono))

def quote(t0, lines, header, credit, t_credit, reel='BR', tin=271.0, speed=0.6):
    """the real words typed over slowed, darkened film"""
    clicks(t0 + 0.3, header, 26, 0.07)
    for txt, tl in lines: clicks(tl, txt, 30)
    return add(t0, 'quote', lines=lines, header=header, credit=credit, t_credit=t_credit, reel=REELS[reel], tin=tin,
               speed=speed, z=(1.0, 1.08), x=(0.5, 0.5), y=(0.5, 0.5), color=True)

def build():
    global PART
    K = lambda l1, l2, t: (l1, l2, t, 760)
    # ===== PART 1: Overboard =====
    PART = 1
    clip(0.0, 'BR', 146.0, z=(1.08, 1.02), type=[(['SOUTH CHINA SEA, 1965'], 0.8)])
    clip(c('on the deck of an american'), 'BR', 26.0, z=(1.02, 1.08))
    clip(c('over the side a swimmer'), 'BR', 34.0, z=(1.02, 1.08))
    clip(c('below him a man sits'), 'BR', 42.0, z=(1.04, 1.12))
    clip(c('then the crew hauls him'), 'BR', 74.0, z=(1.0, 1.06))
    clip(c('this is real united states navy film'), 'BR', 109.0, z=(1.0, 1.06), type=[(['U.S. NAVY FILM, USS BRAINE (DD-630)'], c('this is real') + 0.4)])
    clip(c("the film doesn't say"), 'BR', 130.0, z=(1.04, 1.1))
    clip(c('but it shows one of the jobs'), 'BR', 164.0, z=(1.0, 1.06))
    clip(c('steaming behind the aircraft'), 'BR', 152.0, z=(1.02, 1.08))
    clip(c('sailors had a nickname'), 'BR', 197.0, z=(1.0, 1.06))
    clip(c('they called them tin cans'), 'GH', 1545.0, z=(1.0, 1.06), kin=K('"TIN CANS"', None, c('tin cans') + 0.05))
    clip(c('so what was it really like'), 'BD', 50.0, z=(1.04, 1.1))
    clip(c('where did three hundred men'), 'BD', 253.5, z=(1.02, 1.1))
    clip(c('what happened when the sea'), 'OZ', 481.0, z=(1.0, 1.06))
    clip(c('and what did it feel like'), 'HC', 468.0, z=(1.02, 1.08))
    clip(c('the answers are in'), 'UR', 36.0, z=(1.0, 1.05), type=[(['REAL U.S. NAVY FILM'], c("the navy's own film") + 0.1)])

    # ===== PART 2: Tin can =====
    PART = 2
    clip(c('why tin can'), 'GH', 1379.0, z=(1.0, 1.06))
    clip(c('because a destroyer was built'), 'GH', 1415.0, z=(1.0, 1.06))
    clip(c('her steel hull was thin'), 'GH', 1457.0, z=(1.02, 1.08))
    clip(c('what she had instead was speed'), 'GH', 1469.0, z=(1.0, 1.06))
    clip(c('the greyhound of the sea'), 'GH', 1550.0, z=(1.0, 1.06), kin=K('GREYHOUNDS', 'OF THE SEA', c('the greyhound of the sea') + 0.1))
    clip(c('the united states built more'), 'GH', 1562.0, z=(1.0, 1.05))
    clip(c('one hundred and seventy five'), 'GH', 1577.0, z=(1.0, 1.05), kin=K('175', 'FLETCHER-CLASS DESTROYERS', c('one hundred and seventy five') + 0.1))
    clip(c('many were still at sea'), 'GH', 1553.0, z=(1.0, 1.06))
    clip(c('and USS Braine the ship'), 'BR', 202.0, z=(1.02, 1.08), type=[(['USS BRAINE, A FLETCHER-CLASS DESTROYER'], c('and USS Braine') + 0.4)])
    clip(c('each one carried around'), 'GH', 1529.0, z=(1.0, 1.06), kin=K('ABOUT 300 MEN', 'ON EACH SHIP', c('three hundred men') + 0.1))
    clip(c('and the work never stopped'), 'BD', 16.0, z=(1.02, 1.08))
    clip(c('destroyers hunted submarines'), 'GH', 1325.0, z=(1.04, 1.1))
    clip(c('they guarded the carriers'), 'GH', 1292.0, z=(1.0, 1.06))
    clip(c('they stood watch'), 'GH', 1286.0, z=(1.02, 1.08))
    tsub = c('subscribe')
    clip(c('if you want more true stories'), 'UR', 117.0, z=(1.0, 1.06), sub=(tsub - 0.1, tsub + 4.2))
    clip(c('so where did all those men'), 'BD', 93.0, z=(1.02, 1.08))

    # ===== PART 3: The rack =====
    PART = 3
    clip(c('in racks'), 'BD', 253.0, z=(1.04, 1.1), speed=0.5, kin=K('THE RACK', None, c('in racks') + 0.1))
    clip(c('bunks stacked three high'), 'BD', 254.5, z=(1.08, 1.14), speed=0.4, kin=K('3 HIGH', None, c('three high') + 0.05))
    clip(c("a sailor's whole private"), 'BD', 100.0, z=(1.04, 1.1))
    clip(c('one man who served'), 'BD', 106.0, z=(1.02, 1.08), speed=0.85, type=[(['JUAN RIVERA', 'USS STEINAKER, 1960s'], c('juan rivera') + 0.2)])
    clip(c('twenty one men slept'), 'GH', 1532.0, z=(1.02, 1.08), kin=K('21 MEN', 'ONE COMPARTMENT', c('twenty one men') + 0.05))
    clip(c('and the ship never slept'), 'BR', 212.0, z=(1.0, 1.06))
    clip(c('up on the bridge'), 'BD', 34.0, z=(1.02, 1.08))
    clip(c('and on the lookout'), 'BD', 66.0, z=(1.04, 1.1))
    clip(c('down below'), 'BD', 157.0, z=(1.02, 1.08))
    clip(c('in the radio room'), 'BD', 279.0, z=(1.04, 1.1))
    clip(c("the navy's film from the destroyer"), 'BD', 19.0, z=(1.0, 1.06), type=[(['USS BIDDLE, 1964'], c('USS Biddle') + 0.2)])
    clip(c('the helmsman at the wheel'), 'BD', 40.0, z=(1.04, 1.1))
    clip(c('the men at their consoles'), 'BD', 282.5, z=(1.02, 1.08))
    clip(c('the cooks in the galley'), 'BD', 129.0, z=(1.02, 1.08))
    clip(c('it was cramped'), 'BD', 165.0, z=(1.04, 1.1))
    clip(c("but it wasn't the hardest"), 'OZ', 121.0, z=(1.0, 1.06))
    clip(c('the hardest part was the sea'), 'OZ', 482.0, z=(1.02, 1.08))

    # ===== PART 4: Rough seas =====
    PART = 4
    clip(c('a destroyer was long'), 'GH', 1556.0, z=(1.0, 1.06))
    clip(c('that made her fast'), 'GH', 1382.0, z=(1.0, 1.06))
    clip(c('it also meant'), 'GH', 27.0, z=(1.0, 1.06))
    clip(c('juan rivera remembered'), 'GH', 121.0, z=(1.0, 1.06), type=[(['JUAN RIVERA, USS STEINAKER'], c('juan rivera') + 0.3)])
    clip(c('the bow would rise'), 'GH', 203.0, z=(1.0, 1.06))
    clip(c('and then plunge down'), 'GH', 214.0, z=(1.02, 1.08))
    clip(c('while he was aboard'), 'OZ', 488.0, z=(1.0, 1.06), kin=K('A HURRICANE', None, c('a hurricane') + 0.05))
    clip(c('now think about living'), 'OZ', 333.0, z=(1.02, 1.08))
    clip(c('eating sleeping standing watch'), 'BD', 134.0, z=(1.02, 1.08))
    clip(c('with the whole ship rising'), 'OZ', 557.0, z=(1.0, 1.06))
    clip(c('and out there for weeks'), 'UR', 289.0, z=(1.0, 1.06))
    clip(c('so the fleet brought it'), 'UR', 297.0, z=(1.0, 1.06))
    clip(c('an oiler would steam alongside'), 'BR', 181.0, z=(1.04, 1.1))
    clip(c('close enough to throw'), 'UR', 561.0, z=(1.02, 1.08))
    clip(c('then hoses were passed'), 'UR', 321.0, z=(1.02, 1.08))
    clip(c('and fuel was pumped'), 'UR', 577.0, z=(1.0, 1.06))
    clip(c('while both kept moving'), 'UR', 601.0, z=(1.0, 1.06))
    clip(c('it took skill and nerve'), 'GH', 1268.0, z=(1.0, 1.06))
    clip(c('two ships side by side'), 'UR', 585.0, z=(1.02, 1.08))
    clip(c('holding the same course'), 'UR', 609.0, z=(1.0, 1.06))
    clip(c('in whatever the weather'), 'OZ', 513.0, z=(1.0, 1.06))

    # ===== PART 5: Supplies =====
    PART = 5
    clip(c("fuel wasn't the only"), 'UR', 157.0, z=(1.02, 1.08))
    clip(c('real navy film from 1967'), 'UR', 22.0, z=(1.0, 1.06), type=[(['REPLENISHMENT AT SEA, 1967'], c('real navy film') + 0.3)])
    clip(c('at sunrise a supply ship'), 'UR', 65.0, z=(1.0, 1.06))
    clip(c('then the helicopters arrive'), 'UR', 181.0, z=(1.0, 1.06))
    clip(c('carrying nets full'), 'UR', 221.0, z=(1.02, 1.08))
    clip(c('swinging them down'), 'UR', 237.0, z=(1.0, 1.06))
    clip(c('on the ships below'), 'UR', 253.0, z=(1.0, 1.06))
    clip(c('sailors in orange life jackets'), 'UR', 373.0, z=(1.02, 1.08))
    clip(c('much of what the fleet'), 'UR', 137.0, z=(1.0, 1.06))
    clip(c('back aboard'), 'BD', 118.0, z=(1.02, 1.08))
    clip(c('in the biddle film'), 'BD', 214.0, z=(1.02, 1.08))
    clip(c('then everyone goes back'), 'BD', 300.0, z=(1.02, 1.08))
    clip(c('and on the quiet evenings'), 'BR', 272.0, z=(1.0, 1.05))
    clip(c('men standing on the deck'), 'BR', 239.0, z=(1.0, 1.06))
    clip(c('for a few minutes'), 'BR', 289.0, z=(1.0, 1.06))
    clip(c('then the watch changes'), 'BR', 254.0, z=(1.02, 1.08))
    clip(c('every cruise though'), 'BR', 215.0, z=(1.0, 1.05))

    # ===== PART 6: Coming home =====
    PART = 6
    clip(c('the navy filmed this homecoming'), 'HC', 133.0, z=(1.0, 1.06), type=[(['DESTROYER DIVISION 122, 1952'], c('the navy filmed') + 0.6)])
    clip(c('a division of destroyers'), 'HC', 168.0, z=(1.0, 1.06))
    clip(c('from the war in korea'), 'HC', 211.0, z=(1.0, 1.06))
    clip(c('then a banner comes'), 'HC', 291.0, z=(1.0, 1.05))
    clip(c('welcome home'), 'HC', 303.0, z=(1.0, 1.06))
    clip(c('look at the faces'), 'HC', 318.0, z=(1.04, 1.1))
    clip(c('young men in white caps'), 'HC', 462.0, z=(1.04, 1.1))
    clip(c('grinning at the camera'), 'HC', 465.0, z=(1.04, 1.1))
    clip(c('some of them had spent'), 'HC', 336.0, z=(1.0, 1.06))
    clip(c('the fletcher class destroyers served'), 'GH', 1472.0, z=(1.0, 1.06))
    clip(c('most of them are gone'), 'GH', 1580.0, z=(1.0, 1.05))
    clip(c('but a few have been saved'), 'HC', 384.0, z=(1.0, 1.06))
    clip(c('USS Cassin Young'), 'HC', 396.0, z=(1.0, 1.06))
    clip(c('tin cans greyhounds'), 'HC', 630.0, z=(1.02, 1.08))
    clip(c('the men who served on them'), 'HC', 471.0, z=(1.02, 1.08))
    clip(c('in those same years'), 'GW', 275.0, z=(1.02, 1.1), y=(0.68, 0.7))
    tend = c('you can watch that story')
    add(tend, 'end', reel=REELS['BR'], tin=271.0)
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
