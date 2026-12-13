#!/usr/bin/env python3
"""THE EXTRA FLOOR — procedural soundtrack. numpy/scipy only.
Writes sound.wav (44.1 kHz stereo, 34.0 s, peak ~ -1 dBFS) next to this script.
Cue times mirror SPEC.md / scene.html exactly."""
import os
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
DUR = 34.0
N = int(SR * DUR)
T = np.arange(N) / SR
rng = np.random.default_rng(1009)
L = np.zeros(N)
R = np.zeros(N)
WL = np.zeros(N)   # reverb send
WR = np.zeros(N)


def sst(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def win(a, b, fa=0.05, fb=0.05):
    return sst(a, a + fa, T) * (1 - sst(b - fb, b, T))


def filt(x, kind, f, order=2):
    sos = signal.butter(order, f, kind, fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def noise(n=N):
    return rng.standard_normal(n)


def add(sig, t0, gain=1.0, pan=0.0, wet=0.0):
    i = int(round(t0 * SR))
    n = min(len(sig), N - i)
    if n <= 0:
        return
    gl, gr = gain * np.sqrt(0.5 * (1 - pan)), gain * np.sqrt(0.5 * (1 + pan))
    L[i:i + n] += sig[:n] * gl * 1.414
    R[i:i + n] += sig[:n] * gr * 1.414
    if wet:
        WL[i:i + n] += sig[:n] * gl * wet
        WR[i:i + n] += sig[:n] * gr * wet


def tt(d):
    return np.arange(int(d * SR)) / SR


# ------------------------------------------------------------------ motor hum
def hum(f0, drift=None):
    ph = 2 * np.pi * np.cumsum(f0 * (1 + (drift if drift is not None else 0))) / SR
    return (np.sin(ph) + 0.55 * np.sin(2 * ph + 0.4) + 0.3 * np.sin(3 * ph + 1.1)
            + 0.12 * np.sin(5 * ph) + 0.06 * np.sin(7 * ph + 2))


# idle hum: integer cycles over 34 s so the loop point is click-free
idle = hum(np.full(N, 50.0)) * (1 + 0.15 * np.sin(2 * np.pi * T * 17 / DUR))
idle_env = np.ones(N) * 0.045
idle_env *= 1 - 0.55 * win(6.9, 10.5, 0.3, 0.3)
idle_env *= 1 - sst(21.0, 22.6, T) * (1 - sst(28.5, 28.8, T)) * 0.9
idle_env *= 1 - sst(30.98, 31.0, T) * (1 - sst(32.0, 33.2, T))
L += idle * idle_env
R += idle * idle_env

# ride 1 (2.2 - 6.8): motor rises, steady, settles
e1 = sst(2.2, 3.0, T) * (1 - sst(6.3, 6.85, T))
m1 = hum(62 + 22 * sst(2.2, 3.4, T) - 16 * sst(6.0, 6.85, T))
rumble = filt(noise(), 'low', 140, 2)
L += (m1 * 0.085 + rumble * 0.10) * e1
R += (m1 * 0.085 + np.roll(rumble, 311) * 0.10) * e1

# ride 2 (13.5 - 21.0): the wrong ride — motor strains, wobbles, slows
k2 = np.clip((T - 13.5) / 7.5, 0, 1)
e2 = sst(13.5, 14.3, T) * (1 - sst(20.7, 21.05, T))
wob = 0.03 * np.sin(2 * np.pi * 0.7 * T) * k2 + 0.05 * k2 * np.sin(2 * np.pi * (3 + 6 * k2) * T)
m2 = hum(84 - 30 * k2 ** 1.5, wob)
L += (m2 * (0.085 + 0.05 * k2) + rumble * (0.10 + 0.14 * k2)) * e2
R += (m2 * (0.085 + 0.05 * k2) + np.roll(rumble, 311) * (0.10 + 0.14 * k2)) * e2

# rising dread drone 13.5 - 21.0
fd = 55 * 2 ** (k2 * 7 / 12)
dr = np.zeros(N)
dr2 = np.zeros(N)
for det, g in ((1.0, 1.0), (1.007, 0.8), (1.4983 * 0.994, 0.5), (2.012, 0.35), (2.83, 0.25)):
    ph = 2 * np.pi * np.cumsum(fd * det) / SR
    dr += g * signal.sawtooth(ph + det)
    dr2 += g * signal.sawtooth(ph * 1.002 + det * 2)
dre = (k2 ** 1.6) * sst(13.5, 14.5, T) * (1 - sst(20.9, 21.05, T))
cut = filt(dr, 'low', 420, 2)
cut2 = filt(dr2, 'low', 420, 2)
hiss = filt(noise(), 'band', [2500, 6000], 2) * k2 ** 3
L += (cut * 0.10 + hiss * 0.035) * dre
R += (cut2 * 0.10 + np.roll(hiss, 977) * 0.035) * dre


# ------------------------------------------------------------------ cable creaks
def creak(d, f, seed):
    r = np.random.default_rng(seed)
    t = tt(d)
    fr = f * (1 + 0.25 * np.sin(2 * np.pi * 1.7 * t + r.uniform(0, 6)) + 0.1 * t / d)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    stick = (signal.sawtooth(2 * np.pi * np.cumsum(18 + 14 * np.sin(2 * np.pi * 0.9 * t)) / SR) + 1) / 2
    x = signal.sawtooth(ph) * stick ** 3
    x = filt(x, 'band', [f * 1.5, f * 6], 2)
    return x * np.sin(np.pi * t / d) ** 1.5


for i, (tc, f, g, pan) in enumerate([(3.4, 210, 0.16, -0.5), (5.2, 260, 0.13, 0.4), (14.6, 190, 0.16, 0.5),
                                     (16.9, 240, 0.2, -0.4), (18.7, 170, 0.24, 0.3), (20.1, 150, 0.28, -0.2)]):
    add(creak(0.9, f, 40 + i), tc, g, pan, wet=0.5)


# ------------------------------------------------------------------ floor ticks
def tick(f=1250, d=0.06):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + 0.5 * rng.standard_normal(len(t)) * np.exp(-t * 400))


for n in range(2, 10):
    add(tick(), 2.75 + 0.55 * (n - 2), 0.22, 0.1, wet=0.2)
add(tick(1100), 14.5, 0.24, 0.1, wet=0.2)
# erratic glitch ticks while the indicator scrambles (15.4 - 21.0)
tg = 15.4
gi = 0
while tg < 20.95:
    kk = (tg - 15.4) / 5.6
    add(tick(700 + 900 * ((gi * 37) % 11) / 11, 0.04), tg, 0.10 + 0.08 * kk, 0.1)
    tg += (0.42 - 0.3 * kk) * (0.6 + 0.8 * ((gi * 53) % 7) / 7)
    gi += 1


# ------------------------------------------------------------------ doors
def door_rumble(d, slow=False):
    t = tt(d)
    n = filt(rng.standard_normal(len(t)), 'band', [55, 260 if not slow else 180], 2)
    roll = 0.6 + 0.4 * np.sin(2 * np.pi * (11 if not slow else 6) * t)
    sc = filt(rng.standard_normal(len(t)), 'band', [900, 2600], 2) * 0.12
    env = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.1)
    return (n * roll * 2.2 + sc) * env


def clunk(f=70, d=0.25):
    t = tt(d)
    return np.sin(2 * np.pi * f * t * (1 - 0.3 * t / d)) * np.exp(-t * 22) + 0.4 * rng.standard_normal(len(t)) * np.exp(-t * 120)


add(door_rumble(0.9), 7.0, 0.2, 0, wet=0.3)
add(clunk(), 7.88, 0.28, 0, wet=0.3)
add(door_rumble(0.9), 9.6, 0.2, 0, wet=0.3)
add(clunk(62), 10.46, 0.36, 0, wet=0.3)
add(door_rumble(1.3, slow=True), 21.3, 0.22, 0, wet=0.5)
add(clunk(50, 0.4), 22.55, 0.3, 0, wet=0.6)


# ------------------------------------------------------------------ dings
def ding(f, d, bend=0.0, detune=0.0):
    t = tt(d)
    fr = f * (1 - bend * (1 - np.exp(-t * 1.2)))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph) * np.exp(-t * 3.0 / d * 1.6)
    x += 0.45 * np.sin(2.76 * ph) * np.exp(-t * 6.5 / d * 1.6)
    x += 0.22 * np.sin(5.4 * ph) * np.exp(-t * 11 / d * 1.6)
    if detune:
        x += 0.8 * np.sin(ph * (1 + detune)) * np.exp(-t * 2.4 / d * 1.6)
        x += 0.35 * np.sin(ph * 1.414) * np.exp(-t * 3.5 / d * 1.6)
    return x * np.minimum(1, t / 0.003)


add(ding(1318.5, 1.6), 6.8, 0.30, 0.0, wet=0.5)
add(ding(1046.5, 1.4), 6.98, 0.20, 0.0, wet=0.5)
add(ding(740.0, 3.4, bend=0.11, detune=0.017), 21.0, 0.34, 0.0, wet=0.9)

# ------------------------------------------------------------------ hallway fluorescent buzz 7.9 - 9.6 (leaks in as doors open)
hb = signal.square(2 * np.pi * 120 * T + 0.3 * np.sin(2 * np.pi * 7 * T))
hb = filt(hb, 'band', [200, 3200], 2) + 0.35 * filt(noise(), 'high', 5000, 2)
hbe = (0.25 * sst(7.0, 7.9, T) + 0.75 * sst(7.85, 7.95, T)) * (1 - 0.75 * sst(9.6, 9.7, T)) * (1 - sst(9.7, 10.5, T))
hbe *= 1 + 0.2 * (filt(noise(), 'low', 12, 1) > 0.02)
L += hb * hbe * 0.05
R += np.roll(hb, 53) * hbe * 0.05
room = filt(noise(), 'band', [150, 900], 1) * hbe * 0.03
L += room
R += np.roll(room, 1777)

# ------------------------------------------------------------------ button press 12.6
t = tt(0.07)
click = np.sin(2 * np.pi * 2100 * t) * np.exp(-t * 160) + 0.7 * rng.standard_normal(len(t)) * np.exp(-t * 500)
add(click, 12.6, 0.28, 0.3, wet=0.2)
t = tt(0.05)
add(np.sin(2 * np.pi * 180 * t) * np.exp(-t * 60), 12.6, 0.35, 0.3)
t = tt(0.5)
beep = (np.sin(2 * np.pi * 932 * t) + 0.5 * np.sin(2 * np.pi * 932 * 1.0595 * t)) * np.exp(-t * 6) * np.minimum(1, t / 0.004)
add(beep, 12.66, 0.13, 0.3, wet=0.6)

# ------------------------------------------------------------------ flicker zaps 16.2 / 18.0 / 19.6
for j, tz in enumerate((16.2, 18.0, 19.6)):
    t = tt(0.5)
    r = np.random.default_rng(700 + j)
    gate = np.repeat(r.uniform(0, 1, 16) < 0.6, len(t) // 16 + 1)[:len(t)].astype(float)
    gate = filt(gate, 'low', 300, 1)
    z = signal.square(2 * np.pi * 100 * t) * 0.6 + filt(r.standard_normal(len(t)), 'high', 3000, 2) * 0.9
    z = filt(z, 'high', 180, 2) * gate
    add(z, tz, 0.16 + 0.03 * j, (-0.3, 0.3, 0.0)[j], wet=0.2)
    add(clunk(45, 0.3), tz, 0.2)

# ------------------------------------------------------------------ the reveal 21.3 - 28.5
rv = sst(21.3, 23.2, T) * (1 - sst(28.5, 28.56, T))
sub = np.zeros(N)
subR = np.zeros(N)
for f, g in ((31.0, 1.0), (31.4, 0.8), (46.6, 0.55), (62.3, 0.4), (93.1, 0.22), (124.9, 0.12)):
    sub += g * np.sin(2 * np.pi * f * T + f)
    subR += g * np.sin(2 * np.pi * (f * 1.003) * T + f * 2)
swell = 0.7 + 0.3 * np.sin(2 * np.pi * 0.21 * T)
eyeb = 1 + 0.9 * sst(25.0, 27.0, T)
L += sub * rv * swell * eyeb * 0.085
R += subR * rv * swell * eyeb * 0.085
wind = filt(noise(), 'band', [180, 700], 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * T + 1))
L += wind * rv * 0.035
R += np.roll(wind, 4099) * rv * 0.035


def groan(d, f0, f1, seed):
    r = np.random.default_rng(seed)
    t = tt(d)
    fr = f0 + (f1 - f0) * (t / d) ** 1.4 + 6 * np.sin(2 * np.pi * 0.8 * t)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    x = np.sin(ph + 2.2 * np.sin(ph * 1.414)) + 0.6 * np.sin(ph * 2.76 + 1.5 * np.sin(ph * 0.5))
    x += 0.25 * filt(r.standard_normal(len(t)), 'band', [f0 * 2, f0 * 5], 2)
    return x * np.sin(np.pi * t / d) ** 2


add(groan(2.6, 92, 61, 5), 22.9, 0.12, -0.4, wet=1.0)
add(groan(2.2, 138, 97, 6), 24.0, 0.07, 0.5, wet=1.0)
add(groan(3.0, 74, 49, 7), 25.6, 0.16, 0.2, wet=1.0)

# eye-opening sting at 25.0: sub hit + dissonant cluster swelling until fully open at 27.0
t = tt(3.4)
hit = np.sin(2 * np.pi * 38 * t * (1 - 0.1 * t)) * np.exp(-t * 2.2)
add(hit, 25.0, 0.45, 0, wet=0.4)
cl = np.zeros(len(t))
clR = np.zeros(len(t))
for i, f in enumerate((233.1, 246.9, 349.2, 370.0, 523.3, 554.4, 1046.5, 1108.7)):
    v = 1 + 0.004 * np.sin(2 * np.pi * (4 + i * 0.3) * t)
    cl += np.sin(2 * np.pi * f * v * t + i) / (1 + i * 0.25)
    clR += np.sin(2 * np.pi * f * 1.002 * v * t + i * 2) / (1 + i * 0.25)
cenv = (0.35 * np.exp(-t * 3) + 0.65 * np.clip(t / 2.0, 0, 1) ** 2) * (1 - np.clip((t - 2.6) / 0.8, 0, 1))
i0 = int(25.0 * SR)
L[i0:i0 + len(t)] += cl * cenv * 0.075
R[i0:i0 + len(t)] += clR * cenv * 0.075
WL[i0:i0 + len(t)] += cl * cenv * 0.06
WR[i0:i0 + len(t)] += clR * cenv * 0.06
t = tt(0.5)
add(filt(rng.standard_normal(len(t)), 'high', 2500, 2) * np.exp(-t * 9), 25.0, 0.16, 0, wet=0.8)

# ------------------------------------------------------------------ door slam 28.5
t = tt(0.25)
add(filt(rng.standard_normal(len(t)), 'band', [80, 900], 2) * (t / 0.25) ** 2 * 2.0, 28.5, 0.3, 0)
t = tt(1.2)
bang = (np.sin(2 * np.pi * 47 * t * (1 - 0.25 * t)) * np.exp(-t * 7) * 1.4
        + filt(rng.standard_normal(len(t)), 'low', 2400, 2) * np.exp(-t * 30) * 1.2
        + 0.35 * np.sin(2 * np.pi * 311 * t + 2 * np.sin(2 * np.pi * 437 * t)) * np.exp(-t * 5)
        + 0.2 * np.sin(2 * np.pi * 829 * t) * np.exp(-t * 8))
add(bang, 28.74, 0.95, 0, wet=0.7)
t = tt(0.6)
add(filt(rng.standard_normal(len(t)), 'band', [300, 1500], 2) * np.exp(-t * 6) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)), 28.78, 0.2, 0, wet=0.4)

# post-slam harsh buzz under the panel shot 28.8 - 31.0
pb = filt(signal.square(2 * np.pi * 100 * T), 'band', [150, 2400], 2)
pbe = sst(28.8, 29.0, T) * (1 - sst(30.985, 31.0, T)) * (0.7 + 0.3 * (filt(noise(), 'low', 20, 1) > 0))
L += pb * pbe * 0.03
R += np.roll(pb, 31) * pbe * 0.03

# glitch blips: one per button, 29.0 + k*0.11
for k in range(9):
    t = tt(0.085)
    f = (1568, 1175, 1760, 988, 2093, 1319, 880, 1865, 740)[k]
    b = signal.square(2 * np.pi * f * t) * 0.6 + signal.square(2 * np.pi * f * 1.5 * t + 1) * 0.3
    hold = 6 + (k * 5) % 9
    b = np.repeat(b[::hold], hold)[:len(t)]
    b *= np.minimum(1, t / 0.002) * np.minimum(1, (0.085 - t) / 0.01)
    add(b, 29.0 + k * 0.11, 0.15, -0.4 + 0.1 * k, wet=0.25)
# rising whine as they all light, cut dead at 31.0
t = tt(1.0)
wh = np.sin(2 * np.pi * np.cumsum(600 + 1500 * (t / 1.0) ** 2) / SR) * (t / 1.0) ** 2
add(wh, 30.0, 0.09, 0, wet=0.2)

# ------------------------------------------------------------------ reverb (decaying-noise IR)
def reverb(x, seed, d=2.2, tau=0.55):
    r = np.random.default_rng(seed)
    t = tt(d)
    ir = r.standard_normal(len(t)) * np.exp(-t / tau)
    ir = filt(ir, 'low', 3800, 1)
    ir /= np.sqrt(np.sum(ir ** 2))
    return signal.fftconvolve(x, ir)[:N]


L += reverb(WL, 1) * 0.55
R += reverb(WR, 2) * 0.55

# ------------------------------------------------------------------ master
# blackout: true silence 31.0 - 32.0 (hard cut), then only the idle hum returns
gate = 1 - sst(30.99, 31.0, T) * (1 - sst(32.0, 32.02, T))
tail = np.where(T >= 32.0, 0.0, 1.0)          # nothing but hum after 32.0
humL = idle * idle_env
L = (L - humL) * gate * tail + humL * gate
R = (R - humL) * gate * tail + humL * gate

mix = np.stack([L, R], axis=1)
mix = filt(mix.T, 'high', 24, 2).T
# PS2-era lo-fi: light sample-and-hold blended in + 12-bit-ish quantise
sh = np.repeat(mix[::3], 3, axis=0)[:N]
mix = 0.72 * mix + 0.28 * sh
mix = np.tanh(mix * 1.6) / 1.6
# re-impose silence after filtering and keep the loop seam identical
mix *= gate[:, None]
# 8 ms edge fades so the loop seam cannot click
edge = np.minimum(1, np.minimum(T, DUR - 1 / SR - T) / 0.008)
mix *= edge[:, None]
peak = np.max(np.abs(mix))
mix = mix / peak * 10 ** (-1 / 20)
q = 2 ** 11
mix = np.round(mix * q) / q
mix = np.clip(mix, -0.8913, 0.8913)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sound.wav')
wavfile.write(out, SR, (mix * 32767).astype(np.int16))
print('wrote', out, '%.2f s' % (len(mix) / SR), 'peak %.2f dBFS' % (20 * np.log10(np.max(np.abs(mix)))))
