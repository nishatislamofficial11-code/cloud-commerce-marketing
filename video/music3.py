# Original music for promo v3 (120 BPM, D minor, 24 s). All synthesized, no samples.
import numpy as np, wave, sys
SR = 44100; D = 24.0; N = int(SR * D)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(23)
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

chords = [[62, 65, 69], [58, 62, 65], [53, 57, 60], [60, 64, 67]]  # Dm Bb F C
roots = [50, 46, 41, 48]
def keys(t0, ch, d=1.8, g=1.0):  # soft electric-piano
    t = T(d); s = np.zeros_like(t)
    for m in ch:
        fr = f(m); s += (np.sin(2*np.pi*fr*t) + .35*np.sin(2*np.pi*2*fr*t)*np.exp(-t*3) + .1*np.sin(2*np.pi*3.01*fr*t)*np.exp(-t*6))
    s *= np.exp(-t * 1.6) * (1 + .25 * np.sin(2*np.pi*5*t)) * np.minimum(1, t / .005)
    add(s * .045, t0, -.2, g); add(np.roll(s, 400) * .045, t0, .2, g)
def ding(t0, m=88, g=1.0):
    t = T(1.0); s = sum(a*np.sin(2*np.pi*f(m)*r*t)*np.exp(-t*d) for r, a, d in [(1, 1, 4), (2.0, .5, 6), (3.0, .2, 9), (4.16, .15, 12)])
    add(s * np.minimum(1, t/.002) * .11, t0, .15, g)
def buzz(t0, g=1.0):  # "wrong" thud for আগে
    t = T(.35); s = saw(f(38), t, 12) * np.exp(-t * 9) + np.sin(2*np.pi*55*t) * np.exp(-t * 6)
    add(np.tanh(s * 1.5) * .16, t0, 0, g)
def crackle(t0, d, g=1.0):
    n = int(d * SR); x = np.zeros(n); idx = rng.integers(0, n, int(d * 60)); x[idx] = rng.uniform(-.5, .5, len(idx))
    add(x * .12, t0, 0, g)
def notif(t0, g=1.0):
    pop(t0, 88, g * .8); pop(t0 + .07, 93, g * .6)

# --- arrangement ---
# 0-4: night. keys + clock ticks + crackle + notifications
crackle(0, 6, 1)
for k, b in enumerate((0.0, 2.0)): keys(b, chords[k], 2.0, 2.2); pad(b, 2.0, chords[k], .45, .2)
for b in np.arange(0, 4, .5): tick(b, .9)
for t0 in (0.5, 1.5, 2.5, 3.0, 3.5): notif(t0)
for b in np.arange(2.0, 4.0, 1.0): kick(b, .8)
# 4-6: build
keys(4.0, chords[2], 2.0, 2.0); pad(4.0, 2.0, chords[2], 1.0, .35)
for b in np.arange(4.0, 5.0, .5): kick(b, .7); hat(b + .25)
for i in range(16): kick(5.0 + i / 16, .25 + .6 * i / 15) if i % 2 == 0 else clap(5.0 + i / 16, .2 + .7 * i / 15)
for t0 in (4.0, 4.25, 4.5, 4.625, 4.75, 4.875): notif(t0, .7)
riser(4.4, 1.6, 1.1)
# 6-20: groove
impact(6.0, 1.3)
for b in np.arange(6.0, 20.0, .5):
    kick(b) if int(round(b / .5)) % 4 in (0, 3) else None
    hat(b + .25, 1.0, open_=True); hat(b + .125, .45); hat(b + .375, .45)
    if int(round(b / .5)) % 2 == 1: clap(b)
for b in np.arange(6.0, 20.0, BAR):
    ch = chords[bar_of(b)]
    pad(b, 2.0, ch, .8, .45); keys(b, ch, 1.0, .8); keys(b + 1.0, ch, 1.0, .7)
    for k in range(8):
        bass(b + k * .25, roots[bar_of(b)] + (12 if k in (2, 5) else 0), .22)
    for k in range(8): pluck(b + k * .25, (ch + [ch[0] + 12])[(k * 2 + k // 4) % 4] + 12, .4)
for b in (8.0, 10.0, 12.0, 14.0, 16.0, 18.0):
    whoosh(b - .38, .38, 1.0, -1)
    buzz(b, 1.0); crash(b, .35)
    ding(b + 1.0, 88, 1.0); ding(b + 1.08, 95, .6)
whoosh(7.62, .38, .7, 1)
for t0 in (6.5, 7.0, 7.5): pop(t0, 81)
for i in range(16): clap(19.0 + i / 16, .2 + .8 * i / 15)
riser(18.8, 1.2, 1.0)
# 20-24 finale
impact(20.0, 1.3)
for b in np.arange(20.0, 22.0, .5):
    kick(b); hat(b + .25, 1.0, open_=True)
    if int(round(b / .5)) % 2 == 1: clap(b)
for k, off in enumerate((0, .75, 1.5)): stab(20.0 + off, chords[0], 1.0)
for k in range(8): bass(20.0 + k * .25, roots[0], .22)
for t0 in (20.5, 21.0, 21.5): ding(t0, 86, .7)
impact(22.0, 1.0); kick(22.0, 1.2)
pad(22.0, 1.6, chords[0], 1.2, .6); keys(22.0, chords[0] + [74], 2.0, 1.4)
for i, m in enumerate([74, 77, 81, 86]): pluck(22.0 + i * .125, m, .6)

# ---------- master ----------
mx = np.stack([L, R], 1)
fade = np.ones(N); fs = int(22.9 * SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 2
mx *= fade[:, None]
mx /= np.max(np.abs(mx)) / 1.15
mx = np.tanh(mx * 1.1) / np.tanh(1.1 * 1.15) * 0.92
out = sys.argv[1] if len(sys.argv) > 1 else 'music3.wav'
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx * 32767).astype('<i2').tobytes()); w.close()
print('ok', out)
