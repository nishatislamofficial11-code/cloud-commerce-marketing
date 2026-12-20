# music16: afro-house 120 BPM (log drum, marimba, shaker, congas) for reel16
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

BEAT = 60 / 120; BAR = BEAT * 4
def b(n): return n * BEAT
def logd(t0, m, d=0.45, g=1.0, glide=0):
    t = T(d); fr = f(m) * (1 + 0.6 * np.exp(-t * 40)) * 2 ** (glide * np.minimum(1, t / d) / 12)
    ph = 2 * np.pi * np.cumsum(fr) / SR; s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.1 * np.tanh(3 * np.sin(ph))
    add(s * np.exp(-t * 5) * np.minimum(1, t / 0.003) * np.minimum(1, (d - t) / 0.02) * 0.22, t0, 0, g)
def mar(t0, m, g=1.0, pan=0.0):
    t = T(0.6); fr = f(m); s = np.sin(2 * np.pi * fr * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * fr * 4 * t) * np.exp(-t * 30) + 0.1 * np.sin(2 * np.pi * fr * 10 * t) * np.exp(-t * 60)
    add(s * np.minimum(1, t / 0.002) * 0.08, t0, pan, g)
def shk(t0, g=1.0):
    t = T(0.06); x = rng.standard_normal(len(t)); x = x - onepole(x, 0.5); add(x * np.exp(-t * 70) * 0.035, t0, 0.3, g)
def conga(t0, m, g=1.0, pan=0.0):
    t = T(0.25); fr = f(m) * (1 + 0.15 * np.exp(-t * 60)); s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 16)
    add(s * 0.12, t0, pan, g)
def rim(t0, g=1.0):
    t = T(0.05); s = np.sin(2 * np.pi * 1700 * t) * np.exp(-t * 120) + rng.standard_normal(len(t)) * np.exp(-t * 200) * 0.3; add(s * 0.07, t0, -0.2, g)
CH = [[62, 65, 69], [58, 62, 65], [65, 69, 72], [60, 64, 67]]  # Dm Bb F C
RT = [38, 34, 41, 36]
MEL = [0, 2, 1, 2, 0, 1, 2, 1]
LOGP = [(0, 0), (0.75, 0), (1.5, 7), (2.5, 0), (3, 12), (3.5, 7)]
def groove(x0, x1, g=1.0, full=True, logs=True, marim=True):
    for i, x in enumerate(np.arange(x0, x1 - 1e-6, BAR)):
        c = (bar_of(x)) % 4; pad(x, BAR, CH[c], 0.45 * g, 0.3)
        for k in range(4):
            kick(x + b(k), 0.85 * g)
            if k % 2: clap(x + b(k), 0.4 * g)
            hat(x + b(k) + b(0.5), 0.4 * g, open_=True)
        for k in range(16): shk(x + b(k * 0.25), (1.0 if k % 2 else 0.55) * g)
        if full:
            for k, (p, m) in enumerate(((0.75, 74), (1.5, 69), (2.25, 71), (3.25, 69), (3.75, 67))): conga(x + b(p), m - 12, 0.7 * g, 0.4 if k % 2 else -0.4)
            rim(x + b(1.5), 0.8 * g); rim(x + b(3.75), 0.6 * g)
        if logs:
            for p, d in LOGP: logd(x + b(p), RT[c] + d, 0.42, 0.9 * g)
        if marim:
            for k in range(8): mar(x + b(k * 0.5) + (b(0.25) if k in (3, 6) else 0), CH[c][MEL[k]] + 12, 0.8 * g, -0.3 if k % 2 else 0.3)
# hook b0-b6: sparse, marimba + shaker, counters ticking
for k in range(12): mar(b(k * 0.5), [74, 77, 81, 77][k % 4], 0.7, 0.2)
for k in range(24): shk(b(k * 0.25), 0.7)
for x in np.arange(b(0.4), b(3.8), 0.11): tick(x, 0.35)
logd(0, 38, 1.2, 0.8); logd(b(2), 34, 1.2, 0.8)
for k in range(4): kick(b(k), 0.6); clap(b(k) + b(0.5), 0.15)
impact(b(4), 0.8); thud(b(4), 1.0); buzz(b(4.2), 0.5)
# problem b6-b10
pop(b(6), 88, 0.9)
for k in range(3): pop(b(6.6 + k * 0.7), [79, 81, 84][k], 0.8); 
pad(b(6), b(4), [62, 65, 69], 0.4, 0.2); logd(b(6), 38, 1.5, 0.7); logd(b(8), 33, 1.5, 0.7)
swish(b(8.8), 0.35, 0.8, -1); riser(b(8), b(2), 1.0); revswell(b(9), b(1), 0.9)
for i in range(8): clap(b(9) + i * b(0.125), 0.15 + 0.6 * i / 7)
# reveal b10
impact(b(10), 1.4); crash(b(10), 0.8); braam(b(10), 1.4, 0.35, base=38); stab(b(10), CH[0], 1.0, 0.5)
groove(b(12), b(30))
logd(b(10), 38, 0.8, 1.0); logd(b(11), 45, 0.6, 0.9, glide=-7)
swish(b(12), 0.4, 0.8)
for x in (b(16.5), b(20.5), b(24)): swish(x, 0.3, 0.6); pop(x, 91, 0.8)
for k in range(4): pop(b(17.5 + k * 0.5), [84, 86, 88, 91][k], 0.7)
for k in range(2): pop(b(21.3 + k * 0.6), [86, 89][k], 0.7)
pop(b(25), 93, 1.0); swish(b(25.4), 0.3, 0.6)
for x in np.arange(b(25.8), b(27.2), 0.08): tick(x, 0.4)
pop(b(27.5), 96, 1.0); ding(b(28), 1.1); impact(b(28), 0.6); crash(b(28), 0.5); coin(b(28.3), 0.7)
# pixel b30-b37: filtered break + beams
pad(b(30), b(4), CH[2], 0.7, 0.6)
for k in range(3): whoosh(b(30.6 + k * 0.5), 0.4, 0.7, 1); bell(b(31 + k * 0.5), [86, 89, 93][k], 0.8)
groove(b(30), b(34), 0.6, full=False, logs=False)
for k in range(8): logd(b(30) + b(k * 0.5), RT[2] + [0, 12][k % 2], 0.3, 0.5)
impact(b(34), 0.9); crash(b(34), 0.5)
groove(b(34), b(38), 1.0)
for k in range(5): pop(b(34.4 + k * 0.4), 84 + k * 2, 0.7)
# features b37-b43
swish(b(37), 0.45, 1.0)
for k in range(4): pop(b(38 + k), [84, 86, 89, 91][k], 1.0)
groove(b(38), b(42), 0.85)
riser(b(41), b(2), 1.1); revswell(b(42), b(1), 1.0)
for i in range(8): clap(b(42) + i * b(0.125), 0.2 + 0.7 * i / 7)
# finale b43-
impact(b(43), 1.4); crash(b(43), 0.8); braam(b(43), 1.5, 0.45, base=50)
groove(b(43), b(51), 1.0)
pop(b(43.5), 86, 1.0); pop(b(44.5), 89, 1.1); pop(b(45.5), 91, 1.1); pop(b(46.5), 96, 1.2); ding(b(46.5), 0.4)
for k, m in enumerate((74, 77, 81, 86)): mar(b(51) + k * 0.06, m, 1.0)
pad(b(51), 2.5, CH[0], 0.8, 0.5); logd(b(51), 38, 1.6, 0.9)
# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(24.8 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music16.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
