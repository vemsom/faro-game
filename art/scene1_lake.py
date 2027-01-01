"""Scene 1 - Träsket: the German is stuck in a tall pine on a tiny islet."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from scumm import (Sc, W, H, SH, BAYER, vgrad, cloud, dash_texture, scatter_points, tufts, birds,
                   draw_text, oskar, oskar_shadow, german, rauk, finish, draw_ui, MONACO,
                   lerp, shade, tint)

GRASS_L = (146, 162, 82)
GRASS_M = (104, 132, 72)
GRASS_D = (72, 102, 66)
GRASS_DD = (50, 80, 60)
WOOD_D = (70, 46, 38)
WOOD_M = (116, 78, 50)
WOOD_H = (168, 118, 70)
LEAF_D = (28, 60, 48)
LEAF_M = (52, 92, 62)
LEAF_L = (108, 136, 72)
LEAF_H = (160, 168, 88)


def pine_pad(sc, cx, cy, w, h, seed, tones=(LEAF_D, LEAF_M, LEAF_L), hi=LEAF_H, dark_spikes=True):
    rng = random.Random(seed)
    n = 8
    bumps = []
    for i in range(n):
        fx = (i + 0.5) / n - 0.5
        ex = cx + fx * w * 0.88 + rng.uniform(-1.5, 1.5)
        ey = cy + math.sin(i * 2.1 + seed) * h * 0.10
        rx = w * 0.19 * rng.uniform(0.85, 1.25)
        ry = h * 0.42 * rng.uniform(0.80, 1.15)
        bumps.append((ex, ey, rx, ry))
    bumps.append((cx, cy + h * 0.08, w * 0.36, h * 0.36))

    def shape(scale=1.0, dx=0.0, dy=0.0):
        def draw(d):
            for ex, ey, rx, ry in bumps:
                px = cx + (ex - cx) * scale + dx
                py = cy + (ey - cy) * scale + dy
                d.ellipse([px - rx * scale, py - ry * scale, px + rx * scale, py + ry * scale], fill=255)
        return sc.mask(draw)

    base = shape(1.0)
    # ragged leafy fringe
    ys, xs = np.nonzero(base)
    a = sc.arr()
    a[base] = tones[0]
    sc.put(a)
    mid = shape(0.86, -1.5, -2.0) & base
    sc.fill(mid, tones[1])
    light = shape(0.64, -3.0, -3.8) & base
    sc.fill(light, tones[2])
    # dappled highlights on the upper-left
    a = sc.arr()
    rng2 = np.random.default_rng(seed + 11)
    hl = light & (rng2.random((H, W)) < 0.20)
    a[hl] = hi
    # dark clumps at the bottom for weight
    bottom = base & ~shape(0.90, 0.0, -3.5)
    dk = bottom & (rng2.random((H, W)) < 0.45)
    a[dk] = shade(tones[0], 0.82)
    sc.put(a)
    # needle spikes around the rim
    r = random.Random(seed + 3)
    rim = list(zip(ys, xs))
    for _ in range(max(6, int(w * 0.35))):
        i = r.randrange(len(rim))
        y, x = rim[i]
        if base[y + 4, x] or base[y - 4, x] or base[y, x + 4] or base[y, x - 4]:
            continue
        ang = r.uniform(0, 2 * math.pi)
        L = r.uniform(2, 4)
        col = tones[0] if r.random() < 0.6 else tones[1]
        if dark_spikes and ang > 1.2:
            col = tones[0]
        sc.d.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L)], fill=col)


def far_pine(sc, x, base_y, h, dark, mid, light, seed=0, spread=1.0):
    rng = random.Random(seed)
    # trunk
    sc.d.line([(x, base_y), (x + rng.choice([-1, 0, 1]), base_y - h * 0.75)], fill=dark, width=1)
    tiers = 3 if h < 16 else 4
    for k in range(tiers):
        t = k / max(1, tiers - 1)
        cy = base_y - h * (0.55 + 0.45 * t)
        rw = h * (0.52 - 0.26 * t) * spread
        rh = max(1.5, h * 0.14)
        sc.d.ellipse([x - rw, cy - rh, x + rw, cy + rh], fill=dark)
        sc.d.ellipse([x - rw * 0.72, cy - rh * 0.8 - 0.5, x + rw * 0.2, cy + rh * 0.2], fill=mid)
        if k == tiers - 1:
            sc.d.ellipse([x - rw * 0.45, cy - rh * 0.7, x - rw * 0.02, cy - rh * 0.05], fill=light)


def far_treeline(sc, x0, x1, base_y, hmin, hmax, seed, dark, mid, light, density=1.0, spread=1.0):
    rng = random.Random(seed)
    x = x0
    while x < x1:
        h = rng.uniform(hmin, hmax)
        far_pine(sc, x, base_y + rng.uniform(-1, 1), h, dark, mid, light, seed=rng.randrange(9999), spread=spread)
        x += rng.uniform(4, 9) / density


def cattails(sc, x, y, h, seed=0, reed_d=(52, 86, 56), reed_m=(88, 122, 66), reed_l=(140, 158, 92),
             head=(112, 70, 44), head_l=(168, 116, 72)):
    rng = random.Random(seed)
    # leaves
    for i in range(rng.randint(2, 4)):
        dx = rng.uniform(-6, 6)
        tipx = x + dx
        tipy = y - h * rng.uniform(0.6, 1.05)
        midx = x + dx * 0.25
        sc.d.line([(x + rng.uniform(-1, 1), y), (midx, y - h * 0.55), (tipx, tipy)],
                  fill=rng.choice([reed_d, reed_m, reed_m, reed_l]), width=1)
    # stalk + brown head
    sx = x + rng.uniform(-1, 1)
    top = y - h
    sc.d.line([(x, y), (sx, top)], fill=reed_m, width=1)
    hy = top + rng.uniform(2, 6)
    sc.d.line([(sx, hy), (sx, hy + 5)], fill=head, width=2)
    sc.d.line([(sx - 1, hy + 1), (sx - 1, hy + 4)], fill=head_l, width=1)


def reed_clump(sc, x, y, h, seed=0, n=5, colors=((54, 90, 58), (86, 120, 66), (128, 148, 84))):
    rng = random.Random(seed)
    for i in range(n):
        dx = rng.uniform(-7, 7)
        hh = h * rng.uniform(0.55, 1.05)
        sc.d.line([(x + dx * 0.3, y), (x + dx * 0.8, y - hh * 0.55), (x + dx + rng.uniform(-2, 2), y - hh)],
                  fill=rng.choice(colors), width=1)


def build(with_oskar=True, with_rope=True):
    sc = Sc()
    # ------------------------------------------------------------------ sky
    vgrad(sc, 0, 50, [(0.0, (54, 110, 188)), (0.55, (104, 164, 218)), (1.0, (182, 222, 234))], step=16, noise=16)
    cloud(sc, 74, 16, 78, 26, (250, 247, 236), (188, 200, 218), seed=4)
    cloud(sc, 252, 10, 58, 18, (248, 246, 234), (190, 202, 220), seed=9, shadow_frac=0.35)
    cloud(sc, 172, 27, 44, 12, (232, 238, 240), (176, 198, 218), seed=12, shadow_frac=0.3)

    # ------------------------------------------------------------------ lake base
    vgrad(sc, 46, SH, [(0.0, (156, 200, 208)), (0.16, (102, 164, 170)), (0.45, (58, 124, 132)),
                       (0.78, (42, 96, 112)), (1.0, (32, 80, 100))], step=16, noise=18)

    # hazy far shore + trees across the lake
    sc.d.rectangle([0, 45, W - 1, 48], fill=(96, 126, 112))
    far_treeline(sc, 112, 258, 47, 5, 11, 21, dark=(72, 110, 102), mid=(92, 130, 114), light=(116, 150, 126), density=0.9)
    # water-line haze
    sc.d.line([(104, 47), (262, 47)], fill=(140, 178, 172))

    # water reflections of the far shore
    m = sc.mask(lambda d: d.polygon([(108, 49), (262, 49), (250, 62), (120, 60)], fill=255))
    dash_texture(sc, m, [(70, 112, 118), (86, 134, 136), (50, 96, 108)], 70, seed=31, lmin=2, lmax=10)

    # ------------------------------------------------------------- left land mass
    shore = [(98, 47), (120, 51), (124, 55), (114, 59), (100, 63), (86, 70), (74, 79), (64, 90),
             (55, 102), (48, 114), (45, 124), (52, 131), (66, 136), (84, 140), (98, 143), (106, 146)]
    land_poly = [(0, 44)] + shore + [(0, 146)]
    land = sc.mask(lambda d: d.polygon(land_poly, fill=255))
    sc.fill(land, GRASS_M)
    a = sc.arr()
    yy = np.arange(H)[:, None]
    # lighter near the far side (sunlit meadow), darker toward the foreground
    t = np.clip((yy - 46) / 90.0, 0, 1)
    noise = (BAYER - 0.5) * 0.34
    lit = land & (t + noise < 0.30)
    dark = land & (t - noise > 0.70)
    a[lit] = GRASS_L
    a[dark] = GRASS_D
    sc.put(a)

    # far trees on the left bank
    far_treeline(sc, 0, 100, 49, 9, 20, 5, dark=(40, 78, 68), mid=(62, 102, 76), light=(92, 126, 84), density=1.15)
    far_treeline(sc, 100, 124, 52, 5, 9, 8, dark=(58, 96, 84), mid=(78, 116, 92), light=(104, 138, 102), density=1.0)

    # right side: nearer pine wood framing the lake
    vgrad(sc, 0, 0, [(0, (0, 0, 0))]) if False else None
    sc.d.rectangle([262, 46, W - 1, 50], fill=(96, 122, 82))
    far_treeline(sc, 256, 330, 48, 10, 22, 33, dark=(36, 74, 64), mid=(54, 94, 72), light=(84, 118, 82), density=1.2, spread=1.1)
    far_treeline(sc, 278, 330, 54, 18, 34, 37, dark=(30, 64, 56), mid=(46, 84, 64), light=(76, 110, 74), density=1.0, spread=1.15)

    # ----------------------------------------------------------- reflections
    # tree + islet reflection: vertical wobbly dark bands in the water
    refl = sc.mask(lambda d: d.polygon([(162, 103), (246, 103), (262, 136), (236, 140), (200, 136), (160, 140), (148, 124)], fill=255))
    a = sc.arr()
    xs = np.arange(W)[None, :]
    ys = np.arange(H)[:, None]
    wob = (np.sin(ys * 0.9) * 1.5 + np.sin(ys * 0.37 + xs * 0.2) * 1.5)
    streak = refl & (((xs + wob).astype(int) % 7) < 3) & ((ys + (np.sin(xs * 0.5) * 2).astype(int)) % 5 != 0)
    body = refl & (((xs + wob).astype(int) % 11) < 7)
    a[body] = (34, 84, 94)
    a[streak] = (26, 70, 80)
    # greenish tree reflection in the middle
    tree_ref = refl & (xs > 188) & (xs < 238) & (ys < 128) & (((xs + wob).astype(int) % 5) < 3)
    a[tree_ref] = (34, 78, 76)
    sc.put(a)

    # islet reflection ripples
    m = sc.mask(lambda d: d.polygon([(150, 104), (252, 104), (262, 134), (146, 132)], fill=255))
    dash_texture(sc, m, [(68, 126, 130), (96, 156, 154), (28, 74, 88), (46, 104, 110)], 90, seed=44, lmin=2, lmax=9)

    # ------------------------------------------------------------- sun sparkle path
    m = sc.mask(lambda d: d.polygon([(84, 56), (150, 56), (200, 144), (70, 144)], fill=255))
    dash_texture(sc, m, [(176, 214, 210), (214, 232, 224), (140, 192, 192), (236, 244, 232)], 150, seed=7, lmin=2, lmax=12,
                 weights=[4, 3, 4, 1])
    m2 = sc.mask(lambda d: d.rectangle([0, 52, W - 1, SH - 1], fill=255))
    dash_texture(sc, m2, [(74, 136, 144), (52, 110, 124), (120, 172, 176)], 130, seed=13, lmin=3, lmax=14)

    # ------------------------------------------------------------------ islet
    isl_cx, isl_y = 200, 102
    # low mound + limestone shelf
    mound = sc.mask(lambda d: d.polygon([(154, 103), (163, 97), (180, 93), (198, 91), (217, 92), (235, 96),
                                         (247, 102), (238, 105), (206, 106), (166, 105)], fill=255))
    sc.fill(mound, (124, 132, 78))
    a = sc.arr()
    # lighter grass top / darker bottom
    top = mound & (ys < 95)
    bot = mound & (ys > 100)
    a[top] = (140, 152, 80)
    a[bot] = (92, 112, 68)
    # limestone shelf visible at the waterline, left and right
    for (rx0, rx1, ry) in ((156, 178, 101), (224, 246, 102)):
        rk = sc.mask(lambda d: d.polygon([(rx0, ry), (rx0 + 5, ry - 3), (rx1 - 3, ry - 2), (rx1, ry + 1), (rx1 - 4, ry + 2), (rx0 + 4, ry + 2)], fill=255))
        a[rk] = (196, 190, 172)
        edge = rk & (ys > ry)
        a[edge] = (146, 140, 130)
    sc.put(a)
    tufts(sc, mound, 18, [(150, 162, 84), (108, 136, 72), (72, 104, 64)], seed=51, hmin=2, hmax=5)
    # reeds at the islet's feet
    for i, (rx, ry, rh) in enumerate([(160, 104, 12), (166, 104, 16), (238, 104, 15), (244, 104, 11), (232, 105, 9)]):
        reed_clump(sc, rx, ry, rh, seed=60 + i, n=4)
    # waterline lap
    sc.d.line([(156, 104), (200, 106), (246, 103)], fill=(208, 232, 228))
    sc.d.line([(164, 107), (200, 108), (240, 106)], fill=(64, 128, 136))

    # ------------------------------------------------------------ the tall pine
    # trunk (slightly S-curved), lit from the left
    trunk_left, trunk_right = [], []
    for i in range(46):
        t = i / 45.0
        y = isl_y - 1 - t * 88
        cx = 204 + math.sin(t * 2.4) * 4 + t * 8
        wdt = 6.0 * (1 - t * 0.72) + (2.2 if t < 0.10 else 0)
        trunk_left.append((cx - wdt * 0.5, y))
        trunk_right.append((cx + wdt * 0.5, y))
    trunk = trunk_left + trunk_right[::-1]
    tm = sc.mask(lambda d: d.polygon(trunk, fill=255))
    sc.fill(tm, WOOD_M)
    a = sc.arr()
    # bark shading: left lit, right dark; plus diagonal bark ticks
    left = tm & (xs < 203 + (100 - ys) * 0.10)
    right = tm & ~left
    a[left] = WOOD_H
    a[right] = WOOD_D
    midb = tm & (xs >= 203 + (100 - ys) * 0.10) & (xs < 208 + (100 - ys) * 0.08)
    a[midb] = WOOD_M
    strip = tm & ((ys.astype(int) % 6) == 0)
    a[strip & left] = WOOD_M
    a[strip & right] = (52, 34, 32)
    sc.put(a)

    # branches
    for (pts, wdt) in [([(208, 66), (184, 68), (168, 70)], 3), ([(210, 58), (236, 57), (256, 55)], 3),
                       ([(207, 48), (190, 46), (176, 46)], 2), ([(212, 38), (230, 37), (243, 38)], 2),
                       ([(211, 26), (200, 24), (190, 25)], 2)]:
        sc.d.line(pts, fill=WOOD_D, width=wdt)
        sc.d.line([(p[0], p[1] - 1) for p in pts], fill=WOOD_M, width=1)
    # thicker limb where the German sits
    sc.d.line([(209, 55), (232, 53), (258, 52)], fill=WOOD_D, width=4, joint="curve")
    sc.d.line([(210, 53), (234, 51), (256, 50)], fill=WOOD_H, width=1)
    sc.d.line([(211, 56), (236, 54), (255, 53)], fill=(48, 32, 30), width=1)

    # foliage pads (back to front)
    pine_pad(sc, 258, 68, 26, 11, seed=31)
    pine_pad(sc, 164, 72, 28, 11, seed=32)
    pine_pad(sc, 190, 64, 30, 12, seed=33)
    pine_pad(sc, 248, 58, 30, 12, seed=34)
    pine_pad(sc, 236, 34, 40, 15, seed=35)
    pine_pad(sc, 182, 46, 44, 16, seed=36)
    pine_pad(sc, 212, 22, 58, 22, seed=37)
    pine_pad(sc, 192, 10, 34, 14, seed=38)
    pine_pad(sc, 228, 12, 26, 11, seed=39)

    # the German, sitting high on the right-hand limb waving
    german(sc, 238, 50, phase=0)
    # a few needles in front of the branch so he looks nestled in the tree
    pine_pad(sc, 262, 60, 22, 10, seed=41)

    # reeds at the left end of the islet
    reed_clump(sc, 168, 104, 20, seed=71, n=6)

    # ------------------------------------------------------- foreground details
    # lily pads
    for (lx, ly, lw) in [(120, 134, 13), (146, 139, 16), (182, 136, 12), (102, 128, 10), (214, 143, 13)]:
        sc.d.ellipse([lx - lw // 2, ly - 3, lx + lw // 2, ly + 3], fill=(60, 112, 84))
        sc.d.ellipse([lx - lw // 2 + 1, ly - 3, lx + lw // 2 - 2, ly + 1], fill=(92, 142, 92))
        sc.d.line([(lx, ly), (lx + lw // 3, ly - 2)], fill=(38, 84, 76))
        sc.d.line([(lx - lw // 4, ly + 1), (lx + lw // 4, ly + 1)], fill=(38, 84, 76))
    # a water lily
    for (fx, fy) in [(148, 134), (121, 130)]:
        sc.d.ellipse([fx - 3, fy - 2, fx + 3, fy], fill=(250, 244, 226))
        sc.d.line([(fx, fy - 2), (fx, fy)], fill=(240, 214, 150))
        sc.d.rectangle([fx - 1, fy - 1, fx + 1, fy - 1], fill=(246, 214, 120))

    # near bank: dirt path + grass + reeds
    path = sc.mask(lambda d: d.polygon([(0, 128), (28, 124), (52, 126), (78, 132), (96, 139), (104, 146), (0, 146)], fill=255))
    sc.fill(path, (178, 154, 112))
    a = sc.arr()
    rng = np.random.default_rng(5)
    a[path & (rng.random((H, W)) < 0.30)] = (154, 130, 96)
    a[path & (rng.random((H, W)) < 0.16)] = (204, 182, 136)
    sc.put(a)
    # grass on the bank
    bank = land & ~path
    tufts(sc, bank & (ys > 52), 90, [GRASS_L, GRASS_D, (118, 140, 76), (164, 166, 92), GRASS_DD], seed=81, hmin=2, hmax=6)
    tufts(sc, bank & (ys > 100), 120, [GRASS_D, GRASS_DD, (118, 140, 76), GRASS_L], seed=82, hmin=3, hmax=8)
    # sandy shore edge highlight
    edge = land & ~sc.mask(lambda d: d.polygon([(p[0] - 2, p[1] - 2) for p in shore] + [(0, 146), (0, 44)], fill=255))
    sc.fill(edge & (ys > 100), (198, 182, 138), alpha=0.65, seed=4)

    # reeds along the bank edge (behind Oskar)
    for i, (rx, ry, rh, n) in enumerate([(110, 122, 26, 6), (104, 132, 30, 7), (92, 138, 26, 6), (118, 112, 20, 5),
                                         (82, 133, 18, 5), (74, 127, 16, 4), (128, 108, 14, 4)]):
        reed_clump(sc, rx, ry, rh, seed=120 + i, n=n)
    for i, (rx, ry, rh) in enumerate([(114, 124, 30), (100, 135, 34), (88, 136, 28), (124, 114, 24), (72, 131, 22)]):
        cattails(sc, rx, ry, rh, seed=140 + i)

    if with_rope:
        # an old coil of rope left on the bank
        sc.d.ellipse([18, 132, 40, 140], fill=(84, 80, 62))
        sc.d.ellipse([18, 131, 39, 138], fill=(96, 90, 66))
        for (rx_, ry_, col_) in [(10, 4.6, (146, 116, 76)), (8, 3.5, (196, 164, 110)), (5.5, 2.3, (166, 134, 86)),
                                 (3.2, 1.2, (212, 182, 126))]:
            sc.d.ellipse([28 - rx_, 133 - ry_, 28 + rx_, 133 + ry_], outline=col_)
        sc.d.arc([18, 128, 38, 138], 185, 345, fill=(238, 210, 158))
        sc.d.line([(31, 133), (40, 136), (45, 139)], fill=(190, 158, 106), width=1)
        sc.d.line([(31, 134), (40, 137), (44, 140)], fill=(136, 108, 74), width=1)

    # Oskar on the bank, hands on hips, looking at the tree
    if with_oskar:
        oskar_shadow(sc, 56, 142, w=26)
        oskar(sc, 56, 142, pose="hips", face="right")

    # foreground reeds/cattails framing the right edge
    for i, (rx, ry, rh, n) in enumerate([(286, 146, 44, 8), (300, 147, 52, 8), (312, 148, 40, 7), (274, 147, 30, 6),
                                         (316, 149, 46, 6)]):
        reed_clump(sc, rx, ry, rh, seed=160 + i, n=n, colors=((42, 76, 56), (66, 100, 62), (104, 132, 76)))
    for i, (rx, ry, rh) in enumerate([(294, 147, 50), (308, 148, 58), (282, 148, 38), (318, 149, 44)]):
        cattails(sc, rx, ry, rh, seed=180 + i, reed_d=(38, 72, 56), reed_m=(70, 104, 64), reed_l=(116, 138, 82))

    # a dragonfly
    dmg = (140, 104)
    sc.d.line([(dmg[0], dmg[1]), (dmg[0] + 7, dmg[1] + 1)], fill=(50, 70, 96), width=1)
    sc.d.line([(dmg[0] + 2, dmg[1] - 2), (dmg[0] + 6, dmg[1] - 1)], fill=(170, 214, 230))
    sc.d.line([(dmg[0] + 1, dmg[1] + 2), (dmg[0] + 5, dmg[1] + 3)], fill=(170, 214, 230))

    # two gulls in the distance
    birds(sc, [(92, 30), (110, 24), (286, 20)], (236, 240, 242), size=2)

    draw_ui(sc, [("Prata med", True), ("tysken", False)], selected="Prata med")
    return sc


if __name__ == "__main__":
    import sys
    sc = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    print(finish(sc, "01_tysken_i_tradet.png", out))
