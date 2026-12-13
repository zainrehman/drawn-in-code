"""PRESS START - Drawn in Code channel trailer Short (8-bit pixel trailer style).
Drawn at 180x320, upscaled x6 nearest to 1080x1920, 30 fps, 37.5 s. Synced to sound.py (128 BPM).
  python3 render.py preview   -> key-frame PNGs in preview/
  python3 render.py render    -> video.mp4 (silent); mux with score.wav
"""
import sys, os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, S, FPS = 180, 320, 6, 30
BPM = 128; BEAT = 60 / BPM; BAR = BEAT * 4
DUR = BAR * 20
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'fonts', 'PressStart2P-Regular.ttf')
F8 = ImageFont.truetype(FONT, 8); F16 = ImageFont.truetype(FONT, 16); F24 = ImageFont.truetype(FONT, 24)

# NES-ish palette
BLK = (8, 8, 16); WHT = (240, 240, 232); GRY = (120, 120, 132); DGR = (52, 52, 64)
RED = (220, 40, 48); DRD = (110, 16, 28); ORG = (248, 140, 40); YEL = (252, 216, 80)
GRN = (60, 200, 90); DGN = (20, 80, 44); CYN = (80, 220, 230); BLU = (40, 80, 200)
NVY = (16, 20, 60); PUR = (110, 50, 170); DPU = (40, 18, 70); PNK = (240, 110, 180)
SKN = (248, 196, 150); BRN = (120, 72, 40); TAN = (196, 168, 96); LIM = (214, 196, 110)


def hsh(*a):
    h = 0
    for v in a: h = (h * 1000003 + int(v)) & 0xffffffff
    h ^= h >> 13; h = (h * 2654435761) & 0xffffffff
    return (h ^ (h >> 16)) / 4294967295


def txt(d, s, y, font=F8, col=WHT, x=None, shadow=BLK):
    w = d.textlength(s, font=font)
    x = int((W - w) // 2) if x is None else x
    if shadow:
        d.text((x + 1, y + 1), s, font=font, fill=shadow)
    d.text((x, y), s, font=font, fill=col)
    return x, w


def box(d, x0, y0, x1, y1, fill=BLK, edge=WHT):
    d.rectangle((x0, y0, x1, y1), fill=fill)
    d.rectangle((x0, y0, x1, y1), outline=edge)
    d.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), outline=edge)


def stars(d, t, seed, n=60, speed=0.0, y1=H, cols=(WHT, GRY, CYN)):
    for i in range(n):
        x = int(hsh(seed, i) * W - speed * t * (0.3 + hsh(seed, i, 2))) % W
        y = int(hsh(seed, i, 1) * y1)
        if hsh(seed, i, 3, int(t * 4)) > 0.12:
            d.point((x, y), fill=cols[i % len(cols)])


def dith_band(d, y0, y1, c0, c1):
    """4x4 Bayer dithered vertical gradient."""
    bay = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    for y in range(y0, y1):
        f = (y - y0) / max(1, y1 - y0 - 1) * 16
        for x in range(W):
            d.point((x, y), fill=c1 if bay[y % 4][x % 4] < f else c0)


# pre-render gradient backgrounds (dither by point is slow, so cache)
_cache = {}
def grad_bg(key, bands):
    if key not in _cache:
        im = Image.new('RGB', (W, H), bands[0][2]); d = ImageDraw.Draw(im)
        for y0, y1, c0, c1 in bands: dith_band(d, y0, y1, c0, c1)
        _cache[key] = im
    return _cache[key].copy()


# ---------- sprites ----------
HERO = {
    0: ["..rrrr..", ".rrrrrr.", ".ssssss.", ".sksks..", "..ssss..", ".cccccc.", "cscccccs", ".cccccc.",
        "..d..d..", ".d....d.", "dd....dd"],
    1: ["..rrrr..", ".rrrrrr.", ".ssssss.", ".sksks..", "..ssss..", ".cccccc.", "cscccccs", ".cccccc.",
        "..d.d...", "..dd.d..", "...ddd.."],
}
HCOL = {'r': RED, 's': SKN, 'k': BLK, 'c': CYN, 'd': BLU}


def sprite(d, rows, x, y, cmap, scale=1, flip=False):
    for j, row in enumerate(rows):
        if flip: row = row[::-1]
        for i, ch in enumerate(row):
            if ch != '.':
                d.rectangle((x + i * scale, y + j * scale, x + i * scale + scale - 1, y + j * scale + scale - 1), fill=cmap[ch])


def hero(d, x, y, t, scale=1, run=True):
    sprite(d, HERO[int(t * 8) % 2 if run else 0], int(x), int(y), HCOL, scale)


GHOST = ["..wwww..", ".wwwwww.", "wwkwwkww", "wwkwwkww", "wwwwwwww", "wwwkkwww", "wwwwwwww", "w.ww.ww.", ]


def hud(d, t, world, score):
    d.rectangle((0, 0, W, 13), fill=BLK)
    d.text((3, 3), "1UP", font=F8, fill=RED)
    d.text((29, 3), f"{score:06d}", font=F8, fill=WHT)
    d.text((86, 3), world, font=F8, fill=YEL)
    for i in range(3):  # hearts
        x = 150 + i * 9
        d.rectangle((x, 4, x + 2, 6), fill=RED); d.rectangle((x + 4, 4, x + 6, 6), fill=RED)
        d.rectangle((x, 6, x + 6, 8), fill=RED); d.rectangle((x + 1, 9, x + 5, 9), fill=RED)
        d.point((x + 3, 10), fill=RED)


def banner(d, top, name, sub, lt, col=YEL):
    """World title card that drops in at the start of each world."""
    yy = 22 + max(0, int((0.25 - lt) * 160)) * -1
    box(d, 8, yy, W - 9, yy + 34, fill=BLK, edge=col)
    txt(d, top, yy + 7, col=col)
    txt(d, name, yy + 19, col=WHT)
    if sub:
        txt(d, sub, 242, col=WHT)


def eye(d, cx, cy, r, look=(0, 0), open_=1.0, iris=PUR, glow=PNK, white=WHT):
    """Big pixel eye: almond lid, iris, slit pupil."""
    if open_ <= 0.02:
        d.line((cx - r, cy, cx + r, cy), fill=glow); return
    hh = r * 0.55 * open_
    pts = []
    for k in range(25):
        a = k / 24
        x = cx - r + 2 * r * a
        pts.append((x, cy - hh * math.sin(math.pi * a)))
    for k in range(25):
        a = 1 - k / 24
        x = cx - r + 2 * r * a
        pts.append((x, cy + hh * math.sin(math.pi * a)))
    d.polygon(pts, fill=white, outline=glow)
    ir = r * 0.42
    ix, iy = cx + look[0] * r * 0.35, cy + look[1] * hh * 0.4
    mask = Image.new('1', (W, H), 0); md = ImageDraw.Draw(mask); md.polygon(pts, fill=1)
    tmp = Image.new('RGB', (W, H), (0, 0, 0)); td = ImageDraw.Draw(tmp)
    td.ellipse((ix - ir, iy - ir, ix + ir, iy + ir), fill=iris)
    td.ellipse((ix - ir * 0.65, iy - ir * 0.65, ix + ir * 0.65, iy + ir * 0.65), fill=tuple(int(c * 0.6) for c in iris))
    td.rectangle((ix - max(1, ir * 0.14), iy - ir * 0.8, ix + max(1, ir * 0.14), iy + ir * 0.8), fill=BLK)
    td.rectangle((ix - ir * 0.5, iy - ir * 0.55, ix - ir * 0.5 + 1, iy - ir * 0.55 + 1), fill=WHT)
    return tmp, mask


def draw_eye(img, *a, **k):
    d = ImageDraw.Draw(img)
    res = eye(d, *a, **k)
    if res:
        tmp, mask = res
        iris_mask = Image.eval(tmp.convert('L'), lambda v: 255 if v > 0 else 0).convert('1')
        m = Image.new('1', (W, H), 0); m.paste(iris_mask, (0, 0), mask)
        img.paste(tmp, (0, 0), m)


# ---------- scenes (lt = local time in scene) ----------
def sc_title(img, d, lt, t, loop=False):
    d.rectangle((0, 0, W, H), fill=BLK)
    stars(d, t, 1, 70, speed=4)
    # hook caption (readable on frame 0)
    txt(d, "THIS CHANNEL IS", 30, col=WHT)
    txt(d, "A CURSED GAME", 42, col=RED)
    box(d, 14, 84, W - 15, 168, fill=NVY, edge=CYN)
    txt(d, "DRAWN IN", 98, F16, YEL, shadow=RED)
    txt(d, "CODE", 120, F16, YEL, shadow=RED)
    # an eye in the logo box that wakes up
    op = 0.0 if lt < 1.2 else min(1, (lt - 1.2) * 2)
    if loop: op = 1.0
    if int(t * 10) % 37 == 0: op = 0.1
    draw_eye(img, 90, 152, 12, look=(math.sin(t * 1.3) * 0.8, 0), open_=op, iris=RED, glow=RED)
    if int(lt * 2.4) % 2 == 0:
        txt(d, "PRESS START", 196, col=WHT)


def sc_map(img, d, lt, t):
    img.paste(grad_bg('map', [(0, H, NVY, DPU)]))
    d = ImageDraw.Draw(img)
    stars(d, t, 2, 40)
    txt(d, "SELECT WORLD", 24, col=YEL)
    txt(d, "5 WORLDS. 1 PLAYER.", 40, col=WHT)
    nodes = [(36, 214), (104, 188), (48, 150), (128, 120), (90, 80)]
    cols = [PUR, GRN, RED, LIM, CYN]
    for (x0, y0), (x1, y1) in zip(nodes, nodes[1:]):
        for k in range(0, 24):
            a = k / 24
            if k % 3 == 0:
                d.rectangle((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * a + 1, y0 + (y1 - y0) * a + 1), fill=TAN)
    for i, (x, y) in enumerate(nodes):
        d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=BLK, outline=cols[i])
        d.text((x - 3, y - 3), str(i + 1), font=F8, fill=cols[i])
    # boss skull far top
    d.rectangle((134, 60, 148, 74), fill=BLK, outline=RED); d.text((138, 64), "?", font=F8, fill=RED)
    # cursor hops along nodes
    hop = BAR * 2 / 5.5
    k = min(4, int(max(0, lt - BEAT * 0.5) / hop))
    a = min(1, (max(0, lt - BEAT * 0.5) - k * hop) / 0.18) if k < 4 else 1
    if k < 4 and lt > BEAT * 0.5:
        (x0, y0), (x1, y1) = nodes[k], nodes[min(4, k + 1)]
        x, y = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a - math.sin(a * math.pi) * 8
    else:
        x, y = nodes[k] if lt > BEAT * 0.5 else nodes[0]
    hero(d, x - 4, y - 22, t, run=False)
    txt(d, "PLAYER 1 READY", 238, col=WHT) if int(lt * 3) % 2 == 0 else None


def sc_house(img, d, lt, t):
    img.paste(grad_bg('house', [(0, 160, DPU, PUR), (160, 230, PUR, (150, 70, 160))]))
    d = ImageDraw.Draw(img)
    stars(d, t, 3, 40, y1=150)
    d.ellipse((128, 66, 156, 94), fill=(236, 230, 200)); d.ellipse((136, 70, 160, 92), fill=DPU) if False else None
    sx = int(lt * 10)
    # mansion silhouette (parallax)
    hx = 30 - sx
    d.rectangle((hx, 120, hx + 120, 230), fill=(30, 16, 46))
    d.polygon([(hx - 6, 122), (hx + 60, 84), (hx + 126, 122)], fill=(30, 16, 46))
    d.rectangle((hx + 86, 70, hx + 100, 104), fill=(30, 16, 46))
    for wy in (134, 170):
        for wx in (12, 46, 80, 104):
            lit = hsh(wx, wy, int(t * 1.5)) > 0.35
            d.rectangle((hx + wx, wy, hx + wx + 11, wy + 16), fill=YEL if lit else (60, 40, 70))
            d.line((hx + wx + 5, wy, hx + wx + 5, wy + 16), fill=(30, 16, 46))
    # ghost in a window
    if lt > 1.6:
        gx = hx + 46 + 2; gy = 134 + 3 + int(math.sin(t * 6))
        d.rectangle((hx + 46, 134, hx + 57, 150), fill=BLK)
        sprite(d, GHOST, gx, gy + 3, {'w': WHT, 'k': BLK})
    # ground + tombstones
    d.rectangle((0, 230, W, H), fill=DGN)
    for i in range(0, W + 16, 8):
        x = i - (int(lt * 40) % 8)
        d.rectangle((x, 230, x + 3, 231), fill=GRN)
    for k in range(6):
        x = int((k * 47 + 20 - lt * 40) % 230) - 25
        d.rectangle((x, 212, x + 11, 230), fill=GRY); d.rectangle((x + 1, 210, x + 10, 212), fill=GRY)
        d.text((x + 2, 215), "+", font=F8, fill=DGR)
    hero(d, 40, 219, t)
    # bats
    for k in range(3):
        bx = int((k * 70 + t * 30) % 220) - 20; by = 100 + k * 14 + int(math.sin(t * 5 + k) * 4)
        wing = int(t * 10 + k) % 2
        d.line((bx - 4, by - 2 * wing, bx, by, bx + 4, by - 2 * wing), fill=BLK)
    banner(d, "WORLD 1", "HAUNTED HOUSE", "THE HOUSE IS AWAKE", lt, col=PUR if False else PNK)


def sc_tape(img, d, lt, t):
    g = lambda v: (int(v * 0.35), int(v * 0.9), int(v * 0.45))
    d.rectangle((0, 0, W, H), fill=g(14))
    # CCTV hallway, one-point perspective
    vx, vy = 90, 140
    d.polygon([(0, 70), (vx - 18, vy - 16), (vx - 18, vy + 26), (0, 250)], fill=g(60))
    d.polygon([(W, 70), (vx + 18, vy - 16), (vx + 18, vy + 26), (W, 250)], fill=g(48))
    d.polygon([(0, 250), (vx - 18, vy + 26), (vx + 18, vy + 26), (W, 250)], fill=g(80))
    d.polygon([(0, 70), (vx - 18, vy - 16), (vx + 18, vy - 16), (W, 70)], fill=g(34))
    d.rectangle((vx - 18, vy - 16, vx + 18, vy + 26), fill=g(8))
    for k in range(4):  # ceiling lights
        z = 0.25 + k * 0.2
        y = 70 + (vy - 16 - 70) * z
        hw = 30 * (1 - z) + 3
        d.rectangle((vx - hw, y, vx + hw, y + 1), fill=g(200))
    # the figure: one step closer every beat (jump cuts)
    step = int(lt / BEAT)
    sc = [0.18, 0.28, 0.42, 0.6, 0.85, 1.15, 1.5, 1.9][min(7, step)]
    fh = int(60 * sc); fw = max(2, int(fh * 0.28))
    fy = vy + 26 + int(26 * (sc - 0.18) * 1.6) - fh
    d.rectangle((vx - fw // 2, fy + fh // 6, vx + fw // 2, fy + fh), fill=g(2))
    d.ellipse((vx - fw // 2 + 1, fy, vx + fw // 2 - 1, fy + fh // 5), fill=g(2))
    if sc > 0.5:
        ey = fy + fh // 10
        d.rectangle((vx - fw // 5, ey, vx - fw // 5 + max(0, int(sc)), ey), fill=WHT)
        d.rectangle((vx + fw // 5 - max(0, int(sc)), ey, vx + fw // 5, ey), fill=WHT)
    # static on the cut frames (small band, not a full-screen flash)
    if (lt % BEAT) < 0.05 and step > 0:
        for y in range(70, 250, 2):
            for x in range(0, W, 3):
                if hsh(x, y, step) > 0.6: d.point((x, y), fill=g(160))
    # VHS overlay
    for y in range(0, H, 3): d.line((0, y, W, y), fill=g(10))
    txt(d, "CAM 03", 212, x=8, col=g(220), shadow=None)
    if int(t * 2) % 2 == 0:
        d.ellipse((132, 213, 138, 219), fill=RED); d.text((142, 212), "REC", font=F8, fill=g(220))
    s = int(lt) % 60
    txt(d, f"03:00:{s:02d} AM", 222, x=8, col=g(220), shadow=None)
    banner(d, "WORLD 2", "CURSED TAPES", "HE IS CLOSER EACH CUT", lt, col=GRN)


def sc_argus(img, d, lt, t):
    d.rectangle((0, 0, W, H), fill=(14, 4, 8))
    # server racks scrolling
    off = int(lt * 24)
    for k in range(-1, 7):
        x = k * 30 - off % 30
        d.rectangle((x + 2, 150, x + 26, 240), fill=(40, 14, 20), outline=(80, 24, 32))
        for r in range(8):
            yy = 156 + r * 10
            d.rectangle((x + 5, yy, x + 23, yy + 6), fill=(24, 8, 12))
            on = hsh(k + off // 30, r, int(t * 6)) > 0.5
            d.point((x + 7, yy + 3), fill=RED if on else DRD); d.point((x + 10, yy + 3), fill=GRN if hsh(r, k, int(t * 3)) > 0.7 else DGN)
    d.rectangle((0, 240, W, H), fill=(30, 10, 14))
    # ARGUS eye tracks the hero
    hx = 70 + 30 * math.sin(lt * 1.6)
    look = ((hx - 90) / 60, 0.6)
    pulse_ = 0.5 + 0.5 * math.sin(t * 4)
    d.ellipse((50, 72, 130, 140), fill=(40 + int(30 * pulse_), 6, 12))
    draw_eye(img, 90, 106, 34, look=look, open_=1.0, iris=RED, glow=ORG, white=(255, 220, 210))
    d = ImageDraw.Draw(img)
    hero(d, hx, 229, t)
    msg = "I SEE YOU, PLAYER 1."
    n = int(max(0, lt - 0.6) * 14)
    txt(d, msg[:n] + ("_" if int(t * 4) % 2 else " "), 232 + 16, col=RED)
    banner(d, "WORLD 3", "ROGUE AI: ARGUS", None, lt, col=RED)


def sc_liminal(img, d, lt, t):
    wall = (196, 178, 96); wall2 = (172, 152, 76); carp = (120, 100, 52); ceil = (210, 200, 150)
    d.rectangle((0, 0, W, H), fill=wall)
    vx, vy = 90, 150
    d.polygon([(0, 60), (vx, vy), (W, 60)], fill=ceil)
    d.polygon([(0, 260), (vx, vy), (W, 260)], fill=carp)
    d.polygon([(0, 60), (vx, vy), (0, 260)], fill=wall)
    d.polygon([(W, 60), (vx, vy), (W, 260)], fill=wall2)
    # moving lights + doors toward camera (endless)
    for k in range(7):
        z = ((k / 7) + lt * 0.18) % 1.0
        p = z ** 2.2
        y = vy - (vy - 60) * p
        hw = 4 + 40 * p
        d.rectangle((vx - hw, y, vx + hw, y + 1 + int(3 * p)), fill=WHT)
        # doors on side walls
        dx = vx - (vx - 0) * p
        dh = 4 + 70 * p; dw = 2 + 16 * p
        d.rectangle((dx + 2, vy + (260 - vy) * p * 0.2 - dh * 0.6, dx + 2 + dw * 0.5, vy + (260 - vy) * p * 0.2 + dh * 0.15), fill=BRN)
        dx2 = vx + (W - vx) * p
        d.rectangle((dx2 - 2 - dw * 0.5, vy + (260 - vy) * p * 0.2 - dh * 0.6, dx2 - 2, vy + (260 - vy) * p * 0.2 + dh * 0.15), fill=BRN)
    d.rectangle((vx - 3, vy - 4, vx + 3, vy + 4), fill=(40, 30, 10))
    # hero walking away, small
    sprite(d, HERO[int(t * 6) % 2], 86, 200, {**HCOL, 'k': RED, 's': RED}, 1)
    # light flicker (gentle)
    if 1.9 < lt < 2.1:
        d.rectangle((0, 60, W, 260), fill=(90, 80, 40))
        d.ellipse((84, 140, 96, 152), fill=BLK); d.point((88, 145), fill=WHT); d.point((92, 145), fill=WHT)
    txt(d, "FLOOR 13 OF 12", 232, col=BLK, shadow=YEL)
    banner(d, "WORLD 4", "ENDLESS HALLS", None, lt, col=YEL)


def sc_void(img, d, lt, t):
    img.paste(grad_bg('void', [(0, H, BLK, (24, 10, 44))]))
    d = ImageDraw.Draw(img)
    stars(d, t, 5, 90, speed=2)
    # vast shape blotting out stars, eyes opening one by one
    d.ellipse((-60, 50, 240, 220), fill=(6, 4, 12), outline=(50, 26, 80))
    for k in range(9):
        if lt > 0.5 + k * 0.3:
            ex = int(20 + hsh(k, 9) * 140); ey = int(80 + hsh(k, 8) * 100)
            draw_eye(img, ex, ey, 4 + int(hsh(k, 7) * 5), look=((40 - ex) / 90, 0.5), open_=min(1, (lt - 0.5 - k * 0.3) * 4),
                     iris=CYN, glow=PUR)
    d = ImageDraw.Draw(img)
    # signal rings
    for k in range(4):
        r = ((lt * 30 + k * 18) % 72)
        d.arc((90 - r, 130 - r, 90 + r, 130 + r), 200, 340, fill=PUR if k % 2 else CYN)
    # ground + dish
    d.rectangle((0, 238, W, H), fill=(18, 14, 28))
    d.polygon([(10, 238), (24, 218), (38, 238)], fill=GRY)
    d.pieslice((4, 196, 44, 236), 180, 300, fill=WHT)
    d.line((24, 216, 34, 204), fill=WHT)
    hero(d, 70, 227, t, run=False)
    if int(t * 3) % 2 == 0:
        txt(d, "SIGNAL RECEIVED", 246, col=CYN)
    banner(d, "WORLD 5", "SIGNALS FROM", "THE VOID", lt, col=CYN) if False else None
    yy = 22 + max(0, int((0.25 - lt) * 160)) * -1
    box(d, 8, yy, W - 9, yy + 46, fill=BLK, edge=CYN)
    txt(d, "WORLD 5", yy + 7, col=CYN); txt(d, "SIGNALS FROM", yy + 19); txt(d, "THE VOID", yy + 31)


def sc_warning(img, d, lt, t):
    d.rectangle((0, 0, W, H), fill=BLK)
    stars(d, t, 6, 50)
    beat = (lt % BEAT) / BEAT
    glow = int(80 * (1 - beat))
    d.rectangle((0, 110, W, 190), fill=(60 + glow, 6, 14))
    off = int(lt * 40) % 16
    for x in range(-16, W + 16, 16):
        d.polygon([(x + off, 110), (x + off + 8, 110), (x + off, 118), (x + off - 8, 118)], fill=YEL)
        d.polygon([(x - off, 182), (x - off + 8, 182), (x - off, 190), (x - off - 8, 190)], fill=YEL)
    txt(d, "WARNING", 132, F24 if False else F16, RED if beat > 0.5 else WHT, shadow=BLK)
    txt(d, "FINAL BOSS", 158, col=WHT)
    txt(d, "APPROACHING", 170, col=WHT) if False else None
    if lt > BAR:
        txt(d, "IT HAS BEEN WATCHING", 214, col=PNK)
        txt(d, "EVERY WORLD", 226, col=PNK)


def sc_boss(img, d, lt, t):
    img.paste(grad_bg('boss', [(0, H, (20, 6, 30), (60, 10, 50))]))
    d = ImageDraw.Draw(img)
    stars(d, t, 7, 50)
    # tentacles
    for k in range(7):
        base = 20 + k * 23
        for j in range(18):
            yy = 150 + j * 6
            xx = base + math.sin(t * 2.5 + j * 0.45 + k) * (3 + j * 0.6)
            r = max(1, 6 - j // 3)
            d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(70, 20, 90) if j % 2 else (100, 30, 120))
    # body
    d.ellipse((24, 50, 156, 180), fill=(50, 14, 64), outline=PNK)
    hx = 90 + 60 * math.sin(lt * 1.9)
    phase2 = lt > BAR
    draw_eye(img, 90, 112, 48, look=((hx - 90) / 70, 0.8), open_=1.0, iris=(240, 60, 80) if phase2 else PUR, glow=PNK)
    d = ImageDraw.Draw(img)
    # boss HP bar
    d.rectangle((0, 14, W, 40), fill=BLK)
    d.text((6, 17), "THE WATCHER", font=F8, fill=PNK)
    hp = 1 - 0.045 * min(14, int(lt / (BEAT / 2)))
    d.rectangle((6, 28, W - 7, 35), outline=WHT); d.rectangle((8, 30, 8 + int((W - 17) * hp), 33), fill=RED)
    # hero + shots
    hero(d, hx - 4, 238, t)
    for k in range(6):
        sy = 230 - ((lt * 180 + k * 30) % 120)
        d.rectangle((hx - 1, sy, hx, sy + 3), fill=YEL)
    if phase2:
        # beam from the eye at the player
        bw = int(2 + 3 * abs(math.sin(t * 8)))
        if lt > BAR * 1.5:
            d.polygon([(90 - 4, 120), (90 + 4, 120), (hx + bw, 238), (hx - bw, 238)], fill=(255, 120, 160))
    d.rectangle((0, 252, W, H), fill=BLK)
    txt(d, "FINAL BOSS", 258, col=RED) if int(t * 2) % 2 else None


def sc_continue(img, d, lt, t):
    d.rectangle((0, 0, W, H), fill=BLK)
    # the watcher's eye slowly opens in the dark behind the text
    draw_eye(img, 90, 150, 70, look=(0, 0), open_=min(0.7, lt * 0.25), iris=(40, 10, 50), glow=(40, 14, 50), white=(18, 10, 24))
    d = ImageDraw.Draw(img)
    txt(d, "GAME OVER?", 40, col=RED)
    txt(d, "CONTINUE?", 92, F16, WHT)
    n = 9 - int(lt / BEAT)
    txt(d, str(max(3, n)), 126, F24, YEL)
    box(d, 22, 176, W - 23, 200, fill=RED, edge=WHT)
    txt(d, "SUBSCRIBE", 185, col=WHT)
    txt(d, "NEW LEVEL", 216, col=CYN); txt(d, "EVERY DAY", 228, col=CYN)


TIMELINE = [  # (start bar, end bar, fn)
    (0, 2, sc_title), (2, 4, sc_map), (4, 6, sc_house), (6, 8, sc_tape), (8, 10, sc_argus),
    (10, 12, sc_liminal), (12, 14, sc_void), (14, 16, sc_warning), (16, 18, sc_boss),
]
CONT_END = 18 * BAR + 7 * BEAT  # last beat cuts back to the title screen (loop)


def frame(t):
    img = Image.new('RGB', (W, H), BLK); d = ImageDraw.Draw(img)
    score = int(t * 1337) // 10 * 10
    if t >= CONT_END:
        sc_title(img, d, 2.0, t, loop=True)
    elif t >= 18 * BAR:
        sc_continue(img, d, t - 18 * BAR, t)
    else:
        for b0, b1, fn in TIMELINE:
            if b0 * BAR <= t < b1 * BAR:
                lt = t - b0 * BAR
                fn(img, d, lt, t)
                break
        d = ImageDraw.Draw(img)
        if 4 * BAR <= t < 14 * BAR:
            w = 1 + int((t - 4 * BAR) / (2 * BAR))
            hud(d, t, f"WORLD {w}", score)
        elif 16 * BAR <= t < 18 * BAR:
            pass
    # screen shake: warning rumble, boss roar, final hit
    sh = 0
    if 14 * BAR <= t < 16 * BAR: sh = 1
    if 16 * BAR <= t < 16 * BAR + 0.8: sh = 3
    if 18 * BAR <= t < 18 * BAR + 0.4: sh = 3
    if sh:
        dx = int((hsh(int(t * 30), 1) - 0.5) * 2 * sh); dy = int((hsh(int(t * 30), 2) - 0.5) * 2 * sh)
        img = Image.eval(img, lambda v: v).transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), fillcolor=BLK)
    # START press flash (single soft fade, no strobing)
    if 2 * BAR <= t < 2 * BAR + 0.2:
        a = 1 - (t - 2 * BAR) / 0.2
        img = Image.blend(img, Image.new('RGB', (W, H), WHT), a * 0.6)
    return img


def upscale(img):
    a = np.asarray(img)
    a = a.repeat(S, 0).repeat(S, 1).astype(np.float32)
    a[S - 1::S] *= 0.8  # scanlines
    return a.clip(0, 255).astype(np.uint8)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    if mode == 'preview':
        os.chdir(HERE)
        os.makedirs('preview', exist_ok=True)
        times = [0.0, 2.5, 5.0, 9.0, 11.6, 12.5, 14.6, 17.5, 20, 23.5, 25.5, 27, 31, 33.4, 35, 37.3]
        for tt in times:
            Image.fromarray(upscale(frame(tt))).resize((360, 640), Image.NEAREST).save(f'preview/f_{tt:05.1f}.png')
        # contact sheet
        ims = [Image.open(f'preview/f_{tt:05.1f}.png') for tt in times]
        sheet = Image.new('RGB', (360 * 8, 640 * 2))
        for i, im in enumerate(ims): sheet.paste(im, ((i % 8) * 360, (i // 8) * 640))
        sheet.save('preview/sheet.png'); print('preview done')
    else:
        os.chdir(HERE)
        nf = int(round(DUR * FPS))
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W*S}x{H*S}',
                              '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
                              '-pix_fmt', 'yuv420p', 'video.mp4'], stdin=subprocess.PIPE)
        for i in range(nf):
            p.stdin.write(upscale(frame(i / FPS)).tobytes())
        p.stdin.close(); p.wait(); print('video.mp4', nf, 'frames')
