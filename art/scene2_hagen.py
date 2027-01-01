"""Scene 2 - Hagen: Oskar's Fårö cottage, sheep and lambs, the lake one field away."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from scumm import (Sc, W, H, SH, BAYER, vgrad, cloud, dash_texture, scatter_points, tufts, birds,
                   draw_text, oskar, oskar_shadow, sheep, finish, draw_ui, MONACO,
                   WOOL, WOOL_S, lerp, shade, gotland_flag)

GRASS_L = (158, 170, 86)
GRASS_M = (122, 146, 78)
GRASS_D = (88, 118, 68)
GRASS_DD = (60, 92, 62)


def far_pine(sc, x, base_y, h, dark, mid, light, seed=0, spread=1.0):
    rng = random.Random(seed)
    sc.d.line([(x, base_y), (x + rng.choice([-1, 0, 1]), base_y - h * 0.7)], fill=dark, width=1)
    for k in range(3):
        t = k / 2.0
        cy = base_y - h * (0.55 + 0.45 * t)
        rw = h * (0.5 - 0.24 * t) * spread
        rh = max(1.2, h * 0.14)
        sc.d.ellipse([x - rw, cy - rh, x + rw, cy + rh], fill=dark)
        sc.d.ellipse([x - rw * 0.7, cy - rh * 0.9, x + rw * 0.2, cy + rh * 0.1], fill=mid)
        if k == 2:
            sc.d.ellipse([x - rw * 0.4, cy - rh * 0.7, x, cy - rh * 0.05], fill=light)


def fence(sc, x0, y0, x1, y1, posts=8, h=15, seed=0):
    rng = random.Random(seed)
    light = (176, 146, 104)
    mid = (138, 110, 80)
    dark = (98, 76, 58)
    pts = []
    for i in range(posts):
        t = i / (posts - 1)
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        pts.append((px, py))
    # rails (behind posts): two heights, slight sag between posts
    for frac, th in ((0.30, 2), (0.66, 2)):
        for i in range(posts - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            mx, my = (ax + bx) / 2, (ay + by) / 2 + 1.2
            ya = ay - h * (1 - frac) - rng.uniform(0, 1.5)
            yb = by - h * (1 - frac) - rng.uniform(0, 1.5)
            ym = (ya + yb) / 2 + 1.0
            sc.d.line([(ax, ya), (mx, ym), (bx, yb)], fill=dark, width=th + 1)
            sc.d.line([(ax, ya - 1), (mx, ym - 1), (bx, yb - 1)], fill=mid, width=th)
            sc.d.line([(ax, ya - 1), (mx, ym - 1), (bx, yb - 1)], fill=light, width=1)
    for i, (px, py) in enumerate(pts):
        hh = h + rng.uniform(-1.5, 1.5)
        w = 2
        sc.d.polygon([(px - w, py), (px - w, py - hh), (px, py - hh - 3), (px + w, py - hh), (px + w, py)],
                     fill=dark)
        sc.d.rectangle([px - w + 1, py - hh, px - w + 1, py], fill=mid)
        sc.d.line([(px - w + 1, py - hh + 1), (px - w + 1, py)], fill=light)
        # grass at the foot
        for k in range(3):
            sc.d.line([(px - 2 + k * 2, py + 1), (px - 3 + k * 3, py - 3 - rng.randint(0, 3))],
                      fill=rng.choice([GRASS_M, GRASS_D, GRASS_L]))


def flower_patch(sc, mask, seed, yellow=40, white=22, purple=12, red=0):
    rng = random.Random(seed)
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return
    for _ in range(yellow):
        i = rng.randrange(len(xs))
        x, y = int(xs[i]), int(ys[i])
        sc.d.point((x, y), fill=(246, 208, 72))
        sc.d.point((x + 1, y), fill=(232, 184, 52))
        if rng.random() < 0.35:
            sc.d.point((x, y + 1), fill=(86, 116, 64))
    for _ in range(white):
        i = rng.randrange(len(xs))
        x, y = int(xs[i]), int(ys[i])
        sc.d.point((x, y), fill=(250, 246, 232))
        sc.d.point((x + 1, y), fill=(236, 232, 216))
        sc.d.point((x, y + 1), fill=(238, 202, 84))
    for _ in range(purple):
        i = rng.randrange(len(xs))
        x, y = int(xs[i]), int(ys[i])
        sc.d.point((x, y), fill=(168, 122, 186))
        sc.d.point((x + 1, y - 1), fill=(198, 160, 210))
    for _ in range(red):
        i = rng.randrange(len(xs))
        x, y = int(xs[i]), int(ys[i])
        sc.d.point((x, y), fill=(214, 86, 78))
        sc.d.point((x + 1, y), fill=(238, 130, 112))



def tall_pine(sc, x, base_y, h, seed=0, dark=(36, 70, 60), mid=(56, 92, 70), light=(90, 122, 80),
              trunk=(74, 54, 46), spread=1.0):
    """A tall, wind-bent pine: slender trunk and flat windswept tiers of needles."""
    rng = random.Random(seed)
    top = base_y - h
    lean = rng.uniform(-2.5, 2.5) * spread
    tw = 2 if h > 40 else 1
    sc.d.line([(x, base_y), (x + lean * 0.4, base_y - h * 0.5), (x + lean, top + h * 0.10)], fill=trunk, width=tw)
    sc.d.line([(x - 1, base_y), (x - 1 + lean * 0.4, base_y - h * 0.45)], fill=shade(trunk, 1.25), width=1)
    tiers = 5
    for k in range(tiers):
        t = k / (tiers - 1)
        cy = base_y - h * (0.42 + 0.58 * t)
        cx = x + lean * (0.4 + 0.6 * t) + rng.uniform(-1.5, 1.5)
        rw = h * (0.30 - 0.17 * t) * spread * rng.uniform(0.85, 1.15)
        rh = max(1.6, h * 0.065)
        sc.d.ellipse([cx - rw * 1.25, cy - rh, cx + rw * 1.05, cy + rh], fill=dark)
        sc.d.ellipse([cx - rw * 1.15, cy - rh * 0.85, cx + rw * 0.35, cy + rh * 0.25], fill=mid)
        sc.d.ellipse([cx - rw * 0.95, cy - rh * 0.75, cx - rw * 0.15, cy - rh * 0.05], fill=light)
        if k == 1:
            side = rng.choice([-1, 1])
            sc.d.ellipse([cx + side * rw * 0.9 - rw * 0.55, cy + rh * 0.4 - rh * 0.6,
                          cx + side * rw * 0.9 + rw * 0.55, cy + rh * 0.4 + rh * 0.6], fill=dark)


def build(with_oskar=True, with_oars=True):
    sc = Sc()
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]

    # ------------------------------------------------------------------ sky
    vgrad(sc, 0, 60, [(0.0, (92, 148, 208)), (0.55, (150, 192, 226)), (0.86, (206, 218, 214)),
                      (1.0, (238, 222, 186))], step=16, noise=16)
    cloud(sc, 62, 18, 86, 28, (253, 246, 232), (206, 192, 196), seed=5)
    cloud(sc, 196, 12, 58, 18, (250, 245, 234), (208, 198, 204), seed=8, shadow_frac=0.4)
    cloud(sc, 292, 30, 52, 18, (248, 240, 226), (206, 196, 200), seed=11, shadow_frac=0.4)
    cloud(sc, 140, 36, 40, 10, (240, 226, 204), (214, 200, 194), seed=14, shadow_frac=0.3)

    # ------------------------------------------------- distant fields + tall pine wood
    vgrad(sc, 59, 104, [(0.0, (182, 184, 118)), (0.22, (158, 170, 100)), (0.55, (128, 150, 86)),
                        (1.0, (104, 132, 80))], step=16, noise=16)
    # hazy far tree line out on the fields (right side)
    for (tx0, tx1, ty, sd, hmin, hmax) in [(236, 320, 59, 5, 4, 8), (212, 240, 59, 9, 4, 7)]:
        r = random.Random(sd)
        x = tx0
        while x < tx1:
            h = r.uniform(hmin, hmax)
            far_pine(sc, x, ty, h, (78, 110, 96), (98, 128, 104), (124, 150, 118), seed=r.randrange(999), spread=1.25)
            x += r.uniform(4, 8)
    # field strips for depth (right side, open fields)
    sc.d.line([(190, 65), (250, 66), (320, 65)], fill=(196, 190, 126))
    sc.d.line([(196, 71), (255, 73), (320, 72)], fill=(140, 158, 92))
    sc.d.line([(204, 80), (262, 83), (320, 83)], fill=(122, 144, 84))
    # far sheep specks out in the field
    r = random.Random(23)
    for _ in range(10):
        sx = r.randint(240, 312)
        sy = r.randint(68, 84)
        sc.d.point((sx, sy), fill=(244, 240, 226))
        sc.d.point((sx + 1, sy), fill=(226, 222, 208))

    # tiny Fårö church out on the field (white nave + separate bell tower)
    cx, cy = 252, 65
    sc.d.rectangle([cx, cy - 5, cx + 12, cy], fill=(236, 230, 214))
    sc.d.polygon([(cx - 1, cy - 5), (cx + 6, cy - 9), (cx + 13, cy - 5)], fill=(122, 110, 112))
    sc.d.rectangle([cx + 14, cy - 8, cx + 18, cy], fill=(228, 222, 208))
    sc.d.polygon([(cx + 13, cy - 8), (cx + 16, cy - 13), (cx + 19, cy - 8)], fill=(104, 94, 102))
    sc.d.line([(cx + 16, cy - 15), (cx + 16, cy - 11)], fill=(70, 62, 70))
    sc.d.point((cx + 4, cy - 3), fill=(74, 86, 104))
    sc.d.point((cx + 8, cy - 3), fill=(74, 86, 104))
    sc.d.line([(cx, cy), (cx + 12, cy)], fill=(150, 146, 134))

    # the TALL PINE FOREST behind the house (the long table is set at its edge, seen from the back)
    r = random.Random(41)
    x = 0
    while x < 228:
        h = r.uniform(30, 44)
        tall_pine(sc, x, 64 + r.uniform(-1, 1), h, seed=r.randrange(9999),
                  dark=(72, 100, 94), mid=(88, 116, 100), light=(112, 138, 112), trunk=(70, 84, 84), spread=1.0)
        x += r.uniform(7, 11)
    r = random.Random(43)
    x = 2
    while x < 220:
        h = r.uniform(38, 54)
        if 92 < x < 152:
            h = r.uniform(46, 58)
        tall_pine(sc, x, 67 + r.uniform(-1, 1), h, seed=r.randrange(9999),
                  dark=(36, 70, 60), mid=(56, 92, 70), light=(90, 122, 80), trunk=(74, 54, 46), spread=1.05)
        x += r.uniform(11, 16)
    # undergrowth at the edge of the wood
    for (bx, by, bw, bh) in [(0, 67, 20, 8), (42, 67, 24, 9), (94, 67, 22, 9), (144, 67, 24, 8), (188, 67, 22, 8), (222, 66, 16, 7)]:
        sc.d.ellipse([bx - bw, by - bh, bx + bw, by + bh], fill=(48, 82, 64))
        sc.d.ellipse([bx - bw + 4, by - bh, bx + bw - 8, by + bh - 3], fill=(66, 100, 72))
        sc.d.ellipse([bx - bw + 8, by - bh, bx - bw + 20, by + bh - 5], fill=(96, 128, 80))
    # trunks showing in the shade of the wood
    r = random.Random(47)
    for tx in (12, 38, 66, 98, 126, 152, 178, 202):
        ty0 = 68
        th = r.randint(4, 9)
        sc.d.line([(tx, ty0 + 2), (tx + r.choice([-1, 0, 1]), ty0 - th)], fill=(58, 46, 44), width=2)
        sc.d.line([(tx - 1, ty0 + 1), (tx - 1, ty0 - th + 1)], fill=(86, 66, 52), width=1)

    # --------------------------------------------------------------- field fence
    fence(sc, 186, 102, 326, 95, posts=7, h=15, seed=4)

    # ---------------------------------------------------------------- the house
    # ground line / house sits on a low grassy rise
    # walls
    wall_x0, wall_x1, wall_top, wall_bot = 22, 140, 72, 100
    sc.d.rectangle([wall_x0, wall_top, wall_x1, wall_bot], fill=(226, 218, 200))
    # plank lines + shading
    for px in range(wall_x0 + 3, wall_x1, 5):
        sc.d.line([(px, wall_top + 2), (px, wall_bot - 6)], fill=(204, 194, 176))
        sc.d.line([(px + 1, wall_top + 2), (px + 1, wall_bot - 6)], fill=(236, 230, 214))
    # shadow under the eaves and on the right side
    a = sc.arr()
    wallm = (xs >= wall_x0) & (xs <= wall_x1) & (ys >= wall_top) & (ys <= wall_bot)
    a[wallm & (ys < wall_top + 4)] = (178, 168, 154)
    a[wallm & (xs > wall_x1 - 10)] = (206, 197, 180)
    sc.put(a)

    # roof (red clay tiles)
    roof_pts = [(10, 75), (30, 50), (132, 50), (152, 75)]
    sc.d.polygon([(8, 76), (29, 51), (133, 51), (154, 76)], fill=(70, 48, 44))  # dark rim
    roof_pts = [(11, 74), (31, 51), (131, 51), (151, 74)]
    rm = sc.mask(lambda d: d.polygon(roof_pts, fill=255))
    a = sc.arr()
    base = np.array([176, 86, 60], dtype=np.float32)
    col = np.zeros((H, W, 3), dtype=np.float32)
    col[:] = base
    ry_ = (ys - 51) + 0 * xs
    row = ry_ // 4
    f = ry_ % 4
    tile_dark = (f == 0)
    tile_hi = (f == 1)
    seam = ((xs + (row % 2) * 4) % 8 == 0)
    # sun fades the top of the roof a little
    fade = np.clip(1.10 - ry_ * 0.006, 0.9, 1.12)
    col = col * fade[..., None]
    col[tile_hi] = (206, 116, 78)
    col[tile_dark] = (128, 56, 44)
    col[seam & ~tile_dark] = (146, 68, 50)
    col[seam & tile_hi] = (176, 92, 64)
    a[rm] = np.clip(col[rm], 0, 255)
    # ridge cap + highlight
    a[rm & (ry_ <= 1)] = (214, 124, 82)
    a[rm & (ry_ == 2)] = (128, 56, 44)
    # some weathered/mossy tiles
    rng = np.random.default_rng(12)
    moss = rm & (rng.random((H, W)) < 0.025) & (ys > 62)
    a[moss] = (156, 122, 78)
    sc.put(a)
    # white fascia board under the eaves
    sc.d.line([(10, 75), (152, 75)], fill=(44, 34, 36), width=1)
    sc.d.line([(11, 76), (151, 76)], fill=(238, 232, 216), width=2)
    sc.d.line([(11, 78), (151, 78)], fill=(110, 100, 96), width=1)
    sc.d.line([(11, 79), (151, 79)], fill=(180, 170, 156), width=1)

    # chimney + smoke
    sc.d.rectangle([95, 42, 105, 58], fill=(150, 84, 64))
    sc.d.rectangle([95, 42, 97, 58], fill=(182, 112, 84))
    sc.d.rectangle([99, 42, 100, 58], fill=(122, 68, 56))
    sc.d.rectangle([93, 40, 107, 43], fill=(96, 74, 68))
    sc.d.rectangle([93, 40, 107, 41], fill=(140, 114, 100))
    # roof shadow line where chimney meets roof
    sc.d.line([(95, 57), (105, 57)], fill=(92, 44, 40))
    sm = sc.mask(lambda d: (d.ellipse([100, 30, 110, 40], fill=255), d.ellipse([106, 22, 120, 34], fill=255),
                            d.ellipse([114, 14, 130, 26], fill=255)))
    sc.fill(sm, (238, 234, 226), alpha=0.55, seed=3)

    # stone foundation (gråsten)
    r = random.Random(7)
    sc.d.rectangle([20, 94, 142, 100], fill=(118, 110, 102))
    x = 21
    while x < 141:
        w = r.randint(6, 11)
        h = r.randint(4, 6)
        c = r.choice([(166, 160, 146), (184, 178, 162), (144, 140, 132), (198, 192, 174), (154, 146, 136)])
        sc.d.rounded_rectangle([x, 95 + r.randint(0, 1), min(141, x + w), 95 + h], radius=2, fill=c)
        sc.d.line([(x + 1, 95), (min(140, x + w - 2), 95)], fill=shade(c, 1.15), width=1)
        sc.d.line([(x, 96 + h), (min(141, x + w), 96 + h)], fill=shade(c, 0.72), width=1)
        x += w + 1

    # windows
    def window(wx, wy, ww=20, wh=14, flowers=True):
        sc.d.rectangle([wx - 2, wy - 2, wx + ww + 2, wy + wh + 2], fill=(84, 72, 68))
        sc.d.rectangle([wx - 1, wy - 1, wx + ww + 1, wy + wh + 1], fill=(238, 232, 214))
        sc.d.rectangle([wx, wy, wx + ww, wy + wh], fill=(64, 92, 122))
        # reflections
        sc.d.polygon([(wx + 1, wy + wh - 1), (wx + 7, wy + 1), (wx + 11, wy + 1), (wx + 4, wy + wh - 1)],
                     fill=(118, 154, 182))
        sc.d.polygon([(wx + 12, wy + wh - 1), (wx + 17, wy + 2), (wx + 19, wy + 2), (wx + 15, wy + wh - 1)],
                     fill=(88, 120, 148))
        # mullions
        sc.d.line([(wx + ww // 2, wy), (wx + ww // 2, wy + wh)], fill=(238, 232, 214), width=2)
        sc.d.line([(wx, wy + wh // 2), (wx + ww, wy + wh // 2)], fill=(238, 232, 214), width=2)
        sc.d.rectangle([wx - 1, wy - 1, wx + ww + 1, wy + wh + 1], outline=(120, 108, 98))
        # sill
        sc.d.rectangle([wx - 3, wy + wh + 2, wx + ww + 3, wy + wh + 4], fill=(204, 198, 182))
        sc.d.line([(wx - 3, wy + wh + 5), (wx + ww + 3, wy + wh + 5)], fill=(120, 110, 104))
        # shadow under sill
        sc.d.line([(wx - 1, wy + wh + 6), (wx + ww + 1, wy + wh + 6)], fill=(164, 156, 142))
        if flowers:
            sc.d.rectangle([wx - 1, wy + wh + 2, wx + ww + 1, wy + wh + 5], fill=(66, 96, 58))
            rr = random.Random(wx)
            for _ in range(16):
                fx = wx + rr.randint(0, ww)
                fy = wy + wh + rr.choice([1, 2, 3])
                c = rr.choice([(214, 72, 70), (238, 128, 112), (244, 180, 160), (198, 56, 60)])
                sc.d.point((fx, fy), fill=c)
                sc.d.point((fx + 1, fy), fill=c)
            for _ in range(8):
                fx = wx + rr.randint(0, ww)
                sc.d.point((fx, wy + wh + 1), fill=(86, 124, 72))

    window(34, 82, 20, 12)
    window(112, 82, 18, 12)

    # door
    dx0, dx1, dy0, dy1 = 68, 84, 80, 100
    sc.d.rectangle([dx0 - 3, dy0 - 3, dx1 + 3, dy1], fill=(238, 232, 216))
    sc.d.rectangle([dx0 - 3, dy0 - 3, dx1 + 3, dy1], outline=(108, 98, 92))
    sc.d.rectangle([dx0, dy0, dx1, dy1], fill=(142, 62, 46))
    for lx in range(dx0, dx1 + 1, 5):
        sc.d.line([(lx, dy0), (lx, dy1)], fill=(104, 44, 38))
        sc.d.line([(lx + 1, dy0), (lx + 1, dy1)], fill=(168, 80, 58))
    # glass panes in the upper door
    for gy in (dy0 + 3, dy0 + 10):
        for gx in (dx0 + 3, dx0 + 9):
            sc.d.rectangle([gx, gy, gx + 4, gy + 5], fill=(72, 102, 128))
            sc.d.line([(gx + 1, gy + 4), (gx + 3, gy + 1)], fill=(128, 162, 186))
    # handle
    sc.d.point((dx1 - 3, dy0 + 18), fill=(236, 204, 108))
    sc.d.point((dx1 - 3, dy0 + 19), fill=(170, 130, 60))
    # step + worn path
    sc.d.rectangle([dx0 - 5, dy1 + 1, dx1 + 5, dy1 + 4], fill=(190, 184, 168))
    sc.d.line([(dx0 - 5, dy1 + 4), (dx1 + 5, dy1 + 4)], fill=(112, 104, 98))
    sc.d.rectangle([dx0 - 7, dy1 + 5, dx1 + 7, dy1 + 7], fill=(168, 162, 148))
    sc.d.line([(dx0 - 7, dy1 + 7), (dx1 + 7, dy1 + 7)], fill=(96, 88, 86))
    path = sc.mask(lambda d: d.polygon([(dx0 - 1, 107), (dx1 + 4, 107), (dx1 + 22, 124), (dx1 + 40, 146),
                                        (dx0 - 4, 146), (dx0 - 6, 122)], fill=255))
    sc.fill(path, (174, 154, 116), alpha=0.85, seed=6)
    a = sc.arr()
    rng2 = np.random.default_rng(9)
    a[path & (rng2.random((H, W)) < 0.35)] = (150, 132, 100)
    a[path & (rng2.random((H, W)) < 0.2)] = (198, 180, 142)
    sc.put(a)

    if with_oars:
        # two oars leaning against the wall between the door and the right window
        def _oar(ox, top_y, bot_y, blade_h=15):
            sc.d.line([(ox + 3, top_y + blade_h), (ox + 8, bot_y)], fill=(112, 82, 56), width=3)
            sc.d.line([(ox + 2, top_y + blade_h), (ox + 7, bot_y)], fill=(206, 170, 116), width=2)
            sc.d.line([(ox + 1, top_y + blade_h), (ox + 6, bot_y)], fill=(238, 208, 152), width=1)
            sc.d.polygon([(ox - 1, top_y), (ox + 5, top_y), (ox + 8, top_y + blade_h + 1), (ox + 2, top_y + blade_h + 1)],
                         fill=(150, 112, 78))
            sc.d.polygon([(ox, top_y + 1), (ox + 4, top_y + 1), (ox + 7, top_y + blade_h), (ox + 2, top_y + blade_h)],
                         fill=(204, 168, 114))
            sc.d.line([(ox + 1, top_y + 2), (ox + 4, top_y + blade_h - 1)], fill=(238, 208, 152))
            sc.d.line([(ox + 4, top_y + blade_h + 1), (ox + 6, top_y + blade_h + 2)], fill=(120, 86, 60), width=2)
        _oar(86, 60, 108)
        _oar(95, 57, 108)

    # flagpole with the Gotland flag
    fx, fbot, ftop = 148, 104, 24
    sc.d.line([(fx, fbot), (fx, ftop)], fill=(210, 206, 196), width=2)
    sc.d.line([(fx - 1, fbot), (fx - 1, ftop)], fill=(250, 248, 240), width=1)
    sc.d.line([(fx + 1, fbot), (fx + 1, ftop - 2)], fill=(140, 136, 130), width=1)
    sc.d.ellipse([fx - 2, ftop - 4, fx + 2, ftop], fill=(240, 200, 92))
    sc.d.ellipse([fx - 1, ftop - 4, fx, ftop - 2], fill=(255, 236, 160))
    gotland_flag(sc, fx, ftop)
    # pole base
    sc.d.rectangle([fx - 4, fbot - 1, fx + 4, fbot + 2], fill=(164, 160, 148))
    sc.d.line([(fx - 4, fbot + 2), (fx + 4, fbot + 2)], fill=(92, 86, 84))

    # lilac bush at the left corner of the house
    r = random.Random(19)
    for (bx, by, br, c) in [(-2, 86, 14, (52, 88, 58)), (10, 80, 12, (64, 102, 62)), (4, 96, 11, (44, 78, 56)),
                            (16, 94, 9, (74, 110, 66)), (22, 86, 8, (58, 94, 60))]:
        sc.d.ellipse([bx - br, by - br * 0.8, bx + br, by + br * 0.8], fill=c)
    for _ in range(26):
        fx_ = r.uniform(-4, 24)
        fy_ = r.uniform(70, 94)
        c = r.choice([(186, 146, 202), (212, 178, 222), (156, 116, 178), (232, 206, 236)])
        sc.d.ellipse([fx_ - 1.5, fy_ - 1.5, fx_ + 1.5, fy_ + 1.5], fill=c)
    for _ in range(14):
        fx_ = r.uniform(-2, 24)
        fy_ = r.uniform(72, 96)
        sc.d.point((fx_, fy_), fill=(104, 138, 76))

    # ------------------------------------------------------------ foreground pasture
    yb = 96 + (1.6 * np.sin(xs * 0.055) + 1.0 * np.sin(xs * 0.13 + 1.0))
    gr = (ys >= yb) & (ys <= SH - 1)
    a = sc.arr()
    t = np.clip((ys - 96) / 50.0, 0, 1)
    noise = (BAYER - 0.5) * 0.45
    a[gr] = GRASS_M
    a[gr & (t + noise < 0.26)] = GRASS_L
    a[gr & ((t * 1.15 - noise) > 0.62)] = GRASS_D
    a[gr & ((t - noise) > 0.90)] = GRASS_DD
    sc.put(a)
    # keep the house/garden in front: redraw the grass only around (the house sits above y=100)
    grass_top = gr & (ys >= 100)
    # path and door step area: soften the grass over the path
    # (the path was drawn before, blend some grass edges over it later with tufts)

    # sunlit rim along the top of the pasture
    a = sc.arr()
    rim = gr & ~(ys >= yb + 1)
    a[rim] = (182, 186, 100)
    sc.put(a)

    # grass tufts + flowers
    tufts(sc, grass_top & (ys < 112), 150, [GRASS_L, GRASS_D, (132, 152, 82), (176, 174, 96)], seed=31, hmin=2, hmax=4)
    tufts(sc, grass_top & (ys >= 108) & (ys < 130), 220, [GRASS_L, GRASS_D, (102, 130, 72), GRASS_DD, (150, 162, 86)],
          seed=32, hmin=2, hmax=6)
    tufts(sc, grass_top & (ys >= 126), 300, [GRASS_D, GRASS_DD, (104, 130, 72), GRASS_L, (70, 100, 64)],
          seed=33, hmin=3, hmax=9)
    flower_patch(sc, grass_top & (ys > 100) & (ys < 130), seed=41, yellow=46, white=26, purple=14, red=0)
    flower_patch(sc, grass_top & (ys >= 124), seed=42, yellow=60, white=34, purple=16, red=10)
    flower_patch(sc, sc.mask(lambda d: d.rectangle([0, 100, 320, 112], fill=255)), seed=43, yellow=24, white=18, purple=8)

    # re-create the path lightly over the grass so it reads as a worn track
    path2 = sc.mask(lambda d: d.polygon([(dx0 - 2, 106), (dx1 + 4, 106), (dx1 + 16, 124), (dx1 + 32, 146),
                                         (dx0 + 2, 146), (dx0 - 3, 124), (dx0 - 5, 112)], fill=255))
    sc.fill(path2, (176, 156, 118), alpha=0.72, seed=7)
    a = sc.arr()
    a[path2 & (np.random.default_rng(3).random((H, W)) < 0.25)] = (152, 134, 102)
    sc.put(a)
    tufts(sc, path2, 24, [GRASS_L, GRASS_D, GRASS_M], seed=77, hmin=2, hmax=4)

    # side path round the right corner of the house, in behind it
    side_path = sc.mask(lambda d: d.polygon([(110, 146), (122, 136), (133, 126), (145, 116), (155, 108), (168, 103),
                                             (186, 100), (199, 99), (199, 104), (187, 105), (172, 108), (162, 114),
                                             (151, 123), (139, 134), (128, 144), (124, 146)], fill=255))
    sc.fill(side_path, (176, 156, 118), alpha=0.8, seed=11)
    a = sc.arr()
    a[side_path & (np.random.default_rng(12).random((H, W)) < 0.3)] = (152, 134, 102)
    a[side_path & (np.random.default_rng(13).random((H, W)) < 0.18)] = (198, 180, 142)
    sc.put(a)
    tufts(sc, side_path, 24, [GRASS_L, GRASS_D, GRASS_M], seed=78, hmin=2, hmax=4)

    # --------------------------------------------------------------- the flock
    # distant ewes near the fence
    sheep(sc, 300, 111, s=0.92, face="left", pose="graze", seed=1, wool=(240, 238, 228))
    sheep(sc, 194, 110, s=0.95, face="right", pose="graze", seed=2)

    # midground ewes
    sheep(sc, 286, 119, s=1.02, face="left", pose="look", seed=3, wool=(244, 240, 226))
    sheep(sc, 318, 131, s=1.05, face="left", pose="graze", seed=4, wool=(238, 234, 224))
    sheep(sc, 226, 121, s=1.08, face="left", pose="graze", seed=5, wool=(246, 242, 228))
    sheep(sc, 206, 133, s=0.68, face="right", pose="look", lamb=True, seed=6, wool=(250, 246, 234))

    # foreground hero lamb, bleating at Oskar
    sheep(sc, 254, 142, s=0.88, face="left", pose="bleat", lamb=True, seed=7, wool=(252, 248, 236))

    # Oskar, pointing at the lamb / the lake
    if with_oskar:
        oskar_shadow(sc, 104, 143, w=26)
        oskar(sc, 104, 143, pose="point", face="right")

    # a butterfly by the flowers at the right
    bx, by = 170, 128
    sc.d.point((bx, by), fill=(250, 236, 160))
    sc.d.point((bx - 2, by - 1), fill=(250, 244, 214))
    sc.d.point((bx - 2, by + 1), fill=(250, 244, 214))
    sc.d.point((bx + 2, by - 1), fill=(250, 244, 214))
    sc.d.point((bx + 2, by + 1), fill=(250, 244, 214))

    # gulls
    birds(sc, [(86, 12), (102, 8), (270, 44)], (250, 250, 248), size=2)

    draw_ui(sc, [("Prata med", True), ("lammet", False)], selected="Prata med")
    return sc


if __name__ == "__main__":
    import sys
    sc = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    print(finish(sc, "02_hagen.png", out))
