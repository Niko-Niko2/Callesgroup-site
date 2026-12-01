"""The intro video's soundtrack (tools/video/build/audio.wav). 100 bpm, one bar = 2.4 s; the timed sounds match seek() in gen.py."""
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
SR = 44100; DUR = 40.8; N = int(SR * DUR); BEAT = 0.6; BAR = 2.4
rng = np.random.default_rng(11)
dry = np.zeros((N, 2)); wet = np.zeros((N, 2))
def add(buf, sig, t0, pan=0.0, amp=1.0):
    i = int(t0 * SR); n = min(len(sig), N - i)
    if n <= 0 or i < 0: return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + n, 0] += sig[:n] * amp * l; buf[i:i + n, 1] += sig[:n] * amp * r
def pluck(f, dur=1.2, bright=0.3, dec=5.0):
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * f * t) + bright * np.sin(4 * np.pi * f * t) * np.exp(-t * 7) + 0.1 * np.sin(6 * np.pi * f * t) * np.exp(-t * 12)
    return s * np.exp(-t * dec) * np.minimum(1, t / 0.004)
def pad(freqs, dur, attack=0.5, release=0.9):
    t = np.arange(int(dur * SR)) / SR; out = np.zeros((len(t), 2))
    for f in freqs:
        for ch, det in ((0, 0.998), (1, 1.002)):
            ph = rng.uniform(0, 6.28)
            for h, a in ((1, 1.0), (2, 0.28), (3, 0.10)):
                out[:, ch] += a * np.sin(2 * np.pi * f * det * h * t + ph * h)
    e = np.minimum(1, t / attack) * np.minimum(1, (dur - t) / release); e = e * e * (3 - 2 * e)
    return out * e[:, None] / len(freqs)
def addst(buf, sig, t0, amp=1.0):
    i = max(0, int(t0 * SR)); n = min(len(sig), N - i); buf[i:i + n] += sig[:n] * amp
def kick(f0=110, f1=46, dur=0.45):
    t = np.arange(int(dur * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * np.minimum(1, t / 0.002)
def bass(f, dur=1.0):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 2.6) * np.minimum(1, t / 0.008) * np.minimum(1, (dur - t) / 0.05)
def noise(dur, lo, hi, dec):
    n = int(dur * SR); t = np.arange(n) / SR
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), rng.normal(0, 1, n)) * np.exp(-t * dec)
HAT = lambda: noise(0.08, 6000, 14000, 70); CLAP = lambda: noise(0.22, 900, 5000, 22); CLICK = lambda: noise(0.03, 2500, 9000, 160)

CH = {"Am": (110.0, [220.0, 261.63, 329.63]), "F": (87.31, [174.61, 220.0, 261.63]), "C": (130.81, [196.0, 261.63, 329.63]), "G": (98.0, [196.0, 246.94, 293.66])}
#        bar: 0     1     2    3    4    5    6    7    8     9   10   11   12   13   14   15   16
bars = ["Am", "Am", "F", "C", "G", "F", "C", "G", "Am", "F", "G", "C", "G", "F", "G", "C", "C"]
for b, name in enumerate(bars):
    t0 = b * BAR; root, tones = CH[name]; quiet = b < 3; last = b >= 15
    p = pad(tones + ([root] if quiet else []), BAR + 0.5, 0.9 if quiet else 0.35, 0.8)
    addst(dry, p, t0 - 0.1, 0.20 if quiet else 0.17); addst(wet, p, t0 - 0.1, 0.10)
    if quiet:
        for k in range(4):                                  # sparse ticking note under the problem
            s = pluck(659.25, 0.8, 0.2); add(dry, s, t0 + k * BEAT, 0.2, 0.07); add(wet, s, t0 + k * BEAT, 0.2, 0.12)
        continue
    if b == 16: continue                                    # final bar rings out
    for k in (0, 2): add(dry, kick(), t0 + k * BEAT, 0, 0.62)
    add(dry, bass(root, 1.1), t0, 0, 0.42); add(dry, bass(root, 0.5), t0 + 1.5 * BEAT, 0, 0.26); add(dry, bass(root * (1.5 if name != "G" else 1.0), 1.0), t0 + 2 * BEAT, 0, 0.34)
    if b >= 5 and not last:
        for k in range(8): add(dry, HAT(), t0 + k * BEAT / 2, 0.3, 0.05 if k % 2 else 0.03)
        for k in (1, 3): s = CLAP(); add(dry, s, t0 + k * BEAT, -0.1, 0.10); add(wet, s, t0 + k * BEAT, 0, 0.08)
    order = [0, 2, 1, 2, 0, 2, 1, 2]                        # eighth-note arpeggio an octave up
    for k in range(8 if not last else 4):
        f = tones[order[k]] * 2 * (2 if k in (3, 7) else 1)
        s = pluck(f, 0.9, 0.25); pan = -0.45 if k % 2 else 0.45
        add(dry, s, t0 + k * BEAT / 2, pan, 0.085); add(wet, s, t0 + k * BEAT / 2, pan, 0.07)

# moments synced to picture
for i in range(14): add(dry, CLICK(), 0.3 + i / 16, 0.4, 0.05)                      # typing the search
add(dry, kick(70, 38, 0.9), 3.0, 0, 0.45)                                            # "call the next guy"
add(dry, kick(60, 34, 1.6), 4.8, 0, 0.55); add(wet, kick(60, 34, 1.0), 4.8, 0, 0.2)   # "losing jobs"
sw = noise(1.2, 400, 6000, 0.1) * np.linspace(0, 1, int(1.2 * SR)) ** 3; add(dry, sw, 6.0, 0, 0.07); add(wet, sw, 6.0, 0, 0.08)  # lift into the headline
for f in (523.25, 659.25, 783.99, 1046.5): s = pluck(f, 2.2, 0.3, 2.5); add(dry, s, 7.2, 0, 0.07); add(wet, s, 7.2, 0, 0.10)
for i in range(14): add(dry, CLICK(), 12.75 + i / 11, -0.4, 0.05)                    # typing the business name
for t, f in ((14.4, 783.99), (15.6, 880.0), (16.8, 1046.5)): s = pluck(f, 0.8, 0.5); add(dry, s, t, 0.5, 0.10); add(wet, s, t, 0.5, 0.10)
for t in np.arange(27.0, 28.45, 0.06): add(dry, CLICK(), t, 0, 0.035)                 # prices rolling
for f in (1046.5, 1318.5): s = pluck(f, 1.6, 0.4, 3.0); add(dry, s, 28.5, 0, 0.08); add(wet, s, 28.5, 0, 0.12)
for f in (523.25, 783.99, 1046.5): s = pluck(f, 2.0, 0.3, 2.5); add(dry, s, 37.4, 0, 0.07); add(wet, s, 37.4, 0, 0.10)

n = int(2.0 * SR); t = np.arange(n) / SR
ir = rng.normal(0, 1, (n, 2)) * np.exp(-t * 3.4)[:, None]
ir = sosfilt(butter(2, 5500, "lowpass", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
rev = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = sosfilt(butter(2, 30, "highpass", fs=SR, output="sos"), dry + 0.5 * rev, axis=0)
tt = np.arange(N) / SR; mix *= (np.minimum(1, tt / 0.03) * np.minimum(1, (DUR - tt) / 1.6))[:, None]
mix = np.tanh(mix * 1.5); mix *= 0.80 / np.abs(mix).max()
import os; HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(HERE + "/build", exist_ok=True)
wavfile.write(HERE + "/build/audio.wav", SR, (mix * 32767).astype(np.int16))
print("rms dB", round(20 * np.log10(np.sqrt((mix ** 2).mean())), 1))
