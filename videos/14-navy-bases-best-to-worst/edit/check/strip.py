# strip.py EDIT_DIR BUILD_DIR OUTNAME FROM TO : four moments (8, 36, 64, 93 %) of every finished shot, 24 shots a sheet -> BUILD_DIR/OUTNAME_1.jpg ...
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
edit, b, out, a, z = sys.argv[1:6]; sys.path.insert(0, edit); os.chdir(edit); import timeline14 as T
SH = T.build()['shots']; W, H = 240, 135; f = lambda x: f'{int(x // 60)}:{x % 60:04.1f}'; font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
def four(i):
    p = os.path.join(b, 'shots', f'{i:03d}.mp4')
    if not os.path.exists(p + '.ok'): return None
    n = int(round(SH[i]['t1'] * T.FPS)) - int(round(SH[i]['t0'] * T.FPS)); pk = [int(n * q) for q in (.08, .36, .64, .93)]
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '1', '-i', p, '-vf', "select='" + '+'.join(f'eq(n,{k})' for k in pk) + f"',scale={W}:{H}:flags=area", '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return [Image.frombytes('RGB', (W, H), raw[k * W * H * 3:(k + 1) * W * H * 3]) for k in range(len(raw) // (W * H * 3))]
todo = [int(v) for v in a.split(',')] if ',' in a else [i for i in range(int(a), min(int(z), len(SH)))]          # FROM may also be a list: 3,5,9 0
with ThreadPoolExecutor(3) as ex: res = dict(zip(todo, ex.map(four, todo)))
todo = [i for i in todo if res[i]]; sheets = 0
for k in range(0, len(todo), 24):
    grp = todo[k:k + 24]; rows = (len(grp) + 1) // 2; s = Image.new('RGB', (8 * W + 12, rows * (H + 4)), (20, 20, 20)); d = ImageDraw.Draw(s)
    for j, i in enumerate(grp):
        x0 = (j % 2) * (4 * W + 12); y0 = (j // 2) * (H + 4)
        for q, im in enumerate(res[i]): s.paste(im, (x0 + q * W, y0))
        t = f"{i}  {f(SH[i]['t0'])}  {(SH[i].get('q') or {}).get('reel', '')}  {SH[i]['kind']}"; d.rectangle((x0, y0, x0 + 9 * len(t), y0 + 16), fill=(0, 0, 0)); d.text((x0 + 3, y0), t, font=font, fill=(255, 225, 60))
    sheets += 1; s.save(os.path.join(b, f'{out}_{sheets}.jpg'), quality=88)
print(len(todo), 'shots on', sheets, 'sheets')
