# Evens out the pacing of the recorded voice without touching any words:
# every sentence end gets at least 0.40 s of pause and every paragraph break at least 0.80 s.
# Silence goes in at the quietest point of each gap, with 6 ms fades, so no clicks.
# Writes BUILD/voice/0N.wav and data/align_fixed_0N.json (word times moved to match).
# Usage: python3 voicefix.py BUILD_DIR
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
BUILD = sys.argv[1]; OUT = os.path.join(BUILD, 'voice'); os.makedirs(OUT, exist_ok=True)
sys.argv = [sys.argv[0], BUILD]
from timeline import sentences, toks
SENT, PARA, SR = 0.40, 0.80, 44100

vo = open(os.path.join(VID, 'voiceover.md')).read()
boxes = re.findall(r'```\n(.*?)```', vo, re.S)
spoken = json.load(open(os.path.join(HERE, 'data', 'vo_sections.json')))
report = []
for s in range(1, 7):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(VID, 'media', 'audio', f'0{s}.mp3'),
                          '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    a = json.load(open(os.path.join(HERE, 'data', f'align_0{s}.json')))
    al = a['align']
    paras = boxes[s - 1].strip().split('\n\n')
    pend, c = set(), 0
    for p in paras:
        c += len(sentences(' '.join(p.split()))); pend.add(c - 1)
    spk = sentences(' '.join(spoken[s - 1][2].split()))
    ins = []; wi = 0
    for j, sp in enumerate(spk):
        wi += len(toks(sp))
        if wi >= len(al): continue
        e, b = al[wi - 1][2], al[wi][1]
        need = (PARA if j in pend else SENT) - (b - e)
        if need <= 0.02: continue
        # quietest 5 ms inside the gap (or right at the word boundary when there is no gap)
        lo, hi = int((min(e, b) - 0.03) * SR), int((max(e, b) + 0.03) * SR)
        mono = np.abs(x[lo:hi]).mean(1); w = 220
        en = np.convolve(mono, np.ones(w) / w, 'valid')
        cut = lo + int(np.argmin(en)) + w // 2
        ins.append((cut, round(need, 3), 'para' if j in pend else 'sentence', al[wi - 1][0]))
    # build the new track
    pieces, prev, shift = [], 0, []
    f = int(0.006 * SR); ramp = np.linspace(1, 0, f)[:, None]
    for cut, need, kind, word in ins:
        seg = x[prev:cut].copy()
        seg[-f:] *= ramp                      # fade out into the pause
        pieces.append(seg); pieces.append(np.zeros((int(need * SR), 2), np.float32))
        prev = cut; shift.append((cut / SR, need))
        x[cut:cut + f] *= ramp[::-1]          # fade back in
    pieces.append(x[prev:])
    y = np.concatenate(pieces)
    def moved(t): return t + sum(n for c, n in shift if c <= t + 1e-6)
    a['align'] = [[w, round(moved(st), 3), round(moved(en_), 3)] for w, st, en_ in al]
    json.dump(a, open(os.path.join(HERE, 'data', f'align_fixed_0{s}.json'), 'w'))
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                        '-c:a', 'pcm_s16le', os.path.join(OUT, f'0{s}.wav')], input=y.tobytes())
    added = sum(n for _, n, _, _ in ins)
    report.append((s, len(ins), round(added, 2), round(len(y) / SR, 2)))
    print(f'part {s}: {len(ins)} pauses lengthened, +{added:.1f} s, new length {len(y) / SR:.2f} s')
json.dump(report, open(os.path.join(BUILD, 'voicefix.json'), 'w'))
