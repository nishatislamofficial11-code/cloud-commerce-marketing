# Original music for promo v15 "recover incomplete orders" (cinematic piano 96 BPM, A minor -> C major, 26 s). All synthesized.
import numpy as np, wave, sys
SR = 44100; D = 26.0; N = int(SR * D)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(99)
BEAT = 0.5; BAR = 2.0
def f(m): return 440 * 2 ** ((m - 69) / 12)
def add(s, t0, pan=0.0, g=1.0):
    i = int(t0 * SR)
    if i < 0: s = s[-i:]; i = 0
    n = min(len(s), N - i)
    if n <= 0: return
    L[i:i+n] += s[:n] * g * (1 - pan); R[i:i+n] += s[:n] * g * (1 + pan)
def T(d): return np.arange(int(d * SR)) / SR
def onepole(x, a):
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s += a[i] * (x[i] - s) if hasattr(a, '__len__') else a * (x[i] - s); y[i] = s
    return y
def saw(fr, t, h=18):
    o = np.zeros_like(t)
    for k in range(1, h + 1):
        if fr * k > 9000: break
        o += np.sin(2 * np.pi * fr * k * t) / k
    return o

chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
roots = [45, 41, 48, 43]
def bar_of(t): return int(t // BAR) % 4

# ---------- drums ----------
def kick(t0, g=1.0):
    t = T(0.45); fr = 45 + 110 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) * np.exp(-t * 7.5) + 0.25 * rng.standard_normal(len(t)) * np.exp(-t * 180)
    add(np.tanh(s * 1.6) * 0.42, t0, g=g)
def clap(t0, g=1.0):
    t = T(0.3); x = rng.standard_normal(len(t)); x = np.diff(x, prepend=0)
    e = np.exp(-t * 22) * (1 + 0.6 * ((t % 0.012) < 0.004) * (t < 0.035))
    add(x * e * 0.16, t0, -0.1, g); add(x * e * 0.16, t0 + 0.006, 0.1, g)
def hat(t0, g=1.0, open_=False):
    t = T(0.25 if open_ else 0.07); x = np.diff(np.diff(rng.standard_normal(len(t) + 2)))
    add(x * np.exp(-t * (14 if open_ else 70)) * 0.03, t0, 0.25, g)
def crash(t0, g=1.0):
    t = T(2.2); x = np.diff(rng.standard_normal(len(t) + 1))
    add(x * np.exp(-t * 2.3) * 0.07, t0, -0.2, g); add(np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 2.1) * 0.07, t0, 0.2, g)

# ---------- fx ----------
def riser(t0, d, g=1.0):
    t = T(d); x = rng.standard_normal(len(t)); p = t / d
    a = 0.01 + 0.5 * p ** 2
    y = onepole(x, a); y = y - onepole(y, 0.02)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * p ** 2) / SR) * 0.15
    e = p ** 1.6
    add((y * 0.35 + tone) * e * 0.5, t0, -0.15, g); add((y * 0.35 + tone) * e * 0.5, t0, 0.15, g)
def whoosh(t0, d=0.38, g=1.0, dirn=1):
    t = T(d); x = rng.standard_normal(len(t)); p = t / d
    a = 0.03 + 0.35 * np.sin(np.pi * p) ** 2
    y = onepole(x, a); e = np.sin(np.pi * p ** 0.7) ** 2
    pan = dirn * (p * 1.6 - 0.8)
    s = y * e * 0.42 * g; i = int(t0 * SR); n = min(len(s), N - i)
    L[i:i+n] += s[:n] * (1 - pan[:n]); R[i:i+n] += s[:n] * (1 + pan[:n])
def impact(t0, g=1.0):
    t = T(1.6); boom = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-t * 9)) / SR) * np.exp(-t * 2.6)
    add(np.tanh(boom * 1.5) * 0.5, t0, g=g); crash(t0, g * 0.9)
    t2 = T(0.12); add(rng.standard_normal(len(t2)) * np.exp(-t2 * 40) * 0.2, t0, g=g)
def pop(t0, m=84, g=1.0):
    t = T(0.18); fr = f(m) * (1 + 0.5 * np.exp(-t * 60))
    add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 30) * 0.10, t0, 0.1, g)
def tick(t0, g=1.0):
    t = T(0.03); add(np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 200) * 0.12, t0, 0, g)

# ---------- music ----------
def pad(t0, d, ch, g=1.0, bright=0.4):
    t = T(d + 0.6); s = np.zeros_like(t)
    for m in ch + [ch[0] - 12]:
        for det in (-0.08, 0, 0.08):
            s += saw(f(m + det), t, h=int(3 + 10 * bright))
    e = np.minimum(1, t / 0.25) * np.minimum(1, np.maximum(0, (d + 0.6 - t) / 0.6))
    add(s * e * 0.028, t0, -0.2, g); add(np.roll(s, 300) * e * 0.028, t0, 0.2, g)
def stab(t0, ch, g=1.0, d=0.32):
    t = T(d); s = np.zeros_like(t)
    for m in ch:
        for det in (-0.12, -0.05, 0.05, 0.12):
            s += saw(f(m + 12 + det), t, 14)
    add(s * np.exp(-t * 6) * 0.075, t0, -0.15, g); add(np.roll(s, 220) * np.exp(-t * 6) * 0.075, t0, 0.15, g)
def bass(t0, m, d, g=1.0):
    t = T(d); s = saw(f(m - 12), t, 8) * 0.6 + 0.6 * np.sin(2 * np.pi * f(m - 24) * t)
    e = np.minimum(1, t / 0.01) * np.exp(-t * 2.5)
    add(s * e * 0.13, t0, g=g)
def pluck(t0, m, g=1.0):
    t = T(0.35); s = saw(f(m), t, 10) * np.exp(-t * 13)
    add(s * 0.18, t0, 0.3 * np.sin(t0 * 3), g)

chords = [[64, 67, 71], [60, 64, 67], [55, 59, 62], [62, 66, 69]]  # Em C G D
roots = [40, 36, 43, 38]
def braam(t0, d=1.4, g=1.0, base=40):
    t = T(d); s = np.zeros_like(t)
    for m in (base, base + 7, base + 12, base + 19):
        for det in (-0.1, 0.1): s += saw(f(m + det), t, 16)
    a = 0.02 + 0.25 * np.minimum(1, t / 0.12) * np.exp(-t * 1.2)
    y = onepole(s, a); e = np.minimum(1, t / 0.03) * np.exp(-t * 1.4)
    add(np.tanh(y * e * 0.9) * 0.22, t0, -0.1, g); add(np.tanh(np.roll(y, 300) * e * 0.9) * 0.22, t0, 0.1, g)
    tt = T(0.9); add(np.sin(2 * np.pi * f(base - 12) * tt) * np.exp(-tt * 3) * 0.35, t0, 0, g)
def revswell(t0, d, g=1.0):
    t = T(d); x = np.diff(rng.standard_normal(len(t) + 1)); p = t / d
    add(x * p ** 3 * 0.10, t0, -0.2, g); add(np.diff(rng.standard_normal(len(t) + 1)) * p ** 3 * 0.10, t0, 0.2, g)
def coin(t0, g=1.0):
    for k, (m, dl) in enumerate(((95, 0), (100, 0.06))):
        t = T(0.5); s = np.sin(2 * np.pi * f(m) * t) * np.exp(-t * 9) + 0.3 * np.sin(2 * np.pi * f(m) * 2.01 * t) * np.exp(-t * 14)
        add(s * 0.09, t0 + dl, 0.2 * (-1) ** k, g)
def drone(t0, d, g=1.0):
    t = T(d); s = (np.sin(2 * np.pi * f(28) * t) + 0.5 * np.sin(2 * np.pi * f(40) * t) + 0.2 * saw(f(52), t, 6))
    e = np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 0.5)
    add(s * e * 0.06, t0, 0, g)


chords = [[67, 70, 74], [63, 67, 70], [70, 74, 77], [65, 69, 72]]  # Gm Eb Bb F
roots = [43, 39, 46, 41]
def bell(t0, m, g=1.0, d=0.9):
    t = T(d); mod = np.sin(2 * np.pi * f(m) * 3.5 * t) * 2.2 * np.exp(-t * 6)
    add(np.sin(2 * np.pi * f(m) * t + mod) * np.exp(-t * 4.5) * 0.09, t0, 0.25 * np.sin(m), g)
def ding(t0, g=1.0): bell(t0, 82, 1.2 * g, 1.2); bell(t0 + 0.06, 86, 1.0 * g, 1.2); bell(t0 + 0.12, 89, 0.9 * g, 1.2)
def buzz(t0, g=1.0):
    t = T(0.45); s = saw(f(42), t, 30) + saw(f(42.4), t, 30)
    add(np.tanh(s * 1.5) * np.exp(-t * 4) * 0.10, t0, 0, g)
def thud(t0, g=1.0):
    t = T(0.5); add(np.sin(2 * np.pi * np.cumsum(70 + 120 * np.exp(-t * 30)) / SR) * np.exp(-t * 9) * 0.5, t0, 0, g)
    t2 = T(0.08); add(rng.standard_normal(len(t2)) * np.exp(-t2 * 50) * 0.3, t0, 0, g)
def swish(t0, d=0.4, g=1.0, dirn=1): whoosh(t0 - d, d, g, dirn)

BEAT = 60 / 96; BAR = BEAT * 4
def b(n): return n * BEAT
def piano(t0, m, d=2.0, g=1.0, pan=0.0):
    t = T(d); fr = f(m); s = np.zeros_like(t)
    for k, a in ((1, 1.0), (2, 0.45), (3, 0.22), (4, 0.12), (5, 0.06)):
        s += a * np.sin(2 * np.pi * fr * k * (1 + 0.0004 * k * k) * t) * np.exp(-t * (1.2 + 0.9 * k))
    e = np.minimum(1, t / 0.004) * np.minimum(1, (d - t) / 0.08)
    add(s * e * 0.07, t0, pan, g)
def pch(t0, ch, d=2.0, g=1.0, arp=0.0):
    for k, m in enumerate(ch): piano(t0 + k * arp, m, d, g, -0.3 + 0.2 * k)
def strings(t0, d, ch, g=1.0):
    t = T(d + 0.8); s = np.zeros_like(t)
    for m in ch:
        for det in (-0.07, 0.07): s += saw(f(m) * (1 + 0.003 * np.sin(2 * np.pi * 5.2 * t)), t, 8) if False else saw(f(m + det), t, 8)
    e = np.minimum(1, t / 0.6) * np.minimum(1, np.maximum(0, (d + 0.8 - t) / 0.8))
    y = onepole(s, 0.08); add(y * e * 0.05, t0, -0.25, g); add(np.roll(y, 400) * e * 0.05, t0, 0.25, g)
def key(t0, g=1.0):
    t = T(0.05); x = rng.standard_normal(len(t)) * np.exp(-t * 120); x = np.diff(np.concatenate([[0], x])); add(x * 0.16, t0, 0.15 * np.sin(t0 * 40), g)
def rewind(t0, d, g=1.0):
    t = T(d); fr = 900 * (1 - 0.8 * t / d); s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 30 * t))
    add(s * np.minimum(1, t / 0.05) * 0.05, t0, 0, g); revswell(t0, d, g)
def ring(t0, g=1.0):
    for k in range(2):
        t = T(0.35); add((np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * 0.03 * np.minimum(1, t / 0.02) * np.minimum(1, (0.35 - t) / 0.02), t0 + k * 0.45, 0, g)
AM = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
AR = [45, 41, 48, 43]
CJ = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]  # C G Am F
CR = [48, 43, 45, 41]

# hook b0-b5: soft piano + typing
pch(0, [m + 12 for m in AM[0]], 3.0, 0.8, 0.12); strings(0, b(5), AM[0], 0.6)
for a, e in ((b(0.5), b(1.8)), (b(2), b(3.2)), (b(3.4), b(4.4))):
    for x in np.arange(a, e, 0.09): key(x, 0.8)
pch(b(2.5), [m + 12 for m in AM[1]], 2.0, 0.6, 0.1)
pop(b(5), 72, 1.0); thud(b(5), 1.1); impact(b(5.5), 0.7); braam(b(5.5), 1.4, 0.35, base=33)
# sad b6-b10
for i, x in enumerate((b(6), b(8))):
    c = [1, 2][i]; pch(x, [m + 12 for m in AM[c]], b(2) + 0.6, 0.8, 0.15); strings(x, b(2), AM[c], 0.8)
    for k in range(4): piano(x + b(k * 0.5), (AM[c] + [AM[c][0] + 12])[k] + 24, 0.8, 0.35, 0.3)
# rewind b10-b11, hit b11
rewind(b(9.6), b(1.4), 1.1)
impact(b(11), 1.3); crash(b(11), 0.7); stab(b(11), CJ[0], 1.0, 0.5); kick(b(11), 1.0); clap(b(11), 1.0)
strings(b(11), b(2), CJ[0], 0.9); riser(b(11.5), b(1.5), 0.8); swish(b(13), 0.45, 0.9)
# groove b13-b28 (uplifting)
for i, x in enumerate(np.arange(b(13), b(29), BAR)):
    c = i % 4; strings(x, BAR, CJ[c], 0.7)
    for k in range(8): piano(x + b(k * 0.5), (CJ[c] + [CJ[c][0] + 12])[[0, 1, 2, 3, 2, 1, 0, 1][k]] + 12, 0.9, 0.45, 0.2)
    piano(x, CR[c], BAR, 0.8); piano(x, CR[c] + 12, BAR, 0.5)
    for k in range(4):
        kick(x + b(k), 0.8)
        if k % 2: clap(x + b(k), 0.6)
        hat(x + b(k) + b(0.5), 0.6, open_=True)
for k, x in enumerate((b(13.5), b(14), b(14.5))): pop(x, [84, 86, 88][k], 0.8)
pop(b(16), 91, 0.9); swish(b(16.3), 0.3, 0.6)
pop(b(18), 91, 0.9); ring(b(18.5), 1.0); ring(b(19.4), 0.8); ding(b(20), 0.7)
swish(b(21.5), 0.3, 0.6, -1)
pop(b(23), 93, 1.0); ding(b(23.5), 1.1); impact(b(23.5), 0.6); crash(b(23.5), 0.5)
for k in range(6): pop(b(23.6) + k * 0.07, 84 + k * 2, 0.5)
coin(b(25), 0.8)
# features b28-b34
swish(b(28), 0.45, 1.0)
for k in range(4): pop(b(29 + k), [84, 86, 89, 91][k], 1.0)
riser(b(32), b(2), 1.2); revswell(b(33), b(1), 1.0)
for i in range(8): clap(b(33) + i * b(0.125), 0.2 + 0.7 * i / 7)
# finale b34-
impact(b(34), 1.4); crash(b(34), 0.8); braam(b(34), 1.5, 0.45, base=48)
for i, x in enumerate((b(34), b(38))):
    c = [0, 3][i]; strings(x, BAR, CJ[c], 1.0); pad(x, BAR, CJ[c], 0.7, 0.5)
    for k in range(8): piano(x + b(k * 0.5), (CJ[c] + [CJ[c][0] + 12])[[0, 1, 2, 3, 2, 1, 0, 1][k]] + 24, 0.9, 0.5, 0.2)
    piano(x, CR[c], BAR, 0.9)
    for k in range(4):
        kick(x + b(k)); hat(x + b(k) + b(0.5), 1.0, open_=True)
        if k % 2: clap(x + b(k))
pop(b(34.5), 86, 1.0); pop(b(35.5), 89, 1.1); pop(b(36.5), 91, 1.1); pop(b(37.5), 96, 1.2); ding(b(37.5), 0.4)
pch(b(40.5), [72, 76, 79, 84], 3.0, 1.0, 0.06)
# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(25.2 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music15.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
