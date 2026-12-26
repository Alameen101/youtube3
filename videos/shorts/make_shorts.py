"""Cut vertical Shorts (1080x1920) from finished long videos.

Layout: blurred, darkened copy of the frame as background; the 16:9 video full
width in the middle; a two-line hook title at the top; big captions below,
taken from the video's subtitle file; a 2-second end card pointing to the full
video.

Usage: python3 make_shorts.py OUT_DIR [short_id ...]
Source MP4 paths are set in SOURCES (the finished renders).
"""
import re, subprocess, sys, os

SCRATCH = '/tmp/claude-0/-home-user-youtube3/e25dbb8c-31ee-5f8b-91f1-07105f4c65bc/scratchpad/'
HERE = os.path.dirname(os.path.abspath(__file__))
VIDEOS = os.path.dirname(HERE)
SOURCES = {
    'v2': (SCRATCH + 'SR-71 Blackbird - video 2 (final).mp4', VIDEOS + '/02-sr71-blackbird/subtitles.en.srt'),
    'v3': (SCRATCH + 'What Was Waiting in Cuba - video 3 (final).mp4', VIDEOS + '/03-cuba-invasion-what-if/subtitles.en.srt'),
    'v4': (SCRATCH + 'build4/Typhoon - video 4 (final).mp4', VIDEOS + '/04-typhoon-under-the-ice/subtitles.en.srt'),
    'v5': (SCRATCH + 'build5/NORAD Santa - video 5 (final).mp4', VIDEOS + '/05-norad-tracks-santa/subtitles.en.srt'),
}
TAIL = 3.0          # end card length, seconds
FG_Y = 640          # top of the 16:9 picture
# cut a Short earlier than usual (source time, seconds) so the end card doesn't freeze on a crossfade
END_AT = {'s03_leaked_fuel': 291.6}

# id, source, first caption (starts with), last caption (starts with), title line 1, title line 2,
# optional end-card question (the half of the story the Short leaves out)
SHORTS = [
    ('s01_outran_missiles', 'v2', 'Sixteen miles above', 'no jet that has ever',
     'IT OUTRAN', 'EVERY MISSILE'),
    ('s02_soviet_titanium', 'v2', 'To understand the Blackbird', 'from one of the world',
     'SR-71: BUILT WITH', 'SOVIET TITANIUM'),
    ('s03_leaked_fuel', 'v2', 'The heat did something else', 'and climbed back up',
     'THE SPY PLANE THAT', 'LEAKED BY DESIGN'),
    ('s04_generals_never_knew', 'v3', 'Saturday, the twenty-seventh', 'The Americans would not learn',
     "WHAT KENNEDY'S GENERALS", 'NEVER KNEW'),
    ('s05_warheads_missed', 'v3', 'But two important things', 'not once, in all',
     'THEY NEVER FOUND', 'THE WARHEADS'),
    ('s06_b59', 'v3', 'At the beginning of October, four', 'surrounded by American',
     'THE SUBMARINE THAT', 'ALMOST FIRED'),
    ('s07_under_this_ice', 'v4', 'The sixth of May', 'NATO gave it another name',
     'WHAT WAS HIDING', 'UNDER THIS ICE'),
    ('s08_cia_predicted_eight', 'v4', 'From space, a submarine', 'And it made a prediction',
     "THE CIA'S SECRET", 'TYPHOON PREDICTION', 'DID IT COME TRUE?'),
    ('s09_santa_cold_war_call', 'v5', 'Every Christmas Eve', 'But the newspapers of 1955 tell',
     'WHY NORAD', 'TRACKS SANTA', 'WHAT REALLY HAPPENED?'),
    ('s10_colonels_real_answer', 'v5', 'The first call came', 'It was a Soviet bomber',
     "THE COLONEL'S REAL", 'ANSWER, 1955', 'SO WHICH STORY IS TRUE?'),
    ('s11_santa_on_radar_map', 'v5', 'Back in the operations centre', 'who do not believe in Christmas',
     'SANTA ON THE', 'COLD WAR MAP', 'WHAT HAPPENED NEXT?'),
]


def ts(s):
    h, m, r = s.split(':'); sec, ms = r.split(',')
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def read_srt(path):
    out = []
    for b in open(path, encoding='utf-8').read().strip().split('\n\n'):
        l = b.split('\n')
        a, z = l[1].split(' --> ')
        out.append((ts(a), ts(z), ' '.join(l[2:]).strip()))
    return out


def asst(t):
    t = max(t, 0)
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


def chunks(text, a, z):
    """Split one subtitle line into short caption chunks (about 3-4 words), timed by length."""
    import math
    out_groups = []
    for part in re.split(r'(?<=[.,:;?!])\s+', text):
        w = part.split()
        if not w: continue
        n = max(1, math.ceil(len(w) / 4))
        if len(part) > 24 * n: n += 1
        size = math.ceil(len(w) / n)
        out_groups += [w[k:k + size] for k in range(0, len(w), size)]
    # never leave a single short word on its own
    merged = []
    for g in out_groups:
        if merged and len(g) == 1 and len(merged[-1]) <= 3:
            merged[-1] = merged[-1] + g
        else:
            merged.append(g)
    total = sum(len(' '.join(g)) + 2 for g in merged)
    t, out = a, []
    for g in merged:
        d = (z - a) * (len(' '.join(g)) + 2) / total
        out.append((t, t + d, ' '.join(g)))
        t += d
    return out


def esc(s):
    return s.replace('{', '(').replace('}', ')').replace('\n', ' ')


def build(sid, src, first, last, t1, t2, *rest):
    outdir = rest[-1]
    question = rest[0] if len(rest) > 1 else None
    mp4, srt = SOURCES[src]
    subs = read_srt(srt)
    i0 = next(i for i, s in enumerate(subs) if s[2].startswith(first))
    i1 = next(i for i, s in enumerate(subs) if i >= i0 and s[2].startswith(last))
    start = max(subs[i0][0] - 0.25, 0)
    nxt = subs[i1 + 1][0] if i1 + 1 < len(subs) else subs[i1][1] + 1
    end = min(subs[i1][1] + 0.45, nxt - 0.1)
    end = min(end, END_AT.get(sid, end))
    dur = end - start
    ass = [
        '[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 0', '',
        '[V4+ Styles]',
        'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, '
        'Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
        'Style: T1,Inter Display Black,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,4,2,50,50,1340,1',
        'Style: Cap,Inter Display ExtraBold,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,3,8,60,60,1360,1',
        'Style: End,Inter Display Black,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1',
        'Style: Q,Inter Display Black,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1',
        'Style: Small,Inter Display ExtraBold,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,1,5,2,5,60,60,0,1',
        'Style: Sub,Inter Display Black,84,&H00FFFFFF,&H00FFFFFF,&H002020D0,&H002020D0,0,0,0,0,100,100,2,0,3,22,0,5,60,60,0,1',
        '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
        f'Dialogue: 0,{asst(0)},{asst(dur)},T1,,0,0,0,,{esc(t1)}\\N{{\\c&H3030E0&}}{esc(t2)}',
    ]
    for a, z, text in subs[i0:i1 + 1]:
        a, z = a - start, min(z, end) - start
        for ca, cz, ct in chunks(text, a, z):
            ass.append(f'Dialogue: 1,{asst(ca)},{asst(cz)},Cap,,0,0,0,,{esc(ct)}')
    e0, e1 = asst(dur), asst(dur + TAIL)
    if question:
        ass.append(f'Dialogue: 2,{e0},{e1},Q,,0,0,0,,{{\\pos(540,1400)\\fad(150,0)}}{esc(question)}')
        ass.append(f'Dialogue: 2,{e0},{e1},Small,,0,0,0,,{{\\pos(540,1540)\\fad(150,0)}}FULL STORY ON THE CHANNEL')
    else:
        ass.append(f'Dialogue: 2,{e0},{e1},End,,0,0,0,,{{\\pos(540,1460)\\fad(150,0)}}FULL STORY\\N{{\\c&H3030E0&}}ON THE CHANNEL')
    ass.append(f'Dialogue: 3,{asst(dur + 0.4)},{e1},Sub,,0,0,0,,{{\\pos(540,1730)\\fad(150,0)}}SUBSCRIBE')
    assf = os.path.join(outdir, sid + '.ass')
    open(assf, 'w', encoding='utf-8').write('\n'.join(ass) + '\n')
    out = os.path.join(outdir, sid + '.mp4')
    fc = (f'[0:v]split[a][b];'
          f'[a]scale=-2:1920,crop=1080:1920,gblur=sigma=28,eq=brightness=-0.22:saturation=0.75,drawbox=x=0:y=0:w=iw:h=ih:color=black@0.35:t=fill[bg];'
          f'[b]scale=1080:-2[fg];'
          f'[bg][fg]overlay=0:{FG_Y},tpad=stop_mode=clone:stop_duration={TAIL},'
          f"ass='{assf}':fontsdir=/usr/share/fonts/opentype/inter[v];"
          f'[0:a]afade=t=in:d=0.12,afade=t=out:st={dur - 0.35:.2f}:d=0.35,apad=pad_dur={TAIL}[au]')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{start:.2f}', '-t', f'{dur:.2f}', '-i', mp4,
           '-filter_complex', fc, '-map', '[v]', '-map', '[au]', '-t', f'{dur + TAIL:.2f}',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
           '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print(f'{sid}: {start:.2f}-{end:.2f} ({dur + TAIL:.1f} s) -> {out}')


if __name__ == '__main__':
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    want = set(sys.argv[2:])
    for s in SHORTS:
        if not want or s[0] in want:
            build(*s, outdir)
