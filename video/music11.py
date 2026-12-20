# Original music for promo v11 "Cloud Pay" (120 BPM, A minor -> C major, 25 s). All synthesized.
import numpy as np, wave, sys
SR = 44100; D = 25.0; N = int(SR * D)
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

def key(t0, g=1.0):
    t = T(0.05); s = rng.standard_normal(len(t)) * np.exp(-t * 120)
    s = np.diff(np.concatenate([[0], s])); add(s * 0.18, t0, 0.15 * np.sin(t0 * 40), g)
def tap(t0, g=1.0): pop(t0, 91, 0.9 * g); key(t0, 0.6 * g)
def notif(t0, g=1.0): bell(t0, 88, 0.9 * g, 0.7); bell(t0 + 0.09, 93, 0.8 * g, 0.7)
def clock(t0, g=1.0):
    t = T(0.04); add(np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 150) * 0.12, t0, 0.3, g)
def scan(t0, d, g=1.0):
    t = T(d); fr = 600 + 1400 * (t / d) ** 2; s = np.sin(2 * np.pi * np.cumsum(fr) / SR)
    add(s * np.minimum(1, t / 0.05) * (1 - t / d) * 0.05, t0, 0, g)
mn = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 56, 59]]  # Am F G E
mj = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]  # C G Am F
mjr = [48, 43, 45, 41]

# 0-2 hook
drone(0, 2.0, 0.9); pad(0, 2.0, mn[0], 0.7, 0.2)
for k in range(8): tick(k * 0.125, 0.25)
pop(0.5, 76, 1.0); kick(0.5, 0.8)
kick(1.0, 1.1); clap(1.0, 1.0); stab(1.0, mn[0], 1.0, 0.5); crash(1.0, 0.6); braam(1.0, 1.2, 0.5, base=45)
swish(2.0, 0.4, 0.9)
# 2-6 problem (tense, half-time)
for k, b in enumerate(np.arange(2.0, 6.0, BAR)):
    pad(b, BAR, mn[k % 4], 0.6, 0.15)
    for j in range(4): bass(b + j * 0.5, [45, 41][k % 2] + 12, 0.4, 0.7)
for b in np.arange(2.0, 6.0, 1.0): kick(b, 0.8); clap(b + 0.5, 0.5)
for x in np.arange(2.0, 6.0, 0.25): clock(x, 0.8 if (x * 4) % 2 == 0 else 0.4)
for x in (2.3, 2.9, 3.5, 4.1, 4.7): notif(x, 0.9)
buzz(5.3, 1.1); thud(5.3, 1.0)
riser(5.0, 1.0, 1.0); revswell(5.4, 0.6, 0.9)
# 6 reveal
impact(6.0, 1.4); crash(6.0, 0.8); braam(6.0, 1.6, 0.5, base=48); ding(6.0, 0.8)
pop(6.6, 86, 1.0); pop(7.4, 89, 1.0); swish(8.0, 0.45, 1.0)
pad(6.0, 2.0, mj[0], 0.9, 0.5)
for k in range(8): bell(6.0 + k * 0.25, (mj[0] + [72])[(k * 3) % 4] + 12, 0.25, 0.4)
# 8-17 groove
for b in np.arange(8.0, 17.0, BEAT):
    kick(b, 0.9); hat(b + 0.25, 0.75, open_=True); hat(b + 0.125, 0.25); hat(b + 0.375, 0.25)
    if int(round(b / BEAT)) % 2 == 1: clap(b, 0.7)
for i, b in enumerate(np.arange(8.0, 17.0, BAR)):
    c = i % 4; pad(b, BAR, mj[c], 0.75, 0.35)
    for k in range(8): bass(b + k * 0.25, mjr[c] + 12 + (12 if k == 6 else 0), 0.22, 0.8)
    for k in range(4): pluck(b + k * 0.5 + 0.25, (mj[c] + [mj[c][0] + 12])[k] + 12, 0.35)
tap(9.8); swish(10.3, 0.35, 0.8, 1)
for x in np.arange(10.5, 11.1, 0.07): key(x, 0.9)
tap(11.5); swish(12.0, 0.35, 0.9, -1)
for k in range(6): tick(12.2 + k * 0.18, 0.3)
coin(13.3, 1.0); whoosh(13.3, 1.0, 0.8, 1); coin(14.3, 1.2)
notif(14.4, 1.3)
scan(14.85, 0.7, 1.2); notif(14.95, 0.8)
impact(15.55, 1.0); ding(15.55, 1.3); crash(15.55, 0.6)
for k in range(6): pop(15.7 + k * 0.08, 84 + k * 2, 0.5)
# 17-20 features
swish(17.0, 0.4, 1.0, 1)
for k in range(4): pop(17.3 + k * 0.5, [84, 86, 89, 91][k], 1.1); coin(17.3 + k * 0.5, 0.25)
for b in np.arange(17.0, 20.0, BEAT): kick(b); hat(b + 0.25, 1.0, open_=True)
pad(17.0, 3.0, mj[0], 1.0, 0.6)
riser(19.0, 1.0, 1.2); revswell(19.4, 0.6, 1.0)
for i in range(8): clap(19.5 + i / 16, 0.15 + 0.6 * i / 7)
# 20-25 finale
impact(20.0, 1.4); braam(20.0, 1.5, 0.5, base=48)
for b in np.arange(20.0, 24.0, BEAT):
    kick(b); hat(b + 0.25, 1.0, open_=True)
    if int(round(b / BEAT)) % 2 == 1: clap(b)
for bi_, b in enumerate((20.0, 22.0)):
    ch = mj[[3, 1][bi_]]; pad(b, 2.0, ch, 1.0, 0.55)
    for k in range(8): bass(b + k * 0.25, mjr[[3, 1][bi_]] + 12, 0.22)
    for k in range(8): bell(b + k * 0.25, (ch + [ch[0] + 12])[(k * 3) % 4] + 12, 0.3, 0.4)
pop(20.5, 86, 1.0); pop(21.0, 89, 1.2); pop(21.5, 94, 1.3); ding(21.5, 0.5); pop(22.0, 89, 0.8)
kick(24.0, 1.0); crash(24.0, 0.7); stab(24.0, mj[0] + [84], 1.2, 1.0)
# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(24.2 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music11.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
