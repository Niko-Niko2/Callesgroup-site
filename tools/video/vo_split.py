# Cut the one-take ElevenLabs narration into vo/<line>.wav using silencedetect on the actual file.
# usage: python3 vo_split.py take.mp3   (expects exactly 11 spoken lines, in timeline.js VO order)
import sys, os, re, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.loads(re.sub(r'^\s*window\.TL\s*=', '', open(f'{HERE}/timeline.js').read()).strip().rstrip(';'))
names = list(T['VO'].keys()); src = sys.argv[1]
out = subprocess.run(['ffmpeg', '-i', src, '-af', 'silencedetect=n=-40dB:d=0.45', '-f', 'null', '-'], capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]; ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
dur = float(re.search(r'Duration: (\d+):(\d+):([\d.]+)', out).group(3)) + 60 * int(re.search(r'Duration: (\d+):(\d+):', out).group(2))
segs = []; cur = 0.0
for s, e in zip(starts, ends):
    if s > cur + 0.15: segs.append((cur, s))
    cur = e
if dur > cur + 0.15: segs.append((cur, dur))
print(len(segs), 'segments:', [(round(a, 2), round(b, 2)) for a, b in segs])
assert len(segs) == len(names), 'segment count mismatch; adjust silencedetect d='
os.makedirs(f'{HERE}/vo', exist_ok=True)
for n, (a, b) in zip(names, segs):
    a = max(0, a - 0.06); b = b + 0.08
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(a), '-to', str(b), '-i', src, '-af',
                    'afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse,aresample=44100', '-ac', '1', '-c:a', 'pcm_s16le', f'{HERE}/vo/{n}.wav'], check=True)
    print(n, round(b - a, 2))
