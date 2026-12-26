# thumb9b.py OUTDIR REEL.mp4 : second thumbnail idea for Video 9, "READY FOR WAR?". One real moment of film: recruits at San Diego, 1969
# (330-DIMOC-23489DN "The Beginning", 8:54.3). Eight neighbouring frames are combined against film grain; only light, colour and crop are changed.
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
OUT,REEL=sys.argv[1:3]; W,H,BAND=1920,1080,236; h=H-BAND
BLACK='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL,WHITE,RED,NAVY=(255,206,38),(248,246,241),(200,28,28),(9,20,44); L=np.float32((.299,.587,.114))
r=subprocess.run(['ffmpeg','-v','error','-ss','534.29','-i',REEL,'-frames:v','8','-vf','crop=ih*4/3:ih','-f','rawvideo','-pix_fmt','rgb48le','-'],capture_output=True,check=True).stdout
f=np.frombuffer(r,'<u2').reshape(-1,1080,1440,3).astype(np.float32)/65535; m=f.mean(0); print(len(f),'frames')
def grade(a,g,k,s):
    lo,hi=np.percentile(a.reshape(-1,3),(.4,99.85),axis=0); a=np.clip((a-lo)/(hi-lo),0,1.15); a=np.where(a>.78,.78+.22*np.tanh((a-.78)/.22),a)      # automatic levels, soft on the bright skin
    a=a**g; a=np.clip(a-k*np.sin(2*np.pi*a)/(2*np.pi),0,1); y=(a@L)[...,None]; return np.clip(y+(a-y)*s,0,1)
def panel(a,x,y,k): im=Image.fromarray((a*255+.5).astype(np.uint8)); return im.resize((W,h),Image.LANCZOS,box=(x,y,x+W/k,y+h/k)).filter(ImageFilter.UnsharpMask(5,60,2))
def words(im,parts,hh=182):
    d=ImageDraw.Draw(im); d.rectangle((0,0,W,BAND),fill=NAVY); f=ImageFont.truetype(BLACK,300); lay=Image.new('RGBA',(int(sum(f.getlength(t) for t,_ in parts))+60,440),(0,0,0,0)); g=ImageDraw.Draw(lay); x=20
    for t,c in parts: g.text((x,20),t,font=f,fill=c); x+=f.getlength(t)
    lay=lay.crop(lay.getbbox()); w=min(1800,int(lay.width*hh/lay.height*1.08)); lay=lay.resize((w,hh),Image.LANCZOS); im.paste(lay,((W-w)//2,(BAND-hh)//2),lay)
    f=ImageFont.truetype(BLACK,50); d.rectangle((0,H-84,424,H),fill=RED); d.text((22,H-42),'REAL FOOTAGE',font=f,fill=WHITE,anchor='lm')
a=grade(m,1.04,.28,1.08)
y=(a@L)[...,None]; c=np.stack([np.asarray(Image.fromarray(((a-y)[...,i]*127+128).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))).astype(np.float32) for i in range(3)],-1); a=np.clip(y+(c-128)/127,0,1)   # colour specks of the old film smoothed, the picture itself stays sharp
im=Image.new('RGB',(W,H)); im.paste(panel(a,104,246,W/1176),(0,BAND)); words(im,(('READY FOR ',WHITE),('WAR?',YEL))); im.save(f'{OUT}/thumbnail_video9_NEW_USE_THIS.jpg',quality=93,subsampling=0)
