# A speech model writes down a recording; only the differences with the script are shown, with the time (about 8 seconds for one part).
# Usage: python3 hear.py AUDIO.mp3 SCRIPT.txt MODEL_DIR      MODEL_DIR comes from get_model.sh (Moonshine base, English)
import sys, re, os, difflib, subprocess, numpy as np, onnxruntime as ort
audio, script, model = sys.argv[1:4]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')); from spoken import words as say
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-i', audio, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
raw = open(os.path.join(model, 'tokenizer.bin'), 'rb').read(); V, i = [], 0
while i < len(raw):
    n = raw[i]; i += 1
    if n >= 128: n = raw[i] * 128 + n - 128; i += 1
    V.append(raw[i:i + n]); i += n
def text(ids):
    r = b''
    for k in ids: p = V[k] if k < len(V) else b''; m = re.fullmatch(rb'<0x([0-9A-F]{2})>', p); r += bytes([int(m[1], 16)]) if m else p
    return r.decode('utf8', 'replace').replace('\u2581', ' ').strip()
so = ort.SessionOptions(); so.intra_op_num_threads = 2; load = lambda n: ort.InferenceSession(os.path.join(model, n), so, providers=['CPUExecutionProvider']); E, D = load('encoder_model.onnx'), load('decoder_model_merged.onnx')
def run(a):
    h = E.run(None, {'input_values': a[None].astype(np.float32)})[0]; pk = {f'past_key_values.{l}.{w}.{k}': np.zeros((1, 8, 0, 52), np.float32) for l in range(8) for w in ('decoder', 'encoder') for k in ('key', 'value')}; ids = [1]
    for s in range(int(len(a) / 16000 * 6.5) + 4):
        o = D.run(None, {'input_ids': np.array([[ids[-1]]], np.int64), 'encoder_hidden_states': h, 'use_cache_branch': np.array([s > 0]), **pk}); n = int(o[0][0, -1].argmax())
        for j, nm in enumerate([q.name for q in D.get_outputs()][1:]):
            q = nm.replace('present', 'past_key_values')
            if s == 0 or '.decoder.' in q: pk[q] = o[j + 1]
        ids.append(n)
        if n == 2: break
    return text([k for k in ids[1:] if k != 2])
# pieces of up to about 13 seconds, cut in the longest pause
h = 320; e = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); quiet = e < max(.004, np.percentile(e, 95) * .035); cuts, runs, i = [0], [], 0
while i < len(quiet):
    j = i + 1
    if quiet[i]:
        while j < len(quiet) and quiet[j]: j += 1
        if (j - i) * h / 16000 >= .18: runs.append(((i + j) / 2 * h / 16000, (j - i) * h / 16000))
    i = j
end = len(x) / 16000
while end - cuts[-1] > 13: a = cuts[-1]; c = [r for r in runs if a + 4 < r[0] <= a + 13]; cuts.append(max(c, key=lambda r: (r[1], r[0]))[0] if c else a + 12)
cuts.append(end); NUM = {'0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine', '10': 'ten', '12': 'twelve', '20': 'twenty'}; SAME = {'draught': 'draft', 'zoomwalt': 'zumwalt', 'okay': 'ok'}
H, at = [], []
for a, z in zip(cuts, cuts[1:]):
    s = x[int(a * 16000):int(z * 16000)]; w = [NUM.get(q, q) for q in re.findall(r"[a-z0-9']+", run(s / max(1e-3, np.abs(s).max()) * .9).lower().replace('’', "'").replace('-', ' '))]
    for k, q in enumerate(w): H.append(SAME.get(q, q)); at.append(a + (z - a) * k / max(1, len(w)))
W = [NUM.get(w, w) for w in say(open(script).read())]; n = 0; flat = lambda q: ''.join(q).replace("'", '')
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, W, H, autojunk=False).get_opcodes():
    if op != 'equal' and flat(W[i1:i2]) != flat(H[j1:j2]): n += 1; t = at[min(j1, len(at) - 1)]; print(f"  {int(t // 60)}:{t % 60:04.1f}  script: {' '.join(W[max(0, i1 - 2):i1])} [{' '.join(W[i1:i2])}]  heard: [{' '.join(H[j1:j2])}]")
print(f'{os.path.basename(audio)}: {len(W)} words in the script, {len(H)} heard, {n} differences, {end:.1f} s, {len(W) / end * 60:.0f} words a minute')
