# Style sample for video 4: the first minute of part 01 in the new "declassified file" edit.
# Usage: python3 sample4.py BUILD_DIR [--stills t1,t2,...]
import os, sys, json, math, subprocess, argparse
from multiprocessing import Pool
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import look4 as L

ap = argparse.ArgumentParser(); ap.add_argument('build'); ap.add_argument('--stills', default=''); ap.add_argument('--end', type=float, default=59.6)
A = ap.parse_args(); B = A.build
LAND = os.environ.get('LAND_JSON', '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad/wa/package/land-50m.json')
IMG = lambda n: os.path.join(VID, 'media', 'images', n + '.jpg')
PHOTO = lambda n: os.path.join(VID, 'media', 'photos', n + '.jpg')
AL = json.load(open(os.path.join(HERE, 'data', 'align_01.json')))['align']
def at(word, k=1):
    """start time of the k-th occurrence of a word"""
    c = 0
    for w, s, e in AL:
        if w == word:
            c += 1
            if c == k: return s
    raise KeyError(word)
FPS = 30; END = A.end

T_CRACK = at('cracks'); T_THEN = at('then', 1); T_SECOND = at('second'); T_THIRD = at('third')
T_THREE = at('three'); T_RAY = at('ray'); T_ARCH = at('archerfish'); T_HAWK = at('hawkbill'); T_SURF = at('surfaced')
T_LOOKS = at('looks'); T_BECAUSE = at('because'); T_LARGEST = at('largest'); T_TWENTY = at('twenty')
T_REACH = at('reach'); T_STATES2 = at('states', 2); T_SOVIETS = at('soviets'); T_NINE = at('nine'); T_NATO = at('nato'); T_TYPHOON = at('typhoon')

SONAR = None
def sonar():
    global SONAR
    if SONAR is None: SONAR = L.Sonar(LAND, cx=960, cy=360, k=12.0, lon0=-75.0)
    return SONAR
POLE = None
def pole():
    global POLE
    if POLE is None: POLE = L.Sonar(LAND, cx=960, cy=560, k=34.0, lon0=-75.0, minlat=55)
    return POLE
SNOW = L.Particles()
ICEX = PHOTO('icex1986') if os.path.exists(PHOTO('icex1986')) else None

def frame(fi):
    t = fi / FPS
    grade = 'cold'
    if t < T_THEN - 0.05:                                     # the ice, typed date line
        u = t / (T_THEN - 0.05)
        img = L.camera(IMG('01_001'), L.lerp(1.03, 1.13, L.ease(u)), 0.5, 0.55)
        img = L.typewriter(img, 120, 900, ['06 MAY 1986', 'NORTH POLE  90°N'], t, 0.5, cps=14, size=44)
    elif t < T_SECOND - 0.1:                                  # sail breaks the ice: flash, shake, punch-in
        u = (t - T_THEN) / (T_SECOND - T_THEN)
        z = L.lerp(1.06, 1.12, L.ease(u)) + (0.07 * L.ease_out((t - T_CRACK) / 0.25) if t > T_CRACK else 0)
        dx, dy = L.shake(t, T_CRACK, amp=16, decay=0.4)
        img = L.camera(IMG('01_002'), z, 0.5, 0.42, dx, dy)
        img = L.flash(img, t, T_CRACK - 0.02, dur=0.2)
    elif t < T_THREE - 0.15:                                  # a second, a third: snap zoom bumps
        u = (t - T_SECOND) / (T_THREE - T_SECOND)
        bump = 0.05 * L.ease_out((t - T_THIRD) / 0.2) if t > T_THIRD else 0
        img = L.camera(IMG('01_003'), L.lerp(1.10, 1.06, L.ease(u)) + bump, L.lerp(0.25, 0.75, L.ease(u)), 0.5)
        img = L.flash(img, t, T_SECOND - 0.12, dur=0.12, peak=0.5)
    elif t < T_LOOKS - 0.3:                                   # polar sonar: three blips at the Pole
        S = pole(); img = S.frame(t)
        x, y = S.P(0, 90)
        img = S.blip(img, x - 70, y + 40, t, T_RAY - 0.1, 'USS RAY')
        img = S.blip(img, x + 60, y - 60, t, T_ARCH - 0.1, 'USS ARCHERFISH')
        img = S.blip(img, x + 30, y + 110, t, T_HAWK - 0.1, 'USS HAWKBILL')
        img = S.text(img, 90, 80, 'ARCTIC OCEAN  //  NORTH POLE', t, T_THREE - 0.1, size=34)
        img = S.text(img, 90, 128, 'SURFACED TOGETHER  6 MAY 1986', t, T_SURF, size=34, color=S.HOT)
        grade = 'none'
    elif t < T_BECAUSE - 0.1:                                 # the real 1986 photo on the desk
        if ICEX:
            img = L.desk_scene(t, T_LOOKS - 0.3, T_BECAUSE, ICEX, label=['U.S. NAVY PHOTO', '6 MAY 1986'], angle=-1.8)
        else:
            u = (t - T_LOOKS) / (T_BECAUSE - T_LOOKS)
            img = L.camera(IMG('01_003'), 1.08, L.lerp(0.8, 0.3, L.ease(u)), 0.5)
    elif t < T_LARGEST - 0.08:                                # under the ice: teal, drifting snow
        u = (t - T_BECAUSE) / (T_LARGEST - T_BECAUSE)
        img = L.camera(IMG('01_004'), L.lerp(1.04, 1.14, L.ease(u)), 0.5, L.lerp(0.35, 0.6, L.ease(u)))
        img = SNOW.draw(img, t); grade = 'teal'
    elif t < T_TWENTY - 0.1:                                  # the Typhoon, kinetic title
        u = (t - T_LARGEST) / (T_TWENTY - T_LARGEST)
        img = L.camera(IMG('01_005'), L.lerp(1.14, 1.06, L.ease_out(u)), 0.5, 0.5)
        img = L.flash(img, t, T_LARGEST - 0.08, dur=0.14, peak=0.6)
        img = L.kinetic(img, t, T_LARGEST + 0.1, 'THE LARGEST SUBMARINE', 'EVER BUILT', y=740)
    elif t < T_SOVIETS - 0.2:                                 # range ring from the Barents Sea
        S = sonar(); img = S.frame(t)
        u = L.ease((t - T_TWENTY - 0.3) / max(0.5, (T_STATES2 + 0.3) - (T_TWENTY + 0.3)))
        bx, by = S.P(40, 73)
        if u > 0: img = S.ring_km(img, 40, 73, 8300 * u)
        img = S.blip(img, bx, by, t, T_TWENTY, 'BARENTS SEA', hot=True)
        wx, wy = S.P(-77.0, 38.9)
        img = S.blip(img, wx, wy, t, T_STATES2 + 0.2, 'WASHINGTON  6,700 KM')
        img = S.text(img, 90, 80, '20 MISSILES  //  RANGE ~8,300 KM (WESTERN ESTIMATE)', t, T_TWENTY + 0.2, size=32)
        grade = 'none'
    else:                                                     # the file card: PROJECT 941 / TYPHOON
        img = L.file_scene(t, T_SOVIETS - 0.2, ['PROJECT 941', 'NATO NAME:'], stamp_text='TYPHOON', stamp_t=T_TYPHOON - 0.05,
                           sub='SOVIET BALLISTIC MISSILE SUBMARINE')
    img = L.finish(img, fi, grade)
    fade = min(1.0, t / 0.6, (END - t) / 1.0)
    if fade < 1: img = Image.blend(Image.new('RGB', img.size), img, max(0.0, fade))
    return img

def chunk(args):
    n, f0, f1 = args
    out = os.path.join(B, 'sample_chunks', f'c{n:02d}.mp4')
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-g', '60', out], stdin=subprocess.PIPE)
    for fi in range(f0, f1): p.stdin.write(frame(fi).tobytes())
    p.stdin.close(); p.wait(); return out

if __name__ == '__main__':
    if A.stills:
        os.makedirs(os.path.join(B, 'stills4'), exist_ok=True)
        for t in [float(x) for x in A.stills.split(',')]:
            frame(int(t * FPS)).save(os.path.join(B, 'stills4', f's_{t:05.1f}.jpg'), quality=86)
        sys.exit()
    os.makedirs(os.path.join(B, 'sample_chunks'), exist_ok=True)
    total = int(END * FPS); step = math.ceil(total / 8)
    jobs = [(n, f0, min(total, f0 + step)) for n, f0 in enumerate(range(0, total, step))]
    with Pool(4) as pool: outs = pool.map(chunk, jobs, chunksize=1)
    with open(os.path.join(B, 'sample_chunks', 'list.txt'), 'w') as f:
        for o in outs: f.write(f"file '{o}'\n")
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(B, 'sample_chunks', 'list.txt'),
                    '-c', 'copy', os.path.join(B, 'sample_video.mp4')], check=True)
    json.dump({'crack': T_CRACK, 'second': T_SECOND, 'third': T_THIRD, 'blips': [T_RAY - 0.1, T_ARCH - 0.1, T_HAWK - 0.1],
               'surf': T_SURF, 'desk': T_LOOKS - 0.3, 'largest': T_LARGEST, 'ring': T_TWENTY, 'wash': T_STATES2 + 0.2,
               'file': T_SOVIETS - 0.2, 'stamp': T_TYPHOON - 0.05, 'type0': 0.5, 'end': END}, open(os.path.join(B, 'sample_cues.json'), 'w'))
    print('video done')
