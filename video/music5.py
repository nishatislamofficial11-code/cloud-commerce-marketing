# Original music for promo v5 (120 BPM, G major, 26 s). All synthesized, no samples.
import numpy as np, wave, sys
SR = 44100; D = 26.0; N = int(SR * D)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(55)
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


chords = [[67, 71, 74], [62, 66, 69], [64, 67, 71], [60, 64, 67]]  # G D Em C
roots = [43, 38, 40, 36]
def bell(t0, m, g=1.0, d=0.9):
    t = T(d); mod = np.sin(2 * np.pi * f(m) * 3.5 * t) * 2.2 * np.exp(-t * 6)
    s = np.sin(2 * np.pi * f(m) * t + mod) * np.exp(-t * 4.5)
    add(s * 0.09, t0, 0.25 * np.sin(m), g)
def key(t0, g=1.0):
    t = T(0.04); x = np.diff(rng.standard_normal(len(t) + 1))
    add(x * np.exp(-t * 160) * 0.10 + np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 220) * 0.05, t0, rng.uniform(-.3, .3), g)
def sparkle(t0, g=1.0):
    for k in range(6): bell(t0 + k * 0.045, [86, 90, 93, 98, 102, 105][k], 0.45 * g, 0.5)
def swish(t0, d=0.3, g=1.0, dirn=1): whoosh(t0 - d, d, g, dirn)   # lands at t0

# 0-2 hook: typing then slam
pad(0, 2.0, chords[2], 0.6, 0.2)
for k in range(12): key(0.12 + k * 0.065, 0.9)
kick(1.0, 1.0); clap(1.0, 1.0); stab(1.0, chords[2], 0.9); crash(1.0, 0.5)
swish(1.0, 0.25, 0.7)
# 2-4 answer + build
pop(2.0, 79, 1.4); kick(2.0, 0.8); bell(2.0, 79, 1.0)
pop(2.5, 86, 1.3); bell(2.5, 83, 1.0); kick(2.5, 0.7)
for b in np.arange(3.0, 4.0, 0.25): kick(b, 0.35 + 0.5 * (b - 3)); 
for i in range(16): clap(3.0 + i / 16, 0.1 + 0.8 * i / 15)
riser(2.6, 1.4, 1.0); swish(4.0, 0.4, 1.0)
# 4-12 build steps groove
impact(4.0, 1.0)
for b in np.arange(4.0, 12.0, BEAT):
    kick(b); hat(b + 0.25, 0.9, open_=True); hat(b + 0.125, 0.35); hat(b + 0.375, 0.35)
    if int(round(b / BEAT)) % 2 == 1: clap(b, 0.85)
for b in np.arange(4.0, 12.0, BAR):
    ch = chords[bar_of(b)]; pad(b, 2.0, ch, 0.8, 0.35)
    for k in range(8): bass(b + k * 0.25, roots[bar_of(b)] + 12 + (12 if k in (3, 6) else 0), 0.22, 0.85)
    for k in range(8): bell(b + k * 0.25, (ch + [ch[0] + 12])[(k * 3) % 4] + 12, 0.30, 0.4)
for t0 in (4.0, 6.0, 8.0, 10.0): crash(t0, 0.35)
for t0 in (5.65, 7.65, 9.65): swish(t0 + 0.35, 0.32, 0.8, 1)
# step 1 details
pop(4.5, 84, 1.0)
for k in range(8): key(4.55 + k * 0.08, 0.6)
pop(5.0, 88, 0.8)
# step 2: two themes then select
pop(6.0, 81, 1.1); pop(6.5, 86, 1.1); sparkle(7.0, 1.0); swish(7.0, 0.25, 0.6, -1)
# step 3: products drop
for i, t0 in enumerate((8.0, 8.5, 9.0, 9.5)): pop(t0, [79, 83, 86, 91][i], 1.2); coin(t0 + 0.02, 0.35)
# step 4: payment/courier chips
for i, t0 in enumerate((10.0, 10.25, 10.5, 10.75)): pop(t0, [86, 88, 91, 93][i], 1.0); tick(t0, 0.8)
riser(10.8, 1.2, 1.0); revswell(11.2, 0.8, 1.0)
for i in range(8): clap(11.5 + i / 16, 0.2 + 0.7 * i / 7)
# 12 live!
impact(12.0, 1.3); sparkle(12.0, 1.4); sparkle(12.25, 0.9)
stab(12.0, chords[0], 1.2, 0.8)
for b in np.arange(12.0, 14.0, BEAT):
    kick(b); hat(b + 0.25, 1.0, open_=True)
    if int(round(b / BEAT)) % 2 == 1: clap(b)
pad(12.0, 2.0, chords[0], 1.0, 0.6)
for k in range(8): bass(12.0 + k * 0.25, roots[0] + 12, 0.22)
swish(14.0, 0.38, 1.0, -1)
# 14-18 order journey: lighter groove + dings on nodes
for b in np.arange(14.0, 18.0, BEAT):
    kick(b, 0.85); hat(b + 0.25, 0.8, open_=True); hat(b + 0.125, 0.3)
    if int(round(b / BEAT)) % 2 == 1: clap(b, 0.7)
for b in np.arange(14.0, 18.0, BAR):
    ch = chords[bar_of(b)]; pad(b, 2.0, ch, 1.0, 0.45)
    for k in range(16): pluck(b + k * 0.125, (ch + [ch[0] + 12])[k % 4] + 12, 0.32)
    for k in range(4): bass(b + k * 0.5, roots[bar_of(b)] + 12, 0.45, 0.8)
for i, t0 in enumerate((14.5, 15.5, 16.5, 17.5)):
    bell(t0, [79, 83, 86, 91][i], 1.4, 1.0); bell(t0 + 0.08, [86, 90, 93, 98][i], 0.7, 0.8)
    whoosh(t0 - 0.62, 0.55, 0.45, 1 if i % 2 == 0 else -1)
coin(17.5, 1.0)
# 18-20 feature grid: 8 pops on 1/8 notes
impact(18.0, 0.8)
for b in np.arange(18.0, 20.0, BEAT):
    kick(b); hat(b + 0.25, 1.0, open_=True)
    if int(round(b / BEAT)) % 2 == 1: clap(b)
for b in (18.0,):
    ch = chords[2]; pad(b, 2.0, ch, 0.9, 0.6)
    for off in (0, 0.75, 1.5): stab(b + off, ch, 0.8)
    for k in range(8): bass(b + k * 0.25, roots[2] + 12, 0.22)
for k in range(8): pop(18.0 + k * 0.25, [79, 81, 83, 86, 88, 91, 93, 95][k], 1.0)
# 20-22 question + build
kick(20.0, 1.1); clap(20.0, 1.0); stab(20.0, chords[3], 1.1, 0.6); crash(20.0, 0.6)
pad(20.0, 2.0, chords[3], 1.0, 0.6)
for b in np.arange(20.5, 22.0, 0.5): kick(b, 0.6)
for i in range(24): clap(20.5 + i / 16, 0.1 + 0.9 * (i / 23) ** 1.5)
riser(20.2, 1.8, 1.2); revswell(21.0, 1.0, 1.0)
# 22-26 finale
impact(22.0, 1.4); braam(22.0, 1.6, 0.6, base=43); sparkle(22.0, 1.2)
for b in np.arange(22.0, 24.0, BEAT):
    kick(b); hat(b + 0.25, 1.0, open_=True)
    if int(round(b / BEAT)) % 2 == 1: clap(b)
for off in (0, 0.75, 1.5): stab(22.0 + off, chords[0], 1.0)
for k in range(8): bass(22.0 + k * 0.25, roots[0] + 12, 0.22)
pop(22.5, 86, 1.1); pop(23.0, 91, 1.3); bell(23.0, 91, 1.0)
kick(24.0, 1.1); crash(24.0, 0.8); pad(24.0, 1.9, chords[0], 1.2, 0.6); stab(24.0, chords[0] + [79], 1.3, 1.8)
for i, m in enumerate([74, 79, 83, 86]): bell(24.0 + i * 0.125, m, 0.8)

# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(25.0 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music5.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
