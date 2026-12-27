# A made-up reading of the script, to test the edit before the recordings are there: word times from the length of the words and the
# punctuation, at the pace of the real voice (about 145 words a minute with its pauses). Writes data/draft/align_0N.json and dur.json;
# timeline11.py uses them only when DRAFT=1 is set. Usage: python3 draft.py
import os, re, json
from spoken import words as toks
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(HERE, 'draft'); os.makedirs(OUT, exist_ok=True)
boxes = re.findall(r'```\n(.*?)```', open(os.path.join(VID, 'voiceover.md')).read(), re.S); dur = {}
syl = lambda w: max(1, len(re.findall(r'[aeiouy]+', re.sub(r'e$', '', w))))
for s, box in enumerate(boxes, 1):
    items = []                                  # word, pause after it
    for para in [p for p in box.strip().split('\n') if p.strip()]:
        for piece in re.findall(r'\S+', para):
            ws = toks(piece)
            if not ws: continue
            p = .62 if re.search(r'[.?!]["”]?$', piece) else .30 if re.search(r'[,:;]$', piece) else 0
            items += [[w, 0] for w in ws[:-1]] + [[ws[-1], p]]
        items[-1][1] = .95
    raw = sum(.12 + .13 * syl(w) for w, _ in items) + sum(p for _, p in items); want = len(items) / 145.4 * 60; k = (want - sum(p for _, p in items)) / (raw - sum(p for _, p in items)); t, al = .30, []
    for w, p in items: d = k * (.12 + .13 * syl(w)); al.append([w, round(t, 3), round(t + d, 3)]); t += d + p
    dur[s] = round(t - items[-1][1] + .5, 3); json.dump(dict(words=[w for w, _ in items], align=al), open(os.path.join(OUT, f'align_0{s}.json'), 'w'))
json.dump(dur, open(os.path.join(OUT, 'dur.json'), 'w')); print(dur, round(sum(dur.values()), 1), 'seconds')
