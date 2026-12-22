"""Audio mix for the Santa reel. Usage: mix.py <audio_dir> <out.wav>"""
import subprocess, sys
import numpy as np
SR, DUR = 48000, 19.5
D, OUT = sys.argv[1], sys.argv[2]
N = int(SR * DUR)

def load(f, af='anull', a=0, b=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', f'{D}/{f}.mp3', '-af', af, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return x[int(a * SR):int(b * SR) if b else None].copy()

def fade(x, i=.008, o=.03):
    n, m = int(i * SR), int(o * SR)
    x[:n] *= np.linspace(0, 1, n)[:, None]; x[-m:] *= np.linspace(1, 0, m)[:, None]
    return x

def put(bus, x, t, g=1.0):
    s = int(t * SR); o = max(0, -s); s = max(s, 0); n = min(len(x) - o, N - s)
    if n > 0: bus[s:s + n] += x[o:o + n] * g

voice, santa, sfx, music = (np.zeros((N, 2), np.float32) for _ in range(4))
CH = 'highpass=f=75,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.4:g=3,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2'
norm = lambda x, p: x / np.abs(x).max() * p
put(voice, norm(fade(load('vo1', CH)), .62), .4)
put(voice, norm(fade(load('cta', CH)), .60), 16.95)
RV = CH + ',equalizer=f=140:t=q:w=1:g=3,apad=pad_dur=1.2,aecho=0.85:0.6:60|110|190|310:0.28|0.2|0.13|0.08'
# "Ho" slices: the long third Ho of each take, one per bar hit
def ho(take, a, b, rate=1.0):
    af = f'atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-.06}:d=0.06'
    if rate != 1: af += f',asetrate=44100*{rate},aresample=48000'
    return norm(fade(load(take, 'aresample=44100,' + af + ',' + RV)), .72)
put(santa, ho('h1', .73, 1.55), 10.88)
put(santa, ho('h2', .73, 1.45, .97), 11.88)
put(santa, ho('h1', .73, 1.55, .92), 12.87)
put(santa, ho('h2', 1.66, 4.56), 13.95, .95)

# music: intro groove, main drop at 4 s, final hit at 18 s
xf = .02
for a, b, t in [(10, 14, 0), (18, 26, 4), (28, 35.5, 12)]:
    m = load('music', a=max(a - xf / 2, 0), b=b + xf / 2); put(music, fade(m, xf, xf), t - xf / 2)

# sfx, aligned on their peaks
boom, wh = load('boom'), load('whoosh')
for t, g in [(0, .35), (4, .8), (9, .7), (14, .7), (18, .45)]: put(sfx, boom, t - .4, g)
for t, g in [(2, .45), (4, .5), (5, .4), (6, .4), (7, .5), (9, .55), (11, .4), (14, .5)]: put(sfx, wh, t - .7, g)
rng = np.random.default_rng(5)
def bell():
    t = np.arange(int(.35 * SR)) / SR; o = np.zeros((len(t), 2))
    for _ in range(14):
        f, d, dl, p = rng.uniform(3800, 9500), rng.uniform(14, 30), rng.uniform(0, .03), rng.uniform(.2, .8)
        s = np.where(t > dl, np.sin(2 * np.pi * f * t) * np.exp(-d * np.maximum(t - dl, 0)), 0)
        o += np.stack([s * (1 - p), s * p], 1)
    return (o / 14).astype(np.float32)
for k in np.arange(0, 18, .25):
    if k < 2 or 11 <= k < 14: put(sfx, bell(), k, .42 if k % .5 == 0 else .24)

# duck music under speech
key = np.abs(voice).max(1) + np.abs(santa).max(1)
w = int(.12 * SR); c = np.cumsum(np.pad(key, (w, w))); env = (c[2 * w:] - c[:-2 * w])[:N] / (2 * w)
g = 1 - .58 * np.clip(env / .06, 0, 1)
mix = music * .62 * g[:, None] + sfx * .5 * (.55 + .45 * g[:, None]) + voice * 1.15 + santa
mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
raw = np.clip(mix * .5, -1, 1).astype(np.float32).tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af',
    'loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000', '-t', str(DUR), OUT], input=raw, check=True)
