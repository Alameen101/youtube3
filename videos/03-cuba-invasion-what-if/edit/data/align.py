# Forced-aligns each recorded part to its script text with pocketsphinx.
# Usage: python3 edit/data/align.py BUILD_DIR [part numbers]  -> edit/data/align_0N.json
import json, os, re, subprocess, sys
from pocketsphinx import Decoder
HERE=os.path.dirname(os.path.abspath(__file__)); VID=os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0,HERE); from spoken import words
BUILD=sys.argv[1]; os.makedirs(os.path.join(BUILD,'wav'),exist_ok=True)
import pocketsphinx; DICT=os.path.join(os.path.dirname(pocketsphinx.__file__),'model','en-us','cmudict-en-us.dict')
EXTRA={'sledgehammers':'S L EH JH HH AE M ER Z','excomm':'EH K S K AA M','anadyr':'AE N AH D IH R','indigirka':'IH N D IH G IH R K AH','beloborodov':'B EH L AH B AO R AH D AA F','pliyev':'P L IY Y EH F','gribkov':'G R IH B K AO F','savitsky':'S AH V IH T S K IY','arkhipov':'AA R K IY P AA F','dobrynin':'D OW B R IY N IH N','ilyushin':'IH L Y UW SH IH N','mariel':'M AA R IY EH L','sorties':'S AO R T IY Z','favour':'F EY V ER','defence':'D IH F EH N S','recognised':'R EH K AH G N AY Z D','signalling':'S IH G N AH L IH NG','kilotons':'K IH L AH T AH N Z','megaton':'M EH G AH T AH N','beale':'B IY L','sweeney':'S W IY N IY','taylor':'T EY L ER','guantanamo':'G W AA N T AA N AH M OW','yeilding':'Y IY L D IH NG','kadena':'K AH D IY N AH','aluminium':'AE L Y UW M IH N IY AH M','refuellings':'R IY F Y UW L IH NG Z',
       'vapour':'V EY P ER','defences':'D IH F EH N S IH Z','twelves':'T W EH L V Z','ones':'W AH N Z','inwards':'IH N W ER D Z',"tanker's":'T AE NG K ER Z',"blackbird's":'B L AE K B ER D Z','unstart':'AH N S T AA R T'}
vo=open(os.path.join(VID,'voiceover.md')).read(); boxes=re.findall(r'```\n(.*?)```',vo,re.S)
base={}
for line in open(DICT):
    w=line.split(' ',1)[0]
    if '(' not in w: base[w]=line.strip()
parts=[int(a) for a in sys.argv[2:]] or range(1,7)
allw=set(w for i in parts for w in words(boxes[i-1]))
missing=[w for w in allw if w not in base and w not in EXTRA]
if missing: print('NOT IN DICT:',missing); sys.exit(1)
dpath=os.path.join(BUILD,'vo2.dict')
with open(dpath,'w') as f:
    for w in sorted(allw): f.write(base[w]+'\n' if w in base else f'{w} {EXTRA[w]}\n')
for i in parts:
    ws=words(boxes[i-1]); wav=os.path.join(BUILD,'wav',f'0{i}.wav')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',os.path.join(VID,'media','audio',f'0{i}.mp3'),'-ar','16000','-ac','1','-f','s16le',wav],check=True)
    dec=Decoder(lm=None,dict=dpath,loglevel='ERROR'); dec.set_align_text(' '.join(ws))
    dec.start_utt(); dec.process_raw(open(wav,'rb').read(),full_utt=True); dec.end_utt()
    al=[(s.word,s.start_frame/100,(s.end_frame+1)/100) for s in dec.seg()]
    al=[a for a in al if a[0] not in ('<sil>','<s>','</s>','[NOISE]')]
    json.dump({'words':ws,'align':al},open(os.path.join(HERE,f'align_0{i}.json'),'w'))
    short=[a for a in al if a[2]-a[1]<0.06]
    print(f'part {i}: {len(ws)} words, {len(al)} aligned, ends {al[-1][2] if al else 0:.1f}s, very short words: {[(w,round(s,1)) for w,s,e in short][:8]}',flush=True)
