# Finds the time of every spoken word with pocketsphinx (forced alignment on the script text).
# Usage: python3 align.py BUILD_DIR [part numbers]        the recorded parts -> align_01.json ... align_06.json
#        python3 align.py BUILD_DIR clips FILM_DIR        the admiral's real voice in the Navy film of 1972 -> clips.json
import json, os, re, subprocess, sys
import pocketsphinx
from pocketsphinx import Decoder
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from spoken import words
BUILD = sys.argv[1]; os.makedirs(os.path.join(BUILD, 'wav'), exist_ok=True)
DICT = os.path.join(os.path.dirname(pocketsphinx.__file__), 'model', 'en-us', 'cmudict-en-us.dict')
EXTRA = {'boondockers': 'B UW N D AA K ER Z', 'requin': 'R EY K W IH N', 'signalman': 'S IH G N AH L M AH N', 'torpedoman': 'T AO R P IY D OW M AH N', "electrician's": 'IH L EH K T R IH SH AH N Z', 'dungarees': 'D AH NG G ER IY Z', 'electricians': 'IH L EH K T R IH SH AH N Z'}
base = {l.split(' ', 1)[0]: l.strip() for l in open(DICT) if '(' not in l.split(' ', 1)[0]}
def dictionary(ws, name):
    miss = sorted({w for w in ws if w not in base and w not in EXTRA})
    if miss: raise SystemExit(f'not in the pronunciation list: {miss}')
    p = os.path.join(BUILD, name)
    with open(p, 'w') as f:
        for w in sorted(set(ws)): f.write((base[w] if w in base else f'{w} {EXTRA[w]}') + '\n')
    return p
def align(raw, ws, d, wide=False):
    dec = Decoder(lm=None, dict=d, loglevel='FATAL', **(dict(beam=1e-120, wbeam=1e-90, pbeam=1e-120) if wide else {})); dec.set_align_text(' '.join(ws)); dec.start_utt(); dec.process_raw(raw, full_utt=True); dec.end_utt()
    return [(s.word, s.start_frame / 100, (s.end_frame + 1) / 100) for s in (dec.seg() or []) if s.word not in ('<sil>', '<s>', '</s>', '[NOISE]')]
def pcm(*src): return subprocess.run(['ffmpeg', '-loglevel', 'error', *src, '-ar', '16000', '-ac', '1', '-f', 's16le', '-'], check=True, capture_output=True).stdout

# the pieces of the film (seconds in reel 75243) and the words in them; between two pieces half a sentence is left out
CLIPS = {'A': [((187.40, 191.80), 'Chief Electrician\'s Mate Harrison stepped up'), ((196.02, 204.75), 'and said, Ensign Zumwalt, there\'s only two times that I want to see you. One is at morning quarters, and the other is when I bring someone around for you to put on report.')],
         'B': [((665.70, 682.00), 'There\'s been much concern about whether or not you fellows have the authority to nail someone who\'s obviously wearing disreputable dungarees, or who has gone beyond the limits of the to and from rule. And you certainly have all the authority in the world.')],
         'C': [((215.95, 219.45), 'he then proceeded to take me under his wing and educate me'), ((229.25, 236.00), 'And I\'ll always be very grateful to him for the fact that he did help me get started right.')]}
# what is really cut out of the film (a breath of room around the words), and the last words of a piece, which the aligner leaves out (times read
# from the pauses in the sound and checked with a speech model)
CUT = {'A': [(187.30, 191.80), (195.98, 204.85)], 'B': [(665.60, 682.25)], 'C': [(215.90, 219.50), (229.17, 236.20)]}
TAIL = {('A', 0): [('stepped', 190.97, 191.28), ('up', 191.30, 191.64)], ('A', 1): [('report', 204.30, 204.58)], ('C', 0): [('educate', 218.47, 218.95), ('me', 218.95, 219.15)], ('C', 1): [('right', 235.60, 235.84)]}
def loud(film, a, b, fps=48):
    """how loud the voice is, 48 times a second, 0..1 (for the wave under the screen)"""
    import numpy as np
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{a}', '-t', f'{b - a:.3f}', '-i', film, '-af', 'highpass=f=110', '-ar', '24000', '-ac', '1', '-f', 'f32le', '-'], check=True, capture_output=True).stdout, np.float32); h = 24000 // fps; v = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)); lo, hi = np.percentile(v, 8), np.percentile(v, 97); return [round(float(q), 3) for q in np.clip((v - lo) / (hi - lo), 0, 1) ** .8]
if __name__ == '__main__':
    if 'clips' in sys.argv:
        film = os.path.join(sys.argv[3], '75243.mp4'); out = {}
        for k, ps in CLIPS.items():
            d = dictionary([w for _, t in ps for w in words(t)], f'clip_{k}.dict'); out[k] = []
            for (a, b), t in ps:
                al = align(pcm('-ss', f'{a}', '-t', f'{b - a:.3f}', '-i', film), words(t), d, True); al = [(w, round(a + s, 3), round(a + e, 3)) for w, s, e in al]; tail = TAIL.get((k, len(out[k])), []); al = [q for q in al if not tail or q[1] < tail[0][1] - .01] + tail; c0, c1 = CUT[k][len(out[k])]
                if [w for w, _, _ in al] != words(t): raise SystemExit(f'clip {k}: heard {[w for w, _, _ in al]}, expected {words(t)}')
                out[k].append(dict(a=c0, b=c1, text=t, align=al, env=loud(film, c0, c1))); print(k, c0, c1, ' '.join(f'{w}@{s:.2f}-{e:.2f}' for w, s, e in al))
        json.dump(out, open(os.path.join(HERE, 'clips.json'), 'w')); sys.exit()
    boxes = re.findall(r'```\n(.*?)```', open(os.path.join(VID, 'voiceover.md')).read(), re.S); parts = [int(a) for a in sys.argv[2:]] or list(range(1, 7)); d = dictionary([w for i in parts for w in words(boxes[i - 1])], f'vo_{parts[0]}.dict')
    for i in parts:
        ws = words(boxes[i - 1]); al = align(pcm('-i', os.path.join(VID, 'media', 'audio', f'0{i}.mp3')), ws, d); json.dump({'words': ws, 'align': al}, open(os.path.join(HERE, f'align_0{i}.json'), 'w'))
        print(f'part {i}: {len(ws)} words, {len(al)} aligned, ends {al[-1][2] if al else 0:.1f}s, very short words: {[(w, round(s, 1)) for w, s, e in al if e - s < .06][:8]}', flush=True)
