# Homepage video soundtrack: slow cinematic bed (80 bpm), dark A minor for the problem, C major lift with
# rising notes on the website build, sound effects on every moment, narrator ducking the music.
# All synthesized in code (no samples, nothing licensed). usage: python3 sound.py out.wav [vo]
import sys, os, json, re, numpy as np
from synth import *
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.loads(re.sub(r'^\s*window\.TL\s*=', '', open(f'{HERE}/timeline.js').read()).strip().rstrip(';'))
VOICE = len(sys.argv) > 2 and sys.argv[2] == 'vo'
DUR = T['DUR']; M = Mix(DUR); add = M.add
B = 60 / 80                                     # one beat
def nf(n): return 440 * 2 ** ((n - 69) / 12)    # midi note -> Hz
# ---------- ACT 1: the problem (A minor, low and tense) ----------
add(reverb(bell(nf(81), 2.0), 2.5, 0.4), 0.0, 0.10)
add(pad([nf(45), nf(52), nf(57), nf(60)], T['LOST'], 500, 1.2), 0.0, 0.45)
t = 0.0
while t < T['LOST'] - 0.3:                      # low pulse on every beat, heartbeat on bar starts
    add(kick(0.6, 0.12), t, 0.28); t += B
for k, n in enumerate([69, 72, 76, 72, 69, 72, 76, 79, 76, 72, 69, 64]):   # sparse music-box arp
    add(reverb(pluck(nf(n), 0.3, 0.9), 1.8, 0.35), 0.75 + k * B, 0.06, 0.3 * (-1) ** k)
for k in range(len('contractor near me')):          # typing
    add(key(0.9), T['TYPE'] + k * 1.5 / 14, 0.25, 0.2 * (-1) ** k)
for k in range(3): add(whoosh(0.3), T['RES'] + k * 0.18 - 0.1, 0.12)
add(buzzer(0.5), T['MISS'], 0.35); add(reverb(boom(1.2), 2, 0.3), T['MISS'], 0.5)
add(click(1500, 0.02), T['TAP1'], 0.5)
for k in range(2): add(trill(0.8), T['TAP1'] + 0.35 + k * 1.0, 0.16, -0.2)
add(swell(1.0), T['LOST'] - 1.0, 0.25)
silence(M, T['LOST'] - 0.15, T['LOST'])
# ---------- the hit ----------
L = T['LOST']
add(reverb(braam(36.7, 2.8), 3, 0.45), L, 1.0); add(subdrop(2.0, 80, 25), L, 0.8); add(boom(1.8), L, 0.8)
add(pad([nf(41), nf(48), nf(53)], T['BUILD'] - L, 300, 0.4), L, 0.4)
for k in range(3): add(heartbeat(0.9), L + 1.0 + k * 0.6, 0.55)
# ---------- ACT 2: the build (C major, warm groove + rising notes) ----------
BU = T['BUILD']
add(whoosh(0.6, rev=True), BU - 0.5, 0.4)
CH = [[48, 55, 60, 64], [43, 55, 59, 62], [45, 57, 60, 64], [41, 53, 57, 60]]   # C  G  Am  F
bar = 4 * B; t = BU; i = 0
while t < DUR:
    d = min(bar, DUR - t)
    add(pad([nf(n) for n in CH[i % 4]], d + 0.3, 1100, 0.25), t, 0.3)
    add(tone([nf(CH[i % 4][0] - 12)], d, 0.02, d * 0.5), t, 0.22)            # bass note
    for b in range(4):
        tb = t + b * B
        if tb >= DUR - 0.2: break
        if b in (0, 2): add(kick(0.8, 0.15), tb, 0.38)
        add(hat(0.6), tb + B / 2, 0.05, 0.3)
        if t > T['APPROVE'] - 0.1:                                            # gentle arp later on
            add(pluck(nf(CH[i % 4][1 + b % 3] + 12), 0.25, 0.7), tb, 0.045, 0.3 * (-1) ** b)
    t += bar; i += 1
P = T['PIECES']
add(riser(T['DONE'] - P[0], 200, 2000), P[0], 0.25)
for k, tp in enumerate(P):                                                    # each piece = next note up
    n = [60, 64, 67, 72, 76, 79][k]
    add(reverb(pluck(nf(n), 0.3, 1.0), 1.5, 0.35), tp, 0.16 + 0.02 * k, 0.3 * (-1) ** k)
    add(reverb(bell(nf(n + 12), 0.9), 1.5, 0.3), tp + 0.02, 0.05)
    add(whoosh(0.25), tp - 0.15, 0.08)
silence(M, T['DONE'] - 0.1, T['DONE'])
D = T['DONE']
add(reverb(boom(1.6), 2, 0.35), D, 0.7)
for k, n in enumerate([72, 76, 79, 84]): add(reverb(bell(nf(n), 1.2), 2, 0.3), D + 0.04 + k * 0.07, 0.12)
# ---------- found and called ----------
F = T['FOUND']
add(whoosh(0.5, rev=True), F - 0.4, 0.3); add(reverb(bell(nf(84), 1.2), 1.5, 0.4), F + 0.3, 0.12)
add(click(1500, 0.02), T['TAP2'], 0.55)
for k, n in enumerate([72, 76, 79, 84, 88]): add(bell(nf(n), 1.0), T['TAP2'] + 0.05 + k * 0.07, 0.11, 0.3 * (-1) ** k)
add(tone([nf(76), nf(79)], 0.5, 0.01, 0.2), T['TAP2'] + 0.6, 0.06); add(tone([nf(76), nf(79)], 0.5, 0.01, 0.2), T['TAP2'] + 1.6, 0.06)
# ---------- trust beats ----------
A = T['APPROVE']
add(whoosh(0.4), A - 0.3, 0.25); add(kick(1.0, 0.2), A, 0.5); add(reverb(bell(nf(79), 1.2), 2, 0.3), A + 0.05, 0.12)
O = T['OWN']
add(whoosh(0.4), O - 0.3, 0.2)
for k in range(16): add(key(0.8), O + 0.25 + k * 0.55 / 16, 0.18, 0.2 * (-1) ** k)
add(reverb(bell(nf(84), 1.0), 1.5, 0.3), O + 0.9, 0.08)
ME = T['ME']; add(whoosh(0.4), ME - 0.3, 0.2); add(reverb(bell(nf(76), 1.0), 1.5, 0.3), ME, 0.08)
# ---------- CTA ----------
C = T['CTA']
add(swell(0.8), C - 0.8, 0.2); add(reverb(boom(2.0), 2.5, 0.3), C, 0.7)
for k, n in enumerate([60, 64, 67, 72, 76]): add(reverb(pluck(nf(n), 0.3, 1.0), 1.5, 0.3), C + 0.05 + k * 0.09, 0.1)
add(click(1400, 0.03), C + 0.7, 0.35); add(bell(nf(88), 1.0), C + 0.72, 0.12)
VO_AT = T['VO'] if VOICE else {}
for n, t0 in VO_AT.items(): add(load_vo(f'{HERE}/vo/{n}.wav'), t0, 0.95, bus='v')
finish(M, sys.argv[1], vo_gain=0.95, duck_amt=0.6 if VOICE else 0)
