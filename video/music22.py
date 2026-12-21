# music22: tropical house 104 BPM, marimba, steel pan, offbeat chords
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

BEAT = 0.575; BAR = BEAT * 4
def b(n): return n * BEAT
def marimba(t0, m, g=1.0, pan=0.0):
    t = T(0.5); fr = f(m)
    s = np.sin(2 * np.pi * fr * t) * np.exp(-t * 9) + 0.35 * np.sin(2 * np.pi * fr * 3.93 * t) * np.exp(-t * 30) + 0.2 * np.sin(2 * np.pi * fr * 9.2 * t) * np.exp(-t * 60)
    add(s * np.minimum(1, t / 0.002) * 0.1, t0, pan, g)
def steel(t0, m, d=0.5, g=1.0, pan=0.0):
    t = T(d); fr = f(m)
    s = np.sin(2 * np.pi * fr * t) + 0.5 * np.sin(2 * np.pi * fr * 2.0 * t) * np.exp(-t * 6) + 0.3 * np.sin(2 * np.pi * fr * 2.98 * t) * np.exp(-t * 10) + 0.15 * np.sin(2 * np.pi * fr * 4.2 * t) * np.exp(-t * 14)
    e = np.minimum(1, t / 0.004) * np.exp(-t * 3.5) * np.minimum(1, (d - t) / 0.03)
    add(s * e * 0.07, t0, pan, g)
def shaker(t0, g=1.0):
    t = T(0.07); n = rng.standard_normal(len(t)); n = n - onepole(n, 0.15)
    add(n * np.exp(-t * 55) * np.minimum(1, t / 0.008) * 0.05, t0, 0.35, g)
def snap(t0, g=1.0):
    t = T(0.15); n = rng.standard_normal(len(t)); n = n - onepole(n, 0.4)
    add(n * np.exp(-t * 40) * 0.12, t0, -0.15, g)
def offch(t0, ch, g=1.0):
    for k, m in enumerate(ch):
        t = T(0.22); s = np.sin(2 * np.pi * f(m) * t) + 0.3 * np.sin(4 * np.pi * f(m) * t)
        add(s * np.exp(-t * 14) * 0.04, t0, -0.3 + 0.2 * k, g)
def beep(t0, g=1.0):
    for k, m in enumerate((76, 72)):
        t = T(0.16); s = np.sign(np.sin(2 * np.pi * f(m) * t)) * 0.5 + np.sin(2 * np.pi * f(m) * t)
        add(onepole(s, 0.3) * np.minimum(1, (0.16 - t) / 0.02) * 0.05, t0 + k * 0.18, 0.1, g)
CH = [[64, 67, 71], [60, 64, 67], [55, 59, 62, 67], [62, 66, 69]]  # Em C G D
RT = [40, 36, 43, 38]
ARP = [[76, 79, 83, 79, 76, 71, 74, 76], [72, 76, 79, 76, 72, 67, 71, 72], [74, 79, 83, 79, 74, 71, 74, 79], [74, 78, 81, 78, 74, 69, 73, 74]]
LEAD = [[83, None, 81, 79, None, 76, 79, None], [79, None, 76, 74, None, 72, 74, None], [74, None, 76, 79, None, 83, 81, None], [81, None, 79, 78, None, 74, 76, None]]
def trop(x0, x1, g=1.0, lead=True, arp=True, drums=True):
    for x in np.arange(x0, x1 - 1e-6, BAR):
        c = int(round(x / BAR)) % 4
        if drums:
            for k in range(4): kick(x + b(k), 0.85 * g)
            snap(x + b(1), 0.8 * g); snap(x + b(3), 0.8 * g)
            for k in range(16): shaker(x + b(k * 0.25), (1.0 if k % 2 else 0.5) * g)
            for k in range(4): hat(x + b(k + 0.5), 0.22 * g)
        for k in range(4): offch(x + b(k + 0.5), CH[c], 0.9 * g)
        bass(x, RT[c], b(0.9), 0.8 * g); bass(x + b(1.5), RT[c], b(0.4), 0.55 * g); bass(x + b(2), RT[c] + 12, b(0.4), 0.5 * g); bass(x + b(2.5), RT[c], b(1.2), 0.7 * g)
        pad(x, BAR, CH[c], 0.22 * g, 0.35)
        if arp:
            for k, m in enumerate(ARP[c]): marimba(x + b(k * 0.5), m, 0.75 * g, 0.25 * (1 if k % 2 else -1))
        if lead:
            for k, m in enumerate(LEAD[c]):
                if m: steel(x + b(k * 0.5), m, b(0.6), 0.9 * g, 0.1)
# intro b0-b8: message pings piling up over marimba
for i in range(4): offch(b(i * 2), CH[i % 4], 0.6); pad(b(i * 2), b(2), CH[i % 4], 0.35, 0.3)
for k in range(16): marimba(b(k * 0.5), ARP[(k // 4) % 4][k % 8], 0.5, 0.2)
PING = [0.4, 1.0, 1.5, 2.6, 3.1, 3.5, 3.9, 4.3, 4.6, 4.9, 5.2, 5.45, 5.7, 5.9]
for i, p in enumerate(PING): pop(b(p), 88 + (i % 3) * 3, 0.55 + 0.25 * i / len(PING))
thud(b(2), 0.5); impact(b(2), 0.25)
riser(b(6), b(2), 1.0); revswell(b(7), b(1), 0.9); whoosh(b(7.2), 0.45, 1.0, -1)
# drop b8
impact(b(8), 0.7); crash(b(8), 0.75); steel(b(8), 83, 0.8, 1.2)
trop(b(8), b(31))
steel(b(10), 88, 0.4, 0.6); ding(b(10), 0.7)
beep(b(12), 1.0)
steel(b(14), 88, 0.4, 0.6); ding(b(14), 0.7)
swish(b(16), 0.4, 0.9)
for i in range(8): tick(b(17.5) + i * b(0.25), 0.9)
pop(b(20), 91, 1.0)
for k in range(3): pop(b(20.6 + k * 0.4), [84, 88, 91][k], 0.9)
ding(b(23), 1.0); coin(b(23.1), 0.7); swish(b(23.2), 0.4, 0.6)
swish(b(25.5), 0.45, 0.9)
# features b31-b37
swish(b(31), 0.45, 1.0); trop(b(31), b(35), 0.7, lead=False)
for k in range(4): pop(b(32 + k * 1.1), [84, 86, 89, 91][k], 1.0)
riser(b(35), b(2), 1.0); revswell(b(36), b(1), 0.9)
for i in range(8): snap(b(35) + i * b(0.25), 0.2 + 0.6 * i / 7)
# finale b37-
impact(b(37), 0.7); crash(b(37), 0.75); steel(b(37), 83, 0.8, 1.2)
trop(b(37), b(44.5))
pop(b(38), 86, 1.0); pop(b(39.5), 89, 1.1); pop(b(40.8), 91, 1.1); pop(b(42), 96, 1.2); ding(b(42), 0.4)
# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(25.0 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music22.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
