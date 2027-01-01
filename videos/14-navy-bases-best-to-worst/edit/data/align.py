# Finds the time of every spoken word with pocketsphinx (forced alignment on the script text).
# Usage: python3 align.py BUILD_DIR [part numbers]        the recorded parts -> align_01.json ... align_06.json
import json, os, re, subprocess, sys
import pocketsphinx
from pocketsphinx import Decoder
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from spoken import words
BUILD = sys.argv[1]; os.makedirs(os.path.join(BUILD, 'wav'), exist_ok=True)
DICT = os.path.join(os.path.dirname(pocketsphinx.__file__), 'model', 'en-us', 'cmudict-en-us.dict')
EXTRA = {'adak': 'EY D AE K', 'argentia': 'AA R JH EH N SH AH', 'asmara': 'AE Z M AA R AH', 'gooney': 'G UW N IY', 'hilo': 'HH IY L OW', 'rota': 'R OW T AH', 'seabees': 'S IY B IY Z', 'shoebox': 'SH UW B AA K S', 'sidewinder': 'S AY D W AY N D ER', 'subic': 'S UW B IH K', 'undesirability': 'AH N D IH Z AY R AH B IH L AH T IY', 'waikiki': 'W AY K IY K IY', 'yokosuka': 'Y OW K OW S AH K AH'}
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

if __name__ == '__main__':
    boxes = re.findall(r'```\n(.*?)```', open(os.path.join(VID, 'voiceover.md')).read(), re.S); parts = [int(a) for a in sys.argv[2:]] or list(range(1, 7)); d = dictionary([w for i in parts for w in words(boxes[i - 1])], f'vo_{parts[0]}.dict')
    for i in parts:
        ws = words(boxes[i - 1]); al = align(pcm('-i', os.path.join(VID, 'media', 'audio', f'0{i}.mp3')), ws, d); json.dump({'words': ws, 'align': al}, open(os.path.join(HERE, f'align_0{i}.json'), 'w'))
        print(f'part {i}: {len(ws)} words, {len(al)} aligned, ends {al[-1][2] if al else 0:.1f}s, very short words: {[(w, round(s, 1)) for w, s, e in al if e - s < .06][:8]}', flush=True)
