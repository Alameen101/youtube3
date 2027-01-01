# Before the recordings are there: writes word times as the same voice would probably say them (pace measured in the recordings of Video 13).
# Usage: python3 draft.py OLD_VIDEO_DIR       -> data/draft/align_0N.json and dur.json, used with DRAFT=1
import json, os, re, sys, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(os.path.dirname(HERE)); OLD = sys.argv[1]; sys.path.insert(0, HERE)
from spoken import words
def marked(box):
    """words with what stands after them: 0 nothing, 1 comma, 2 end of a sentence, 3 end of a paragraph"""
    out = []
    for para in [p for p in re.split(r'\n\s*\n|\n', box) if p.strip()]:
        for tok in para.split():
            w = words(tok)
            if w: out += [[x, 0] for x in w]; out[-1][1] = 2 if re.search(r'[.?!:]["”]?$', tok) and not re.search(r'\bU\.S\.$', tok) else 1 if tok.endswith((',', ';')) else 0
        if out: out[-1][1] = 3
    return out
def boxes(d): return re.findall(r'```\n(.*?)```', open(os.path.join(d, 'voiceover.md')).read(), re.S)
L, G = [], {0: [], 1: [], 2: [], 3: []}
for s, b in enumerate(boxes(OLD)[:6], 1):
    al = json.load(open(os.path.join(OLD, 'edit', 'data', f'align_0{s}.json')))['align']; mk = marked(b)
    if len(mk) != len(al): print('part', s, 'differs', len(mk), len(al)); continue
    L += [(len(w), k > 0, e - a) for (w, a, e), (_, k) in zip(al, mk)]; [G[k].append(al[i + 1][1] - al[i][2]) for i, (_, k) in enumerate(mk[:-1])]
A = np.array([(1, n, z) for n, z, _ in L], float); c = np.linalg.lstsq(A, np.array([d for *_, d in L]), rcond=None)[0]; g = {k: float(np.median(v)) for k, v in G.items()}; print('word =', c.round(3), 'pauses', {k: round(v, 2) for k, v in g.items()})
os.makedirs(os.path.join(HERE, 'draft'), exist_ok=True); dur = {}
for s, b in enumerate(boxes(VID)[:6], 1):
    mk = marked(b); ws = words(b); assert [w for w, _ in mk] == ws, ('part', s, [(a, b) for a, b in zip([w for w, _ in mk], ws) if a != b][:4]); t = .12; al = []
    for w, k in mk: d = max(.09, float(c @ (1, len(w), k > 0))); al.append([w, round(t, 2), round(t + d, 2)]); t += d + g[k]
    json.dump(dict(words=ws, align=al), open(os.path.join(HERE, 'draft', f'align_0{s}.json'), 'w')); dur[s] = round(al[-1][2] + .25, 2)
json.dump(dur, open(os.path.join(HERE, 'draft', 'dur.json'), 'w')); print(dur, 'together', round(sum(dur.values()), 1))
