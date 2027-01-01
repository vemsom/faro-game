"""Scene 3 - Kutens Bensin: the old gas station / creperie with its rusty Americana."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from scumm import (Sc, W, H, SH, BAYER, vgrad, cloud, dash_texture, scatter_points, tufts, birds,
                   draw_text, text_mask, stamp_mask, oskar, oskar_shadow, eka, finish, draw_ui, MONACO,
                   ROCKWELL, TYPEWRITER, DIN, IMPACT, GEORGIA_B, CHALK,
                   lerp, shade, tint)

ROCK = "/System/Library/Fonts/Supplemental/Rockwell.ttc"

GRASS_L = (158, 164, 86)
GRASS_M = (118, 138, 74)
GRASS_D = (82, 108, 66)
GRASS_DD = (58, 86, 62)


def tiled_roof(sc, poly, seed=0, base=(172, 88, 60), hi=(204, 114, 76), dark=(124, 56, 44),
               moss=(158, 124, 78), row_h=4, tile_w=8, top_y=None):
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    rm = sc.mask(lambda d: d.polygon(poly, fill=255))
    ys_, xs_ = np.nonzero(rm)
    ytop = ys_.min() if top_y is None else top_y
    ry = (ys - ytop) + 0 * xs
    row = ry // row_h
    f = ry % row_h
    col = np.zeros((H, W, 3), dtype=np.float32)
    col[:] = base
    fade = np.clip(1.08 - ry * 0.004, 0.92, 1.10)
    col = col * fade[..., None]
    tile_hi = (f == 1) + 0 * xs
    tile_dark = (f == 0) + 0 * xs
    seam = ((xs + (row % 2) * (tile_w // 2)) % tile_w == 0) + 0 * xs
    col[tile_hi] = hi
    col[tile_dark] = dark
    col[(seam == 1) & ~tile_dark.astype(bool)] = shade(base, 0.80)
    col[(seam == 1) & tile_hi.astype(bool)] = shade(hi, 0.86)
    a = sc.arr()
    a[rm] = np.clip(col[rm], 0, 255)
    rng = np.random.default_rng(seed)
    a[rm & (rng.random((H, W)) < 0.035)] = moss
    a[rm & (rng.random((H, W)) < 0.025)] = dark
    sc.put(a)
    return rm


def soft_shadow(sc, cx, cy, rx, ry, color=(70, 58, 66), alpha=0.42, seed=0):
    m = sc.mask(lambda d: d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255))
    sc.fill(m, color, alpha=alpha, seed=seed)


def barrel(sc, x0, y0, w, h, base=(64, 112, 152), seed=0, plant=True,
           flower_cols=((212, 74, 90), (240, 140, 150), (248, 194, 186), (170, 50, 72)),
           rust=0.30, soil=False):
    """Oil-drum planter. (x0, y0) top-left of the cylinder body, h tall, w wide."""
    rng = random.Random(seed)
    lit = tuple(min(255, int(v * 1.22 + 12)) for v in base)
    mid = base
    dark = tuple(int(v * 0.62) for v in base)
    dk2 = tuple(int(v * 0.44) for v in base)
    top_y = y0
    bot_y = y0 + h
    # shadow on ground
    soft_shadow(sc, x0 + w // 2 + 2, bot_y, w * 0.62, 3, alpha=0.42, seed=seed)
    # body mask (slightly rounded sides)
    body = sc.mask(lambda d: d.rounded_rectangle([x0, top_y, x0 + w - 1, bot_y], radius=2, fill=255))
    a = sc.arr()
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    u = (xs - x0) / max(1, w - 1)
    noise = (BAYER - 0.5) * 0.35
    col = np.zeros((H, W, 3), dtype=np.float32)
    col[:] = mid
    col[(u + noise < 0.22)] = lit
    col[(u + noise > 0.66)] = dark
    col[(u + noise > 0.86)] = dk2
    # ribs
    for frac in (0.30, 0.62, 0.93):
        yy = int(top_y + h * frac)
        if abs((yy - top_y)) % 2:
            pass
        rib = ys == yy
        rib_hi = ys == yy - 1
        col[rib & (u < 0.62)] = dark
        col[rib_hi & (u < 0.30)] = lit
        col[rib_hi & (u >= 0.30) & (u < 0.70)] = tuple(min(255, int(v * 1.12 + 6)) for v in mid)
    a[body] = np.clip(col[body], 0, 255)
    # rust patches & drips
    rngn = np.random.default_rng(seed + 5)
    rsel = body & (rngn.random((H, W)) < rust)
    a[rsel] = (132, 82, 56)
    rsel2 = body & (rngn.random((H, W)) < rust * 0.45) & (ys > top_y + h * 0.5)
    a[rsel2] = (102, 64, 48)
    # vertical rust streaks
    r = random.Random(seed + 9)
    for _ in range(max(3, w // 6)):
        sx = r.randint(x0 + 1, x0 + w - 2)
        sy = r.randint(top_y + 2, top_y + h // 2)
        L = r.randint(3, h // 2)
        for k in range(L):
            if r.random() < 0.8:
                a[min(H - 1, sy + k), sx] = (140, 88, 58)
    sc.put(a)
    # top rim ellipse + soil
    d = sc.d
    d.ellipse([x0, top_y - 4, x0 + w - 1, top_y + 4], fill=tuple(int(v * 0.55) for v in base))
    d.ellipse([x0, top_y - 4, x0 + w - 1, top_y + 2], fill=lit)
    d.ellipse([x0 + 2, top_y - 3, x0 + w - 3, top_y + 2], fill=(70, 52, 44))
    d.arc([x0, top_y - 4, x0 + w - 1, top_y + 4], 200, 340, fill=(252, 244, 226))
    if plant:
        cx = x0 + w // 2
        for i in range(rng.randint(4, 6)):
            fx = cx + rng.uniform(-w * 0.32, w * 0.32)
            fy = top_y - rng.uniform(8, 17)
            # stem
            d.line([(cx + rng.uniform(-3, 3), top_y - 1), (fx, fy)], fill=rng.choice([(58, 100, 60), (84, 124, 70), (46, 84, 58)]))
            # leaves
            for _ in range(2):
                lx = (fx + cx) / 2 + rng.uniform(-4, 4)
                ly = (fy + top_y) / 2 + rng.uniform(-3, 3)
                d.ellipse([lx - 2, ly - 1.2, lx + 2, ly + 1.2], fill=rng.choice([(74, 116, 68), (100, 140, 78), (54, 94, 62)]))
            # flower cluster
            c = rng.choice(flower_cols)
            for _ in range(rng.randint(2, 4)):
                px = fx + rng.uniform(-2.5, 2.5)
                py = fy + rng.uniform(-2.5, 2.5)
                d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=c)
            d.point((fx, fy), fill=(252, 232, 170))
    else:
        # rusty drums stacked/standing: just rim highlight
        pass


def ice_pump(sc, x, base_y):
    """Retro petrol pump with a globe on top. x = centre."""
    d = sc.d
    soft_shadow(sc, x + 3, base_y, 16, 4, alpha=0.5, seed=2)
    top = base_y - 29
    body_top = top + 14
    # plinth
    d.rectangle([x - 10, base_y - 4, x + 10, base_y], fill=(96, 88, 86))
    d.rectangle([x - 10, base_y - 4, x + 10, base_y - 3], fill=(160, 150, 138))
    # body
    RED = (178, 58, 46)
    RED_D = (118, 34, 36)
    RED_H = (216, 94, 66)
    CREAM = (242, 232, 206)
    d.rounded_rectangle([x - 8, body_top, x + 8, base_y - 4], radius=3, fill=RED_D)
    d.rounded_rectangle([x - 8, body_top, x + 7, base_y - 5], radius=3, fill=RED)
    d.line([(x - 6, body_top + 2), (x - 6, base_y - 8)], fill=RED_H)
    d.line([(x + 5, body_top + 2), (x + 5, base_y - 8)], fill=RED_D)
    # cream front panel with dial
    d.rounded_rectangle([x - 5, body_top + 3, x + 4, body_top + 12], radius=2, fill=CREAM)
    d.rectangle([x - 5, body_top + 3, x + 4, body_top + 4], fill=(206, 194, 168))
    # dial
    d.ellipse([x - 3, body_top + 5, x + 5, body_top + 13], fill=(60, 54, 60))
    d.ellipse([x - 2, body_top + 6, x + 4, body_top + 12], fill=(248, 242, 222))
    d.line([(x + 1, body_top + 9), (x + 3, body_top + 7)], fill=(196, 56, 44))
    d.point((x + 1, body_top + 9), fill=(40, 34, 40))
    for k in range(3):
        d.point((x - 1 + k, body_top + 11), fill=(120, 108, 96))
    # lower panel: brand plate + nozzle holster
    d.rectangle([x - 5, body_top + 15, x + 4, body_top + 21], fill=CREAM)
    d.rectangle([x - 4, body_top + 16, x + 3, body_top + 20], fill=(52, 102, 152))
    d.line([(x - 3, body_top + 17), (x + 2, body_top + 17)], fill=(238, 206, 96))
    d.line([(x - 3, body_top + 18), (x + 2, body_top + 18)], fill=(238, 206, 96))
    d.line([(x - 3, body_top + 19), (x - 1, body_top + 19)], fill=(238, 206, 96))
    # globe base + globe
    d.rectangle([x - 5, top + 10, x + 5, body_top + 1], fill=(72, 64, 64))
    d.rectangle([x - 5, top + 10, x + 5, top + 11], fill=(150, 140, 130))
    d.ellipse([x - 9, top - 2, x + 9, top + 14], fill=(70, 60, 60))
    d.ellipse([x - 8, top - 3, x + 8, top + 13], fill=CREAM)
    d.ellipse([x - 6, top - 1, x - 1, top + 5], fill=(255, 250, 236))
    d.ellipse([x - 4, top + 1, x + 4, top + 9], fill=(204, 60, 48))
    d.ellipse([x - 2, top + 2, x + 2, top + 6], fill=(242, 232, 206))
    d.arc([x - 8, top - 3, x + 8, top + 13], 30, 150, fill=(160, 146, 132))
    # hose: from the top right, loops down and back to the nozzle
    hose = [(x + 8, body_top + 4), (x + 14, body_top + 8), (x + 15, body_top + 20), (x + 12, base_y - 9),
            (x + 10, base_y - 10)]
    d.line(hose, fill=(44, 40, 46), width=2, joint="curve")
    d.line([(p[0] - 1, p[1]) for p in hose], fill=(96, 88, 92), width=1, joint="curve")
    # nozzle
    d.rectangle([x + 8, base_y - 14, x + 11, base_y - 9], fill=(48, 44, 48))
    d.line([(x + 9, base_y - 8), (x + 12, base_y - 5)], fill=(160, 156, 150), width=2)
    # small star on the pump base
    d.point((x + 2, body_top + 18), fill=(238, 206, 96))


def pennant_sign(sc, x, base_y, lines, seed=0, direction="right", pole_h=72):
    """Rusty signpost with yellow arrow boards. lines: list of (text, y_top). x = pole."""
    d = sc.d
    rng = random.Random(seed)
    soft_shadow(sc, x + 4, base_y, 10, 3, alpha=0.4)
    # pole
    d.line([(x, base_y), (x, base_y - pole_h)], fill=(84, 66, 58), width=3)
    d.line([(x - 1, base_y), (x - 1, base_y - pole_h)], fill=(150, 120, 92), width=1)
    for yy in range(base_y - pole_h + 2, base_y, 9):
        d.point((x, yy), fill=(188, 150, 104))
    for text, ytop in lines:
        tm = text_mask(text, ROCK, 9, threshold=120)
        w = tm.shape[1]
        bw = w + 12
        if direction == "right":
            pts = [(x - 2, ytop), (x + bw, ytop), (x + bw + 7, ytop + 5), (x + bw, ytop + 10), (x - 2, ytop + 10)]
            hi_pts = [(x - 1, ytop + 2), (x + bw, ytop + 2), (x + bw + 4, ytop + 5)]
            lo_pts = [(x - 1, ytop + 9), (x + bw, ytop + 9)]
            tx = x + 5
        else:
            pts = [(x + 2, ytop), (x - bw, ytop), (x - bw - 7, ytop + 5), (x - bw, ytop + 10), (x + 2, ytop + 10)]
            hi_pts = [(x + 1, ytop + 2), (x - bw, ytop + 2), (x - bw - 4, ytop + 5)]
            lo_pts = [(x + 1, ytop + 9), (x - bw, ytop + 9)]
            tx = x - bw + 5
        d.polygon(pts, fill=(70, 50, 40))
        inner = [(pts[0][0] + (1 if direction == "left" else -1), ytop + 1),
                 (pts[1][0] + (-1 if direction == "left" else 1), ytop + 1),
                 (pts[2][0] + (-5 if direction == "left" else 5), ytop + 5),
                 (pts[3][0] + (-1 if direction == "left" else 1), ytop + 9),
                 (pts[4][0] + (1 if direction == "left" else -1), ytop + 9)]
        d.polygon(inner, fill=(212, 168, 72))
        d.line(hi_pts, fill=(240, 206, 116))
        d.line(lo_pts, fill=(158, 116, 56))
        for _ in range(16):
            rx = rng.randint(min(tx, x), tx + w)
            ry = rng.randint(ytop + 1, ytop + 8)
            d.point((rx, ry), fill=rng.choice([(152, 86, 54), (118, 66, 46), (232, 192, 100)]))
        stamp_mask(sc, tm, tx, ytop + 1, (72, 48, 38))
        d.point((x, ytop + 5), fill=(60, 50, 48))


def kiosk(sc, x0, base_y, w=40, h=42):
    d = sc.d
    roof_y = base_y - h
    # body: corrugated white-painted sheet metal, rusty
    d.rectangle([x0, roof_y + 4, x0 + w - 1, base_y], fill=(72, 60, 56))
    d.rectangle([x0 + 1, roof_y + 4, x0 + w - 2, base_y - 1], fill=(222, 214, 198))
    for px in range(x0 + 3, x0 + w - 2, 3):
        d.line([(px, roof_y + 6), (px, base_y - 2)], fill=(196, 186, 170))
        d.line([(px + 1, roof_y + 6), (px + 1, base_y - 2)], fill=(234, 228, 214))
    # rust streaks and blotches
    rng = random.Random(11)
    for _ in range(12):
        rx = rng.randint(x0 + 2, x0 + w - 3)
        ry = rng.randint(roof_y + 10, base_y - 8)
        L = rng.randint(3, 10)
        d.line([(rx, ry), (rx, min(base_y - 2, ry + L))], fill=rng.choice([(152, 92, 60), (118, 74, 54), (176, 118, 78)]))
    # roof: shallow pitched corrugated roof with overhang
    d.polygon([(x0 - 4, roof_y + 5), (x0 + 5, roof_y - 3), (x0 + w - 4, roof_y - 3), (x0 + w + 3, roof_y + 5)],
              fill=(64, 54, 54))
    d.polygon([(x0 - 3, roof_y + 4), (x0 + 6, roof_y - 2), (x0 + w - 3, roof_y - 2), (x0 + w + 2, roof_y + 4)],
              fill=(168, 104, 78))
    d.line([(x0 + 6, roof_y - 1), (x0 + w - 3, roof_y - 1)], fill=(206, 138, 98))
    for px in range(x0 + 2, x0 + w - 2, 4):
        d.line([(px, roof_y + 1), (px, roof_y + 4)], fill=(140, 82, 62))
    d.line([(x0 - 3, roof_y + 4), (x0 + w + 2, roof_y + 4)], fill=(84, 62, 54))
    # shadow under the roof
    d.rectangle([x0 + 1, roof_y + 5, x0 + w - 2, roof_y + 8], fill=(172, 162, 148))
    # serving hatch
    d.rectangle([x0 + 5, roof_y + 9, x0 + w - 6, roof_y + 20], fill=(74, 48, 40))
    d.rectangle([x0 + 7, roof_y + 11, x0 + w - 8, roof_y + 18], fill=(38, 34, 40))
    # warm light + shelves inside
    d.rectangle([x0 + 9, roof_y + 13, x0 + w - 10, roof_y + 14], fill=(120, 84, 48))
    d.rectangle([x0 + 9, roof_y + 17, x0 + w - 10, roof_y + 18], fill=(120, 84, 48))
    for k in range(4):
        d.rectangle([x0 + 10 + k * 5, roof_y + 14, x0 + 12 + k * 5, roof_y + 16], fill=(176, 128, 70))
    d.rectangle([x0 + w - 16, roof_y + 12, x0 + w - 13, roof_y + 18], fill=(238, 208, 120))
    # counter
    d.rectangle([x0 + 3, roof_y + 20, x0 + w - 4, roof_y + 23], fill=(150, 112, 72))
    d.line([(x0 + 3, roof_y + 20), (x0 + w - 4, roof_y + 20)], fill=(212, 170, 108))
    d.line([(x0 + 3, roof_y + 23), (x0 + w - 4, roof_y + 23)], fill=(84, 58, 46))
    # CUBA COLA sign (two lines of chunky letters)
    sx0, sy0, sx1, sy1 = x0 + 4, roof_y + 26, x0 + w - 5, base_y
    d.rectangle([sx0 - 1, sy0 - 1, sx1 + 1, sy1 + 1], fill=(90, 66, 56))
    d.rectangle([sx0, sy0, sx1, sy1], fill=(196, 54, 48))
    d.rectangle([sx0, sy0, sx1, sy0 + 2], fill=(218, 72, 58))
    d.line([(sx0 + 1, sy0 + 8), (sx1 - 1, sy0 + 8)], fill=(246, 240, 226))
    draw_text(sc, "CUBA", (sx0 + sx1) // 2, sy0, ROCK, 8, (250, 246, 234), anchor="mt", threshold=124)
    draw_text(sc, "COLA", (sx0 + sx1) // 2, sy0 + 7, ROCK, 8, (250, 246, 234), anchor="mt", threshold=124)
    # white stars on the sign
    for (px, py) in [(sx0 + 2, sy0 + 3), (sx1 - 3, sy0 + 3), (sx0 + 2, sy1 - 3), (sx1 - 3, sy1 - 3)]:
        d.point((px, py), fill=(250, 246, 234))
    # rust creeping over the sign
    for _ in range(8):
        d.point((rng.randint(sx0, sx1), rng.randint(sy0, sy1)), fill=(152, 90, 58))
    soft_shadow(sc, x0 + w // 2 + 3, base_y + 1, w * 0.6, 4, alpha=0.45, seed=4)


def kao_letters(sc, cx, y, size=13):
    """Blue KAFFE letters standing on the kiosk roof."""
    tm = text_mask("KAFFE", ROCK, size, threshold=120)
    h, w = tm.shape
    x = cx - w // 2
    # dark blue drop shadow, blue body, pale highlight rim
    stamp_mask(sc, tm, x + 1, y + 2, (28, 52, 96))
    stamp_mask(sc, tm, x, y + 1, (36, 76, 138))
    stamp_mask(sc, tm, x, y, (56, 116, 188))
    # highlight top-left inner pixels
    hi = np.zeros_like(tm)
    hi[1:, 1:] = tm[:-1, :-1] & tm[1:, 1:]
    a = sc.arr()
    ys, xs = np.nonzero(hi & tm)
    for yy, xx in zip(ys, xs):
        a[y + yy, x + xx] = (124, 174, 226)
    sc.put(a)
    # thin mounting legs
    for px in (x + 3, x + w - 4):
        sc.d.line([(px, y + h), (px, y + h + 3)], fill=(70, 62, 60))


def rusty_car(sc):
    """A rusted 1950s American car, front three-quarter view, nose to the left, at the right edge."""
    d = sc.d
    X, Y = 326, 138
    # local helper: coordinates relative to (X, Y)
    def R(x0, y0, x1, y1, c):
        d.rectangle([X + x0, Y + y0, X + x1, Y + y1], fill=c)

    def P(pts, c):
        d.polygon([(X + px, Y + py) for px, py in pts], fill=c)

    def E(x0, y0, x1, y1, c):
        d.ellipse([X + x0, Y + y0, X + x1, Y + y1], fill=c)

    def LN(pts, c, w=1):
        d.line([(X + px, Y + py) for px, py in pts], fill=c, width=w)

    TEAL = (86, 122, 126)
    TEAL_D = (52, 82, 90)
    TEAL_H = (132, 166, 162)
    RUST = (150, 88, 58)
    RUST_D = (108, 62, 44)
    RUST_H = (188, 122, 78)
    CHROME = (198, 196, 188)
    CHROME_H = (246, 244, 234)
    CHROME_D = (104, 104, 108)

    soft_shadow(sc, X - 42, Y + 2, 46, 6, alpha=0.5, seed=7)

    # rear body mass that runs off the right edge
    P([(-12, -36), (2, -48), (2, -14), (-6, -14)], TEAL_D)
    # body shell
    P([(-74, -12), (-78, -26), (-70, -34), (-52, -38), (-30, -40), (-6, -44), (4, -22), (4, -10), (-66, -8)], TEAL_D)
    # roof + cabin
    P([(-40, -42), (-30, -56), (-6, -58), (4, -56), (4, -42)], TEAL)
    P([(-38, -43), (-29, -55), (-8, -56), (4, -55), (4, -53), (-29, -53), (-36, -42)], TEAL_H)
    P([(-30, -56), (-6, -58), (4, -56), (4, -48), (-8, -50), (-25, -48)], RUST)
    # windshield
    P([(-34, -42), (-27, -53), (-3, -53), (0, -44), (-8, -44), (-15, -46)], (44, 62, 76))
    P([(-31, -45), (-26, -52), (-14, -52), (-18, -46)], (92, 124, 144))
    P([(-10, -52), (-4, -52), (-6, -45), (-9, -44)], (74, 100, 118))
    LN([(-25, -48), (-14, -52)], (188, 208, 214))
    LN([(-34, -42), (-27, -53), (-3, -53), (0, -44)], (206, 204, 196), 2)
    # side windows
    P([(1, -52), (4, -54), (4, -44), (1, -43)], (48, 68, 82))
    LN([(1, -52), (4, -54)], (190, 188, 180))
    # hood
    P([(-74, -30), (-68, -35), (-42, -40), (-30, -42), (-6, -43), (-12, -36), (-48, -28), (-70, -24)], TEAL)
    P([(-70, -31), (-44, -37), (-30, -39), (-36, -35), (-58, -30), (-72, -27)], TEAL_H)
    # hood centre chrome strip + ornament
    LN([(-74, -29), (-40, -36), (-16, -39)], CHROME, 1)
    P([(-72, -33), (-68, -37), (-66, -34)], CHROME_H)
    # front fender + headlight (near, left)
    E(-82, -30, -58, -8, TEAL_D)
    E(-80, -29, -60, -11, TEAL)
    E(-78, -27, -66, -15, TEAL_H)
    # headlight ring + lens
    E(-80, -24, -68, -12, CHROME_D)
    E(-79, -23, -69, -13, CHROME)
    E(-77, -22, -71, -16, (226, 226, 214))
    E(-76, -21, -73, -18, (250, 246, 226))
    # grille (big chrome mouth)
    P([(-74, -16), (-58, -18), (-56, -8), (-72, -8)], (42, 38, 44))
    for k in range(5):
        yy = -16 + k * 2
        LN([(-72, yy), (-59, yy - 1)], CHROME, 1)
    P([(-76, -18), (-56, -20), (-55, -16), (-75, -14)], CHROME)
    LN([(-75, -17), (-56, -19)], CHROME_H)
    # bumper (heavy chrome, wraps around)
    P([(-86, -9), (-84, -13), (-50, -12), (-48, -6), (-54, -3), (-82, -4)], CHROME_D)
    P([(-86, -9), (-84, -13), (-50, -12), (-49, -7), (-54, -5), (-83, -6)], CHROME)
    LN([(-84, -12), (-51, -11)], CHROME_H, 1)
    P([(-84, -8), (-72, -8), (-72, -5), (-82, -5)], RUST)  # rust patch on the bumper
    # front wheel
    E(-62, -9, -40, 2, (30, 28, 34))
    E(-58, -7, -44, 1, (56, 52, 58))
    E(-55, -6, -47, 0, (140, 114, 92))
    E(-53, -5, -49, -2, (74, 60, 52))
    # side body, doors, rear fender
    P([(-48, -28), (-36, -30), (-10, -32), (-4, -28), (-4, -10), (-40, -9)], TEAL)
    P([(-44, -26), (-10, -30), (-8, -26), (-42, -22)], TEAL_H)
    LN([(-36, -30), (-36, -10)], TEAL_D)
    LN([(-12, -30), (-12, -10)], TEAL_D)
    # door handle + trim
    R(-32, -22, -27, -21, CHROME)
    LN([(-46, -13), (-6, -13)], CHROME_D)
    LN([(-46, -14), (-6, -14)], CHROME)
    # rear fender hint at the right edge
    E(-14, -14, 6, -4, TEAL_D)
    # rust: patches, streaks, holes
    rng = random.Random(41)
    rust_pts = [(-62, -24, 8, 4), (-52, -18, 6, 5), (-40, -34, 7, 3), (-28, -37, 9, 3), (-22, -26, 5, 6),
                (-14, -20, 6, 4), (-8, -28, 4, 5), (-44, -20, 3, 3), (-34, -18, 2, 2), (-58, -13, 5, 2),
                (-20, -35, 3, 2), (-6, -18, 5, 3), (-72, -22, 4, 2), (-26, -22, 2, 5), (-38, -36, 3, 4)]
    for (rx, ry, rw, rh) in rust_pts:
        P([(rx, ry), (rx + rw, ry + rng.randint(-1, 1)), (rx + rw - 1, ry + rh), (rx + rng.randint(0, 2), ry + rh - 1)], RUST)
        if rng.random() < 0.6:
            P([(rx + 1, ry + 1), (rx + rw - 2, ry + 1), (rx + rw - 3, ry + max(2, rh - 2))], RUST_D)
        if rng.random() < 0.5:
            LN([(rx + 1, ry), (rx + rw - 2, ry)], RUST_H)
    # streaks of rust running down from the window and along seams
    for sx, sy, L in [(-26, -42, 9), (-20, -40, 12), (-44, -38, 7), (-16, -30, 8), (-8, -32, 6), (-56, -34, 5)]:
        LN([(sx, sy), (sx - 1, sy + L)], RUST)
        LN([(sx + 1, sy), (sx, sy + L - 2)], RUST_D)
    # a few teal highlights and chrome sparkle
    for (hx, hy) in [(-68, -31), (-50, -35), (-40, -24), (-16, -27), (-2, -50)]:
        d.point((X + hx, Y + hy), fill=(176, 204, 196))
    for (hx, hy) in [(-80, -12), (-64, -11), (-52, -11), (-74, -20), (-58, -20)]:
        d.point((X + hx, Y + hy), fill=(255, 252, 240))
    # weeds in front of the bumper and wheel
    for _ in range(16):
        gx = X - rng.randint(10, 88)
        gy = Y + rng.randint(-2, 2)
        hh = rng.randint(4, 12)
        d.line([(gx, gy), (gx + rng.choice([-2, -1, 0, 1, 2]), gy - hh)], fill=rng.choice([(72, 100, 60), (96, 124, 68), (132, 146, 78), (58, 86, 58)]))
    for _ in range(6):
        gx = X + rng.randint(-86, -72)
        gy = Y + rng.randint(-10, 0)
        d.line([(gx, gy), (gx + rng.choice([-1, 1]), gy - rng.randint(3, 7))], fill=(110, 130, 70))



def broken_eka(sc, cx, base_y, length):
    """A small, rotten, holey eka dumped among the junk. Drawn in weathered grey wood."""
    d = sc.d
    x0 = cx - length // 2
    top_y = base_y - 17
    soft_shadow(sc, cx + 3, base_y, length * 0.62, 4, alpha=0.45, seed=13)
    eka(sc, cx, base_y, length=length, livery=(118, 104, 94), livery_d=(82, 74, 72), livery_h=(158, 148, 132), seed=7, oars=False)
    # the gaping hole in the side
    hx = cx
    hol = [(hx - 6, base_y - 9), (hx + 9, base_y - 10), (hx + 14, base_y - 5), (hx + 11, base_y), (hx - 4, base_y), (hx - 10, base_y - 4)]
    d.polygon(hol, fill=(36, 30, 34))
    d.polygon([(hx - 2, base_y - 4), (hx + 8, base_y - 5), (hx + 10, base_y - 1), (hx - 2, base_y - 1)], fill=(56, 46, 44))
    # splintered plank ends around the hole
    d.polygon([(hx - 6, base_y - 9), (hx - 1, base_y - 8), (hx - 5, base_y - 4)], fill=(196, 158, 116))
    d.polygon([(hx + 9, base_y - 10), (hx + 14, base_y - 5), (hx + 8, base_y - 5)], fill=(158, 124, 96))
    d.polygon([(hx - 10, base_y - 4), (hx - 5, base_y - 6), (hx - 7, base_y)], fill=(150, 118, 92))
    # a snapped board sticking up
    d.line([(hx + 10, top_y - 2), (hx + 16, top_y - 7)], fill=(174, 138, 100), width=2)
    d.line([(hx + 10, top_y - 3), (hx + 15, top_y - 7)], fill=(214, 182, 134), width=1)
    # rot / cracks
    d.line([(x0 + 6, top_y + 3), (x0 + 8, top_y + 9)], fill=(66, 56, 56))
    d.line([(x0 + length - 12, top_y + 3), (x0 + length - 11, top_y + 8)], fill=(66, 56, 56))
    for (px_, py_) in [(x0 + 12, base_y - 3), (x0 + 18, base_y - 1), (x0 + length - 16, base_y - 2), (hx + 18, base_y - 2)]:
        d.point((px_, py_), fill=(70, 60, 58))
    # grass around the keel
    for (gx_, gh_) in [(x0 + 3, 4), (x0 + 14, 5), (hx + 20, 4), (x0 + length - 4, 5)]:
        d.line([(gx_, base_y), (gx_ + 2, base_y - gh_)], fill=(92, 108, 70))
        d.line([(gx_ + 2, base_y), (gx_ + 1, base_y - gh_ + 2)], fill=(132, 130, 80))


def build(no_boat=False, with_oskar=True):
    sc = Sc()
    d = sc.d
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]

    # ------------------------------------------------------------------ sky
    vgrad(sc, 0, 66, [(0.0, (74, 122, 184)), (0.45, (128, 164, 208)), (0.80, (198, 198, 196)),
                      (1.0, (242, 214, 170))], step=16, noise=16)
    cloud(sc, 86, 16, 78, 24, (252, 234, 204), (202, 176, 172), seed=7)
    cloud(sc, 206, 10, 54, 16, (250, 232, 204), (206, 184, 180), seed=13, shadow_frac=0.4)
    cloud(sc, 286, 26, 58, 18, (248, 224, 194), (208, 184, 178), seed=17, shadow_frac=0.45)
    cloud(sc, 150, 34, 40, 9, (246, 220, 190), (216, 192, 182), seed=19, shadow_frac=0.3)

    # ---------------------------------------------------- distant flat fields
    vgrad(sc, 59, 102, [(0.0, (176, 170, 112)), (0.3, (156, 160, 98)), (0.65, (128, 142, 82)),
                        (1.0, (104, 122, 74))], step=16, noise=16)
    # far tree belt
    r = random.Random(23)
    for (tx0, tx1, ty, hmin, hmax, sd) in [(0, 60, 61, 6, 12, 2), (190, 282, 61, 5, 10, 5), (280, 320, 61, 6, 12, 8)]:
        rr = random.Random(sd)
        x = tx0
        while x < tx1:
            h = rr.uniform(hmin, hmax)
            d.line([(x, ty), (x, ty - h * 0.6)], fill=(64, 92, 80), width=1)
            for k in range(3):
                cy = ty - h * (0.5 + 0.25 * k)
                rw = h * (0.5 - 0.12 * k)
                d.ellipse([x - rw, cy - h * 0.16, x + rw, cy + h * 0.16], fill=(68, 100, 86))
                d.ellipse([x - rw * 0.7, cy - h * 0.16, x + rw * 0.15, cy + h * 0.06], fill=(88, 120, 96))
            x += rr.uniform(4, 8)
    # field boundaries and a road strip
    d.line([(0, 68), (120, 70), (200, 69), (320, 68)], fill=(196, 184, 120))
    d.line([(0, 78), (110, 80), (230, 79), (320, 81)], fill=(120, 136, 80))
    d.line([(0, 90), (320, 88)], fill=(146, 148, 90))
    # telephone poles along the road
    for (px, ph) in [(156, 26), (238, 22), (308, 20)]:
        d.line([(px, 68), (px, 68 - ph)], fill=(92, 74, 64), width=1)
        d.line([(px - 4, 68 - ph + 4), (px + 4, 68 - ph + 4)], fill=(92, 74, 64), width=1)
    # a big leafy tree behind the kiosk on the left
    for (bx, by, brx, bry, c) in [(2, 62, 20, 16, (48, 84, 62)), (22, 56, 18, 14, (58, 96, 66)),
                                  (40, 64, 14, 11, (44, 80, 60)), (12, 74, 20, 10, (38, 70, 58))]:
        d.ellipse([bx - brx, by - bry, bx + brx, by + bry], fill=c)
    for _ in range(60):
        px = r.randint(0, 54)
        py = r.randint(44, 76)
        d.point((px, py), fill=r.choice([(84, 122, 74), (70, 108, 68), (106, 138, 82), (38, 70, 58)]))
    d.rectangle([14, 74, 18, 96], fill=(64, 46, 40))

    # ------------------------------------------------------------------ ground
    vgrad(sc, 88, SH, [(0.0, (194, 172, 136)), (0.35, (184, 160, 126)), (0.75, (166, 144, 116)),
                       (1.0, (146, 126, 106))], step=16, noise=14)
    ground = (ys >= 88)
    # grass patches (edges and far strip)
    a = sc.arr()
    rngn = np.random.default_rng(31)
    gsel = ground & (rngn.random((H, W)) < 0.20) & (ys < 106)
    a[gsel] = (126, 140, 82)
    gsel2 = ground & (rngn.random((H, W)) < 0.16) & (ys > 128) & ((xs < 70) | (xs > 240))
    a[gsel2] = (104, 124, 74)
    pebble = ground & (rngn.random((H, W)) < 0.09)
    a[pebble] = (212, 194, 162)
    pebble2 = ground & (rngn.random((H, W)) < 0.06)
    a[pebble2] = (130, 114, 98)
    sc.put(a)
    # wheel-rut / driveway hint
    d.line([(0, 132), (60, 136), (120, 140)], fill=(140, 124, 108), width=2)
    tufts(sc, sc.mask(lambda d_: d_.rectangle([0, 100, 320, 112], fill=255)), 60, [GRASS_M, GRASS_L, GRASS_D], seed=51, hmin=2, hmax=5)

    # shadow of the main house on the gravel
    soft_shadow(sc, 132, 114, 100, 4, alpha=0.35, seed=2)

    # ------------------------------------------------------------------ kiosk
    kiosk(sc, 2, 124, 40, 40)
    kao_letters(sc, 22, 72, size=10)

    # ------------------------------------------------------- main Kutens house
    hx0, hx1, hy0, hy1 = 46, 210, 60, 113
    # walls
    d.rectangle([hx0, hy0, hx1, hy1], fill=(234, 226, 208))
    a = sc.arr()
    wallm = (xs >= hx0) & (xs <= hx1) & (ys >= hy0) & (ys <= hy1)
    nrng = np.random.default_rng(41)
    a[wallm & (nrng.random((H, W)) < 0.10)] = (220, 210, 192)
    a[wallm & (nrng.random((H, W)) < 0.06)] = (244, 238, 222)
    # shadow under the eaves, warm light from the left
    a[wallm & (ys < hy0 + 10)] = (198, 188, 172)
    a[wallm & (xs < hx0 + 12)] = (244, 236, 216)
    # darker base, weather stains
    a[wallm & (ys > hy1 - 7)] = (206, 194, 176)
    a[wallm & (ys > hy1 - 7) & (nrng.random((H, W)) < 0.3)] = (188, 176, 158)
    sc.put(a)
    # rain streaks from the eaves
    for (sx, L) in [(70, 5), (84, 8), (100, 4), (152, 6), (166, 9), (180, 5), (198, 7), (60, 4)]:
        d.line([(sx, hy0 + 10), (sx, hy0 + 10 + L)], fill=(198, 186, 170))
    # roof (red clay tiles)
    tiled_roof(sc, [(34, 64), (56, 34), (200, 34), (222, 64)], seed=5, top_y=34)
    d.line([(56, 33), (200, 33)], fill=(216, 128, 86), width=1)
    d.line([(55, 34), (201, 34)], fill=(98, 44, 38), width=1)
    d.line([(34, 64), (222, 64)], fill=(60, 40, 40), width=1)
    # white fascia board and its shadow
    d.line([(36, 65), (221, 65)], fill=(74, 58, 54), width=1)
    d.line([(37, 66), (220, 66)], fill=(242, 236, 220), width=2)
    d.line([(37, 68), (220, 68)], fill=(138, 124, 112), width=1)
    d.line([(37, 69), (220, 69)], fill=(204, 192, 176), width=1)
    # drainpipe at the right corner
    d.line([(hx1 - 1, 70), (hx1 - 1, hy1)], fill=(120, 112, 108), width=2)
    d.line([(hx1 - 2, 70), (hx1 - 2, hy1)], fill=(170, 164, 156), width=1)
    d.line([(hx1 - 1, 70), (hx1 - 8, 68)], fill=(120, 112, 108), width=1)

    # ---- the big hand-painted sign: KUTENS BENSIN
    red = (186, 56, 42)
    red_d = (112, 34, 34)
    red_h = (224, 92, 62)
    tm = text_mask("KUTENS BENSIN", ROCK, 17, threshold=120)
    th, tw = tm.shape
    sx = 128 - tw // 2
    sy = 67
    stamp_mask(sc, tm, sx + 1, sy + 1, red_d)
    stamp_mask(sc, tm, sx, sy, red)
    hi = np.zeros_like(tm)
    hi[1:, :] = tm[:-1, :] & tm[1:, :]
    hi[2:, :] &= tm[:-2, :]
    a = sc.arr()
    hys, hxs = np.nonzero(hi & tm)
    for yy, xx in zip(hys, hxs):
        a[sy + yy, sx + xx] = red_h
    rr = np.random.default_rng(77)
    chip = tm & (rr.random(tm.shape) < 0.022)
    cys, cxs = np.nonzero(chip)
    for yy, xx in zip(cys, cxs):
        a[sy + yy, sx + xx] = (226, 216, 198)
    sc.put(a)

    # ---- window (blue trim, white mullions)
    def window(wx, wy, ww, wh):
        d.rectangle([wx - 2, wy - 2, wx + ww + 2, wy + wh + 2], fill=(56, 84, 106))
        d.rectangle([wx - 2, wy - 2, wx + ww + 2, wy - 1], fill=(96, 138, 172))
        d.rectangle([wx - 1, wy - 1, wx + ww + 1, wy + wh + 1], fill=(244, 238, 222))
        d.rectangle([wx, wy, wx + ww, wy + wh], fill=(66, 94, 118))
        d.polygon([(wx, wy + wh), (wx + 6, wy), (wx + 10, wy), (wx + 3, wy + wh)], fill=(116, 148, 170))
        d.polygon([(wx + 10, wy + wh), (wx + 15, wy + 1), (wx + 16, wy + 1), (wx + 12, wy + wh)], fill=(88, 118, 142))
        d.line([(wx + ww // 2, wy), (wx + ww // 2, wy + wh)], fill=(244, 238, 222), width=2)
        d.line([(wx, wy + wh // 2), (wx + ww, wy + wh // 2)], fill=(244, 238, 222), width=2)
        d.rectangle([wx + ww // 2, wy, wx + ww // 2 + 1, wy + wh], fill=(244, 238, 222))
        d.rectangle([wx, wy + wh // 2, wx + ww, wy + wh // 2 + 1], fill=(244, 238, 222))
        d.rectangle([wx - 2, wy - 2, wx + ww + 2, wy + wh + 2], outline=(48, 74, 96))
        # blue sill with a highlight
        d.rectangle([wx - 3, wy + wh + 3, wx + ww + 3, wy + wh + 5], fill=(90, 132, 166))
        d.line([(wx - 3, wy + wh + 3), (wx + ww + 3, wy + wh + 3)], fill=(156, 192, 216))
        d.line([(wx - 2, wy + wh + 6), (wx + ww + 2, wy + wh + 6)], fill=(120, 108, 100))

    window(60, 90, 18, 13)

    # ---- GOODYEAR sign (blue diamond, yellow wing) left of the door
    gx, gy = 92, 97
    d.polygon([(gx, gy - 8), (gx + 10, gy), (gx, gy + 8), (gx - 10, gy)], fill=(70, 60, 56))
    d.polygon([(gx, gy - 7), (gx + 9, gy), (gx, gy + 7), (gx - 9, gy)], fill=(38, 84, 148))
    d.polygon([(gx, gy - 6), (gx + 7, gy - 1), (gx, gy + 1), (gx - 7, gy - 1)], fill=(56, 108, 172))
    d.line([(gx - 4, gy - 1), (gx + 4, gy - 1)], fill=(246, 208, 78), width=2)
    d.line([(gx - 3, gy + 2), (gx + 3, gy + 2)], fill=(242, 232, 206))
    d.line([(gx - 3, gy + 4), (gx + 3, gy + 4)], fill=(242, 232, 206))

    # ---- entrance: red-framed double glass doors with a glimpse inside
    dx0, dx1, dy0, dy1 = 112, 148, 89, 113
    d.rectangle([dx0 - 3, dy0 - 3, dx1 + 3, dy1], fill=(70, 50, 44))
    d.rectangle([dx0 - 2, dy0 - 2, dx1 + 2, dy1], fill=(160, 74, 52))
    d.rectangle([dx0 - 2, dy0 - 2, dx1 + 2, dy0 - 1], fill=(208, 120, 84))
    d.rectangle([dx0, dy0, dx1, dy1], fill=(34, 28, 34))
    glow = sc.mask(lambda dd: dd.rectangle([dx0 + 1, dy0 + 2, dx1 - 1, dy1 - 2], fill=255))
    sc.fill(glow, (84, 50, 42), alpha=0.85, seed=3)
    # warm lamps inside
    for (lx, ly, r_) in [(121, 101, 4), (141, 104, 4)]:
        d.ellipse([lx - r_ - 1, ly - r_ - 1, lx + r_ + 1, ly + r_ + 1], fill=(122, 66, 44))
        d.ellipse([lx - r_, ly - r_, lx + r_, ly + r_], fill=(216, 150, 72))
        d.ellipse([lx - r_ + 2, ly - r_ + 2, lx + r_ - 2, ly + r_ - 2], fill=(250, 206, 112))
        d.point((lx, ly), fill=(255, 240, 176))
    # jukebox glow at the bottom of the doorway
    d.rounded_rectangle([128, 104, 136, 112], radius=2, fill=(170, 52, 60))
    d.rectangle([129, 106, 130, 111], fill=(250, 214, 110))
    d.rectangle([132, 106, 133, 111], fill=(120, 200, 220))
    d.rectangle([134, 106, 135, 111], fill=(250, 170, 130))
    d.ellipse([127, 101, 137, 106], fill=(120, 64, 88))
    d.ellipse([128, 102, 136, 105], fill=(170, 84, 104))
    # door leaves: small panes over a wooden lower panel
    for (lx0, lx1) in [(dx0 + 1, dx0 + 16), (dx0 + 19, dx1 - 1)]:
        d.rectangle([lx0, dy0 + 1, lx1, dy1], outline=(154, 72, 50))
        for col_i in range(2):
            for row_i in range(3):
                px0 = lx0 + 2 + col_i * 7
                py0 = dy0 + 3 + row_i * 5
                px1 = px0 + 5
                py1 = py0 + 4
                if (col_i, row_i) in ((0, 1), (1, 0), (1, 2)):
                    glass = (96, 112, 120)
                else:
                    glass = (48, 68, 82)
                d.rectangle([px0, py0, px1, py1], fill=glass)
                d.line([(px0, py1 - 1), (px0 + 2, py0)], fill=(128, 156, 174))
                d.line([(px0, py0), (px1, py0)], fill=(30, 34, 46))
        d.rectangle([lx0, dy1 - 5, lx1, dy1], fill=(142, 66, 48))
        d.line([(lx0, dy1 - 5), (lx1, dy1 - 5)], fill=(200, 116, 80))
        d.line([(lx0 + 1, dy1 - 2), (lx1 - 1, dy1 - 2)], fill=(104, 44, 38))
    # handles
    d.rectangle([dx0 + 15, 104, dx0 + 16, 108], fill=(236, 204, 116))
    d.rectangle([dx0 + 18, 104, dx0 + 19, 108], fill=(236, 204, 116))
    # step / worn threshold and a faint track out onto the gravel
    d.rectangle([dx0 - 4, dy1 + 1, dx1 + 4, dy1 + 4], fill=(192, 180, 162))
    d.line([(dx0 - 4, dy1 + 4), (dx1 + 4, dy1 + 4)], fill=(104, 94, 88))
    sc.fill(sc.mask(lambda dd: dd.polygon([(dx0 - 6, dy1 + 5), (dx1 + 6, dy1 + 5), (dx1 + 16, 141), (dx0 - 14, 141)], fill=255)),
            (168, 150, 124), alpha=0.55, seed=5)

    # ---- CRÊPERIE TATI signboard right of the door
    bx0, by0, bx1, by1 = 153, 84, 201, 103
    d.rectangle([bx0 - 1, by0 - 1, bx1 + 1, by1 + 1], fill=(84, 66, 58))
    d.rectangle([bx0, by0, bx1, by1], fill=(244, 236, 218))
    d.rectangle([bx0, by0, bx1, by0 + 1], fill=(204, 194, 176))
    d.line([(bx0 + 3, by0 - 2), (bx0 + 3, by0 + 2)], fill=(120, 104, 94))
    d.line([(bx1 - 3, by0 - 2), (bx1 - 3, by0 + 2)], fill=(120, 104, 94))
    draw_text(sc, "CRÊPERIE", (bx0 + bx1) // 2, by0 + 1, ROCK, 7, (190, 58, 44), anchor="mt", threshold=120)
    draw_text(sc, "TATI", (bx0 + bx1) // 2, by0 + 9, ROCK, 9, (190, 58, 44), anchor="mt", threshold=120)
    d.point((bx0 + 4, by1 - 2), fill=(190, 120, 80))
    d.point((bx1 - 5, by1 - 3), fill=(190, 120, 80))
    d.point((bx1 - 10, by0 + 2), fill=(196, 128, 86))

    # ---- climbing roses & greenery on the white wall
    r = random.Random(57)
    bush = [(49, 105, 7), (51, 96, 7), (54, 88, 6), (57, 81, 5), (47, 111, 7), (62, 78, 4),
            (204, 105, 7), (206, 97, 6), (202, 112, 7), (208, 88, 4),
            (170, 110, 5), (182, 110, 4), (160, 109, 4)]
    for (cx, cy, cr) in bush:
        d.ellipse([cx - cr, cy - cr * 0.75, cx + cr, cy + cr * 0.75], fill=r.choice([(52, 90, 60), (70, 108, 66), (44, 80, 58)]))
    for (gx, gy, spread, n) in [(52, 96, 8, 26), (204, 98, 7, 22), (172, 109, 12, 18)]:
        for _ in range(n):
            px = gx + r.randint(-spread, spread)
            py = gy + r.randint(-spread, spread)
            if px > 198 and py < 101 and px < 203:
                continue
            if 151 < px < 203 and 84 < py < 103:
                continue
            if 58 < px < 80 and 87 < py < 108:
                continue
            d.point((px, py), fill=r.choice([(88, 126, 72), (64, 100, 64), (110, 142, 80), (46, 82, 58)]))
    for (gx, gy, spread, n) in [(51, 93, 7, 16), (204, 96, 6, 14), (172, 108, 11, 14)]:
        for _ in range(n):
            px = gx + r.randint(-spread, spread)
            py = gy + r.randint(-spread, spread)
            if 151 < px < 203 and 84 < py < 103:
                continue
            if 58 < px < 80 and 87 < py < 108:
                continue
            c = r.choice([(214, 70, 86), (240, 130, 140), (246, 180, 174), (190, 50, 72)])
            d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=c)
            d.point((px, py), fill=(252, 222, 196))

    # --------------------------------------------------------------- signpost
    pennant_sign(sc, 317, 134, [("SUDERSAND", 44), ("HELGUMANNEN", 56)], seed=3, direction="left", pole_h=88)

    # ------------------------------------------------------------------- pumps
    ice_pump(sc, 223, 126)

    # -------------------------------------------------------------------- car
    rusty_car(sc)

    # ---------------------------------------------------------- barrels + plants
    # blue barrel with flowers at centre-right foreground
    barrel(sc, 188, 127, 22, 20, base=(62, 112, 158), seed=5)
    # the old broken eka, dumped among the junk at Kutens (bottom-left)
    if not no_boat:
        broken_eka(sc, 74, 146, 58)
    # grey drum in front of the car at the right edge
    barrel(sc, 304, 126, 18, 20, base=(132, 124, 116), seed=8, plant=False, rust=0.45)

    # --------------------------------------------------------------- Oskar
    if with_oskar:
        oskar_shadow(sc, 124, 146, w=26)
        oskar(sc, 124, 146, pose="think", face="right")

    # --------------------------------------------------- foreground weeds/gravel
    fg = sc.mask(lambda dd: dd.rectangle([0, 128, W - 1, SH - 1], fill=255))
    tufts(sc, fg & (xs < 80) & (xs > 26), 34, [GRASS_M, GRASS_D, GRASS_L, GRASS_DD], seed=61, hmin=2, hmax=6)
    tufts(sc, fg & (xs > 150) & (xs < 188), 20, [GRASS_M, GRASS_D, GRASS_DD], seed=62, hmin=2, hmax=5)
    tufts(sc, fg & (xs > 228) & (xs < 304), 20, [GRASS_M, GRASS_D, GRASS_DD], seed=64, hmin=2, hmax=5)
    # scattered pebbles
    r = random.Random(71)
    for _ in range(70):
        px, py = r.randint(2, 317), r.randint(112, 144)
        d.point((px, py), fill=r.choice([(202, 188, 162), (120, 106, 96), (182, 166, 140)]))

    birds(sc, [(120, 26), (136, 22), (262, 40)], (246, 238, 224), size=2)

    draw_ui(sc, [("Titta på", True), ("Kutens bensin", False)], selected="Titta på")
    return sc


if __name__ == "__main__":
    import sys
    sc = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    print(finish(sc, "03_kutens_bensin.png", out))
