# Forced-aligns each recorded part to its script text with pocketsphinx.
# Usage: python3 edit/data/align.py BUILD_DIR [part numbers]  -> edit/data/align_0N.json
import json, os, re, subprocess, sys
from pocketsphinx import Decoder
HERE=os.path.dirname(os.path.abspath(__file__)); VID=os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0,HERE); from spoken import words
BUILD=sys.argv[1]; os.makedirs(os.path.join(BUILD,'wav'),exist_ok=True)
import pocketsphinx; DICT=os.path.join(os.path.dirname(pocketsphinx.__file__),'model','en-us','cmudict-en-us.dict')
EXTRA={'corpsmen':'K AO R M EH N',"battalion's":'B AH T AE L Y AH N Z','booboo':'B UW B UW',"booboo's":'B UW B UW Z','ermey':'ER M IY','taliano':'T AE L IY AA N OW','nang':'N AE NG',"battleship's":'B AE T AH L SH IH P S','braine':'B R EY N','steinaker':'S T AY N AE K ER','rivera':'R IH V EH R AH','wardroom':'W AO R D R UW M','helmsman':'HH EH L M Z M AH N','passageways':'P AE S AH JH W EY Z','armour':'AA R M ER','harbour':'HH AA R B ER','cassin':'K AE S IH N','greyhound':'G R EY HH AW N D','greyhounds':'G R EY HH AW N D Z','oiler':'OY L ER','biddle':'B IH D AH L','yemassee':'Y EH M AH S IY','parris':'P EH R IH S','pugil':'P Y UW JH IH L','noncommissioned':'N AA N K AH M IH SH AH N D','pillowcase':'P IH L OW K EY S','amtrak':'AE M T R AE K','iwo':'IY W OW','jima':'JH IY M AH','doe':'D OW','eyed':'AY D','familygram':'F AE M AH L IY G R AE M','radiomen':'R EY D IY OW M EH N','conad':'K OW N AE D','norad':'N AO R AE D','defences':'D IH F EH N S IH Z','dialled':'D AY AH L D','misdial':'M IH S D AY AH L',"shoup's":'SH UW P S','practise':'P R AE K T IH S','archerfish':'AA R CH ER F IH SH','hawkbill':'HH AO K B IH L','sosus':'S OW S AH S','okhotsk':'OW K AA T S K','severodvinsk':'S EH V EH R AH D V IH N S K','fuelled':'F Y UW L D','programme':'P R OW G R AE M','judgement':'JH AH JH M AH N T','donskoy':'D AA N S K OY','dmitry':'D M IY T R IY','bulava':'B UW L AA V AH','kola':'K OW L AH','lugar':'L UW G ER','nunn':'N AH N','icepack':'AY S P AE K','icecap':'AY S K AE P','analysts':'AE N AH L IH S T S','oh':'OW',"typhoon's":'T AY F UW N Z','scrapyard':'S K R AE P Y AA R D'}
vo=open(os.path.join(VID,'voiceover.md')).read(); boxes=re.findall(r'```\n(.*?)```',vo,re.S)
base={}
for line in open(DICT):
    w=line.split(' ',1)[0]
    if '(' not in w: base[w]=line.strip()
parts=[int(a) for a in sys.argv[2:]] or list(range(1,7))
allw=set(w for i in parts for w in words(boxes[i-1]))
missing=[w for w in allw if w not in base and w not in EXTRA]
if missing: print('NOT IN DICT:',missing); sys.exit(1)
dpath=os.path.join(BUILD,f'vo_{parts[0]}.dict')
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
