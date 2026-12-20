# Original music for promo v14 "all inboxes in one place" (future funk 112 BPM, E minor -> G major, 26.3 s). All synthesized.
import numpy as np, wave, sys
SR = 44100; D = 26.3; N = int(SR * D)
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

BEAT = 60 / 112; BAR = BEAT * 4
def b(n): return n * BEAT
def slap(t0, m, d=0.22, g=1.0):
    t = T(d); fr = f(m - 12); s = saw(fr, t, 12)
    cut = 0.05 + 0.6 * np.exp(-t * 25); y = onepole(s, cut)
    add(np.tanh(y * 2.5) * np.minimum(1, t / 0.003) * np.exp(-t * 7) * 0.16, t0, 0, g)
def wah(t0, ch, d=0.25, g=1.0):
    t = T(d); s = np.zeros_like(t)
    for m in ch: s += saw(f(m + 12), t, 12)
    cut = 0.04 + 0.3 * np.sin(np.pi * np.minimum(1, t / d)) ** 2; y = onepole(s, cut)
    add(y * np.exp(-t * 5) * 0.09, t0, -0.25, g); add(np.roll(y, 200) * np.exp(-t * 5) * 0.09, t0, 0.25, g)
def guit(t0, m, g=1.0):
    t = T(0.18); s = saw(f(m + 12), t, 14); y = onepole(s, 0.25)
    add(y * np.exp(-t * 18) * 0.12, t0, 0.4, g)
def tri(t0, m, d=0.4, g=1.0):
    t = T(d); s = np.sign(np.sin(2 * np.pi * f(m) * t)) * 0.3 + np.sin(2 * np.pi * f(m) * t)
    add(onepole(s, 0.3) * np.exp(-t * 6) * 0.07, t0, 0.15, g)
def notif(t0, m=88, g=1.0): bell(t0, m, 0.9 * g, 0.6); bell(t0 + 0.08, m + 5, 0.8 * g, 0.6)
def key(t0, g=1.0):
    t = T(0.05); x = rng.standard_normal(len(t)) * np.exp(-t * 120); x = np.diff(np.concatenate([[0], x])); add(x * 0.18, t0, 0.15 * np.sin(t0 * 40), g)
EM = [[64, 67, 71], [60, 64, 67], [62, 66, 69], [59, 62, 66]]  # Em C D Bm
ER = [40, 36, 38, 35]
GJ = [[67, 71, 74], [64, 67, 71], [60, 64, 67], [62, 66, 69]]  # G Em C D
GR = [43, 40, 36, 38]
def groove(t0, ch, r, g=1.0, full=True):
    for k in range(4):
        x = t0 + b(k); kick(x, 0.95 * g)
        if k % 2: clap(x, 0.75 * g)
        hat(x + b(0.5), 0.8 * g, open_=True); hat(x + b(0.25), 0.3 * g); hat(x + b(0.75), 0.3 * g)
    pat = [0, 0.75, 1.5, 2, 2.5, 3.25, 3.5]; nts = [r, r + 12, r, r + 7, r + 12, r + 10, r + 12]
    for p, n in zip(pat, nts): slap(t0 + b(p), n + 12, 0.2, 0.9 * g)
    if full:
        for p in (0.5, 1.5, 2.75, 3.5): wah(t0 + b(p), ch, b(0.45), 0.9 * g)
        for k in range(8): guit(t0 + b(k * 0.5 + 0.25), ch[k % 3], 0.5 * g)

# hook b0-b4
for k, x in enumerate((b(0.5), b(1), b(1.5))): notif(x, [84, 88, 91][k], 1.0); pop(x, [79, 83, 86][k], 0.6)
pad(0, b(4), EM[0], 0.6, 0.25)
kick(b(3), 1.0); clap(b(3), 1.0); stab(b(3), EM[0], 1.0, 0.45); crash(b(3), 0.6); swish(b(4), 0.4, 0.9)
# chaos b4-b12 (Em), lots of notifs
for i, x in enumerate(np.arange(b(4), b(12), BAR)):
    c = i % 4; groove(x, EM[c], ER[c] + 12, 0.85); pad(x, BAR, EM[c], 0.5, 0.3)
for k, x in enumerate(np.arange(b(4.5), b(11), b(0.5))): notif(x, [84, 86, 88, 91, 93][k % 5], 0.45)
buzz(b(10), 0.9); thud(b(10), 0.8)
riser(b(10.5), b(1.5), 1.0); revswell(b(11), b(1), 0.9)
# merge b12
for k in range(3): whoosh(b(11.6) + k * 0.05, 0.35, 0.6, 1)
impact(b(12), 1.4); crash(b(12), 0.8); braam(b(12), 1.4, 0.4, base=43); ding(b(13), 0.9)
pad(b(12), b(4), GJ[0], 0.9, 0.5)
for k in range(8): bell(b(12) + b(k * 0.5), (GJ[0] + [79])[(k * 3) % 4] + 12, 0.3, 0.5)
swish(b(16), 0.4, 0.9)
# inbox demo b16-b36 (G major)
for i, x in enumerate(np.arange(b(16), b(36), BAR)):
    c = i % 4; groove(x, GJ[c], GR[c] + 12, 0.85); pad(x, BAR, GJ[c], 0.5, 0.35)
for x in (b(16), b(17), b(18)): notif(x, 88, 0.8)
pop(b(20), 86, 0.7)
for x in np.arange(b(22), b(23.6), 0.1): key(x, 0.8)
pop(b(24), 91, 0.9); swish(b(24.3), 0.3, 0.6, -1)
for x in np.arange(b(26), b(27.8), 0.09): key(x, 0.8)
pop(b(28), 93, 1.0); whoosh(b(28) - 0.05, 0.3, 0.7, 1)
ding(b(30), 0.9)
swish(b(32), 0.4, 0.9); pop(b(33), 79, 1.0); tick(b(33), 1.0); pop(b(34), 86, 0.8)
# features b36-b42
swish(b(36), 0.45, 1.0)
for i, x in enumerate(np.arange(b(36), b(42), BAR)):
    c = i % 4; groove(x, GJ[c], GR[c] + 12, 1.0)
for k in range(3): pop(b(37 + k * 1.5), [84, 88, 91][k], 1.1)
riser(b(40), b(2), 1.2); revswell(b(41), b(1), 1.0)
for i in range(8): clap(b(41) + i * b(0.125), 0.2 + 0.7 * i / 7)
# finale b42-b49
impact(b(42), 1.4); crash(b(42), 0.8); braam(b(42), 1.5, 0.45, base=43)
for i, x in enumerate((b(42), b(46))):
    c = [0, 3][i]; groove(x, GJ[c], GR[c] + 12, 1.0); pad(x, BAR, GJ[c], 1.0, 0.55)
    for k in range(8): bell(x + b(k * 0.5), (GJ[c] + [GJ[c][0] + 12])[(k * 3) % 4] + 12, 0.3, 0.4)
pop(b(42.5), 86, 1.0); pop(b(43.5), 89, 1.1); pop(b(44.5), 91, 1.1); pop(b(45.5), 96, 1.2); ding(b(45.5), 0.4)
kick(b(48), 1.0); crash(b(48), 0.7); stab(b(48), GJ[0] + [86], 1.2, 1.0); slap(b(48), 43 + 12, 0.6, 1.0)
# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(25.6 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music14.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
