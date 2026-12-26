# forced-align each section's spoken text to its wav with pocketsphinx; writes build/align_0N.json
import json,re,sys,os,time
from pocketsphinx import Decoder
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open(f'{S}/vo_sections.json'))
EXTRA={'detente':'D EY T AA N T','defences':'D IH F EH N S IH Z','civilisation':'S IH V AH L AH Z EY SH AH N'}
def words(t):
    t=t.replace(' It began with a secret paper.','').replace('é','e').replace('É','E')
    out=[]
    for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9'\-]*",t):
        for ww in m.group(0).lower().split('-'):
            ww=ww.strip("'")
            if ww: out.append(ww)
    return out
for i in [int(a) for a in sys.argv[1:]] or range(1,7):
    ws=words(d[i-1][2])
    dec=Decoder(lm=None,dict=f'{S}/build/vo.dict',loglevel='ERROR')
    dec.set_align_text(' '.join(ws))
    raw=open(f'{S}/build/wav/0{i}.wav','rb').read()[44:]
    t0=time.time()
    dec.start_utt(); dec.process_raw(raw,full_utt=True); dec.end_utt()
    al=[(s.word,s.start_frame/100,(s.end_frame+1)/100) for s in dec.seg()]
    al=[a for a in al if a[0] not in ('<sil>','<s>','</s>','[NOISE]')]
    json.dump({'words':ws,'align':al},open(f'{S}/build/align_0{i}.json','w'))
    print(i,len(ws),len(al),al[:3],al[-2:],round(time.time()-t0,1),'s',flush=True)
