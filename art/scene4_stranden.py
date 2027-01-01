"""Scene 4 - Stranden: golden hour at a Fårö beach with rauks, lagoon water and an old eka."""
import math
import random

import numpy as np

from scumm import (Sc, W, H, SH, BAYER, vgrad, cloud, dash_texture, tufts, birds,
                   draw_text, oskar, oskar_shadow, sheep, rauk, eka, finish, draw_ui, MONACO,
                   lerp, shade, tint)

SUN = (150, 64)

# shoreline: x of the waterline for each y  (sea is to the LEFT of it)
YS_K = [72, 76, 78, 82, 88, 97, 108, 120, 132, 146]
XS_K = [340, 332, 300, 246, 206, 172, 146, 122, 100, 70]


def shore_x(y):
    return np.interp(y, YS_K, XS_K)


def sandy_dune_grass(sc, x, y, h, seed=0, colors=((176, 162, 92), (140, 142, 80), (108, 122, 72),
                                                  (214, 186, 112), (86, 102, 68))):
    """Tall lyme grass (sandråg) clump with curved blades and pale seed heads."""
    rng = random.Random(seed)
    for i in range(rng.randint(6, 10)):
        dx = rng.uniform(-10, 10)
        hh = h * rng.uniform(0.6, 1.05)
        bend = rng.uniform(-6, 8)
        pts = [(x + dx * 0.25, y), (x + dx * 0.6 + bend * 0.3, y - hh * 0.55),
               (x + dx + bend, y - hh)]
        c = rng.choice(colors)
        sc.d.line(pts, fill=c, width=1)
        if rng.random() < 0.5:
            tx, ty = pts[-1]
            sc.d.line([(tx, ty), (tx + bend * 0.25, ty - 3)], fill=(232, 208, 140), width=1)
            sc.d.point((tx + bend * 0.2, ty - 2), fill=(244, 224, 164))


def sunset_cloud(sc, cx, cy, w, h, top_col, under_col, seed=0, under_frac=0.55):
    """Flat evening cloud: dusky body, glowing underside (lit from below by the low sun)."""
    rng = random.Random(seed)

    def draw(d):
        n = 6
        for i in range(n):
            fx = (i + 0.5) / n - 0.5
            rx = w * (0.14 + 0.16 * rng.random())
            ry = h * (0.30 + 0.30 * rng.random()) * (1.15 if 1 <= i <= 4 else 0.75)
            ex = cx + fx * w * 0.9
            ey = cy + rng.uniform(-h * 0.12, h * 0.12)
            d.ellipse([ex - rx, ey - ry, ex + rx, ey + ry], fill=255)
        d.ellipse([cx - w * 0.46, cy - h * 0.30, cx + w * 0.46, cy + h * 0.30], fill=255)

    m = sc.mask(draw)
    ys, xs = np.nonzero(m)
    if len(ys) == 0:
        return
    yy = np.arange(H)[:, None]
    top, bot = ys.min(), ys.max()
    frac = (yy - top) / max(1, bot - top)
    a = sc.arr()
    a[m] = top_col
    dith = (BAYER - 0.5) * 0.34
    a[m & (frac > (1.0 - under_frac) + dith)] = under_col
    # hottest glow right at the underside rim
    rim = m & (frac > (1.0 - under_frac * 0.45) + dith * 0.7)
    a[rim] = tuple(min(255, int(v + 16)) for v in under_col)
    # darker billow tops
    a[m & (frac < 0.22 + dith)] = shade(top_col, 0.86)
    sc.put(a)



def _sand_shadow(sc, cx, cy, rx, ry, a=0.4, seed=1, color=(92, 72, 100)):
    m = sc.mask(lambda dd: dd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255))
    sc.fill(m, color, alpha=a, seed=seed)


def boat_sleepers(sc):
    """Two weathered keel blocks on the sand where the boat is built."""
    d = sc.d
    for (x0, y0, w) in [(186, 133, 22), (240, 132, 24)]:
        _sand_shadow(sc, x0 + w // 2 + 2, y0 + 3, w // 2 + 5, 3, a=0.35, seed=x0)
        d.rectangle([x0, y0, x0 + w, y0 + 4], fill=(96, 74, 62))
        d.rectangle([x0, y0, x0 + w, y0 + 1], fill=(160, 128, 92))
        d.line([(x0 + 2, y0 + 3), (x0 + w - 2, y0 + 3)], fill=(72, 56, 52))
        for nx in range(x0 + 4, x0 + w - 2, 7):
            d.point((nx, y0 + 2), fill=(120, 96, 76))


def planks_pile(sc):
    """New planks and boards lying on the sand by the dunes."""
    d = sc.d
    _sand_shadow(sc, 240, 113, 24, 4, a=0.4, seed=31)
    boards = [
        ([(222, 108), (254, 101), (257, 106), (225, 113)], (196, 160, 108), (230, 198, 140), (142, 108, 74)),
        ([(226, 102), (256, 96), (259, 101), (229, 107)], (182, 146, 98), (218, 182, 126), (132, 100, 70)),
        ([(224, 113), (250, 108), (253, 112), (227, 117)], (210, 176, 122), (240, 210, 156), (154, 120, 82)),
    ]
    for pts, base, hi, lo in boards:
        d.polygon(pts, fill=base)
        d.line([pts[0], pts[1]], fill=hi)
        d.line([pts[3], pts[2]], fill=lo)
        mx = (pts[0][0] + pts[1][0]) // 2
        my = (pts[0][1] + pts[1][1]) // 2
        d.point((mx - 6, my + 1), fill=(84, 62, 48))
        d.point((mx + 7, my), fill=(84, 62, 48))
    d.line([(254, 101), (257, 106)], fill=(120, 88, 62))


def driftwood(sc):
    """Grey, sun-bleached driftwood on the wet sand."""
    d = sc.d
    _sand_shadow(sc, 130, 133, 22, 4, a=0.38, seed=41)
    d.line([(112, 131), (124, 128), (138, 127), (148, 129)], fill=(112, 100, 100), width=5, joint="curve")
    d.line([(112, 131), (124, 128), (138, 127), (148, 129)], fill=(190, 178, 158), width=4, joint="curve")
    d.line([(114, 130), (124, 127), (138, 126), (146, 127)], fill=(226, 216, 198), width=1, joint="curve")
    d.line([(118, 133), (132, 131), (144, 131)], fill=(150, 138, 122), width=1, joint="curve")
    d.ellipse([127, 126, 132, 130], fill=(120, 106, 98))
    d.ellipse([128, 127, 131, 129], fill=(170, 156, 138))
    d.line([(138, 129), (145, 134), (152, 135)], fill=(176, 164, 146), width=3, joint="curve")
    d.line([(138, 128), (145, 133)], fill=(220, 210, 192), width=1)
    d.line([(120, 137), (134, 135), (142, 137)], fill=(170, 158, 140), width=3, joint="curve")
    d.line([(121, 136), (133, 134)], fill=(222, 212, 194), width=1)
    d.polygon([(111, 128), (114, 127), (115, 135), (112, 134)], fill=(150, 136, 120))


def beach_boat(sc, mode, cx=222, base_y=136):
    """The old eka on the sand: 'broken', 'patched' (planks nailed on) or 'done' (also driftwood rail + bow)."""
    d = sc.d
    L = 94
    top_y = base_y - 17
    _sand_shadow(sc, cx + 10, base_y + 2, 48, 5, a=0.5, seed=4)
    _sand_shadow(sc, cx, base_y + 3, 44, 4, a=0.45, seed=5, color=(62, 54, 86))
    if mode == "done":
        eka(sc, cx, base_y, length=L, livery=(74, 114, 134), livery_d=(46, 80, 104), livery_h=(120, 156, 168), seed=8, oars=False)
        d.line([(cx - 44, base_y - 15), (cx - 16, base_y - 13)], fill=(228, 196, 150))
        d.line([(cx - 40, base_y - 12), (cx - 12, base_y - 10)], fill=(198, 170, 140))
    else:
        eka(sc, cx, base_y + 1, length=L, livery=(116, 104, 96), livery_d=(80, 72, 72), livery_h=(158, 148, 132), seed=6, oars=False)
    # ---- damage: big hole, splintered boards, a snapped gunwale
    hole = [(cx + 2, base_y - 9), (cx + 24, base_y - 10), (cx + 30, base_y - 5), (cx + 26, base_y + 1),
            (cx + 8, base_y + 1), (cx - 1, base_y - 3)]
    d.polygon(hole, fill=(38, 30, 34))
    d.polygon([(cx + 6, base_y - 4), (cx + 22, base_y - 5), (cx + 24, base_y - 1), (cx + 8, base_y - 1)], fill=(58, 46, 44))
    d.polygon([(cx + 2, base_y - 9), (cx + 9, base_y - 8), (cx + 4, base_y - 4)], fill=(196, 158, 116))
    d.polygon([(cx + 24, base_y - 10), (cx + 30, base_y - 5), (cx + 24, base_y - 5)], fill=(160, 126, 96))
    d.polygon([(cx - 1, base_y - 3), (cx + 4, base_y - 5), (cx + 2, base_y + 0)], fill=(150, 118, 92))
    d.polygon([(cx + 16, base_y - 10), (cx + 20, base_y - 10), (cx + 18, base_y - 7)], fill=(142, 112, 90))
    d.polygon([(cx + 8, top_y - 2), (cx + 16, top_y - 2), (cx + 13, top_y + 2), (cx + 10, top_y + 1)], fill=(44, 36, 38))
    d.line([(cx + 16, top_y - 2), (cx + 21, top_y - 6)], fill=(178, 142, 104), width=2)
    d.line([(cx - 28, top_y + 2), (cx - 26, top_y + 8)], fill=(70, 58, 56))
    d.line([(cx - 22, top_y + 4), (cx - 21, top_y + 9)], fill=(70, 58, 56))
    if mode in ("patched", "done"):
        # fresh pale planks nailed over the hole
        d.polygon([(cx + 2, base_y - 10), (cx + 28, base_y - 11), (cx + 29, base_y - 6), (cx + 4, base_y - 5)], fill=(206, 170, 116))
        d.line([(cx + 2, base_y - 10), (cx + 28, base_y - 11)], fill=(238, 208, 152))
        d.line([(cx + 4, base_y - 5), (cx + 29, base_y - 6)], fill=(148, 114, 80))
        d.polygon([(cx + 1, base_y - 4), (cx + 27, base_y - 5), (cx + 26, base_y), (cx + 3, base_y + 1)], fill=(190, 154, 104))
        d.line([(cx + 1, base_y - 4), (cx + 27, base_y - 5)], fill=(224, 192, 136))
        d.line([(cx + 3, base_y + 1), (cx + 26, base_y)], fill=(134, 102, 72))
        d.polygon([(cx + 11, base_y - 13), (cx + 18, base_y - 13), (cx + 17, base_y + 0), (cx + 10, base_y - 1)], fill=(214, 180, 124))
        d.line([(cx + 11, base_y - 13), (cx + 18, base_y - 13)], fill=(242, 214, 158))
        d.line([(cx + 11, base_y - 13), (cx + 10, base_y - 1)], fill=(160, 126, 88))
        for (nx, ny) in [(cx + 6, base_y - 8), (cx + 23, base_y - 9), (cx + 6, base_y - 2), (cx + 22, base_y - 3),
                         (cx + 13, base_y - 11), (cx + 14, base_y - 3)]:
            d.point((nx, ny), fill=(64, 52, 48))
        d.line([(cx + 8, top_y - 1), (cx + 17, top_y - 1)], fill=(204, 168, 114), width=2)
    if mode == "done":
        # pale driftwood gunwale rail, lashings and a driftwood bow post
        rail = [(cx - 40, base_y - 18), (cx - 10, base_y - 17), (cx + 20, base_y - 17), (cx + 46, base_y - 19)]
        d.line(rail, fill=(150, 138, 122), width=4, joint="curve")
        d.line(rail, fill=(202, 190, 170), width=2, joint="curve")
        d.line([(cx - 38, base_y - 19), (cx - 8, base_y - 18), (cx + 20, base_y - 18), (cx + 44, base_y - 20)],
               fill=(236, 226, 208), width=1, joint="curve")
        for lx in (cx - 30, cx - 4, cx + 24):
            d.line([(lx, base_y - 19), (lx + 1, base_y - 15)], fill=(110, 82, 58), width=2)
        d.polygon([(cx - 48, base_y - 25), (cx - 41, base_y - 23), (cx - 38, base_y - 4), (cx - 43, base_y - 2)], fill=(196, 182, 160))
        d.line([(cx - 47, base_y - 24), (cx - 41, base_y - 23)], fill=(236, 226, 208))
        d.line([(cx - 44, base_y - 20), (cx - 41, base_y - 8)], fill=(150, 136, 120))
    rng = random.Random(51)
    for _ in range(10 if mode == "broken" else 6):
        gx_ = cx + rng.randint(-44, 44)
        gy_ = base_y + rng.randint(0, 2)
        d.line([(gx_, gy_), (gx_ + rng.choice([-2, -1, 1, 2]), gy_ - rng.randint(2, 5))],
               fill=rng.choice([(156, 146, 84), (120, 126, 74), (94, 110, 70)]))


def build(with_oskar=True, boat="done", planks=False, drift=False, with_gull=True):
    sc = Sc()
    d = sc.d
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    yf = ys.astype(np.float32)
    xf = xs.astype(np.float32)

    # ------------------------------------------------------------------ sky
    vgrad(sc, 0, 73, [(0.0, (46, 72, 132)), (0.22, (78, 100, 158)), (0.45, (132, 116, 166)),
                      (0.66, (196, 140, 162)), (0.84, (244, 178, 132)), (1.0, (253, 218, 152))],
          step=16, noise=16)

    # sun glow (ordered-dither halo blended into the sky)
    sx, sy = SUN
    dist = np.sqrt((xf - sx) ** 2 + (yf - sy) ** 2)
    a = sc.arr()
    glow = np.exp(-(dist / 24.0) ** 2) * 0.85 + np.exp(-(dist / 56.0) ** 2) * 0.25
    warm = np.array([255, 212, 146], dtype=np.float32)
    sky_m = (yf < 72) & (xf >= 0)
    g = np.clip(glow, 0, 0.92)[..., None]
    blend = a * (1 - g) + warm * g
    blend = blend + (BAYER[..., None] - 0.5) * 16
    blend = np.round(blend / 12) * 12
    a[sky_m] = np.clip(blend[sky_m], 0, 255)
    # far horizon haze band
    band = sky_m & (yf > 62)
    a[band] = np.clip(a[band] * 0.55 + np.array([254, 212, 150]) * 0.45 + (BAYER[band][:, None] - 0.5) * 10, 0, 255)
    sc.put(a)

    # sun disc
    for (r_, c_) in [(10, (254, 210, 140)), (8, (255, 228, 168)), (6, (255, 242, 202)), (4, (255, 250, 226))]:
        d.ellipse([sx - r_, sy - r_, sx + r_, sy + r_], fill=c_)
    # tiny sun spots / soft pixel notches
    d.point((sx - 2, sy - 4), fill=(255, 250, 226))
    d.point((sx + 3, sy + 1), fill=(255, 240, 196))
    d.rectangle([sx - 14, 72, sx + 14, 73], fill=(253, 222, 160))

    # clouds: dusky tops, golden undersides
    sunset_cloud(sc, 74, 24, 96, 14, (120, 108, 148), (246, 184, 138), seed=3)
    sunset_cloud(sc, 246, 18, 92, 15, (110, 102, 146), (244, 178, 134), seed=8)
    sunset_cloud(sc, 20, 44, 56, 8, (182, 134, 150), (252, 200, 142), seed=11)
    sunset_cloud(sc, 300, 36, 56, 10, (150, 120, 150), (250, 190, 140), seed=15)
    sunset_cloud(sc, 208, 42, 62, 8, (178, 132, 150), (253, 202, 146), seed=19)
    sunset_cloud(sc, 104, 50, 46, 6, (214, 156, 146), (254, 214, 156), seed=23)

    # ----------------------------------------------------- sea (base) gradient
    vgrad(sc, 72, SH, [(0.0, (252, 208, 146)), (0.10, (238, 172, 134)), (0.24, (166, 126, 140)),
                       (0.5, (84, 98, 136)), (0.78, (52, 80, 122)), (1.0, (38, 64, 106))],
          step=16, noise=16)

    # sea mask: left of the shoreline curve (and to the horizon on the far left)
    sw = shore_x(yf)
    sea = (yf >= 72) & (xf < sw)
    # far beach + sand: fill everything below the horizon that is not sea
    vgrad(sc, 72, SH, [(0.0, (252, 218, 168)), (0.22, (246, 204, 152)), (0.5, (236, 190, 140)),
                       (0.78, (224, 174, 128)), (1.0, (208, 158, 118))], step=16, noise=14)
    a = sc.arr()
    a[sea] = 0
    sc.put(a)

    # redraw sea gradient inside the sea mask
    sea_grad = np.zeros((H, W, 3), dtype=np.float32)
    stops = [(0.0, (252, 208, 146)), (0.10, (238, 172, 134)), (0.24, (166, 126, 140)),
             (0.5, (84, 98, 136)), (0.78, (52, 80, 122)), (1.0, (38, 64, 106))]
    t = np.clip((yf - 72) / 74.0, 0, 1) + 0 * xf
    ts = [s[0] for s in stops]
    cols = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        cols[..., c] = np.interp(t, ts, [s[1][c] for s in stops])
    cols += (BAYER[..., None] - 0.5) * 16
    cols = np.round(cols / 16) * 16
    a = sc.arr()
    a[sea] = np.clip(cols[sea], 0, 255)
    sc.put(a)

    # ------------------------------------------------------ rauk reflections in the water
    rauks = [(48, 118, 54, 30, 11), (88, 113, 40, 24, 23), (118, 108, 27, 17, 31),
             (140, 104, 17, 11, 37)]
    for (rx, rby, rh, rw, sd) in rauks:
        rr = random.Random(sd * 7 + 1)
        depth = int(rh * 0.60) + 3
        for k in range(depth):
            yy = rby + 1 + k
            if yy >= SH:
                break
            t = k / depth
            if rr.random() < 0.10 + 0.30 * t:
                continue
            half = rw * 0.50 * (1.0 - 0.42 * t) * rr.uniform(0.75, 1.10)
            cx = rx + math.sin(k * 0.7 + sd) * 1.8 + rr.uniform(-1.2, 1.2)
            a0 = int(cx - half)
            a1 = int(cx + half)
            sc.d.line([(a0, yy), (a1, yy)], fill=rr.choice([(52, 62, 96), (64, 74, 104), (86, 86, 116)]))
            # shadow notch on the far side, warm glint on the sun side
            sc.d.line([(a0, yy), (a0 + max(1, int(half * 0.30)), yy)], fill=(40, 52, 86))
            if rr.random() < 0.75:
                sc.d.line([(int(cx + half * 0.30), yy), (a1, yy)], fill=rr.choice([(176, 124, 124), (214, 150, 130)]))
            if rr.random() < 0.35:
                sc.d.line([(a0 - rr.randint(1, 3), yy), (a1 + rr.randint(1, 3), yy)], fill=(46, 58, 92))

    # distant tiny lighthouse left on the horizon (Holmudden)
    d.rectangle([26, 67, 28, 72], fill=(226, 206, 190))
    d.rectangle([26, 67, 26, 72], fill=(250, 232, 208))
    d.rectangle([25, 65, 29, 66], fill=(92, 78, 104))
    d.point((27, 64), fill=(255, 238, 170))
    d.line([(18, 72), (40, 72)], fill=(126, 104, 126))
    d.line([(16, 73), (44, 73)], fill=(70, 80, 112))

    # ---------------------------------------------------------------- sun glitter path
    glit_zone = sea & (np.abs(xf - (sx - 4)) < (7 + (yf - 72) * 0.50)) & (yf < 128)
    dash_texture(sc, glit_zone, [(255, 240, 192), (254, 216, 148), (255, 250, 224), (248, 190, 128)],
                 210, seed=5, lmin=2, lmax=12, weights=[4, 5, 2, 3])
    # general ripples: warm highlights above, cool shadows below
    rip_w = sea & (yf < 100)
    rip_d = sea & (yf >= 96)
    dash_texture(sc, rip_w, [(250, 190, 140), (232, 152, 130), (160, 126, 142)], 150, seed=7, lmin=2, lmax=10)
    dash_texture(sc, rip_d, [(38, 66, 108), (58, 84, 122), (98, 104, 136), (134, 112, 134)], 190, seed=9,
                 lmin=2, lmax=12, weights=[3, 4, 3, 1])
    # wave crests closer in
    for (wx0, wy, wl) in [(24, 126, 16), (60, 132, 12), (38, 138, 20), (74, 122, 10), (12, 118, 12)]:
        d.line([(wx0, wy), (wx0 + wl, wy - 1)], fill=(112, 118, 146))
        d.line([(wx0 + 2, wy - 1), (wx0 + wl - 2, wy - 2)], fill=(166, 138, 146))

    # ------------------------------------------------------------ wet sand + foam
    # wet band: a strip of saturated sand hugging the waterline on the beach side
    wl_mask = np.zeros((H, W), dtype=bool)
    offs = [2, 4, 6, 8, 10, 12, 14, 16, 17]
    wet = np.zeros((H, W), dtype=bool)
    for off in offs:
        wet |= (yf >= 76) & (~sea) & (xf >= sw + off - 1) & (xf < sw + off + 1)
    a = sc.arr()
    a[wet] = (196, 148, 124)
    # golden sky reflection in the wet sand (vertical sheen from the sun)
    sheen = wet & (np.abs(xf - (sx + (yf - 72) * 0.35)) < 16 + (yf - 72) * 0.10)
    a[sheen] = (242, 186, 136)
    # dither the edge between wet and dry
    rngn = np.random.default_rng(21)
    edge_wet = wet & (rngn.random((H, W)) < 0.25)
    a[edge_wet] = tuple(int(v) for v in lerp((196, 148, 124), (236, 190, 140), 0.5))
    sc.put(a)
    # thin streaks on the wet sand (receding wave lines)
    for k, off in enumerate((5, 9, 13)):
        pts = []
        for yy in range(80, 146, 3):
            xx = float(shore_x(yy)) + off + math.sin(yy * 0.33 + k * 1.7) * 2.0
            if 0 <= xx < W:
                pts.append((xx, yy))
        for i in range(len(pts) - 1):
            if (i + k) % 2 == 0:
                d.line([pts[i], pts[i + 1]], fill=(176, 130, 116) if k != 1 else (246, 200, 148))

    # foam lines along the waterline (broken white-gold)
    rng = random.Random(33)
    for yy in range(77, 146):
        if rng.random() < 0.80:
            x0 = int(round(float(shore_x(yy))))
            d.point((x0 - 1, yy), fill=(255, 248, 232))
            if rng.random() < 0.65:
                d.point((x0 - 2, yy), fill=(255, 236, 204))
            if rng.random() < 0.45:
                d.point((x0, yy), fill=(250, 220, 186))
            if rng.random() < 0.14:
                d.point((x0 - 3, yy), fill=(255, 246, 226))
    yy = 77
    while yy < 146:
        xx = float(shore_x(yy))
        seg = rng.randint(3, 9)
        for k in range(seg):
            y2 = yy + k * 0.6
            x2 = float(shore_x(y2))
            if y2 < SH and rng.random() < 0.85:
                d.point((x2 + rng.uniform(-1, 1), y2), fill=rng.choice([(255, 246, 228), (254, 230, 196), (250, 212, 170)]))
                if rng.random() < 0.5:
                    d.point((x2 - 2 + rng.uniform(-1, 1), y2 + 1), fill=(250, 220, 184))
        yy += rng.uniform(4, 10)
    # lacy foam arcs in the shallows
    for (fx, fy, fw) in [(120, 122, 14), (94, 132, 10), (150, 104, 10), (182, 92, 8), (64, 141, 12)]:
        d.arc([fx - fw // 2, fy - 2, fx + fw // 2, fy + 3], 185, 350, fill=(255, 242, 220))
        d.arc([fx - fw // 2 - 3, fy, fx + fw // 2 - 2, fy + 4], 190, 340, fill=(244, 210, 172))

    # -------------------------------------------------------------------- rauks
    lit = (255, 236, 198)
    mid = (198, 162, 154)
    dark = (94, 80, 112)
    cap = (242, 178, 92)
    cap_d = (176, 106, 58)
    for (rx, rby, rh, rw, sd) in rauks:
        # foam where the rock meets the water
        d.arc([rx - rw * 0.7, rby - 3, rx + rw * 0.7, rby + 3], 10, 170, fill=(252, 226, 190))
        d.arc([rx - rw * 0.6, rby - 2, rx + rw * 0.6, rby + 3], 20, 160, fill=(255, 244, 224))
        rauk(sc, rx, rby, rh, rw, seed=sd, lit=lit, mid=mid, dark=dark, cap=cap, cap_d=cap_d,
             light_side=1, grass=None)
        # warm rim light on the sun-facing (right) edge
        d.line([(rx + rw * 0.30, rby - rh + 5), (rx + rw * 0.40, rby - 3)], fill=(255, 240, 200))

    # -------------------------------------------------------------------- dunes
    # low dune ridge on the right, backlit from the left
    dune_poly = [(224, 104), (238, 96), (252, 86), (268, 79), (288, 75), (306, 74), (320, 74), (320, 104)]
    dm = sc.mask(lambda dd: dd.polygon(dune_poly, fill=255))
    a = sc.arr()
    nrng = np.random.default_rng(51)
    a[dm] = (236, 190, 142)
    # lit left-facing slopes, shadowed hollows
    lit_slope = dm & (xf < 262) & (yf < 100)
    a[lit_slope & (nrng.random((H, W)) < 0.55)] = (250, 212, 160)
    sh_slope = dm & (yf > 88) & (xf > 262)
    a[sh_slope & (nrng.random((H, W)) < 0.5)] = (196, 148, 128)
    sh_slope2 = dm & (yf > 95) & (nrng.random((H, W)) < 0.35)
    a[sh_slope2] = (170, 128, 122)
    sc.put(a)
    # dune crest shadow line
    d.line([(238, 96), (252, 86), (268, 79), (288, 75), (306, 74), (320, 74)], fill=(174, 132, 124))
    d.line([(240, 95), (253, 85), (269, 78), (289, 74), (306, 73), (320, 73)], fill=(252, 218, 170))

    # lyme grass on the dunes
    r = random.Random(61)
    gold = ((204, 178, 100), (156, 148, 84), (118, 124, 74), (224, 190, 112), (92, 104, 68))
    for i in range(46):
        gx = r.randint(230, 322)
        gy = int(np.interp(min(gx, 320), [238, 252, 268, 288, 306, 320], [97, 87, 80, 77, 76, 76])) + r.randint(1, 7) + (4 if gx < 244 else 0)
        sandy_dune_grass(sc, gx, gy, r.randint(5, 12), seed=100 + i, colors=gold)
    # beach grass tufts on the sand at the dune foot
    for i in range(18):
        gx = r.randint(244, 318)
        gy = r.randint(98, 112)
        sandy_dune_grass(sc, gx, gy, r.randint(4, 8), seed=200 + i,
                         colors=((176, 160, 92), (132, 136, 80), (104, 116, 74), (204, 178, 108)))

    # a weathered sand fence (sandfång) at the foot of the dune
    fence_posts = [(272, 104, 14), (287, 101, 15), (302, 99, 13), (316, 98, 14)]
    for (px, py, ph) in fence_posts:
        d.line([(px, py), (px + 2, py - ph)], fill=(66, 48, 52), width=2)
        d.line([(px - 1, py), (px + 1, py - ph)], fill=(122, 88, 66), width=1)
    for i in range(len(fence_posts) - 1):
        ax, ay, ah = fence_posts[i]
        bx, by, bh = fence_posts[i + 1]
        d.line([(ax + 1, ay - ah + 4), ((ax + bx) // 2 + 1, (ay + by) // 2 - ah + 6), (bx + 1, by - bh + 4)],
               fill=(84, 60, 54), width=2)
        d.line([(ax + 1, ay - ah + 3), ((ax + bx) // 2 + 1, (ay + by) // 2 - ah + 5), (bx + 1, by - bh + 3)],
               fill=(158, 116, 82), width=1)

    # ------------------------------------------------------------------ birds
    birds(sc, [(92, 32), (108, 26), (124, 34), (196, 30), (212, 24), (58, 22)], (62, 54, 88), size=2)
    # a gull gliding low over the water, catching the sun
    d.line([(176, 56), (181, 53), (186, 55)], fill=(252, 236, 206), width=1)
    d.line([(186, 55), (191, 52), (196, 55)], fill=(252, 236, 206), width=1)
    d.point((186, 56), fill=(150, 120, 140))
    d.line([(180, 54), (183, 53)], fill=(255, 248, 226), width=1)

    # ------------------------------------------------------------- footprints
    for i, (fx, fy) in enumerate([(98, 145), (106, 143), (114, 141), (123, 139), (132, 138), (141, 138)]):
        off = 3 if i % 2 == 0 else -2
        m = sc.mask(lambda dd: dd.ellipse([fx - 3, fy + off - 1, fx + 3, fy + off + 1], fill=255))
        sc.fill(m, (176, 130, 114), alpha=0.75, seed=i)
        sc.d.point((fx - 1, fy + off), fill=(146, 106, 104))
        sc.d.point((fx + 2, fy + off), fill=(146, 106, 104))

    # ------------------------------- the boat place: keel blocks, wood, and the old eka
    boat_sleepers(sc)
    if planks:
        planks_pile(sc)
    if drift:
        driftwood(sc)
    if boat and boat != "none":
        beach_boat(sc, boat, 222, 136)

    # ------------------------------------------- Oskar at the bow, pointing at the rauks
    if with_oskar:
        oskar_shadow(sc, 154, 143, w=30, color=(84, 66, 94), alpha=0.45)
        # long evening shadow to the right
        lsh = sc.mask(lambda dd: dd.polygon([(148, 139), (196, 131), (200, 135), (156, 145)], fill=255))
        sc.fill(lsh, (92, 72, 98), alpha=0.35, seed=8)
        oskar(sc, 152, 143, pose="point", face="left")

    # a gull standing on the sand, watching (in the game it is an animated sprite)
    if with_gull:
        gx, gy = 296, 122
        d.ellipse([gx - 9, gy - 2, gx + 9, gy + 2], fill=(126, 100, 104))  # shadow
        d.ellipse([gx - 6, gy - 9, gx + 5, gy - 1], fill=(244, 238, 226))
        d.ellipse([gx - 4, gy - 8, gx + 5, gy - 3], fill=(182, 184, 192))
        d.line([(gx - 5, gy - 6), (gx - 8, gy - 4)], fill=(230, 224, 212), width=2)  # wing tip
        d.ellipse([gx + 3, gy - 14, gx + 9, gy - 8], fill=(248, 242, 230))
        d.point((gx + 4, gy - 11), fill=(40, 34, 40))
        d.line([(gx + 9, gy - 11), (gx + 12, gy - 10)], fill=(238, 176, 72))
        d.point((gx + 12, gy - 10), fill=(190, 90, 60))
        d.line([(gx - 1, gy - 1), (gx - 1, gy + 1)], fill=(232, 160, 84))
        d.line([(gx + 1, gy - 1), (gx + 1, gy + 1)], fill=(232, 160, 84))

    # a few shells and pebbles on the dry sand
    r = random.Random(71)
    for _ in range(26):
        px, py = r.randint(200, 318), r.randint(104, 144)
        if 166 < px < 272 and 112 < py < 139:
            continue
        c = r.choice([(250, 236, 210), (212, 174, 140), (164, 130, 116), (246, 224, 186)])
        d.point((px, py), fill=c)
        if r.random() < 0.4:
            d.point((px + 1, py), fill=shade(c, 0.85))

    draw_ui(sc, [("Titta på", True), ("ekan", False)], selected="Titta på")
    return sc


if __name__ == "__main__":
    import sys
    sc = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    print(finish(sc, "04_stranden.png", out))
