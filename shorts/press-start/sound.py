"""PRESS START - original epic chiptune score for the Drawn in Code trailer Short.
128 BPM, D minor, 20 bars = 37.5 s. Pulse lead + pulse arp + triangle bass + noise drums.
Timeline (bars): 0-1 title | 2-3 world map | 4-13 five worlds (2 bars each) |
14-15 WARNING | 16-17 BOSS | 18-19 CONTINUE? countdown -> loops to title.
"""
import numpy as np, wave

SR = 44100
BPM = 128
BEAT = 60 / BPM
BAR = BEAT * 4
E8 = BEAT / 2
DUR = BAR * 20
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.RandomState(3)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pulse(f, n, duty=0.5, vib=0.0, vdel=0.12):
    tt = np.arange(n) / SR
    fv = f * (1 + vib * np.sin(2 * np.pi * 5.5 * tt) * np.clip((tt - vdel) / 0.15, 0, 1))
    ph = np.cumsum(fv) / SR % 1.0
    return np.where(ph < duty, 1.0, -1.0)


def tri(f, n):
    ph = np.cumsum(np.full(n, f)) / SR % 1.0
    return 4 * np.abs(ph - 0.5) - 1


def adsr(n, a=0.004, d=0.08, s=0.7, r=0.05):
    e = np.full(n, s)
    ai, di, ri = int(a * SR), int(d * SR), int(r * SR)
    ai = min(ai, n); e[:ai] = np.linspace(0, 1, ai)
    di = min(di, n - ai); e[ai:ai + di] = np.linspace(1, s, di)
    ri = min(ri, n); e[n - ri:] *= np.linspace(1, 0, ri)
    return e


def add(sig, t0, gl=1.0, gr=1.0):
    i = int(t0 * SR)
    if i >= N: return
    sig = sig[:N - i]
    L[i:i + len(sig)] += sig * gl
    R[i:i + len(sig)] += sig * gr


def note(kind, m, t0, dur, vol, pan=0.0, **kw):
    n = int(dur * SR)
    if n <= 0: return
    f = mtof(m)
    if kind == 'tri':
        s = tri(f, n) * adsr(n, 0.003, 0.02, 0.9, 0.02)
    else:
        s = pulse(f, n, kw.get('duty', 0.5), kw.get('vib', 0.0)) * adsr(n, 0.003, kw.get('d', 0.08), kw.get('s', 0.65), 0.03)
    add(s * vol, t0, 1 - max(0.0, pan), 1 + min(0.0, pan))


# ---------- harmony ----------
CH = {'Dm': (38, [62, 65, 69]), 'Bb': (34, [58, 62, 65]), 'F': (41, [57, 60, 65]),
      'C': (36, [60, 64, 67]), 'Gm': (43, [58, 62, 67]), 'A': (33, [61, 64, 69])}
bars = ['Dm', 'Bb', 'Dm', 'C',
        'Dm', 'Bb', 'F', 'C',
        'Dm', 'Bb', 'Gm', 'A',
        'Dm', 'C', 'Bb', 'A',
        ['Dm', 'Bb'], ['Gm', 'A'], 'Dm', 'A']


def chords_in(b):
    c = bars[b]
    return [(c, 0, BAR)] if isinstance(c, str) else [(c[0], 0, BAR / 2), (c[1], BAR / 2, BAR / 2)]


# ---------- arpeggio (pulse 12.5%, 16ths) ----------
for b in range(20):
    if b == 18: continue
    vol = 0.07 if b in (0, 1, 19) else 0.055
    for c, off, ln in chords_in(b):
        tones = CH[c][1]
        pat = [tones[0], tones[1], tones[2], tones[0] + 12, tones[2], tones[1]]
        steps = int(round(ln / (BEAT / 4)))
        for k in range(steps):
            t0 = b * BAR + off + k * BEAT / 4
            note('pulse', pat[k % len(pat)] + 12, t0, BEAT / 4 * 0.9, vol, pan=-0.35, duty=0.125, d=0.05, s=0.4)

# ---------- bass (triangle, octave 8ths) ----------
for b in range(20):
    if b in (0, 1):
        for c, off, ln in chords_in(b):
            note('tri', CH[c][0] + 12, b * BAR + off, ln * 0.95, 0.22)
        continue
    if b == 18:
        note('tri', 38, b * BAR, BAR * 0.9, 0.3); continue
    if b == 19:
        note('tri', 45, b * BAR, BAR * 0.95, 0.2); continue
    for c, off, ln in chords_in(b):
        root = CH[c][0]
        for k in range(int(round(ln / E8))):
            m = root + (12 if k % 2 else 0)
            note('tri', m + 12, b * BAR + off + k * E8, E8 * 0.85, 0.26)

# ---------- lead melody (pulse 50% + 25% octave double, vibrato, echo) ----------
A = [[(74, 3), (77, 1), (81, 2), (79, 1), (77, 1)],
     [(82, 3), (81, 1), (79, 2), (77, 2)],
     [(77, 2), (81, 2), (84, 3), (81, 1)],
     [(79, 4), (76, 2), (72, 2)]]
B = [[(74, 3), (77, 1), (81, 2), (86, 2)],
     [(84, 2), (82, 2), (81, 2), (79, 2)],
     [(79, 2), (82, 2), (81, 2), (79, 1), (77, 1)],
     [(76, 4), (73, 2), (76, 2)]]
C2 = [[(86, 3), (84, 1), (81, 2), (77, 2)],
      [(79, 3), (81, 1), (84, 4)]]
WARN = [[(86, 2), (85, 2), (86, 2), (85, 2)],
        [(85, 2), (84, 2), (85, 2), (88, 2)]]
BOSS = [[(86, 2), (81, 1), (86, 1), (89, 2), (88, 2)],
        [(86, 2), (82, 2), (81, 2), (85, 2)]]
lead = {}
for i, bar in enumerate(A): lead[4 + i] = bar
for i, bar in enumerate(B): lead[8 + i] = bar
for i, bar in enumerate(C2): lead[12 + i] = bar
for i, bar in enumerate(WARN): lead[14 + i] = bar
for i, bar in enumerate(BOSS): lead[16 + i] = bar
lead[18] = [(86, 8)]
# title-screen motif (soft) and map motif
lead[1] = [(0, 4), (69, 2), (74, 2)]
lead[2] = [(77, 4), (76, 2), (74, 2)]
lead[3] = [(72, 4), (76, 2), (79, 2)]
lead[19] = [(0, 4), (69, 2), (73, 2)]

for b, seq in lead.items():
    t = b * BAR
    vol = 0.11 if b >= 4 else 0.08
    for m, ln in seq:
        d = ln * E8
        if m:
            for echo, g, pan in ((0, 1.0, 0.0), (BEAT * 0.75, 0.32, 0.6), (BEAT * 1.5, 0.14, -0.6)):
                note('pulse', m, t + echo, d * 0.95, vol * g, pan=pan, duty=0.5, vib=0.006, d=0.12, s=0.7)
                if b >= 4:
                    note('pulse', m - 12, t + echo, d * 0.95, vol * g * 0.45, pan=pan, duty=0.25, vib=0.006, d=0.12, s=0.7)
        t += d

# ---------- chord stabs in WARNING / BOSS ----------
for b in (14, 15, 16, 17):
    for c, off, ln in chords_in(b):
        for k in range(int(round(ln / BEAT))):
            for m in CH[c][1]:
                note('pulse', m, b * BAR + off + k * BEAT, BEAT * 0.35, 0.045, duty=0.25, d=0.06, s=0.3)
# final hit
for m in (62, 65, 69, 74):
    note('pulse', m, 18 * BAR, BAR * 0.9, 0.06, duty=0.25, d=0.6, s=0.25)

# ---------- drums ----------
def kick(t0, v=0.55):
    n = int(0.16 * SR); tt = np.arange(n) / SR
    f = 150 * np.exp(-tt * 28) + 45
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 18)
    s = np.sign(s) * np.minimum(1, np.abs(s) * 1.6)  # crunchy, NES-ish
    add(s * v, t0)


def noise_hit(t0, dur, v, decay, step=1):
    n = int(dur * SR)
    raw = rng.uniform(-1, 1, n // step + 1).repeat(step)[:n]
    s = raw * np.exp(-np.arange(n) / SR * decay)
    add(s * v, t0)


def snare(t0, v=0.32):
    noise_hit(t0, 0.18, v, 22, step=2)
    n = int(0.08 * SR)
    add(tri(190, n) * np.exp(-np.arange(n) / SR * 40) * v * 0.6, t0)


def hat(t0, v=0.09):
    noise_hit(t0, 0.04, v, 120, step=1)


for b in range(20):
    t = b * BAR
    if b in (0, 1, 19): continue
    if b == 2:
        for k in range(4): kick(t + k * BEAT, 0.4)
        continue
    if b == 3:  # snare build
        for k in range(8): snare(t + k * E8, 0.12 + 0.02 * k)
        for k in range(8): snare(t + BAR / 2 + k * BEAT / 4, 0.16 + 0.02 * k)
        for k in range(4): kick(t + k * BEAT, 0.45)
        continue
    if b == 18:
        kick(t, 0.6); noise_hit(t, 1.6, 0.25, 2.2, step=3)  # crash
        continue
    boss = b in (16, 17)
    warn = b in (14, 15)
    for k in range(4):
        kick(t + k * BEAT) if (boss or warn or k in (0, 2)) else None
        if k in (1, 3): snare(t + k * BEAT)
    if not (boss or warn): kick(t + 2.5 * BEAT, 0.4)
    hstep = BEAT / 4 if boss else E8
    for k in range(int(BAR / hstep)): hat(t + k * hstep, 0.07 if k % 2 else 0.1)
    if b in (7, 11, 13, 15, 17):  # fills
        for k in range(4): snare(t + 3 * BEAT + k * BEAT / 4, 0.18 + 0.04 * k)
    if b in (4, 8, 12, 16): noise_hit(t, 1.0, 0.16, 3.5, step=3)

# ---------- SFX ----------
def blip(t0, f0, f1, dur, v, duty=0.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (tt / dur)
    ph = np.cumsum(f) / SR % 1
    add(np.where(ph < duty, 1, -1) * np.exp(-tt * 6) * v, t0)

# PRESS START chime
for i, m in enumerate((81, 86, 93)):
    blip(2 * BAR + i * 0.06, mtof(m), mtof(m), 0.16, 0.08)
# map cursor hops
for k in range(5):
    blip(2 * BAR + BEAT * 0.5 + k * BAR * 2 / 5.5, 660, 990, 0.06, 0.05)
# world-card blips
for w in range(5):
    blip((4 + 2 * w) * BAR, 1320, 1320, 0.05, 0.05); blip((4 + 2 * w) * BAR + 0.07, 1760, 1760, 0.08, 0.05)
# riser into warning + siren
n = int(BAR * SR); tt = np.arange(n) / SR
add(rng.uniform(-1, 1, n) * (tt / BAR) ** 2 * 0.12, 13 * BAR)
# boss roar
n = int(1.3 * SR); tt = np.arange(n) / SR
f = 110 * np.exp(-tt * 1.2) + 30
roar = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * rng.uniform(-1, 1, n).repeat(1)) * np.exp(-tt * 2.0)
add(roar * 0.18, 16 * BAR)
# player shots in boss fight
for k in range(14):
    blip(16 * BAR + 0.2 + k * BEAT / 2, 1800, 400, 0.07, 0.035, duty=0.25)
# countdown ticks (bars 18-19, 7 beats then title)
for k in range(7):
    blip(18 * BAR + k * BEAT, 880, 880, 0.05, 0.06)

# ---------- master ----------
mix = np.stack([L, R], 1)
mix = np.tanh(mix * 1.3) / np.tanh(1.3)
# tiny fade at the very end so the loop seam is clean
fade = int(0.02 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= max(1e-9, np.abs(mix).max()) / 0.89
pcm = (mix * 32767).astype(np.int16)
import os
with wave.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'score.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('score.wav', DUR, 's')
