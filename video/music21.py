# music21: future bass 150 BPM (half-time), supersaw chords, chops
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

BEAT = 0.4; BAR = BEAT * 4
def b(n): return n * BEAT
def ssaw(t0, ch, d, g=1.0, cut=0.25, wob=0.0, swell=True, pan=0.0):
    t = T(d)
    for k, m in enumerate(ch):
        for dt in (-0.12, -0.05, 0.0, 0.06, 0.13):
            s = saw(f(m) * 2 ** (dt / 12), t, 16)
            y = onepole(s, cut)
            e = np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.05)
            if swell: e = e * (0.25 + 0.75 * np.minimum(1, t / (d * 0.6)) ** 0.7)
            if wob > 0: e = e * (1 - wob * 0.5 * (1 - np.cos(2 * np.pi * t / b(0.5))))
            add(y * e * 0.026, t0, pan + 0.35 * dt / 0.13 * (1 if k % 2 else -1), g)
def snare(t0, g=1.0):
    t = T(0.35); n = rng.standard_normal(len(t)); n = n - onepole(n, 0.25)
    s = n * np.exp(-t * 14) * 0.22 + np.sin(2 * np.pi * (190 + 60 * np.exp(-t * 40)) * t) * np.exp(-t * 20) * 0.25
    add(np.tanh(s * 1.3), t0, 0.05, g)
def chop(t0, m, d=0.18, g=1.0, pan=0.0):
    t = T(d); fr = f(m) * (1 + 0.03 * np.exp(-t * 30)); ph = 2 * np.pi * np.cumsum(np.full(len(t), fr)) / SR
    s = np.sin(ph) + 0.5 * np.sin(2 * ph) * np.sin(2 * np.pi * 7 * t) + 0.35 * np.sin(3 * ph)
    e = np.minimum(1, t / 0.006) * np.minimum(1, (d - t) / 0.03); add(s * e * 0.07, t0, pan, g)
def keys(t0, ch, d, g=1.0):
    for k, m in enumerate(ch):
        t = T(d); s = np.sin(2 * np.pi * f(m) * t) + 0.3 * np.sin(4 * np.pi * f(m) * t) * np.exp(-t * 3)
        add(s * np.exp(-t * 1.6) * 0.05, t0 + k * 0.012, -0.3 + 0.2 * k, g)
CH = [[65, 69, 72, 76], [57, 64, 67, 72], [62, 65, 69, 72, 76], [58, 65, 69, 74]]  # Fmaj7 Am7 Dm9 Bbmaj7
RT = [41, 45, 38, 46]
CHOP = [[81, 84, 81, 79], [79, 76, 79, 81], [77, 81, 84, 86], [86, 84, 81, 77]]
def groove(x0, x1, g=1.0, full=True, chops=True):
    for x in np.arange(x0, x1 - 1e-6, BAR):
        c = int(round(x / BAR)) % 4
        kick(x, 1.0 * g); kick(x + b(2.5), 0.8 * g)
        snare(x + b(2), 0.9 * g); clap(x + b(2), 0.4 * g)
        for k in range(8): hat(x + b(k * 0.5), (0.25 if k % 2 else 0.12) * g)
        hat(x + b(3.75), 0.2 * g)
        bass(x, RT[c], b(2), 0.9 * g); bass(x + b(2.5), RT[c], b(1.3), 0.7 * g)
        if full:
            ssaw(x + b(0.1), CH[c], b(1.9), 0.9 * g, 0.28, 0.0); ssaw(x + b(2.6), CH[c], b(1.35), 0.8 * g, 0.3, 0.6)
        else:
            pad(x, BAR, CH[c], 0.35 * g, 0.4)
        if chops:
            for k, m in enumerate(CHOP[c]): chop(x + b(k * 0.75 + (0.5 if k == 3 else 0)), m, 0.16, 0.8 * g, 0.3 * (1 if k % 2 else -1))
# intro b0-b12: dreamy keys, filtered
for i in range(3): keys(b(i * 4), CH[i], b(4), 1.0)
pad(0, b(12), [65, 69, 72], 0.6, 0.3)
for k in range(12): pluck(b(k), [77, 81, 84, 81, 79, 76, 77, 81, 84, 86, 84, 81][k], 0.45)
pop(b(2), 86, 0.6); thud(b(5), 0.9); buzz(b(5.1), 0.3)
pop(b(7.5), 84, 0.5)
riser(b(8), b(4), 1.1); revswell(b(10), b(2), 1.0)
for i in range(16): snare(b(8) + i * b(0.25), 0.15 + 0.6 * (i / 15) ** 1.5)
# drop b12
impact(b(12), 0.9); crash(b(12), 0.7); braam(b(12), 1.2, 0.35, 41)
groove(b(12), b(46), 1.0)
# demo hits
whoosh(b(16), 0.35, 0.9, 1)
for i in range(5): tick(b(17) + i * b(0.4), 0.9)
pop(b(22), 86, 0.9); pop(b(27), 88, 0.9); pop(b(32), 89, 0.9)
pop(b(34), 93, 1.1); ding(b(34.3), 0.7); swish(b(34.6), 0.35, 0.7)
swish(b(36.5), 0.4, 0.9)
for i in range(5): tick(b(38) + i * b(0.35), 0.9)
pop(b(40.5), 91, 1.0); coin(b(41), 0.9); ding(b(41.2), 0.6)
# features b46-b54 lighter
swish(b(46), 0.45, 1.0)
for k in range(4): pop(b(47 + k * 1.5), [84, 86, 89, 91][k], 1.0)
groove(b(46), b(52), 0.7, full=False)
riser(b(52), b(2), 1.1); revswell(b(53), b(1), 1.0)
for i in range(8): snare(b(52) + i * b(0.25), 0.2 + 0.6 * i / 7)
# finale b54-
impact(b(54), 0.9); crash(b(54), 0.7); braam(b(54), 1.2, 0.35, 41)
groove(b(54), b(64), 1.0)
pop(b(55), 86, 1.0); pop(b(56.5), 89, 1.1); pop(b(58), 91, 1.1); pop(b(59.5), 96, 1.2); ding(b(59.5), 0.4)
ssaw(b(64), CH[0], 1.6, 1.0, 0.3, 0.0, swell=False); kick(b(64), 1.0)
# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(25.0 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music21.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
