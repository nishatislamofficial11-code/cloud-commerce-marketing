# Original music for promo v8 "a seller's day" (120 BPM, D major, 26 s). All synthesized, no samples.
import numpy as np, wave, sys
SR = 44100; D = 26.0; N = int(SR * D)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(88)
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


chords = [[62, 66, 69], [57, 61, 64], [59, 62, 66], [55, 59, 62]]  # D A Bm G
roots = [38, 45, 47, 43]
def bell(t0, m, g=1.0, d=0.9):
    t = T(d); mod = np.sin(2 * np.pi * f(m) * 3.5 * t) * 2.2 * np.exp(-t * 6)
    add(np.sin(2 * np.pi * f(m) * t + mod) * np.exp(-t * 4.5) * 0.09, t0, 0.25 * np.sin(m), g)
def ding(t0, g=1.0): bell(t0, 86, 1.3 * g, 1.2); bell(t0 + 0.09, 93, 1.0 * g, 1.2)
def notif(t0, g=1.0): bell(t0, 88, 0.9 * g, 0.5); bell(t0 + 0.07, 95, 0.7 * g, 0.5)
def swish(t0, d=0.4, g=1.0, dirn=1): whoosh(t0 - d, d, g, dirn)
def clockspin(t0, d, g=1.0):
    n = 14
    for i in range(n): tick(t0 + d * (i / n) ** 0.8, g * (0.4 + 0.6 * i / n))
def rooster(t0, g=1.0):  # soft morning chime instead
    for k, m in enumerate([74, 78, 81, 86]): bell(t0 + k * 0.08, m, 0.8 * g, 1.0)
def lofi_kick(t0, g=1.0): kick(t0, 0.8 * g)

# 0-2 intro: ticking clock + soft pad, spin into morning
pad(0, 2.0, chords[0], 0.6, 0.15); drone(0, 2.0, 0.7)
for k in range(4): tick(k * 0.5, 0.9); tick(k * 0.5 + 0.25, 0.4)
bell(0.5, 74, 0.6); bell(1.0, 78, 0.6)
clockspin(1.3, 0.7, 1.0); riser(1.2, 0.8, 0.9)
swish(2.0, 0.5, 1.0)
# segment grooves
for si, b0 in enumerate((2.0, 6.0, 10.0, 14.0)):
    impact(b0, 0.7 + 0.15 * (si == 0)); crash(b0, 0.4)
    for b in np.arange(b0, b0 + 4.0, BEAT):
        kick(b, 0.9); hat(b + 0.25, 0.9, open_=True); hat(b + 0.125, 0.3); hat(b + 0.375, 0.3)
        if int(round(b / BEAT)) % 2 == 1: clap(b, 0.85)
    for bi_, b in enumerate(np.arange(b0, b0 + 4.0, BAR)):
        ch = chords[(si * 2 + bi_) % 4]; r = roots[(si * 2 + bi_) % 4] + 12
        pad(b, 2.0, ch, 0.85, 0.4)
        for k in range(8): bass(b + k * 0.25, r + (12 if k in (3, 6) else 0), 0.22, 0.85)
        for k in range(8): pluck(b + k * 0.25 + 0.125, (ch + [ch[0] + 12])[(k * 3) % 4] + 12, 0.28)
    if b0 < 14.0:
        clockspin(b0 + 3.35, 0.6, 0.9); swish(b0 + 4.0, 0.45, 1.0, 1 if si % 2 else -1)
rooster(2.0, 1.0)
# S1 morning: 4 order notifications
for t0 in (2.5, 3.0, 3.5, 4.0): notif(t0, 1.1); pop(t0, 86, 0.6)
# S2 noon: 4 bookings flip
for i, t0 in enumerate((6.75, 7.25, 7.75, 8.25)): tick(t0 - 0.05, 1.0); pop(t0, [83, 86, 90, 93][i], 1.1)
ding(8.75, 0.8)
# S3 afternoon: SMS + tracking steps
notif(10.5, 1.3)
for i, t0 in enumerate((11.25, 11.75, 12.25, 12.75)): pop(t0, [81, 85, 88, 93][i], 1.0)
ding(12.75, 0.8)
# S4 evening: report bars
for k in range(7): pop(14.5 + k * 0.125, [74, 78, 81, 83, 86, 88, 93][k], 0.8)
coin(15.5, 0.8); coin(16.0, 0.7); pop(16.5, 90, 1.0)
riser(17.2, 0.8, 0.8); clockspin(17.35, 0.6, 0.9); swish(18.0, 0.5, 1.0)
# S5 night: softer, half-time, chat
pad(18.0, 3.0, chords[2], 1.0, 0.25); drone(18.0, 3.0, 0.6)
for b in (18.0, 19.0, 20.0): kick(b, 0.7); clap(b + 0.5, 0.5)
for k in range(24): hat(18.0 + k * 0.125, 0.25)
for k in range(6): bell(18.0 + k * 0.5, [78, 81, 86, 81, 78, 74][k], 0.5, 0.9)
pop(18.5, 84, 1.1); for_typ = [tick(18.85 + k * 0.08, 0.4) for k in range(4)]
pop(19.25, 88, 1.1); pop(19.75, 84, 1.0); ding(20.25, 0.7)
riser(20.2, 0.8, 1.2); revswell(20.5, 0.5, 1.0)
for i in range(8): clap(20.5 + i / 16, 0.15 + 0.7 * i / 7)
# 21-26 finale
impact(21.0, 1.4); braam(21.0, 1.5, 0.6, base=38); rooster(21.0, 1.2)
for b in np.arange(21.0, 25.0, BEAT):
    kick(b); hat(b + 0.25, 1.0, open_=True)
    if int(round(b / BEAT)) % 2 == 1: clap(b)
for bi_, b in enumerate((21.0, 23.0)):
    ch = chords[bi_ * 2 % 4]; pad(b, 2.0, ch, 1.0, 0.55)
    for k in range(8): bass(b + k * 0.25, roots[bi_ * 2 % 4] + 12, 0.22)
    for k in range(8): bell(b + k * 0.25, (ch + [ch[0] + 12])[(k * 3) % 4] + 12, 0.3, 0.4)
pop(21.5, 86, 1.0); pop(22.0, 90, 1.2); pop(22.25, 93, 0.8); pop(22.5, 86, 1.3); ding(22.5, 0.6); pop(23.0, 90, 0.8)
kick(25.0, 1.0); crash(25.0, 0.7); stab(25.0, chords[0] + [74], 1.2, 1.0)
for i, m in enumerate([74, 78, 81, 86]): bell(25.0 + i * 0.125, m, 0.8)

# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(25.2 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music8.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
