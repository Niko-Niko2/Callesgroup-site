# Small synth toolkit shared by the Calles Group ad soundtracks (no samples, everything generated).
import numpy as np
from scipy.signal import lfilter, butter
SR = 44100
rng = np.random.default_rng(7)

class Mix:
    def __init__(self, dur):
        self.N = int(SR * dur); self.L = np.zeros(self.N); self.R = np.zeros(self.N); self.V = np.zeros(self.N)
    def add(self, sig, t, gain=1.0, pan=0.0, bus=None):
        i = int(round(t * SR)); j = min(self.N, i + len(sig))
        if i >= self.N or i < 0: return
        s = sig[: j - i] * gain
        if bus == 'v': self.V[i:j] += s; return
        self.L[i:j] += s * (1 - max(0, pan)); self.R[i:j] += s * (1 + min(0, pan))

def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)
def lp(x, cut, order=1):
    b, a = butter(order, min(cut, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, x)
def hp(x, cut, order=1):
    b, a = butter(order, cut / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def kick(g=1.0, dec=0.16):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t / 0.035)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, dec) + rng.standard_normal(n) * env(n, 0.0005, 0.004) * 0.3) * g
def snare(g=1.0):
    n = int(0.3 * SR); t = np.arange(n) / SR
    return (bp(rng.standard_normal(n), 1200, 7000) * env(n, 0.001, 0.07) * 1.4 + np.sin(2 * np.pi * 190 * t) * env(n, 0.001, 0.05) * 0.6) * g
def hat(g=1.0, d=0.025):
    n = int(0.12 * SR); return hp(rng.standard_normal(n), 7000, 2) * env(n, 0.0005, d) * g
def boom(dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 34 + 70 * np.exp(-t / 0.08)
    return np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2) * env(n, 0.001, 0.55) + lp(rng.standard_normal(n), 2500) * env(n, 0.001, 0.14) * 0.9
def whoosh(dur=0.5, rev=False):
    n = int(dur * SR); x = rng.standard_normal(n); sweep = np.linspace(0, 1, n) ** 2
    y = hp(lp(x, 4000), 400) * np.sin(np.pi * np.linspace(0, 1, n)) ** 2 * (0.4 + sweep)
    return y[::-1] if rev else y
def click(freq=2400, d=0.03):
    n = int(0.06 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * freq * t) * env(n, 0.0005, d) + hp(rng.standard_normal(n), 3000) * env(n, 0.0003, 0.003) * 0.5
def key(g=1.0):        # keyboard tap
    n = int(0.05 * SR)
    return (bp(rng.standard_normal(n), 1500, 6000) * env(n, 0.0003, 0.006) + np.sin(2 * np.pi * (900 + rng.random() * 300) * np.arange(n) / SR) * env(n, 0.0005, 0.01) * 0.4) * g
def pluck(f, d=0.22, dur=0.9):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t/0.08) + 0.2*np.sin(2*np.pi*4.02*f*t)*np.exp(-t/0.03)
    return y * env(n, 0.001, d)
def bell(f, dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for m, d, a in [(1, .6, 1), (2.0, .35, .5), (3.0, .2, .25), (4.2, .12, .15)]:
        y += np.sin(2 * np.pi * f * m * t) * np.exp(-t / d) * a
    return y * np.minimum(1, t / 0.001)
def tone(freqs, dur, a=0.01, d=None, wave='sine'):
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for f in freqs:
        y += (2 * ((t * f) % 1) - 1) if wave == 'saw' else np.sin(2 * np.pi * f * t)
    e = np.minimum(1, t / a) * (np.exp(-t / d) if d else 1) * np.minimum(1, np.maximum(0, (dur - t) / 0.05))
    return y / len(freqs) * e
def pad(freqs, dur, cut=1400, a=0.15):
    y = lp(tone(freqs, dur, a, None, 'saw'), cut, 2); n = len(y)
    return y * np.minimum(1, np.maximum(0, (n - np.arange(n)) / (0.3 * SR)))
def riser(dur, f0=120, f1=1500):
    rn = int(dur * SR); x = np.arange(rn) / rn
    return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * x ** 2) / SR) * x ** 2 * 0.3 + hp(rng.standard_normal(rn), 2000) * x ** 3 * 0.3
def shepard(dur, rate=0.35, base=55.0, voices=7):
    """Endless-rising Shepard-Risset glissando: sounds like it keeps climbing forever (tension)."""
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for v in range(voices):
        pos = (v / voices + rate * t) % 1.0                   # 0..1 across the band
        f = base * 2 ** (pos * voices)
        amp = np.sin(np.pi * pos) ** 2                         # fade in at bottom, out at top
        ph = 2 * np.pi * np.cumsum(f) / SR
        y += np.sin(ph) * amp
    return y / voices * 2
def scratch(dur=0.35):   # record-scratch: noise through a fast back-and-forth band sweep
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    out = np.zeros(n); blk = 256
    for i in range(0, n, blk):
        ph = t[i] / dur
        fc = 600 + 2600 * abs(np.sin(np.pi * ph * 2.2))
        out[i:i+blk] = bp(x[i:i+blk] if i + blk <= n else x[i:], fc * 0.7, fc * 1.3)[:len(out[i:i+blk])]
    return np.tanh(out * 3) * np.sin(np.pi * np.minimum(1, t / dur)) ** 0.5
def trill(dur=0.9, f1=1320, f2=1568):   # stylized ring: alternating tones, NOT a real phone ringtone
    n = int(dur * SR); t = np.arange(n) / SR
    sw = (np.floor(t * 24) % 2)
    y = np.sin(2 * np.pi * np.where(sw > 0, f1, f2) * t) * 0.6 + np.sin(2 * np.pi * np.where(sw > 0, f1, f2) * 2 * t) * 0.15
    return y * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.03)
def buzzer(dur=0.5):    # game-show style buzzer (square-ish, low)
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 116 * t)) * 0.5
    return lp(y, 2200, 2) * np.minimum(1, t / 0.005) * np.minimum(1, (dur - t) / 0.03)
def tick(f=3000):
    n = int(0.04 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * env(n, 0.0003, 0.008) + hp(rng.standard_normal(n), 5000) * env(n, 0.0002, 0.002) * 0.6)

def finish(M, path, vo_gain=1.0, duck_amt=0.5):
    import wave
    mx = max(np.max(np.abs(M.L)), np.max(np.abs(M.R)), 1e-9)
    e = lp(np.abs(M.V), 6); duck = 1 - duck_amt * np.clip(e * 6, 0, 1)
    L = M.L / mx * duck; R = M.R / mx * duck
    mix = np.stack([L * 0.85 + M.V * vo_gain, R * 0.85 + M.V * vo_gain], 1)
    mix = np.tanh(mix * 1.1); mix /= np.max(np.abs(mix)) / 0.89
    fade = int(0.35 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(path, 'wb') as w_:
        w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR)
        w_.writeframes((mix * 32767).astype('<i2').tobytes())
def load_vo(path):
    import wave
    with wave.open(path) as w_:
        x = np.frombuffer(w_.readframes(w_.getnframes()), '<i2').astype(float) / 32768
        sr = w_.getframerate()
    if sr != SR:
        x = np.interp(np.arange(int(len(x) * SR / sr)) * sr / SR, np.arange(len(x)), x)
    return x / np.max(np.abs(x))

# ---- cinematic additions (slow cuts) ----
def braam(f=55.0, dur=2.6):
    """Big low brass-like hit: detuned saw stack, filter opens then closes."""
    n = int(dur * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for m, det in [(1, 0), (1, 0.4), (1, -0.4), (2, 0.3), (2, -0.25), (3, 0.2), (0.5, 0)]:
        y += 2 * ((t * f * m * (1 + det / 100)) % 1) - 1
    y /= 7
    out = np.zeros(n); blk = 1024
    for i in range(0, n, blk):
        ph = t[i]; cut = 180 + 1600 * np.exp(-ph / 0.35) * min(1, ph / 0.03)
        b, a = butter(2, cut / (SR / 2)); out[i:i+blk] = lfilter(b, a, y[i:i+blk])
    e = np.minimum(1, t / 0.02) * np.exp(-t / (dur * 0.45))
    return np.tanh(out * 2.5) * e
def heartbeat(g=1.0):
    a = kick(1.0, 0.11); b = kick(0.7, 0.09); n = int(0.5 * SR); y = np.zeros(n)
    y[:len(a)] += a[:n]; k = int(0.17 * SR); y[k:k + len(b)] += b[:n - k]
    return lp(y, 180, 2) * 2.2 * g
def swell(dur=1.2):
    """Reverse-cymbal style swell that rises into a hit."""
    n = int(dur * SR); x = hp(rng.standard_normal(n), 3000) * (np.arange(n) / n) ** 3
    return x + riser(dur, 300, 3000) * 0.6
def subdrop(dur=1.5, f0=90, f1=30):
    n = int(dur * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t / 0.25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.005) * np.exp(-t / (dur * 0.5))
def reverb(x, secs=2.2, wet=0.25):
    from scipy.signal import fftconvolve
    n = int(secs * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (secs / 6.0))
    ir = lp(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2))
    y = fftconvolve(x, ir)[:len(x)]
    return x + y * wet
def silence(M, t0, t1):
    """Hard cut every music/fx sound between t0 and t1 (drama gap before a hit)."""
    i, j = int(t0 * SR), int(t1 * SR); f = int(0.02 * SR)
    for ch in (M.L, M.R):
        ch[i:i + f] *= np.linspace(1, 0, f)[:len(ch[i:i + f])]; ch[i + f:j] = 0
