#!/bin/bash
# finalcheck.sh FILE OUTDIR : everything about the finished file, in parallel
F="$1"; O="$2"; mkdir -p "$O"
ffprobe -v error -show_entries format=duration,size,bit_rate:stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,color_space,color_primaries,color_transfer,nb_frames,sample_rate,channels -of default=nw=1 "$F" > "$O/probe.txt" 2>&1 &
ffmpeg -nostdin -hide_banner -nostats -i "$F" -vn -af ebur128=peak=true -f null - 2>&1 | tail -n 16 > "$O/loud.txt" &
ffmpeg -nostdin -hide_banner -nostats -v info -i "$F" -an -vf "scale=480:270:flags=fast_bilinear,blackdetect=d=0.2:pix_th=0.03,freezedetect=n=0.0005:d=1.5" -f null - 2>&1 | grep -E "black_start|freeze_|frame=|rror" > "$O/decode.txt" &
python3 -B - "$F" "$O/sheet.jpg" <<'P' &
import sys, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
f,o=sys.argv[1:3]; T=[1,14,22,31,47,51,75,93,118,150,167,200,226,254,283,305,330,358,370,396,415,440,445.6,452,487,505,525,540,556,570,590,602,618,640,655,662,668,680]; W,H=384,216
def g(t): r=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-ss',str(t),'-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout; return Image.frombytes('RGB',(W,H),r)
with ThreadPoolExecutor(2) as ex: ims=list(ex.map(g,T))
s=Image.new('RGB',(5*W,((len(T)+4)//5)*H)); d=ImageDraw.Draw(s)
for k,(t,im) in enumerate(zip(T,ims)): x,y=(k%5)*W,(k//5)*H; s.paste(im,(x,y)); d.text((x+4,y+4),f'{int(t//60)}:{t%60:04.1f}',fill=(255,230,60))
s.save(o,quality=84)
P
wait; cat "$O/probe.txt"; echo; grep -E "I:|LRA:|Peak:" "$O/loud.txt"; echo; cat "$O/decode.txt" | tail -n 12; ls -la "$O/sheet.jpg"
