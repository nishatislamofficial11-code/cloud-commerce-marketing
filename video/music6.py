# Original music for promo v6 (120 BPM half-time trap/cinematic, F minor, 28 s). All synthesized, no samples.
import numpy as np, wave, sys
SR = 44100; D = 28.0; N = int(SR * D)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(66)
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


chords = [[65, 68, 72], [61, 65, 68], [63, 67, 70], [60, 64, 67]]  # Fm Db Eb C
roots = [41, 37, 39, 36]
def b808(t0, m, d=0.6, g=1.0, glide_to=None):
    t = T(d); fr = f(m - 12) * np.ones_like(t)
    if glide_to is not None: fr = fr * (2 ** ((glide_to - m) / 12)) ** np.clip((t - d * 0.4) / (d * 0.4), 0, 1)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR); s = np.tanh(s * 2.2) * 0.6 + np.sin(2 * np.pi * np.cumsum(fr) / SR) * 0.4
    e = np.minimum(1, t / 0.005) * np.exp(-t * 2.2) * np.minimum(1, (d - t) / 0.03)
    add(s * e * 0.30, t0, 0, g)
def snare(t0, g=1.0):
    t = T(0.35); x = rng.standard_normal(len(t)); x = x - onepole(x, 0.05)
    body = np.sin(2 * np.pi * np.cumsum(220 * (1 + 0.5 * np.exp(-t * 40))) / SR) * np.exp(-t * 25)
    add((x * np.exp(-t * 14) * 0.22 + body * 0.18), t0, 0, g); clap(t0, 0.5 * g)
def roll(t0, d, n, g=1.0):
    for i in range(n): hat(t0 + d * i / n, g * (0.4 + 0.6 * i / n))
def bell(t0, m, g=1.0, d=0.9):
    t = T(d); mod = np.sin(2 * np.pi * f(m) * 3.5 * t) * 2.2 * np.exp(-t * 6)
    add(np.sin(2 * np.pi * f(m) * t + mod) * np.exp(-t * 4.5) * 0.09, t0, 0.25 * np.sin(m), g)
def ding(t0, g=1.0):
    bell(t0, 84, 1.3 * g, 1.2); bell(t0 + 0.09, 91, 1.0 * g, 1.2); coin(t0 + 0.02, 0.5 * g)
def key(t0, g=1.0):
    t = T(0.04); x = np.diff(rng.standard_normal(len(t) + 1))
    add(x * np.exp(-t * 160) * 0.10 + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 220) * 0.05, t0, rng.uniform(-.3, .3), g)
def hit(t0, ch, g=1.0):  # orchestral-ish hit
    braam(t0, 1.0, 0.7 * g, base=ch[0] - 24); stab(t0, ch, 1.1 * g, 0.5); kick(t0, g); crash(t0, 0.6 * g)
def swish(t0, d=0.4, g=1.0, dirn=1): whoosh(t0 - d, d, g, dirn)
def scan(t0, d, g=1.0):
    t = T(d); p = t / d; s = np.sin(2 * np.pi * np.cumsum(600 + 1400 * p) / SR) * 0.05 * np.sin(np.pi * p)
    add(s, t0, -0.3, g); add(s, t0 + 0.01, 0.3, g)

# 0-3 intro
drone(0, 3.2, 1.2); pad(0, 3.0, chords[0], 0.6, 0.15)
impact(0.0, 0.5)
hit(0.5, chords[0], 0.9); hit(1.5, chords[1], 1.0)
roll(2.0, 1.0, 24, 0.9); riser(2.0, 1.0, 1.0); revswell(2.2, 0.8, 1.0)
for i in range(8): snare(2.5 + i / 16, 0.15 + 0.6 * i / 7)
# 3-6 orbit
impact(3.0, 1.3); braam(3.0, 1.8, 0.8, base=41); b808(3.0, 41 + 12, 1.0)
pad(3.0, 3.0, chords[0], 0.9, 0.35)
for i, t0 in enumerate((3.5, 3.75, 4.0, 4.25, 4.5, 4.75)): pop(t0, [80, 84, 87, 89, 92, 96][i], 1.0)
snare(4.0, 0.8); kick(4.75, 0.8); b808(4.75, 41 + 12, 0.5); snare(5.0, 0.7)
for k in range(8): hat(5.0 + k * 0.125, 0.5)
bell(5.0, 77, 1.0); bell(5.0, 84, 0.7)
roll(5.5, 0.5, 16, 0.8)
swish(6.0, 0.45, 1.1)
# 6-18 features: half-time trap groove, 2 s per feature
for bi_, b in enumerate(np.arange(6.0, 18.0, BAR)):
    ch = chords[bi_ % 4]; r = roots[bi_ % 4] + 12
    kick(b, 1.0); b808(b, r, 0.7)
    kick(b + 0.75, 0.8); b808(b + 0.75, r, 0.45)
    kick(b + 1.25, 0.8); b808(b + 1.25, r, 0.7, glide_to=r + (3 if bi_ % 2 else 5))
    snare(b + 1.0, 1.0)
    for k in range(16): hat(b + k * 0.125, 0.55 if k % 2 == 0 else 0.3)
    roll(b + 1.75, 0.25, 8, 0.7)
    pad(b, 2.0, ch, 0.8, 0.4)
    for k in range(4): bell(b + k * 0.5 + 0.25, (ch + [ch[0] + 12])[k] + 12, 0.35, 0.5)
    crash(b, 0.35)
    if b > 6.0: swish(b, 0.42, 0.95, 1 if bi_ % 2 else -1)
    sub_t = T(0.5); add(np.sin(2 * np.pi * 45 * sub_t) * np.exp(-sub_t * 6) * 0.25, b)
# 1 website: scroll ticks
for k in range(6): tick(6.3 + k * 0.2, 0.5)
pop(7.5, 89, 0.9)
# 2 chat
pop(8.25, 86, 1.2)
for k in range(3): tick(8.5 + k * 0.08, 0.5)
pop(8.75, 81, 1.2); pop(9.0, 88, 1.0); coin(9.0, 0.4)
pop(9.5, 86, 1.2); ding(9.75, 0.8)
# 3 pay
for k in range(8): key(10.2 + k * 0.06, 0.7)
scan(10.3, 0.7, 1.0); ding(11.0, 1.0)
# 4 courier
pop(12.25, 84, 1.0); whoosh(12.3, 1.2, 0.35); pop(12.75, 86, 1.0); pop(13.25, 88, 1.0); ding(13.5, 0.9)
# 5 fraud
scan(14.3, 0.9, 1.3)
for k in range(9): tick(14.3 + k * 0.1, 0.6)
ding(15.5, 1.0)
# 6 reports
for k in range(7): pop(16.25 + k * 0.125, [77, 80, 84, 85, 87, 89, 92][k], 0.9)
coin(17.0, 0.7); coin(17.25, 0.7)
# 18-20 montage
hit(18.0, chords[0], 0.8)
for b in np.arange(18.0, 20.0, BEAT): kick(b, 0.9); hat(b + 0.25, 0.9, open_=True)
snare(19.0, 1.0); b808(18.0, 53, 0.9)
for k in range(6): pop(18.0 + k * 0.25, [80, 84, 87, 89, 92, 96][k], 1.1)
pad(18.0, 2.0, chords[2], 1.0, 0.55)
# 20-22 build
hit(20.0, chords[3], 1.0); b808(20.0, 48, 1.0, glide_to=41)
pad(20.0, 2.0, chords[3], 1.0, 0.6)
for i in range(32): snare(20.5 + i / 21.33, 0.08 + 0.7 * (i / 31) ** 1.5)
roll(21.0, 1.0, 32, 1.0); riser(20.2, 1.8, 1.3); revswell(21.0, 1.0, 1.2)
# 22-28 finale
impact(22.0, 1.5); braam(22.0, 2.0, 1.0, base=41); b808(22.0, 53, 1.2)
for bi_, b in enumerate(np.arange(22.0, 26.0, BAR)):
    ch = chords[bi_ % 4]; r = roots[bi_ % 4] + 12
    kick(b); b808(b, r, 0.7); kick(b + 0.75, 0.8); b808(b + 0.75, r, 0.45); kick(b + 1.25, 0.8); b808(b + 1.25, r, 0.6)
    snare(b + 1.0)
    for k in range(16): hat(b + k * 0.125, 0.5 if k % 2 == 0 else 0.28)
    pad(b, 2.0, ch, 1.0, 0.55)
    for k in range(8): bell(b + k * 0.25, (ch + [ch[0] + 12])[(k * 3) % 4] + 12, 0.3, 0.4)
pop(22.5, 84, 1.0); pop(23.0, 87, 1.1); pop(23.25, 91, 1.1); pop(23.5, 96, 1.1); pop(24.0, 84, 1.3); ding(24.0, 0.6)
pop(24.5, 89, 0.8)
hit(26.0, chords[0], 1.0); pad(26.0, 2.0, chords[0], 1.2, 0.5)
for i, m in enumerate([77, 80, 84, 89]): bell(26.0 + i * 0.125, m, 0.9)

# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(26.9 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music6.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
