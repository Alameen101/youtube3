# Sound for the style sample: voice part 01 plus synthesised effects at the picture cues.
# Usage: python3 sample4_audio.py BUILD_DIR   (needs BUILD/sample_cues.json from sample4.py)
import os, sys, json, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sfx4 as X
B = sys.argv[1]; C = json.load(open(os.path.join(B, 'sample_cues.json')))
SR = X.SR; END = C['end']
v = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(VID, 'media', 'audio', '01.mp3'), '-t', str(END),
                    '-af', 'loudnorm=I=-16:TP=-2:LRA=7', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
voice = np.frombuffer(v, np.float32).astype(np.float64)
n = int(END * SR); fx = np.zeros(n)
voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]
# low hum under the cold open and under the ice
dr = X.drone(END); g = np.ones(n) * 0.045
t = np.arange(n) / SR
g *= np.clip(t / 2.5, 0, 1) * np.clip((END - t) / 1.5, 0, 1)
fx += dr * g
# typewriter date line: 25 characters at 14 per second from 0.5 s (spaces silent)
line = '06 MAY 1986' + 'NORTH POLE  90 N'
for i, ch in enumerate(line):
    if ch != ' ': X.place(fx, X.click(), C['type0'] + i / 14, 0.10)
X.place(fx, X.crack(), C['crack'] - 0.03, 0.55)
X.place(fx, X.hit(), C['second'] - 0.12, 0.22)
X.place(fx, X.hit(), C['third'], 0.22)
for b in C['blips']: X.place(fx, X.ping(1180), b, 0.20)
X.place(fx, X.hit(), C['largest'] - 0.08, 0.32)
X.place(fx, X.ping(880), C['ring'], 0.22)
X.place(fx, X.ping(1180), C['wash'], 0.20)
# file card typing: 'PROJECT 941' + 'NATO NAME:' at 12 per second from file + 0.4
card = 'PROJECT 941' + 'NATO NAME:'
for i, ch in enumerate(card):
    if ch != ' ': X.place(fx, X.click(), C['file'] + 0.4 + i / 12, 0.10)
X.place(fx, X.thud(), C['stamp'], 0.55)
mix = voice + fx
out = os.path.join(B, 'sample_mix.wav')
p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    '-af', 'alimiter=limit=0.89:attack=3:release=60', '-c:a', 'pcm_s16le', out], input=mix.astype(np.float64).tobytes())
print('audio', out)
