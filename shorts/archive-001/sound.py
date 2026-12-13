"""ARCHIVE_001 Short: CRT + tape bed, typing, alerts, footsteps, glitches, CAMERA_02 stingers. Timeline matches scene.html. No narration."""
import numpy as np, soundfile as sf
from scipy import signal

SR = 48000; END = 31.6
N = int(END * SR); t = np.arange(N) / SR
rng = np.random.default_rng(87)
BED, FX = np.zeros(N), np.zeros(N)
def add(bus, x, at, g=1.0):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    x = np.asarray(x, float)[: max(0, N - i)]; bus[i:i + len(x)] += x * g
def bp(x, lo, hi, o=2): return signal.sosfilt(signal.butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "high", fs=SR, output="sos"), x)
def env(n, a=0.003, r=0.02):
    e = np.ones(n); na, nr = max(1, int(a * SR)), max(1, int(r * SR)); e[:na] = np.linspace(0, 1, na); e[n - nr:] *= np.linspace(1, 0, nr); return e
db = lambda x: 10 ** (x / 20)
def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)

# ---- bed: mains hum, flyback whine, tape hiss, reel motor; dips during the blackout and the tape stop
power = np.ones(N)
power *= 1 - (ramp(25.45, 25.5) - ramp(25.9, 25.97))          # blackout
power *= 1 - (ramp(30.2, 30.7) - ramp(30.75, 30.8))           # tape stop, then restart (loop)
BED += (0.6 * np.sin(2 * np.pi * 60 * t) + 0.35 * np.sin(2 * np.pi * 120 * t) + 0.15 * np.sin(2 * np.pi * 180 * t)) * db(-36) * power
BED += np.sin(2 * np.pi * 15734 * t) * db(-54) * power
hiss = hp(rng.standard_normal(N), 3000) * (1 + 0.15 * np.sin(2 * np.pi * 0.7 * t))
BED += hiss * db(-47) * power
motor = lp(rng.standard_normal(N), 140) * (1 + 0.3 * np.sin(2 * np.pi * 2.3 * t))
BED += motor * db(-30) * power
# fluorescent buzz in the hallway (CAM_01 only), stuttering after 17 s
buzz = signal.sawtooth(2 * np.pi * 120 * t) * 0.5
stut = np.ones(N)
for k in range(int(17 / 0.07), int(22.3 / 0.07)):
    if rng.random() < 0.18: stut[int(k * 0.07 * SR):int((k + 1) * 0.07 * SR)] = 0.15
cam1 = 1 - (ramp(22.3, 22.35) - ramp(30.75, 30.8))
BED += bp(buzz, 200, 2500) * db(-44) * stut * cam1
# drone: low, darkens as the figure approaches and in CAMERA_02
dr = np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t + np.sin(2 * np.pi * 0.11 * t)) + 0.3 * np.sin(2 * np.pi * 110.6 * t)
dark = np.clip(ramp(8.5, 21) + ramp(22.3, 28) * 0.5, 0, 1.4)
dr += dark * (0.9 * np.sin(2 * np.pi * 41.2 * t) + 0.6 * np.sin(2 * np.pi * 58.3 * t))
BED += lp(dr, 300) * db(-31) * (0.5 + 0.7 * dark) * power * (1 - 0.85 * (ramp(20.6, 20.7) - ramp(21.15, 21.2)))   # drops out when it stops

# ---- typing: one tick per character, like the terminal
LOG = [(0.25, 'playback resumed...'), (1.1, 'original timestamp: 1987-04-17 03:12'), (2.6, 'comparing archived frame...'), (3.8, 'current session: MATCH FOUND'),
       (5.6, 'WARNING: RECORDING MODIFIED.'), (6.8, 'modified frame: JUST NOW'), (7.9, 'source: CAMERA_02'), (8.7, 'REMOTE SUBJECT DETECTED.'),
       (9.6, 'location: ARCHIVE_001'), (10.5, 'subject identity: UNKNOWN'), (11.7, 'CAMERA_02: NEVER INSTALLED.'), (12.9, 'registry: NO RECORD FOUND'),
       (13.9, 'signal: ACTIVE'), (15.0, 'tracing signal origin...'), (16.4, 'origin: NOT IN THIS BUILDING'), (17.9, 'origin: CURRENT SESSION'),
       (19.3, 'cross-ref active viewers... 1 FOUND'), (20.8, 'switching to CAMERA_02...'), (22.4, 'CAMERA_02 // LIVE'), (22.6, 'recording status: LIVE'),
       (23.0, 'location: CURRENT SESSION'), (23.9, 'subject_01: VIEWER'), (26.0, 'subject_02 detected.'), (26.9, 'subject_02 timestamp: 1987-04-17'),
       (28.0, 'IT IS WATCHING THIS SESSION.'), (30.75, 'ARCHIVE_001')]
def tick():
    n = int(0.014 * SR); return bp(rng.standard_normal(n), 2200 + rng.random() * 2500, 9000) * np.exp(-np.arange(n) / SR * 380)
for at, s in LOG:
    for k, ch in enumerate(s):
        if ch != ' ': add(FX, tick(), at + k / 30, db(-30) * (0.7 + 0.3 * rng.random()))

# ---- alert beeps on the inverse-video warnings
for at in (5.6, 11.7, 17.9, 22.4, 28.0):
    for k, f0 in enumerate((1180, 880) if at != 28.0 else (880, 660, 440)):
        n = int(0.11 * SR); tt = np.arange(n) / SR
        add(FX, np.sign(np.sin(2 * np.pi * f0 * tt)) * 0.4 * env(n, 0.002, 0.03), at + k * 0.13, db(-24))

# ---- footsteps: the 1987 figure walking toward the camera (step every ~0.6 s, louder as it nears)
def figz(x):
    if x < 17: return 21 - (x - 8.5) / 8.5 * 13.5
    s = np.clip((x - 17) / 3.6, 0, 1); s = s * s * (3 - 2 * s); return 7.5 - s * 5.3
tt0 = 8.5
while tt0 < 20.6:
    z = figz(tt0); n = int(0.25 * SR); x = np.arange(n) / SR
    step = lp(rng.standard_normal(n), 900) * np.exp(-x * 30) + np.sin(2 * np.pi * 70 * x) * np.exp(-x * 25) * 0.6
    add(FX, lp(step, 400 + 3000 / z), tt0, db(-14) * min(1, 2.4 / z) ** 0.9)
    tt0 += 0.6 + 0.08 * np.sin(tt0 * 1.3)

# ---- glitch bursts (bit-crushed noise), heavier on the big ones
GL = [(3.8, .22, .5), (5.6, .2, .45), (8.35, .5, .8), (11.6, .2, .5), (17.9, .25, .55), (21.55, .8, 1), (25.45, .5, .9), (29.35, .22, .7), (30.15, .62, 1)]
for a, d, k in GL:
    n = int(d * SR); x = rng.standard_normal(n); hold = int(20 + 60 * rng.random())
    x = np.repeat(x[::hold], hold)[:n] * (np.sin(2 * np.pi * (23 + 40 * k) * np.arange(n) / SR) > -0.2)
    add(FX, bp(x, 150, 7000) * env(n, 0.002, 0.04), a, db(-26 + 10 * k))

# ---- 21.2 it looks up: low pressure hit
n = int(2.0 * SR); x = np.arange(n) / SR
add(FX, np.sin(2 * np.pi * (52 - 16 * x) * x) * np.exp(-x * 2.2), 21.2, db(-12))
# ---- 22.3 camera switch: relay thunk
n = int(0.3 * SR); x = np.arange(n) / SR
add(FX, lp(rng.standard_normal(n), 500) * np.exp(-x * 40) + np.sin(2 * np.pi * 95 * x) * np.exp(-x * 22), 22.3, db(-12))
# ---- 25.45 blackout: power-down sweep; 25.95 lights back with subject_02: reversed swell into a hard hit
n = int(0.45 * SR); x = np.arange(n) / SR
add(FX, np.sin(2 * np.pi * np.cumsum(900 * np.exp(-x * 6) + 40) / SR) * np.exp(-x * 4) * 0.5, 25.45, db(-18))
n = int(1.0 * SR); x = np.arange(n) / SR
add(FX, bp(rng.standard_normal(n), 400, 5000) * (x / 1.0) ** 3, 25.95 - 1.0, db(-20))
n = int(2.6 * SR); x = np.arange(n) / SR
hit = np.sin(2 * np.pi * (46 - 12 * x) * x) * np.exp(-x * 1.6) + lp(rng.standard_normal(n), 300) * np.exp(-x * 5) * 0.6
hit += bp(rng.standard_normal(n), 1800, 6000) * np.exp(-x * 9) * 0.35
add(FX, hit, 25.95, db(-6))
# high string-like cluster under the reveal
cl = sum(np.sin(2 * np.pi * f * t) for f in (1244, 1318, 1397)) / 3
FX += cl * db(-40) * (ramp(26, 27.5) - ramp(30.1, 30.2))
# ---- 29.35 head turns to the camera: creak + sting at 29.9
n = int(0.55 * SR); x = np.arange(n) / SR
creak = bp(np.sign(np.sin(2 * np.pi * np.cumsum(28 + 18 * np.sin(x * 9)) / SR)) * rng.random(n) ** 3, 500, 3000)
add(FX, creak * env(n, 0.05, 0.1), 29.35, db(-20))
n = int(1.4 * SR); x = np.arange(n) / SR
add(FX, (bp(rng.standard_normal(n), 2500, 9000) * np.exp(-x * 4) + np.sin(2 * np.pi * 61 * x) * np.exp(-x * 2.5)), 29.9, db(-10))
# ---- 30.2 tape stop (pitch dive) and 30.75 restart click
n = int(0.55 * SR); x = np.arange(n) / SR
add(FX, np.sin(2 * np.pi * np.cumsum(220 * (1 - x / 0.55) ** 2 + 20) / SR) * (1 - x / 0.55), 30.2, db(-16))
n = int(0.06 * SR); add(FX, hp(rng.standard_normal(n), 1500) * np.exp(-np.arange(n) / SR * 120), 30.76, db(-18))

mix = BED + FX
fade = np.ones(N); fade[:int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR)); fade[-int(0.03 * SR):] = np.linspace(1, 0, int(0.03 * SR))
mix *= fade
mix *= 0.7 / (np.abs(mix).max() + 1e-9)
import os
sf.write(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sound.wav"), mix.astype(np.float32), SR)
print("ok", len(mix) / SR)
