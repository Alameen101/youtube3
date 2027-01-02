# Builds the master audio: the six voice files placed on the timeline, each levelled to
# the same loudness, plus a soft low "boom" (synthesised, no music) on the title and each chapter.
# Final mix is limited to -1.5 dBTP at about -14 LUFS.  Usage: python3 audio.py BUILD_DIR
import json, os, re, subprocess, sys
BUILD = sys.argv[1]
TL = json.load(open(os.path.join(BUILD, 'timeline.json')))
END = TL['end']; TARGET = -14.0

def loudness(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])

# boom: a falling sine thump plus a little low rumble
boom = os.path.join(BUILD, 'boom.wav')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i',
                "aevalsrc=exprs='0.85*sin(2*PI*(42*t+(70/5)*(1-exp(-5*t))))*exp(-1.7*t)':s=48000:d=3.5",
                '-f', 'lavfi', '-i', "aevalsrc=exprs='(random(0)*2-1)*exp(-2.5*t)':s=48000:d=3.5",
                '-filter_complex', '[1]lowpass=f=180,lowpass=f=180,volume=0.6[n];[0][n]amix=inputs=2:normalize=0,'
                'afade=t=in:d=0.01,afade=t=out:st=2.6:d=0.9,aformat=channel_layouts=stereo', boom], check=True)

ins, chains, labels = [], [], []
for k, a in enumerate(TL['audio']):
    g = TARGET - loudness(a['file'])
    ins += ['-i', a['file']]
    ms = int(round(a['start'] * 1000))
    chains.append(f'[{k}]aresample=48000,aformat=channel_layouts=stereo,volume={g:.2f}dB,adelay={ms}|{ms}[v{k}]')
    labels.append(f'[v{k}]')
    print('voice', k + 1, 'gain', round(g, 2), 'dB')
n = len(TL['audio'])
for j, b in enumerate(TL['booms']):
    ins += ['-i', boom]
    ms = int(round(b['t'] * 1000))
    vol = -9 if b['gain'] >= 1 else -15
    chains.append(f'[{n + j}]volume={vol}dB,adelay={ms}|{ms}[b{j}]')
    labels.append(f'[b{j}]')
fc = ';'.join(chains) + ';' + ''.join(labels) + f'amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{END},' \
     'alimiter=limit=0.84:attack=5:release=60:level=disabled[out]'
out = os.path.join(BUILD, 'master.wav')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[out]', '-ar', '48000', out], check=True)
print('master', round(loudness(out), 1), 'LUFS')
