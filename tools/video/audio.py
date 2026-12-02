"""The intro video's soundtrack (tools/video/build/audio.wav): an upbeat 120 bpm track plus a sound for every
on-screen moment (typing, taps, the "not found" buzz, the price roll, the checks). Every time comes from timeline.py,
so the sound follows the picture. Run it after changing timeline.py. Needs numpy and scipy."""
import os, sys
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from timeline import BEAT, BAR, END, EV, SEARCH, NAME

SR = 44100; N = int(SR * END); S16 = BEAT / 4
rng = np.random.default_rng(21)
drums = np.zeros((N, 2)); music = np.zeros((N, 2)); lead = np.zeros((N, 2)); fx = np.zeros((N, 2)); wet = np.zeros((N, 2))

def add(buf, sig, t0, amp=1.0, pan=0.0):
    i = int(round(t0 * SR))
    if i < 0: sig = sig[-i:]; i = 0
    n = min(len(sig), N - i)
    if n <= 0: return
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    buf[i:i + n, 0] += sig[:n] * amp * l; buf[i:i + n, 1] += sig[:n] * amp * r
def tt(dur): return np.arange(int(dur * SR)) / SR
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def hp(x, f): return sosfilt(butter(2, f, "highpass", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
def nz(dur): return rng.normal(0, 1, int(dur * SR))

# ---------- drums ----------
def kick(dur=0.42):
    t = tt(dur); f = 48 + 110 * np.exp(-t * 32)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8.5) * np.minimum(1, t / 0.0015) + 0.25 * hp(nz(dur), 2500) * np.exp(-t * 400)
def clap():
    t = tt(0.28); e = sum(np.exp(-np.maximum(t - d, 0) * 60) * (t >= d) for d in (0, 0.011, 0.023)) * 0.5 + np.exp(-t * 16) * 0.5
    return bp(nz(0.28), 900, 6500) * e
def snare(dur=0.18):
    t = tt(dur); return (hp(nz(dur), 1500) * 0.9 + np.sin(2 * np.pi * 190 * t) * 0.6) * np.exp(-t * 26)
def chh(): t = tt(0.05); return hp(nz(0.05), 7500) * np.exp(-t * 110)
def ohh(): t = tt(0.24); return hp(nz(0.24), 6500) * np.exp(-t * 15)
def crash(dur=2.2): t = tt(dur); return hp(nz(dur), 3800) * np.exp(-t * 2.4) * np.minimum(1, t / 0.002)

# ---------- pitched ----------
def saw(f, t, harm=10, roll=1.0):
    return sum(np.sin(2 * np.pi * f * h * t) / h ** roll for h in range(1, harm + 1) if f * h < 9000)
def bass(f, dur=0.22):
    t = tt(dur); return (np.sin(2 * np.pi * f * t) + 0.9 * saw(f, t, 9, 1.15) * np.exp(-t * 7)) * np.exp(-t * 6) * np.minimum(1, t / 0.004) * np.minimum(1, (dur - t) / 0.02)
def stab(freqs, dur=0.26):
    t = tt(dur); out = np.zeros((len(t), 2))
    for f in freqs:
        for ch, det in ((0, 0.9975), (1, 1.0025)): out[:, ch] += saw(f * det, t, 12, 1.0)
    return out * (np.exp(-t * 13) * np.minimum(1, t / 0.003))[:, None] / len(freqs)
def bell(f, dur=0.9, dec=6.0, fm=1.6):
    t = tt(dur); return np.sin(2 * np.pi * f * t + fm * np.exp(-t * 11) * np.sin(4 * np.pi * f * t)) * np.exp(-t * dec) * np.minimum(1, t / 0.003)
def pad(freqs, dur, attack=0.25, release=0.5):
    t = tt(dur); out = np.zeros((len(t), 2))
    for f in freqs:
        for ch, det in ((0, 0.997), (1, 1.003)):
            ph = rng.uniform(0, 6.28); out[:, ch] += np.sin(2 * np.pi * f * det * t + ph) + 0.3 * np.sin(4 * np.pi * f * det * t + ph) + 0.12 * np.sin(6 * np.pi * f * det * t)
    e = np.minimum(1, t / attack) * np.minimum(1, (dur - t) / release); return out * (e * e * (3 - 2 * e))[:, None] / len(freqs)
def addst(buf, sig, t0, amp=1.0):
    i = max(0, int(round(t0 * SR))); n = min(len(sig), N - i); buf[i:i + n] += sig[:n] * amp

# ---------- interface sounds ----------
def click(f=1900): t = tt(0.03); return (hp(nz(0.03), 2500) * 0.7 + np.sin(2 * np.pi * f * t)) * np.exp(-t * 170)
def pop(f=700, up=1.5, dur=0.09):
    t = tt(dur); fr = f * (1 + (up - 1) * t / dur); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 28) * np.minimum(1, t / 0.002)
def thud(): t = tt(0.22); f = 60 + 130 * np.exp(-t * 40); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 16) + 0.3 * bp(nz(0.22), 300, 2500) * np.exp(-t * 60)
def buzz():
    t = tt(0.13); one = lp(np.sign(np.sin(2 * np.pi * 138 * t)) + 0.5 * np.sign(np.sin(2 * np.pi * 207 * t)), 1100) * np.minimum(1, t / 0.004) * np.minimum(1, (0.13 - t) / 0.01)
    return np.concatenate([one, np.zeros(int(0.06 * SR)), one])
def ring():
    t = tt(0.4); one = bp((np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 22 * t))), 300, 3400) * np.minimum(1, t / 0.01) * np.minimum(1, (0.4 - t) / 0.02)
    return np.concatenate([one, np.zeros(int(0.2 * SR)), one])
def whoosh(dur=0.6, peak=0.5):
    n = nz(dur); x = np.linspace(0, 1, len(n)); e = np.exp(-((x - peak) / 0.22) ** 2)
    return (bp(n, 300, 1600) * (1 - x) + bp(n, 1800, 9000) * x) * e
def riser(dur):
    x = np.linspace(0, 1, int(dur * SR)); f = 180 * (9 ** x)
    return hp(nz(dur), 2500) * x ** 2.2 * 0.8 + np.sin(2 * np.pi * np.cumsum(f) / SR) * x ** 2 * 0.35
def boom(dur=1.8): t = tt(dur); f = 34 + 50 * np.exp(-t * 9); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4) * np.minimum(1, t / 0.003)
def ching(f):
    t = tt(1.1); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 5), (2.76, 0.5, 7), (5.4, 0.3, 10), (8.93, 0.15, 14))) * np.minimum(1, t / 0.001)

NOTE = {"A1": 55.0, "C2": 65.41, "F2": 87.31, "G2": 98.0, "B3": 246.94, "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.0, "A4": 440.0,
        "C5": 523.25, "D5": 587.33, "E5": 659.25, "G5": 783.99, "A5": 880.0, "C6": 1046.5, "D6": 1174.66, "E6": 1318.51, "G6": 1567.98, "C7": 2093.0}
CH = {"Am": ("A1", ["C4", "E4", "A4"]), "F": ("F2", ["C4", "F4", "A4"]), "C": ("C2", ["C4", "E4", "G4"]), "G": ("G2", ["B3", "D4", "G4"])}
#          0     1     2  |  3    4  |  5    6    7   |  8    9   10    11  |  12   13   14 |  15    16 |  17   18   19
CHORDS = ["Am", "Am", "F", "C", "G", "F", "G", "Am", "F", "C", "G", "Am", "F", "G", "C", "Am", "G", "C", "F", "C"]
STYLE = ["tense", "tense", "break", "full", "full", "full", "full", "fill", "full", "full", "full", "fill", "build", "full", "full", "soft", "softup", "full", "full", "end"]
MOTIF = {"a": ["E5", 0, "G5", "A5", 0, "G5", "E5", 0], "b": ["D5", 0, "E5", "G5", 0, "E5", "D5", "C5"], "c": ["E5", 0, "G5", "C6", 0, "A5", "G5", 0], "d": ["A5", 0, "G5", "E5", 0, "D5", "C5", 0]}
LEAD = {3: "a", 4: "b", 6: "c", 7: "d", 8: "a", 9: "b", 10: "c", 11: "d", 13: "c", 14: "d", 15: "a", 16: "b", 17: "a", 18: "c"}
STAB_STEPS = [0, 3, 6, 10, 13]
kicks = []

for b, (ch, style) in enumerate(zip(CHORDS, STYLE)):
    t0 = b * BAR; root, tones = CH[ch]; rf = NOTE[root]; tf = [NOTE[n] for n in tones]
    full = style in ("full", "fill")
    # pad under everything (quiet); louder where the drums drop out
    p = pad(tf, BAR + 0.3); addst(music, p, t0 - 0.05, {"tense": 0.13, "break": 0.2, "soft": 0.18, "softup": 0.18, "end": 0.12}.get(style, 0.07)); addst(wet, p, t0 - 0.05, 0.05)
    if style == "tense":                                   # muffled pulse, like music through a wall
        for k in range(4): add(drums, lp(kick(), 180), t0 + k * BEAT, 0.34)
        for k in range(8): add(music, bass(rf * 2, 0.2), t0 + k * BEAT / 2, 0.16); add(drums, chh(), t0 + k * BEAT / 2, 0.07 if k % 2 == 0 else 0.04, 0.3)
        for k in STAB_STEPS: s = lp(stab(tf).T, 1500).T; addst(music, s, t0 + k * S16, 0.30 + 0.08 * b)
    if style == "build":                                   # prices roll: kick only, then the full band at the ding
        for k in range(3): add(drums, kick(), t0 + k * BEAT, 0.72); kicks.append(t0 + k * BEAT)
        for k in range(8): add(music, bass(rf * (2 if k % 2 else 1)), t0 + k * BEAT / 2, 0.24)
        for k in range(16): add(drums, chh(), t0 + k * S16, 0.04 + 0.008 * k, 0.3)
        for k in range(4): add(drums, snare(0.1), t0 + BAR - (4 - k) * S16, 0.14 + 0.04 * k, 0.1)
        add(fx, riser(1.5), t0 + BAR - 1.5, 0.16)
    if full:
        for k in range(4): add(drums, kick(), t0 + k * BEAT, 0.72); kicks.append(t0 + k * BEAT)
        for k in (1, 3): c = clap(); add(drums, c, t0 + k * BEAT, 0.42); add(wet, c, t0 + k * BEAT, 0.14)
        for k in range(16):
            if k % 4 == 2: add(drums, ohh(), t0 + k * S16, 0.15, 0.35)
            else: add(drums, chh(), t0 + k * S16, 0.14 if k % 4 == 0 else 0.07, 0.35 if k % 2 else -0.2)
        for k in range(8): add(music, bass(rf * (2 if k % 2 else 1)), t0 + k * BEAT / 2, 0.27 if k % 2 == 0 else 0.23)
        for k in STAB_STEPS: s = stab(tf); addst(music, s, t0 + k * S16, 0.24); addst(wet, s, t0 + k * S16, 0.07)
    if style == "fill":                                    # snare run into the next scene
        for k in range(8): add(drums, snare(), t0 + BAR - (8 - k) * S16, 0.10 + 0.035 * k, 0.1)
        r = riser(1.0); add(fx, r, t0 + BAR - 1.0, 0.10)
    if style in ("soft", "softup"):                        # trust scene: no kick, room for the tick sounds
        for k in (1, 3): c = clap(); add(drums, c, t0 + k * BEAT, 0.30); add(wet, c, t0 + k * BEAT, 0.14)
        for k in range(16): add(drums, chh(), t0 + k * S16, 0.10 if k % 4 == 0 else 0.05, 0.3)
        add(music, bass(rf, 0.9), t0, 0.34); add(music, bass(rf, 0.5), t0 + 2.5 * BEAT, 0.26)
        for k in STAB_STEPS: s = stab(tf, 0.3); addst(music, s, t0 + k * S16, 0.18); addst(wet, s, t0 + k * S16, 0.08)
    if style == "softup":
        add(fx, riser(1.5), t0 + BAR - 1.5, 0.12)
        for k in range(4): add(drums, snare(), t0 + BAR - (4 - k) * S16, 0.12 + 0.04 * k, 0.1)
    if style == "end":                                     # last hit, then let it ring
        add(drums, kick(), t0, 0.72); kicks.append(t0); c = crash(); add(drums, c, t0, 0.16); add(wet, c, t0, 0.06)
        add(music, bass(rf, 1.6), t0, 0.4); s = stab(tf, 1.5); addst(music, s, t0, 0.2); addst(wet, s, t0, 0.12)
        for i, n in enumerate(("C5", "E5", "G5", "C6")): bl = bell(NOTE[n], 1.8, 3.0); add(lead, bl, t0 + i * 0.06, 0.12, (-0.4, 0.4)[i % 2]); add(wet, bl, t0 + i * 0.06, 0.12)
    if b in LEAD:                                          # the hook, with a dotted-eighth echo
        for k, n in enumerate(MOTIF[LEAD[b]]):
            if not n: continue
            bl = bell(NOTE[n], 0.7); t = t0 + k * BEAT / 2; a = 0.24 if style not in ("soft", "softup") else 0.17
            add(lead, bl, t, a, -0.15); add(wet, bl, t, a * 0.5); add(lead, bl, t + 0.375, a * 0.33, 0.6); add(lead, bl, t + 0.75, a * 0.12, -0.6)

# ---------- break and drops ----------
bm = boom(); add(fx, bm, EV["losing"], 0.75); add(wet, bm, EV["losing"], 0.15)
add(fx, riser(1.5), EV["drop"] - 1.5, 0.20)
for i, off in enumerate((1.0, 0.75, 0.5, 0.375, 0.25, 0.1875, 0.125, 0.0625)):     # snare roll that speeds up into the drop
    add(drums, snare(0.18 if off > 0.3 else 0.1), EV["drop"] - off, 0.10 + 0.024 * i, (-0.1, 0.1)[i % 2])
for t in (EV["drop"], EV["ding"], 34.0):
    c = crash(); add(drums, c, t, 0.22); add(wet, c, t, 0.08); add(fx, boom(1.0), t, 0.22)
for t in (10.0, 16.0, 30.0): w = whoosh(); add(fx, w, t - 0.3, 0.16, -0.3); add(wet, w, t - 0.3, 0.08)

# ---------- a sound for each thing on screen ----------
for i in range(len(SEARCH)): add(fx, click(1700 + 300 * rng.random()), EV["type1"] + i / EV["type1cps"], 0.16, 0.4)
for t in (EV["l1"], EV["notfound"], EV["nextguy"], EV["losing2"], EV["hd1"], EV["hd2"], EV["h7a"], EV["h7b"], EV["h6"]): add(fx, thud(), t, 0.42)
for i, t in enumerate(EV["results"]): add(fx, pop(620 + 90 * i), t, 0.14, 0.4)
bz = buzz(); add(fx, bz, EV["notfound"] + 0.02, 0.17, 0.35); add(wet, bz, EV["notfound"] + 0.02, 0.05)
add(fx, click(1300), EV["nextguy"], 0.3, 0.4); rg = ring(); add(fx, rg, EV["nextguy"] + 0.15, 0.085, 0.4); add(wet, rg, EV["nextguy"] + 0.15, 0.05)
w = whoosh(0.4, 0.6); add(fx, w, EV["underline"] - 0.1, 0.12); add(fx, pop(520, 1.3), EV["sub2"], 0.10)
for i in range(len(NAME)): add(fx, click(1700 + 300 * rng.random()), EV["type2"] + i / EV["type2cps"], 0.16, -0.4)
for t, n in zip(EV["swatches"], ("G5", "A5", "C6", "D6")):
    add(fx, click(1300), t, 0.26, -0.3); bl = bell(NOTE[n], 0.6, 8); add(fx, bl, t + 0.01, 0.16, 0.5); add(wet, bl, t + 0.01, 0.10)
for t, n in zip(EV["steps"], ("C5", "E5", "G5")):
    add(fx, pop(500, 1.6, 0.11), t, 0.2); bl = bell(NOTE[n] * 2, 0.9, 5); add(fx, bl, t + 0.03, 0.13, -0.3); add(wet, bl, t + 0.03, 0.12)
for i in range(3): add(fx, pop(560 + 110 * i), EV["cards"] + i * 0.1, 0.16, (-0.5, 0, 0.5)[i])
K = 26
for k in range(K): add(fx, click(2400), EV["roll"] + (1 - (1 - k / K) ** (1 / 3)) * 1.42, 0.11, (-0.3, 0.3)[k % 2])
for i, f in enumerate((NOTE["E6"], NOTE["C7"])): cg = ching(f); add(fx, cg, EV["ding"] + 0.09 * i, 0.12, (-0.2, 0.2)[i]); add(wet, cg, EV["ding"] + 0.09 * i, 0.10)
add(fx, hp(nz(0.2), 6000) * np.exp(-tt(0.2) * 22), EV["ding"], 0.08)
add(fx, pop(640, 1.9, 0.12), EV["tag"], 0.2, -0.2); add(fx, pop(520, 1.3), EV["care"], 0.12); add(fx, pop(480, 1.2), EV["sub6"], 0.10)
for i, t in enumerate(EV["items"]):
    add(fx, click(1500), t, 0.2); add(fx, pop(660 + 110 * i, 1.5), t + 0.02, 0.18); bl = bell(NOTE["C6"] * (1, 1.125, 1.25, 1.5)[i], 0.5, 9); add(fx, bl, t + 0.02, 0.08, 0.4); add(wet, bl, t + 0.02, 0.08)
add(fx, pop(480, 1.7, 0.12), EV["button"], 0.22); add(fx, pop(520, 1.3), EV["contact"], 0.12)
add(fx, click(1200), EV["tap"], 0.34)
for i, n in enumerate(("C6", "E6", "G6", "C7")): bl = bell(NOTE[n], 0.9, 5); add(fx, bl, EV["tap"] + 0.05 + 0.07 * i, 0.12, (-0.4, 0.4)[i % 2]); add(wet, bl, EV["tap"] + 0.05 + 0.07 * i, 0.12)

# ---------- pump the music off the kick, add room, master ----------
sc = np.ones(N); tail = tt(0.42); dip = 1 - 0.6 * np.exp(-tail / 0.11)
for k in kicks:
    i = int(round(k * SR)); n = min(len(dip), N - i); sc[i:i + n] = np.minimum(sc[i:i + n], dip[:n])
n = int(1.6 * SR); t = np.arange(n) / SR
ir = rng.normal(0, 1, (n, 2)) * np.exp(-t * 4.2)[:, None]; ir = sosfilt(butter(2, 6000, "lowpass", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
rev = np.stack([fftconvolve(wet[:, c], ir[:, c])[:N] for c in range(2)], 1)
mix = drums + music * sc[:, None] + lead * (0.5 + 0.5 * sc)[:, None] + fx + 0.45 * rev
mix = sosfilt(butter(2, 28, "highpass", fs=SR, output="sos"), mix, axis=0)
x = np.arange(N) / SR; mix *= (np.minimum(1, x / 0.02) * np.minimum(1, (END - x) / 1.0))[:, None]
mix = np.tanh(mix * 1.25); mix *= 0.63 / np.abs(mix).max()      # about -14 LUFS, with headroom
os.makedirs(HERE + "/build", exist_ok=True)
wavfile.write(HERE + "/build/audio.wav", SR, (mix * 32767).astype(np.int16))
print("rms dB", round(20 * np.log10(np.sqrt((mix ** 2).mean())), 1), "kicks", len(kicks))
