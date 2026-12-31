"""The thumbnail of Video 13, new one: WELCOME ABOARD.   python3 -B edit/thumb13b.py [folder with cv2]
The picture is made with ChatGPT (prompt: thumbnail/ChatGPT thumbnail prompt - video 13.txt). The sailor is an invented man, so no "REAL FOOTAGE" and no ship's name on it.
Corrected here after our film of the crew of USS Pyro, December 1965: the hat sits low and level, no long curls on the forehead, a white T-shirt under the jumper. Then the bar and the words."""
import sys, os
if len(sys.argv) > 1: sys.path.insert(0, sys.argv[1])
import cv2, numpy as np                                                        # package opencv-python-headless
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); D = HERE + '/../thumbnail/'; OUT = D + 'thumbnail_video13_NEW_USE_THIS.jpg'
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL, WHITE, RED = (255, 206, 38), (248, 246, 241), (196, 22, 24); BAR = 214; ZOOM = 1.07
TH,SC,DX,DY=12.5,1.03,-4,4
im=np.asarray(Image.open(D+'chatgpt_picture_video13.webp').convert('RGB').resize((1920,1081),Image.LANCZOS))[:1080].astype(np.float32); H,W=im.shape[:2]; blur=lambda a,r: cv2.GaussianBlur(a.astype(np.float32),(0,0),r)
def poly(pts,soft=0,up=4):
    q=Image.new('L',(W*2,H*2),0); ImageDraw.Draw(q).polygon([(x*2,y*2) for x,y in pts],fill=255); a=np.asarray(q.resize((W,H),Image.BOX)).astype(np.float32)/255; return blur(a,soft) if soft else a
v=lambda x,y:(1040+x/2,200+y/2)                       # place in the enlarged view -> place in the picture
rng=np.random.default_rng(5); gr=blur(rng.normal(0,1,(H,W)),.8); gr/=gr.std(); gs=blur(rng.normal(0,1,(H,W)),1.6); gs/=gs.std()
hat=np.maximum(np.asarray(Image.open(D+'chatgpt_picture_video13_hat_mask.png').convert('L')).astype(np.float32)/255,np.maximum(poly([(1151,325),(1152,352),(1155,363),(1172,367),(1192,361),(1205,340)]),poly([(1510,450),(1524,481),(1529,484),(1533,470),(1537,450)])))
# ---- sky without a head in front of it
Y,X=np.mgrid[0:H,0:W].astype(np.float32); x=X/W; y=Y/H; T=np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,y**3,x*y*y],-1); sk=np.zeros((H,W),bool); sk[4:330,1000:1900]=True; sk[330:440,1000:1090]=True; sk[250:395,1600:1650]=True; sk&=~(blur(hat,14)>.002); sk&=(im[...,2]-im[...,0]>60)
A=T[sk]; sky=np.stack([(T@np.linalg.lstsq(A,im[...,c][sk],rcond=None)[0]) for c in range(3)],-1); res=(im-sky)[sk]; sky+=gr[...,None]*res.std()*.8
B=im.copy(); old=np.clip(blur(cv2.dilate(hat,np.ones((9,9))),1.2)*1.3,0,1)*(1-np.clip(poly([(1300,470),(1500,470),(1522,488),(1522,600),(1300,600)],1),0,1)); B=B*(1-old[...,None])+sky*old[...,None]
back=np.clip(poly([(1525,420),(1560,420),(1560,470),(1546,494),(1529,512),(1527,480)],1.0),0,1)[...,None]; B=B*(1-back)+sky*back
# ---- curls in front of the forehead
off=46; sh=np.roll(im,(6,off),(0,1)); low=np.where((Y<450)[...,None],sky,sh); front=[(1141,496),(1141.5,480),(1143,464),(1147,446),(1152,430)]
s=np.clip(poly([(1090,350),(1200,340),(1200,430)]+front[::-1]+[(1118,492),(1090,470)],1.0),0,1)[...,None]; B=B*(1-s)+low*s
# ---- forehead without hair: skin grows up from below, column by column, with the light of the forehead
skin=im.copy(); base=blur(im,3.2); y0=430
line=lambda X_: np.interp(X_,[1141,1165,1185,1210,1240,1270,1300,1330],[492,490,478,470,463,464,470,478])     # below this line the skin is free of hair
for xx in range(1138,1332):
    l=int(line(xx)); col=base[l+3:l+9,max(1143,xx)].mean(0); n=l-y0; k=np.linspace(0,1,n)[:,None]; skin[y0:l,xx]=col*(.93+.07*k)
sm=skin.copy(); sm[y0:500,1138:1332]=cv2.GaussianBlur(skin[y0:500,1138:1332],(0,0),4.5); tex=(im-base)[498:498+34,1165:1165+150]; tx=np.tile(tex,(3,2,1))[:70,:194]; sm[y0:500,1138:1332]+=tx*.75+gr[y0:500,1138:1332,None]*1.2
wob=np.interp(np.arange(H),[430,450,470,490,520],[1296,1300,1308,1322,1345])[:,None]+gs*2.2; hl=np.clip((wob-X)/7+.5,0,1); up=np.clip((line(X)[...]-Y)/9+.5,0,1) if True else 0
f=np.clip(poly([(1141,500)]+front[1:]+[(1350,430),(1350,500)],.9),0,1)*up*hl; B=B*(1-f[...,None])+sm*f[...,None]
# ---- the hat, lower and level, with its lower edge where the hair had hidden it
P=(1527.,480.); t=np.deg2rad(TH); R=np.float32([[np.cos(t)*SC,np.sin(t)*SC,0],[-np.sin(t)*SC,np.cos(t)*SC,0]]); R[:,2]=np.float32([P[0]+DX,P[1]+DY])-R[:,:2]@np.float32(P)
hm=cv2.erode(hat,cv2.getStructuringElement(2,(5,5))); u8=np.clip(im,0,255).astype(np.uint8); w=(slice(200,520),slice(1100,1640)); g=(hm[w]<.5).astype(np.uint8)*255; src=im.copy(); src[w]=np.where((g>0)[...,None],cv2.inpaint(u8[w],g,5,cv2.INPAINT_NS).astype(np.float32),src[w])
h2=cv2.warpAffine(src,R,(W,H),flags=cv2.INTER_CUBIC); m2=cv2.warpAffine(hm,R,(W,H),flags=cv2.INTER_LINEAR)
hem=[v(158,470),v(166,488),v(178,494),v(240,489),v(330,482),v(430,474),v(520,467),v(600,463),v(655,462),v(700,467)]
add=poly(hem+[v(700,436),v(600,424),v(500,420),v(400,422),v(330,428),v(250,440),v(185,446)]); cloth=np.roll(h2,(29,2),(0,1)); need=np.clip(blur(add,1.6)*np.clip((Y-blur(np.interp(X,*zip(*[v(158,446),v(250,440),v(330,428),v(400,422),v(500,420),v(600,424),v(700,438)])),1))/5,0,1),0,1); need=np.maximum(need,np.clip(add-m2,0,1)); fade=np.clip((v(705,0)[0]-X)/16,0,1); need*=fade
h2=h2*(1-need[...,None])+cloth*need[...,None]; m3=np.clip(np.maximum(m2,add),0,1)
band=np.clip(m3-np.roll(m3,(-6,0),(0,1)),0,1)-np.clip(m3-np.roll(m3,(-3,0),(0,1)),0,1); h2*=(1-.16*np.clip(blur(np.clip(band,0,1),.9),0,1)*fade)[...,None]
edge=np.clip(m3-np.roll(m3,(-5,0),(0,1)),0,1); front_only=np.clip((1385-X)/30,0,1); h2*=(1-.20*blur(edge,1.6)*front_only)[...,None]; m3=np.clip(blur(m3,.75),0,1)
sd=np.clip(blur(np.roll(m3,(13,2),(0,1)),5),0,1)*(1-m3); head=np.clip(blur(((X>1141)&(X<1526)&(Y>430)).astype(np.float32),1.2),0,1); B*=(1-.50*sd*head)[...,None]
O=np.clip(B*(1-m3[...,None])+h2*m3[...,None],0,255)
# ---- white T-shirt under the jumper, as on every sailor of the USS Pyro in our film of 1965; its light is the light of the skin that was there
c2=lambda x,y:((900+x/2)*1.14833,(200+y/2)*1.14833)
def bez(p0,p1,p2,n=40): return [((1-k)**2*p0[0]+2*k*(1-k)*p1[0]+k*k*p2[0],(1-k)**2*p0[1]+2*k*(1-k)*p1[1]+k*k*p2[1]) for k in np.linspace(0,1,n)]
def shirt(low): return bez(c2(500,1000+low),c2(705,1190+low),c2(905,905+low))
sides=[c2(905,850),c2(868,953),c2(838,1040),c2(803,1150),c2(772,1240),c2(757,1262),c2(712,1270),c2(690,1262),c2(652,1212),c2(604,1148),c2(545,1062),c2(505,1000)]
V=poly(sides); top=poly(shirt(0)+[c2(905,1400),c2(500,1400)]); skn=((O[...,0]-O[...,2]>26)&((O@np.float32([.299,.587,.114]))>70)).astype(np.float32); wide=cv2.dilate(V,cv2.getStructuringElement(2,(31,31)))*poly([c2(480,1000),c2(930,800),c2(930,1300),c2(480,1300)]); V=np.maximum(V,cv2.morphologyEx(cv2.dilate(skn*wide,np.ones((3,3))),cv2.MORPH_CLOSE,np.ones((5,5))))
ts=V*top; lum=blur(O@np.float32([.299,.587,.114]),7); L0=np.percentile(lum[ts>.9],80); g_=np.clip((lum/L0),.35,1.12)**.55
white=np.stack([g_*c for c in (232,233,236)],-1); cool=np.clip(1-g_,0,1)[...,None]; white=white*(1-cool*np.float32([.18,.10,0])); fold=blur(rng.normal(0,1,(H,W)),9); fold/=fold.std(); white*=(1+.022*fold)[...,None]; white+=gr[...,None]*2.2+gs[...,None]*1.2
rib=top*(1-poly(shirt(30)+[c2(905,1400),c2(500,1400)])); seam=poly(shirt(28)+[c2(905,1400),c2(500,1400)])*(1-poly(shirt(34)+[c2(905,1400),c2(500,1400)])); white*=(1+.035*rib-.17*blur(seam,.8))[...,None]
rim=poly(shirt(0)+[c2(905,1400),c2(500,1400)])*(1-poly(shirt(5)+[c2(905,1400),c2(500,1400)])); white*=(1-.06*rim)[...,None]
con=np.clip(blur(np.roll(top,(-5,0),(0,1)),3.4)-top,0,1)*V; O*=(1-.42*con)[...,None]; inn=np.clip(blur(1-V,4.5)*1.0,0,1)*ts; white*=(1-.55*inn)[...,None]
q=np.clip(blur(ts,.75),0,1)[...,None]; O=np.clip(O*(1-q)+white*q,0,255)
# ---- a little closer, a little more light and colour, then the bar and the words
w, h = round(W / ZOOM), round(H / ZOOM); x0, y0 = round((W - w) * .55), H - h; q = cv2.resize(O[y0:y0 + h, x0:x0 + w].astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / 255; q = np.clip(q, 0, 1)
q = q - .16 * np.sin(2 * np.pi * q) / (2 * np.pi); m = (q @ np.float32([.299, .587, .114]))[..., None]; q = np.clip(m + (q - m) * 1.12, 0, 1); q = np.clip(q + .45 * (q - blur(q, 1.8)) + .10 * (q - blur(q, 22)), 0, 1)
fx, fy = (1275 - x0) * ZOOM, (600 - y0) * ZOOM; q = np.clip(q * (1 + .10 * np.exp(-(((X - fx) / 190) ** 2 + ((Y - fy) / 190) ** 2)))[..., None], 0, 1)
def words(parts, w, h):
    f = ImageFont.truetype(BLACK, 300); L = Image.new('RGBA', (int(sum(f.getlength(t) for t, _ in parts)) + 200, 460), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = 50
    for t, c in parts: d.text((x, 40), t, font=f, fill=c); x += f.getlength(t)
    L = L.crop(L.getbbox()); k = min(w / L.width, h / L.height); return L.resize((round(min(w, L.width * k * 1.10)), round(L.height * k)), Image.LANCZOS)
p = Image.fromarray((q * 255).round().astype(np.uint8)); d = ImageDraw.Draw(p); d.rectangle((0, 0, W, BAR - 1), fill=RED); t = words([('WELCOME ', WHITE), ('ABOARD', YEL)], 1810, 168); p.paste(t, ((W - t.width) // 2, (BAR - t.height) // 2), t)
p.save(OUT, quality=93, subsampling=0, optimize=True); print(OUT, p.size, os.path.getsize(OUT) // 1024, 'KB')
