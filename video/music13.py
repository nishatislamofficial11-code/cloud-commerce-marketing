# Original music for promo v13 "fraud check" (thriller trap 140 BPM half-time, D minor -> F major, 25.5 s). All synthesized.
import numpy as np, wave, sys
SR = 44100; D = 25.5; N = int(SR * D)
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

BEAT = 60 / 140; BAR = BEAT * 4
def b(n): return n * BEAT
def b808(t0, m, d, g=1.0, glide=0):
    t = T(d); fr = f(m - 24) * (1 + glide * np.minimum(1, t / 0.12)) ; ph = np.cumsum(2 * np.pi * fr / SR)
    s = np.tanh(np.sin(ph) * 2.2) * np.minimum(1, t / 0.005) * np.exp(-t * 1.1) * np.minimum(1, (d - t) / 0.03)
    tt = T(0.05); add(np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 60) * 0.3, t0, 0, g)
    add(s * 0.30, t0, 0, g)
def snr(t0, g=1.0):
    t = T(0.3); x = rng.standard_normal(len(t)); x = x - onepole(x, 0.3)
    add((x * np.exp(-t * 16) * 0.22 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.25), t0, 0, g)
def hh(t0, g=1.0):
    t = T(0.04); x = np.diff(rng.standard_normal(len(t) + 1)); add(x * np.exp(-t * 90) * 0.07, t0, 0.25, g)
def roll(t0, d, n, g=1.0):
    for k in range(n): hh(t0 + k * d / n, g * (0.5 + 0.5 * k / n))
def dpluck(t0, m, g=1.0):
    t = T(0.5); s = saw(f(m), t, 8) * np.exp(-t * 9); add(onepole(s, 0.2) * 0.25, t0, 0.35 * np.sin(m), g)
def scanS(t0, d, g=1.0):
    t = T(d); fr = 300 + 2200 * (t / d); s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 18 * t))
    add(s * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05) * 0.05, t0, 0, g)
def alarm(t0, g=1.0):
    for k in range(2):
        t = T(0.16); add(np.sign(np.sin(2 * np.pi * (880 - 220 * k) * t)) * np.exp(-t * 6) * 0.05, t0 + k * 0.17, 0, g)
def lock(t0, g=1.0):
    t = T(0.12); add(rng.standard_normal(len(t)) * np.exp(-t * 60) * 0.25, t0, 0, g); thud(t0 + 0.06, 0.9 * g); tick(t0 + 0.1, 1.0 * g)
MN = [[62, 65, 69], [58, 62, 65], [55, 58, 62], [57, 61, 64]]  # Dm Bb Gm A
MR = [38, 34, 31, 33]
MJ = [[65, 69, 72], [60, 64, 67], [62, 65, 69], [58, 62, 65]]  # F C Dm Bb
JR = [41, 36, 38, 34]

# hook bars 0-1
drone(0, b(8), 0.9); pad(0, b(8), MN[0], 0.6, 0.15)
for k in range(16): tick(b(k * 0.5), 0.35)
pop(b(2), 74, 0.8); kick(b(2), 0.7)
b808(b(4), 50, b(3), 1.0); snr(b(4), 1.0); crash(b(4), 0.5); braam(b(4), 1.3, 0.55, base=38); stab(b(4), MN[0], 0.8, 0.5)
riser(b(6), b(2), 0.7); swish(b(8), 0.4, 0.8)
# tension groove bars 2..8 (b8..b36)
for bar in range(2, 9):
    t0 = b(bar * 4); c = (bar - 2) % 4
    pad(t0, BAR, MN[c], 0.7, 0.2)
    kick(t0, 0.9); b808(t0, MR[c] + 12, b(1.4), 0.9); kick(t0 + b(2.5), 0.7); b808(t0 + b(2.5), MR[c] + 12, b(1.2), 0.7, 0.03 if c == 3 else 0)
    snr(t0 + b(2), 0.85)
    for k in range(8): hh(t0 + b(k * 0.5), 0.8 if k % 2 == 0 else 0.5)
    if bar % 2 == 1: roll(t0 + b(3.5), b(0.5), 6, 0.8)
    for k in range(4): dpluck(t0 + b(k), (MN[c] + [MN[c][0] + 12])[k] + 12, 0.5)
for k in range(56): tick(b(8 + k * 0.5), 0.18)
# events
pop(b(8), 79, 0.9); pop(b(9), 81, 0.9)
for x in (b(10), b(10.4)): pop(x, 86, 0.5)
pop(b(11), 74, 0.6)
pop(b(12), 84, 0.7); tap = lambda x: (pop(x, 91, 0.9), tick(x, 0.8)); tap(b(14))
scanS(b(14), b(2), 1.2)
impact(b(16), 0.8); crash(b(16), 0.4)
for k in range(12): pop(b(16) + k * b(3) / 12, 70 + k * 2, 0.25)
for k, x in enumerate((b(19), b(20), b(21), b(22))): pop(x, [88, 86, 64, 62][k], 0.8)
alarm(b(23), 0.9)
ding(b(24), 1.0); thud(b(24), 0.8)
buzz(b(26), 1.1); thud(b(26), 1.1); alarm(b(26.3), 0.8)
pop(b(28), 84, 0.7); tap(b(30)); lock(b(30.6), 1.2); impact(b(31), 0.6)
coin(b(32), 0.8)
# features bars 9..10 (b36..b44) -> brighter
swish(b(36), 0.45, 1.0); impact(b(36), 0.7)
for bar in (9, 10):
    t0 = b(bar * 4); c = bar - 9
    pad(t0, BAR, MJ[c], 0.9, 0.45)
    for k in range(4):
        kick(t0 + b(k), 0.9)
        if k % 2: clap(t0 + b(k), 0.7)
        hat(t0 + b(k) + b(0.5), 0.8, open_=True)
    for k in range(8): bass(t0 + b(k * 0.5), JR[c] + 12, b(0.45), 0.8)
    for k in range(8): bell(t0 + b(k * 0.5), (MJ[c] + [MJ[c][0] + 12])[(k * 3) % 4] + 12, 0.3, 0.4)
pop(b(37), 86, 0.8); pop(b(38), 84, 1.0); pop(b(40), 86, 1.0); pop(b(42), 89, 1.0)
# slam bar 11
riser(b(43), b(1), 0.8); b808(b(44), 50, b(2), 1.0); snr(b(44), 1.0); stab(b(44), MN[0], 1.0, 0.4)
b808(b(46), 53, b(2), 1.0); snr(b(46), 1.0); stab(b(46), MJ[0], 1.0, 0.4); crash(b(46), 0.6)
revswell(b(47), b(1), 1.0)
for i in range(8): hh(b(47) + i * b(0.125), 0.4 + 0.6 * i / 7)
# finale b48..
impact(b(48), 1.4); crash(b(48), 0.8); braam(b(48), 1.6, 0.45, base=41)
for bar in (12, 13):
    t0 = b(bar * 4); c = [0, 3][bar - 12]
    pad(t0, BAR, MJ[c], 1.0, 0.55)
    for k in range(4):
        kick(t0 + b(k)); hat(t0 + b(k) + b(0.5), 1.0, open_=True)
        if k % 2: clap(t0 + b(k))
    for k in range(8): bass(t0 + b(k * 0.5), JR[c] + 12, b(0.45))
    for k in range(8): bell(t0 + b(k * 0.5), (MJ[c] + [MJ[c][0] + 12])[(k * 3) % 4] + 12, 0.3, 0.4)
pop(b(48.5), 86, 1.0); pop(b(50), 89, 1.1); pop(b(51), 91, 1.1); pop(b(52), 96, 1.2); ding(b(52), 0.4)
kick(b(56), 1.0); crash(b(56), 0.7); stab(b(56), MJ[0] + [84], 1.2, 1.0); b808(b(56), 41 + 12, 1.2, 0.8)
# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(24.6 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music13.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
