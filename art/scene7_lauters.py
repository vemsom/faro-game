"""Scene 7 - Lauters fiskeläge (Jauvika): sjöbodar, brygga, gistgard och gubben."""
import random

import numpy as np
from PIL import Image, ImageDraw

import scene3_kutens as s3
from scumm import (Sc, W, H, SH, BAYER, vgrad, cloud, dash_texture, scatter_points, tufts, birds,
                   draw_text, text_mask, stamp_mask, oskar, oskar_shadow, eka, rauk, finish, draw_ui,
                   MONACO, ROCKWELL, DIN, GEORGIA_B, lerp, shade, tint)

SHORE = [(0, 119), (36, 115), (62, 109), (90, 104), (140, 102), (180, 98), (230, 96), (280, 94), (320, 94)]

GRASS_L = (166, 168, 92)
GRASS_M = (124, 142, 78)
GRASS_D = (86, 112, 70)
GRASS_DD = (58, 88, 64)
SAND = (196, 182, 156)


def shore_y(xs):
    px = [p[0] for p in SHORE]
    py = [p[1] for p in SHORE]
    return np.interp(xs, px, py)


def far_headland(sc):
    d = sc.d
    poly = [(0, 56), (0, 38), (10, 33), (26, 31), (44, 35), (58, 41), (76, 47), (92, 51), (106, 56)]
    m = sc.mask(lambda dd: dd.polygon(poly, fill=255))
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    a = sc.arr()
    px_ = [p[0] for p in poly]
    py_ = [p[1] for p in poly]
    top_line = np.interp(np.arange(W), px_, py_)[None, :]
    depth = ys - top_line
    # rocky cliff palette, lighter on the left (lit from the left)
    a[m] = (84, 104, 114)
    noise = (BAYER - 0.5) * 0.9
    a[m & (depth < 2.4 + noise)] = (112, 136, 90)                    # grass on the headland
    a[m & (depth < 1.1 + noise * 0.5)] = (140, 158, 96)
    a[m & (depth > 5) & (depth < 9) & (xs < 66 + noise * 8) & (xs > 6)] = (170, 160, 140)  # limestone band
    a[m & (depth > 8) & (xs < 56 + noise * 6)] = (140, 132, 122)
    a[m & (depth > 4) & ((xs * 3 + ys * 5) % 23 == 0)] = (64, 84, 100)
    a[m & (depth > 3) & ((xs * 7 + ys) % 31 == 0)] = (120, 140, 138)
    sc.put(a)
    # rauks standing along the top of the headland
    rauk(sc, 20, 36, 13, 9, seed=3, light_side=-1)
    rauk(sc, 36, 38, 10, 7, seed=5, light_side=-1)
    rauk(sc, 52, 43, 8, 6, seed=6, light_side=-1)
    rauk(sc, 72, 49, 5, 4, seed=8, light_side=-1)
    d.line([(0, 56), (106, 56)], fill=(70, 92, 100))


def far_boat(sc, hx=178, hy=56):
    d = sc.d
    # a small white fishing cutter far out on the bay
    d.polygon([(hx, hy + 6), (hx + 24, hy + 6), (hx + 20, hy + 10), (hx + 3, hy + 10)], fill=(56, 62, 74))
    d.polygon([(hx + 1, hy + 4), (hx + 23, hy + 4), (hx + 21, hy + 7), (hx + 2, hy + 7)], fill=(240, 236, 224))
    d.line([(hx + 2, hy + 6), (hx + 21, hy + 6)], fill=(160, 68, 58))
    d.rectangle([hx + 8, hy - 1, hx + 15, hy + 4], fill=(232, 226, 212))
    d.rectangle([hx + 9, hy - 3, hx + 14, hy], fill=(194, 80, 64))
    d.rectangle([hx + 10, hy - 1, hx + 12, hy + 1], fill=(70, 96, 118))
    d.line([(hx + 12, hy - 3), (hx + 12, hy - 9)], fill=(70, 66, 70))
    d.line([(hx + 9, hy - 7), (hx + 15, hy - 7)], fill=(120, 116, 114))
    # its reflection
    for (rx, rw, c) in [(hx + 4, 12, (238, 234, 222)), (hx + 2, 16, (92, 78, 70))]:
        d.line([(rx, hy + 12), (rx + rw, hy + 12)], fill=c)
    d.line([(hx + 6, hy + 14), (hx + 16, hy + 14)], fill=(204, 200, 190))
    d.line([(hx + 9, hy + 16), (hx + 13, hy + 16)], fill=(120, 108, 100))


def ducks(sc):
    d = sc.d
    for (dx, dy, f) in [(44, 76, 1), (56, 80, 1), (66, 74, -1)]:
        d.ellipse([dx - 4, dy - 2, dx + 4, dy + 2], fill=(92, 84, 80))
        d.ellipse([dx - 3, dy - 3, dx + 3, dy], fill=(156, 140, 120))
        d.ellipse([dx + 3 * f - 2, dy - 5, dx + 3 * f + 2, dy - 1], fill=(238, 234, 222))
        d.point((dx + 4 * f, dy - 3), fill=(236, 168, 70))
        d.line([(dx - 5, dy + 2), (dx + 5, dy + 2)], fill=(200, 216, 212))
        d.line([(dx - 2, dy + 4), (dx + 4, dy + 4)], fill=(120, 162, 174))


def salteri(sc):
    d = sc.d
    x0, x1, base = 190, 244, 98
    cx = (x0 + x1) // 2
    # wall (falun red timber)
    wall = sc.mask(lambda dd: (dd.rectangle([x0, 84, x1, base], fill=255),
                               dd.polygon([(x0, 84), (cx, 71), (x1, 84)], fill=255)))
    a = sc.arr()
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    a[wall] = (164, 86, 62)
    a[wall & ((xs - x0) % 4 == 0)] = (120, 60, 48)
    a[wall & ((xs - x0) % 4 == 1)] = (186, 104, 74)
    a[wall & (ys > base - 5)] = (112, 102, 96)
    a[wall & (xs < x0 + 2)] = (196, 116, 82)
    a[wall & (xs > x1 - 2)] = (112, 58, 48)
    rng = np.random.default_rng(4)
    a[wall & (rng.random((H, W)) < 0.05)] = (140, 74, 56)
    sc.put(a)
    # white corner boards + window trim
    d.line([(x0 + 1, 84), (x0 + 1, base)], fill=(236, 228, 212), width=2)
    d.line([(x1 - 2, 84), (x1 - 2, base)], fill=(206, 198, 186), width=2)
    # grey slate roof with pale bargeboards
    d.polygon([(x0 - 7, 88), (cx, 66), (x1 + 7, 88), (x1 + 4, 92), (cx, 70), (x0 - 4, 92)], fill=(72, 74, 86))
    d.polygon([(x0 - 7, 88), (cx, 66), (x1 + 7, 88), (x1 + 6, 90), (cx, 68), (x0 - 6, 90)], fill=(112, 114, 128))
    d.line([(x0 - 2, 90), (cx, 69), (x1 + 2, 90)], fill=(224, 214, 196), width=2)
    d.line([(cx - 1, 64), (cx + 1, 69)], fill=(160, 160, 170), width=2)
    # gable hatch
    d.rectangle([cx - 4, 76, cx + 4, 82], fill=(70, 50, 48))
    d.rectangle([cx - 3, 77, cx + 3, 81], fill=(48, 42, 46))
    d.line([(cx - 3, 77), (cx + 3, 81)], fill=(150, 104, 74))
    # two small white-framed windows
    for wx in (x0 + 10, x0 + 38):
        d.rectangle([wx - 1, 86, wx + 10, 94], fill=(238, 230, 214))
        d.rectangle([wx + 1, 88, wx + 8, 92], fill=(64, 90, 112))
        d.line([(wx + 4, 88), (wx + 4, 92)], fill=(238, 230, 214))
        d.line([(wx + 2, 89), (wx + 3, 89)], fill=(150, 184, 202))
    # planked door
    d.rectangle([x0 + 22, 86, x0 + 33, base], fill=(84, 54, 48))
    d.rectangle([x0 + 23, 87, x0 + 32, base - 1], fill=(110, 72, 58))
    for lx in (x0 + 25, x0 + 28, x0 + 31):
        d.line([(lx, 87), (lx, base - 1)], fill=(84, 52, 46))
    d.point((x0 + 31, 93), fill=(232, 196, 110))
    # stone footing
    rr = random.Random(11)
    bx = x0 - 2
    while bx < x1 + 2:
        w = rr.randint(4, 8)
        c = rr.choice([(150, 142, 130), (170, 160, 146), (130, 122, 116), (184, 172, 152)])
        d.rectangle([bx, base - 1, min(x1 + 2, bx + w), base + 1], fill=c)
        bx += w + 1


def bod_2(sc):
    """The smaller grey boathouse right of the salteri."""
    d = sc.d
    x0, x1, base = 248, 284, 96
    cx = (x0 + x1) // 2
    wall = sc.mask(lambda dd: (dd.rectangle([x0, 82, x1, base], fill=255),
                               dd.polygon([(x0, 82), (cx, 72), (x1, 82)], fill=255)))
    a = sc.arr()
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    a[wall] = (132, 118, 102)
    a[wall & ((xs - x0) % 4 == 0)] = (96, 84, 76)
    a[wall & ((xs - x0) % 4 == 1)] = (158, 142, 122)
    a[wall & (ys > base - 4)] = (96, 90, 88)
    a[wall & (xs > x1 - 3)] = (98, 86, 80)
    sc.put(a)
    # dark tarred roof
    d.polygon([(x0 - 5, 86), (cx, 68), (x1 + 5, 86), (x1 + 2, 90), (cx, 72), (x0 - 2, 90)], fill=(58, 58, 70))
    d.polygon([(x0 - 5, 86), (cx, 68), (x1 + 5, 86), (x1 + 4, 88), (cx, 70), (x0 - 4, 88)], fill=(92, 92, 106))
    d.line([(x0 - 1, 88), (cx, 71), (x1 + 1, 88)], fill=(196, 188, 172), width=1)
    # door + tiny window
    d.rectangle([cx - 6, 82, cx + 6, base], fill=(64, 52, 50))
    d.rectangle([cx - 5, 83, cx + 5, base - 1], fill=(96, 70, 56))
    d.line([(cx, 83), (cx, base - 1)], fill=(64, 46, 44))
    d.rectangle([x0 + 4, 84, x0 + 10, 90], fill=(228, 220, 206))
    d.rectangle([x0 + 5, 85, x0 + 9, 89], fill=(70, 96, 114))
    d.line([(x0 + 7, 85), (x0 + 7, 89)], fill=(228, 220, 206))
    d.rectangle([x0 - 1, base, x1 + 1, base + 2], fill=(110, 104, 100))


def gistgard(sc):
    """The net-drying rack (gistgard) on the right, with tarred nets."""
    d = sc.d
    # poles
    poles = [(286, 98, 283, 40), (300, 98, 300, 36), (314, 98, 316, 40), (323, 96, 321, 56)]
    # the nets hang between the poles from a crossbar
    net = sc.mask(lambda dd: dd.polygon([(285, 44), (315, 42), (318, 86), (282, 88)], fill=255))
    sc.fill(net, (160, 140, 108), alpha=0.34, seed=9)
    # mesh pattern on the nets
    for k in range(-2, 24):
        bx = 282 + k * 4
        d.line([(bx, 44), (bx + 14, 88)], fill=(186, 164, 126))
    for k in range(0, 12):
        yy = 46 + k * 4
        d.line([(283 + (k % 2), yy), (317, yy - 1)], fill=(112, 96, 76))
    # ragged bottom edge of the net
    rr = random.Random(31)
    for bx in range(282, 320, 3):
        d.line([(bx, 87 + rr.randint(-1, 1)), (bx, 90 + rr.randint(0, 2))], fill=(142, 122, 92))
    # poles over the net
    for (bx, by, tx, ty) in poles:
        d.line([(bx, by), (tx, ty)], fill=(70, 50, 42), width=3)
        d.line([(bx - 1, by), (tx - 1, ty)], fill=(132, 96, 68), width=1)
    for (bx, by, tx, ty) in poles[:3]:
        d.line([(tx - 4, ty + 3), (tx + 5, ty + 3)], fill=(64, 46, 40), width=2)
    d.line([(282, 46), (318, 43)], fill=(70, 50, 42), width=2)
    # floats / buoys hanging from the crossbar
    for (bx, by, c) in [(292, 46, (214, 84, 62)), (306, 45, (240, 190, 80)), (312, 45, (214, 84, 62))]:
        d.line([(bx, by), (bx, by + 5)], fill=(200, 190, 170))
        d.ellipse([bx - 2, by + 4, bx + 2, by + 10], fill=c)
        d.point((bx - 1, by + 6), fill=(250, 236, 214))


def pier(sc):
    d = sc.d
    # the wooden pier running out to the left over the water
    # posts first (down into the water)
    for px_ in (6, 24, 42, 60):
        d.line([(px_, 100), (px_, 116)], fill=(56, 44, 40), width=3)
        d.line([(px_ - 1, 100), (px_ - 1, 114)], fill=(122, 92, 66), width=1)
        d.line([(px_ - 2, 115), (px_ + 3, 115)], fill=(206, 222, 216))
    # deck planks
    d.rectangle([2, 96, 66, 103], fill=(54, 42, 38))
    d.rectangle([2, 97, 66, 101], fill=(152, 116, 80))
    for px_ in range(4, 66, 4):
        d.line([(px_, 97), (px_, 101)], fill=(104, 76, 56))
        d.line([(px_, 97), (px_, 97)], fill=(204, 162, 106))
    d.line([(3, 97), (65, 97)], fill=(214, 174, 116))
    d.line([(3, 102), (65, 102)], fill=(72, 54, 46))
    # bollards
    for bx in (8, 30, 56):
        d.rectangle([bx, 92, bx + 3, 98], fill=(74, 54, 44))
        d.rectangle([bx, 92, bx + 1, 98], fill=(154, 114, 76))
    # a small white fishing boat moored at the end
    bx, by = 2, 96
    s3.soft_shadow(sc, bx + 22, by + 12, 22, 3, color=(36, 62, 86), alpha=0.5, seed=4)
    d.polygon([(bx, by + 4), (bx + 6, by + 9), (bx + 40, by + 9), (bx + 46, by + 4), (bx + 42, by + 12), (bx + 6, by + 12)],
              fill=(40, 44, 58))
    d.polygon([(bx + 2, by + 3), (bx + 6, by + 7), (bx + 40, by + 7), (bx + 44, by + 3), (bx + 42, by + 9), (bx + 6, by + 9)],
              fill=(240, 236, 224))
    d.line([(bx + 5, by + 8), (bx + 40, by + 8)], fill=(58, 104, 152))
    d.line([(bx + 6, by + 9), (bx + 39, by + 9)], fill=(160, 60, 52))
    d.rectangle([bx + 24, by + 7, bx + 26, by + 8], fill=(70, 92, 112))    # windscreen
    d.rectangle([bx + 14, by + 6, bx + 22, by + 7], fill=(210, 200, 182))  # thwart
    d.line([(bx + 36, by + 6), (bx + 38, by + 10)], fill=(50, 50, 58), width=2)  # outboard
    d.rectangle([bx + 36, by + 3, bx + 40, by + 7], fill=(190, 192, 198))
    d.line([(bx + 40, by + 6), (bx + 44, by + 4)], fill=(60, 60, 68))
    # reflection in the water
    d.line([(bx + 5, by + 13), (bx + 38, by + 13)], fill=(226, 224, 214))
    d.line([(bx + 9, by + 15), (bx + 32, by + 15)], fill=(150, 170, 176))
    d.line([(bx + 14, by + 17), (bx + 26, by + 17)], fill=(110, 140, 154))
    # rope from the bow to the first bollard
    d.line([(bx + 43, by + 3), (34, 92), (30, 92)], fill=(196, 170, 122))


def gubbe(sc, cx=256, base_y=136):
    """Old fisherman sitting on an upturned crate, mending a net. (cx, base_y) = ground."""
    d = sc.d
    s3.soft_shadow(sc, cx + 2, base_y, 20, 3, alpha=0.45, seed=17)
    # the crate he sits on
    d.rectangle([cx - 13, base_y - 13, cx + 13, base_y], fill=(74, 54, 42))
    d.rectangle([cx - 12, base_y - 12, cx + 12, base_y - 1], fill=(134, 102, 70))
    for sy in (base_y - 10, base_y - 6, base_y - 2):
        d.line([(cx - 12, sy), (cx + 12, sy)], fill=(92, 68, 50))
        d.line([(cx - 12, sy + 1), (cx + 12, sy + 1)], fill=(160, 126, 88))
    # rubber boots + dark trousers
    for (bx, w) in [(cx - 12, 10), (cx + 2, 10)]:
        d.polygon([(bx, base_y - 9), (bx + w - 1, base_y - 9), (bx + w, base_y - 3), (bx - 1, base_y - 3)], fill=(48, 66, 62))
        d.rectangle([bx - 1, base_y - 3, bx + w, base_y], fill=(36, 52, 52))
        d.line([(bx, base_y - 3), (bx + w - 1, base_y - 3)], fill=(84, 108, 98))
        d.line([(bx + 1, base_y - 8), (bx + w - 3, base_y - 8)], fill=(70, 94, 86))
    d.polygon([(cx - 13, base_y - 13), (cx + 11, base_y - 13), (cx + 9, base_y - 22), (cx - 9, base_y - 22)], fill=(46, 54, 70))
    # hunched torso in a navy woollen sweater
    d.polygon([(cx - 16, base_y - 18), (cx - 15, base_y - 31), (cx - 7, base_y - 38), (cx + 5, base_y - 38),
               (cx + 13, base_y - 32), (cx + 13, base_y - 22), (cx + 2, base_y - 18)], fill=(52, 70, 96))
    d.polygon([(cx - 16, base_y - 18), (cx - 15, base_y - 31), (cx - 7, base_y - 38), (cx - 3, base_y - 36),
               (cx - 9, base_y - 28), (cx - 10, base_y - 18)], fill=(84, 104, 132))
    for yy in range(base_y - 36, base_y - 19, 3):
        d.line([(cx - 13, yy), (cx + 10, yy - 1)], fill=(40, 56, 80))
    # forearms + hands working the net in his lap
    d.line([(cx - 11, base_y - 33), (cx - 8, base_y - 25), (cx - 1, base_y - 21)], fill=(52, 70, 96), width=5, joint="curve")
    d.line([(cx + 8, base_y - 33), (cx + 9, base_y - 25), (cx + 4, base_y - 21)], fill=(52, 70, 96), width=5, joint="curve")
    d.line([(cx - 10, base_y - 32), (cx - 7, base_y - 26)], fill=(84, 104, 132), width=2)
    # the net in his lap
    net = sc.mask(lambda dd: dd.polygon([(cx - 12, base_y - 23), (cx + 12, base_y - 24), (cx + 15, base_y - 13),
                                         (cx - 6, base_y - 11)], fill=255))
    sc.fill(net, (196, 198, 190), alpha=0.5, seed=3)
    for k in range(-4, 8):
        d.line([(cx - 10 + k * 3, base_y - 23), (cx - 14 + k * 3, base_y - 11)], fill=(176, 180, 172))
    for k in range(0, 5):
        d.line([(cx - 12, base_y - 22 + k * 3), (cx + 14, base_y - 23 + k * 3)], fill=(112, 116, 116))
    # hands
    d.ellipse([cx - 4, base_y - 24, cx + 1, base_y - 19], fill=(238, 192, 152))
    d.ellipse([cx + 2, base_y - 24, cx + 7, base_y - 19], fill=(226, 180, 142))
    # wooden net needle
    d.line([(cx - 1, base_y - 21), (cx + 6, base_y - 27)], fill=(206, 168, 112), width=1)
    d.rectangle([cx + 5, base_y - 29, cx + 7, base_y - 26], fill=(176, 138, 90))
    # head: weathered face, grey beard, knitted cap, pipe
    hx, hy = cx - 5, base_y - 38
    d.rectangle([hx - 2, hy + 4, hx + 2, hy + 8], fill=(196, 146, 112))    # neck
    d.ellipse([hx - 7, hy - 21, hx + 6, hy - 6], fill=(236, 190, 152))     # head (crown at cuff of cap)
    d.ellipse([hx - 7, hy - 14, hx - 4, hy - 8], fill=(210, 160, 126))     # ear
    d.ellipse([hx + 3, hy - 14, hx + 7, hy - 9], fill=(242, 200, 160))     # nose
    d.point((hx + 5, hy - 9), fill=(214, 140, 112))
    # eyes (squinting, looking at the net)
    d.line([(hx - 3, hy - 13), (hx, hy - 13)], fill=(70, 54, 48))
    d.line([(hx + 2, hy - 13), (hx + 4, hy - 13)], fill=(70, 54, 48))
    d.point((hx - 1, hy - 12), fill=(58, 44, 42))
    d.point((hx + 2, hy - 12), fill=(58, 44, 42))
    d.line([(hx - 4, hy - 15), (hx - 1, hy - 16)], fill=(198, 194, 186))   # bushy brow
    d.line([(hx + 2, hy - 16), (hx + 5, hy - 15)], fill=(198, 194, 186))
    # grey beard and moustache
    d.polygon([(hx - 7, hy - 8), (hx - 3, hy - 6), (hx + 3, hy - 6), (hx + 6, hy - 9), (hx + 6, hy),
               (hx + 3, hy + 4), (hx - 1, hy + 2), (hx - 4, hy + 4), (hx - 8, hy - 1)], fill=(226, 222, 212))
    d.polygon([(hx - 4, hy - 2), (hx - 2, hy + 2), (hx + 1, hy + 2), (hx + 4, hy - 3), (hx + 1, hy - 4),
               (hx - 2, hy - 4)], fill=(192, 188, 182))
    d.line([(hx - 4, hy - 8), (hx, hy - 7)], fill=(250, 246, 238))
    d.line([(hx + 1, hy - 7), (hx + 5, hy - 9)], fill=(250, 246, 238))
    # knitted cap: navy with a red band + bobble
    d.ellipse([hx - 8, hy - 23, hx + 7, hy - 12], fill=(48, 62, 92))
    d.ellipse([hx - 6, hy - 23, hx + 3, hy - 17], fill=(74, 92, 126))
    d.rectangle([hx - 8, hy - 15, hx + 7, hy - 11], fill=(172, 58, 48))
    for kx in range(hx - 7, hx + 7, 2):
        d.line([(kx, hy - 15), (kx, hy - 12)], fill=(124, 40, 38))
    d.ellipse([hx - 2, hy - 27, hx + 2, hy - 23], fill=(232, 222, 198))
    d.point((hx - 1, hy - 26), fill=(250, 244, 228))
    # pipe + smoke
    d.line([(hx + 3, hy - 4), (hx + 8, hy - 2), (hx + 9, hy - 4)], fill=(84, 54, 40))
    d.rectangle([hx + 8, hy - 8, hx + 11, hy - 3], fill=(112, 74, 50))
    d.line([(hx + 9, hy - 8), (hx + 10, hy - 8)], fill=(170, 122, 82))
    for (px_, py_, c) in [(hx + 11, hy - 11, (230, 230, 226)), (hx + 13, hy - 15, (216, 220, 220)),
                          (hx + 11, hy - 19, (204, 212, 214)), (hx + 14, hy - 23, (196, 206, 210))]:
        d.point((px_, py_), fill=c)
        d.point((px_ + 1, py_), fill=c)


def crate_stack(sc, x, y, seed=0):
    """Weathered fish crates stacked on the ground; (x, y) = bottom-left."""
    d = sc.d
    r = random.Random(seed)
    boxes = [(0, 0, 20, 11, (146, 114, 78), (100, 76, 56)), (2, -11, 17, 10, (162, 128, 88), (110, 82, 60)),
             (22, 1, 16, 9, (132, 104, 74), (88, 68, 52))]
    for (dx, dy, w, h, base, dark) in boxes:
        x0, y0, x1, y1 = x + dx, y + dy - h, x + dx + w, y + dy
        d.rectangle([x0, y0, x1, y1], fill=dark)
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=base)
        for sy in range(y0 + 2, y1 - 1, 3):
            d.line([(x0 + 1, sy), (x1 - 1, sy)], fill=dark)
            d.line([(x0 + 2, sy - 1), (x1 - 2, sy - 1)], fill=shade(base, 1.16))
        d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=shade(base, 1.3))
        d.line([(x0 + 1, y0 + 1), (x0 + 1, y1 - 1)], fill=shade(base, 1.12))
        d.line([(x1 - 1, y0 + 1), (x1 - 1, y1 - 1)], fill=shade(base, 0.72))


def buoys(sc, x, y):
    """A string of colourful floats stacked by the crates."""
    d = sc.d
    for (dx, dy, r, c) in [(0, 0, 5, (214, 84, 62)), (9, 2, 4, (240, 196, 84)), (5, -6, 4, (236, 232, 220)),
                           (14, -3, 4, (214, 84, 62)), (-4, -5, 3, (84, 150, 176))]:
        cx, cy = x + dx, y + dy - r
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=shade(c, 0.55))
        d.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], fill=c)
        d.ellipse([cx - r + 2, cy - r + 2, cx - 1, cy - 1], fill=shade(c, 1.25))
        d.point((cx + r - 2, cy + r - 3), fill=shade(c, 0.7))


def rope_coil(sc, x, y):
    d = sc.d
    for (rx, ry, c) in [(9, 3.5, (196, 170, 122)), (7, 2.6, (166, 138, 96)), (5, 1.8, (212, 188, 138)),
                        (3, 1.1, (150, 122, 84))]:
        d.ellipse([x - rx, y - ry, x + rx, y + ry], outline=c)
    d.ellipse([x - 2, y - 1, x + 2, y + 1], fill=(64, 48, 40))
    d.line([(x + 7, y - 1), (x + 12, y - 4), (x + 15, y - 2)], fill=(196, 170, 122))


def sjobod(sc, bod="locked"):
    """The foreground boathouse (sjöbod): locked | open (book on shelf) | empty."""
    d = sc.d
    x0, x1, base = 82, 154, 128
    cx = (x0 + x1) // 2
    s3.soft_shadow(sc, cx + 4, base, 44, 5, alpha=0.45, seed=21)
    # ---- gable wall: weathered grey-brown vertical boards
    wall = sc.mask(lambda dd: (dd.rectangle([x0, 88, x1, base], fill=255),
                               dd.polygon([(x0, 88), (cx, 64), (x1, 88)], fill=255)))
    a = sc.arr()
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    a[wall] = (106, 96, 88)
    dx = (xs - x0)
    a[wall & (dx % 5 == 0)] = (72, 64, 60)
    a[wall & (dx % 5 == 1)] = (128, 116, 104)
    rng = np.random.default_rng(12)
    a[wall & (rng.random((H, W)) < 0.05)] = (88, 80, 76)
    a[wall & (rng.random((H, W)) < 0.045)] = (122, 112, 100)
    a[wall & (ys > base - 9)] = (84, 78, 76)
    a[wall & (ys > base - 3)] = (70, 66, 68)
    a[wall & (xs < x0 + 3)] = (140, 128, 112)
    a[wall & (xs > x1 - 4)] = (72, 64, 62)
    sc.put(a)
    # ---- roof: slate/tarred planks with a ridge, overhanging both gables
    roof_d, roof_m, roof_h = (54, 56, 68), (88, 90, 104), (132, 134, 148)
    d.polygon([(x0 - 9, 95), (cx, 55), (cx, 61), (x0 - 4, 98)], fill=roof_m)
    d.polygon([(cx, 55), (x1 + 9, 95), (x1 + 4, 98), (cx, 61)], fill=roof_m)
    d.polygon([(x0 - 9, 95), (cx, 55), (cx, 57), (x0 - 8, 97)], fill=roof_h)
    d.polygon([(cx, 55), (x1 + 9, 95), (x1 + 8, 97), (cx, 57)], fill=roof_h)
    d.line([(x0 - 4, 98), (cx, 61), (x1 + 4, 98)], fill=roof_d, width=2)
    # shingle courses
    for k in range(1, 8):
        t = k / 8.0
        d.line([(x0 - 9 + (cx - x0 + 9) * t, 95 - 40 * t), (x0 - 4 + (cx - x0 + 4) * t, 98 - 37 * t)], fill=(70, 72, 86))
        d.line([(cx + (x1 + 9 - cx) * t, 55 + 40 * t), (cx + (x1 + 4 - cx) * t, 61 + 37 * t)], fill=(70, 72, 86))
    # ridge cap + little finial board
    d.rectangle([cx - 2, 52, cx + 2, 60], fill=(150, 150, 162))
    d.line([(cx - 2, 52), (cx + 2, 52)], fill=(206, 206, 214))
    # pale bargeboards along the gable edges (on the wall)
    d.line([(x0, 88), (cx, 65), (x1, 88)], fill=(220, 210, 192), width=2)
    d.line([(x0 + 1, 90), (cx, 67), (x1 - 1, 90)], fill=(150, 140, 128))
    # gable hatch
    d.rectangle([cx - 7, 71, cx + 7, 81], fill=(112, 100, 90))
    d.rectangle([cx - 6, 72, cx + 6, 80], fill=(42, 40, 46))
    d.line([(cx - 6, 72), (cx + 6, 80)], fill=(152, 110, 78))
    d.line([(cx + 6, 72), (cx - 6, 80)], fill=(152, 110, 78))
    # ---- sign board above the door: SJÖBOD
    d.rectangle([cx - 20, 83, cx + 18, 96], fill=(56, 46, 42))
    d.rectangle([cx - 19, 84, cx + 17, 95], fill=(150, 66, 52))
    d.line([(cx - 19, 84), (cx + 17, 84)], fill=(206, 116, 84))
    d.line([(cx - 19, 95), (cx + 17, 95)], fill=(94, 42, 38))
    draw_text(sc, "SJÖBOD", cx - 1, 84, DIN, 10, (244, 232, 204), anchor="mt", threshold=118, shadow=(88, 38, 34))
    # ---- door frame + opening
    d.rectangle([102, 98, 134, 128], fill=(60, 52, 48))
    d.rectangle([104, 100, 132, 128], fill=(152, 138, 122))
    d.line([(104, 100), (132, 100)], fill=(196, 182, 160))
    d.line([(104, 100), (104, 128)], fill=(186, 172, 150))
    d.rectangle([107, 101, 129, 128], fill=(36, 32, 38))
    if bod == "locked":
        # closed tarred double door
        d.rectangle([107, 101, 129, 128], fill=(56, 38, 36))
        d.rectangle([108, 102, 128, 128], fill=(118, 72, 54))
        for px_ in range(108, 129, 4):
            d.line([(px_, 102), (px_, 128)], fill=(78, 46, 40))
            d.line([(px_ + 1, 102), (px_ + 1, 128)], fill=(152, 98, 72))
        d.line([(118, 102), (118, 128)], fill=(54, 34, 34), width=2)
        # battens
        for by_ in (106, 118):
            d.line([(108, by_), (128, by_)], fill=(74, 44, 38), width=2)
            d.line([(108, by_ + 2), (128, by_ + 2)], fill=(146, 92, 68))
        d.line([(110, 108), (126, 118)], fill=(74, 44, 38), width=2)
        d.line([(110, 120), (126, 106)], fill=(74, 44, 38), width=2)
        # iron hinges
        for hy in (105, 120):
            d.rectangle([107, hy, 113, hy + 2], fill=(64, 62, 70))
            d.rectangle([108, hy, 112, hy], fill=(128, 128, 138))
        # hasp + the big brass padlock
        d.rectangle([112, 110, 124, 113], fill=(70, 68, 76))
        d.rectangle([113, 110, 123, 111], fill=(142, 142, 152))
        d.arc([114, 104, 122, 114], 180, 360, fill=(206, 208, 214), width=2)
        d.line([(120, 109), (122, 109)], fill=(206, 208, 214), width=2)
        d.rounded_rectangle([112, 109, 124, 120], radius=2, fill=(96, 66, 34))
        d.rounded_rectangle([113, 110, 123, 119], radius=2, fill=(226, 178, 72))
        d.line([(114, 111), (122, 111)], fill=(252, 224, 132))
        d.line([(114, 118), (122, 118)], fill=(158, 116, 46))
        d.point((115, 112), fill=(255, 244, 190))
        d.ellipse([116.5, 113, 119.5, 116], fill=(54, 40, 32))
        d.line([(118, 115), (118, 118)], fill=(54, 40, 32))
    else:
        # open: dark interior with shelf and gear
        interior = sc.mask(lambda dd: dd.rectangle([107, 101, 129, 128], fill=255))
        a = sc.arr()
        yy = np.arange(H)[:, None]
        a[interior & (yy < 108)] = (24, 22, 28)
        a[interior & (yy >= 108) & (yy < 120)] = (42, 38, 44)
        a[interior & (yy >= 120)] = (76, 62, 52)
        a[interior & (yy == 127)] = (40, 34, 36)
        sc.put(a)
        # coils and a hanging lantern hook inside
        d.arc([109, 102, 114, 108], 0, 180, fill=(150, 130, 100))
        d.line([(119, 101), (119, 105)], fill=(90, 84, 90))
        # the shelf
        d.rectangle([107, 115, 129, 116], fill=(150, 118, 82))
        d.line([(107, 115), (129, 115)], fill=(200, 168, 118))
        d.line([(108, 117), (108, 119)], fill=(108, 82, 62))
        d.line([(128, 117), (128, 119)], fill=(108, 82, 62))
        # an oar leaning in the corner
        d.line([(127, 102), (124, 128)], fill=(178, 140, 92), width=2)
        d.line([(126, 102), (123, 128)], fill=(218, 182, 128), width=1)
        if bod == "open":
            # the German-Swedish dictionary on the shelf
            bx0, by0, bx1, by1 = 113, 104, 125, 115
            d.rectangle([bx0 - 1, by0 - 1, bx1 + 1, by1], fill=(54, 34, 32))
            d.rectangle([bx0, by0, bx1, by1 - 1], fill=(152, 54, 44))
            d.rectangle([bx0, by0, bx0 + 2, by1 - 1], fill=(104, 36, 34))     # spine
            d.rectangle([bx1, by0 + 1, bx1, by1 - 1], fill=(240, 232, 208))   # page block
            d.point((bx1, by0 + 1), fill=(150, 54, 44))
            for gy in (by0 + 2, by0 + 4, by1 - 2):
                d.line([(bx0 + 3, gy), (bx1 - 2, gy)], fill=(232, 194, 112))
            d.line([(bx0 + 1, by0 + 1), (bx0 + 1, by1 - 2)], fill=(196, 86, 66))
            d.rectangle([bx0 + 5, by0 + 6, bx0 + 9, by0 + 8], fill=(236, 204, 126))
            d.line([(bx0 + 5, by0 + 6), (bx0 + 9, by0 + 6)], fill=(252, 232, 168))
            d.line([(bx0 + 1, by0), (bx1 - 2, by0)], fill=(214, 118, 84))
        # the open door leaf swung out to the left
        d.polygon([(106, 101), (95, 104), (95, 127), (106, 128)], fill=(64, 44, 40))
        d.polygon([(105, 102), (96, 105), (96, 126), (105, 127)], fill=(132, 80, 58))
        for k in range(1, 3):
            d.line([(105 - k * 3, 103 + k), (105 - k * 3, 127 - k // 2)], fill=(84, 50, 42))
        d.line([(96, 110), (105, 109)], fill=(80, 48, 40), width=2)
        d.line([(96, 119), (105, 120)], fill=(80, 48, 40), width=2)
        d.line([(104, 102), (95, 105)], fill=(176, 116, 82))
    # ---- lifebuoy on the right part of the wall
    lx, ly = 142, 108
    d.ellipse([lx - 6, ly - 6, lx + 6, ly + 6], fill=(70, 60, 58))
    d.ellipse([lx - 5, ly - 5, lx + 5, ly + 5], fill=(242, 234, 216))
    for a0 in (15, 105, 195, 285):
        d.arc([lx - 5, ly - 5, lx + 5, ly + 5], a0, a0 + 50, fill=(192, 62, 50), width=2)
    d.ellipse([lx - 2, ly - 2, lx + 2, ly + 2], fill=(72, 62, 60))
    d.point((lx - 4, ly - 4), fill=(255, 250, 238))
    # small nail / hook above it
    d.line([(lx, ly - 7), (lx, ly - 5)], fill=(64, 56, 56))
    # ---- fish crates stacked left of the door
    crate_stack(sc, 83, 128, seed=3)


def build(with_oskar=True, bod="locked"):
    assert bod in ("locked", "open", "empty")
    sc = Sc()
    d = sc.d
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    sy = shore_y(np.arange(W))[None, :]

    # ------------------------------------------------------------------- sky
    vgrad(sc, 0, 60, [(0.0, (86, 140, 200)), (0.42, (134, 180, 220)), (0.78, (200, 224, 222)),
                      (1.0, (246, 232, 198))], step=16, noise=16)
    cloud(sc, 72, 16, 84, 22, (252, 248, 238), (198, 206, 220), seed=4)
    cloud(sc, 236, 12, 64, 15, (250, 246, 236), (204, 210, 220), seed=7, shadow_frac=0.4)
    cloud(sc, 170, 34, 56, 12, (250, 244, 230), (210, 214, 220), seed=9, shadow_frac=0.45)
    cloud(sc, 40, 40, 46, 10, (248, 240, 226), (212, 214, 220), seed=12, shadow_frac=0.45)

    # ------------------------------------------------------------------ sea
    sea = (ys < sy)
    vgrad(sc, 56, 140, [(0.0, (206, 216, 208)), (0.10, (170, 202, 206)), (0.30, (106, 162, 182)),
                        (0.62, (64, 124, 150)), (1.0, (40, 94, 126))], step=16, noise=14)
    wmask = sea & (ys >= 57) & (ys < 108)
    dash_texture(sc, wmask, [(226, 238, 232), (150, 188, 196), (86, 140, 160), (186, 212, 212)], 240, seed=21,
                 lmin=2, lmax=12, weights=[2, 3, 3, 2])
    # brighter ripples in the open water left/center
    glint = wmask & (xs > 60) & (xs < 200) & (ys < 86)
    dash_texture(sc, glint, [(248, 248, 238), (216, 234, 232)], 60, seed=24, lmin=3, lmax=10)

    far_headland(sc)
    far_boat(sc, 178, 58)
    ducks(sc)

    # ----------------------------------------------------------------- land
    land = ys >= sy
    a = sc.arr()
    depth = ys - sy
    noise = (BAYER - 0.5)
    a[land] = GRASS_M
    a[land & (depth > 12 * noise + 18)] = GRASS_D
    a[land & (depth > 12 * noise + 34)] = GRASS_DD
    a[land & (depth < 10 + 6 * noise)] = (172, 162, 132)                  # gravelly shore strip
    a[land & (depth < 4 + 4 * noise)] = (194, 182, 156)
    a[land & (depth < 1.6 + 2 * noise)] = (150, 142, 122)
    rng = np.random.default_rng(23)
    gravel = land & (depth < 10 + 5 * noise)
    a[gravel & (rng.random((H, W)) < 0.08)] = (214, 202, 178)
    a[gravel & (rng.random((H, W)) < 0.07)] = (132, 126, 116)
    a[land & (rng.random((H, W)) < 0.05)] = GRASS_L
    a[land & (rng.random((H, W)) < 0.04)] = (98, 120, 72)
    sc.put(a)

    # sanfter Übergang: Dünen-Gras auf dem Land
    tufts(sc, land & (depth > 8) & (ys < 120), 80, [GRASS_L, GRASS_D, (178, 168, 96), GRASS_M], seed=31,
          hmin=2, hmax=4)
    tufts(sc, land & (depth > 12) & (ys >= 118) & (ys < 134), 110, [GRASS_L, GRASS_D, (146, 150, 84), GRASS_M],
          seed=32, hmin=2, hmax=5)
    tufts(sc, land & (ys >= 132), 90, [GRASS_D, GRASS_M, (166, 166, 88), GRASS_DD], seed=33, hmin=2, hmax=6)
    fr = random.Random(43)
    for _ in range(40):
        px_, py_ = fr.randint(2, 318), fr.randint(112, 144)
        if py_ < shore_y(px_) + 3:
            continue
        if fr.random() < 0.5:
            d.point((px_, py_), fill=(250, 206, 90))
            d.point((px_ + 1, py_), fill=(230, 172, 62))
        else:
            d.point((px_, py_), fill=(250, 244, 228))
            d.point((px_, py_ + 1), fill=(236, 200, 88))

    # ------------------------------------------------- right: the village
    salteri(sc)
    bod_2(sc)
    gistgard(sc)
    # barrels and a rack near the salteri
    s3.barrel(sc, 186, 90, 10, 11, base=(96, 104, 112), plant=False)
    d.line([(150, 100), (150, 92)], fill=(84, 66, 56), width=2)
    d.line([(170, 100), (170, 92)], fill=(84, 66, 56), width=2)
    d.line([(148, 93), (172, 93)], fill=(84, 66, 56), width=2)
    for k in range(6):
        d.line([(152 + k * 3, 94), (153 + k * 3, 99)], fill=(190, 168, 132))
    d.line([(150, 94), (170, 99)], fill=(150, 126, 94))

    # ----------------------------------------------- pier (left) + boat
    pier(sc)

    # rauks and rocks on the near shore to the left of the boathouse
    d.ellipse([54, 108, 82, 116], fill=(116, 110, 108))
    d.ellipse([56, 107, 80, 113], fill=(162, 152, 138))
    d.ellipse([60, 107, 74, 110], fill=(194, 182, 162))
    rauk(sc, 68, 112, 15, 10, seed=4, light_side=-1, grass=[(112, 136, 82), (86, 112, 70)])
    rauk(sc, 57, 113, 9, 7, seed=9, light_side=-1)
    d.ellipse([84, 124, 98, 130], fill=(128, 120, 114))
    d.ellipse([86, 123, 96, 127], fill=(176, 164, 146))

    # ------------------------------------------------- the foreground boathouse
    sjobod(sc, bod=bod)

    # ---------------------------------------------------------- props right
    crate_stack(sc, 272, 136, seed=7)
    buoys(sc, 296, 140)
    rope_coil(sc, 178, 137)
    # a leaning gaff hook against the boathouse right side
    d.line([(158, 130), (163, 112)], fill=(122, 90, 62), width=2)
    d.line([(163, 112), (163, 107)], fill=(110, 98, 90), width=2)
    d.line([(163, 107), (160, 105)], fill=(110, 98, 90), width=2)
    # fish crates by the crates near the gubbe
    crate_stack(sc, 216, 140, seed=11)

    # ------------------------------------------------------------- the old fisherman
    if bod != "x":
        gubbe(sc, 256, 136)

    # ---------------------------------------------- dirt track at the bottom
    path = sc.mask(lambda dd: dd.polygon([(126, 146), (150, 138), (196, 137), (250, 139), (262, 146)], fill=255))
    sc.fill(path, (176, 158, 126))
    a = sc.arr()
    prng = np.random.default_rng(5)
    a[path & (prng.random((H, W)) < 0.28)] = (148, 128, 104)
    a[path & (prng.random((H, W)) < 0.16)] = (204, 186, 152)
    sc.put(a)
    for (px_, py_) in [(150, 140), (168, 143), (206, 141), (228, 143), (188, 139)]:
        d.point((px_, py_), fill=(120, 108, 96))

    # foreground grass + flowers drawn last (in front of the track edges)
    fg = sc.mask(lambda dd: dd.rectangle([0, 138, 320, SH - 1], fill=255)) & land & ~path
    tufts(sc, fg, 60, [GRASS_D, GRASS_M, (150, 152, 84), GRASS_DD], seed=71, hmin=2, hmax=6)
    for (fx_, fy_) in [(18, 141), (40, 138), (118, 140), (268, 142), (306, 139), (98, 144)]:
        c = [(250, 206, 90), (250, 244, 228), (214, 146, 186)][fx_ % 3]
        d.point((fx_, fy_), fill=c)
        d.point((fx_ + 1, fy_ - 1), fill=shade(c, 0.86))
        d.line([(fx_, fy_ + 1), (fx_, fy_ + 3)], fill=(88, 112, 70))

    birds(sc, [(148, 26), (164, 20), (186, 30), (300, 22)], (240, 236, 226), size=2)

    if with_oskar:
        oskar_shadow(sc, 176, 142, w=26, color=(46, 42, 44), alpha=0.38)
        oskar(sc, 176, 142, pose="stand", face="right")

    draw_ui(sc, [("Titta på", True), ("sjöboden", False)], selected="Titta på")
    return sc


if __name__ == "__main__":
    import sys
    bod = sys.argv[2] if len(sys.argv) > 2 else "locked"
    sc = build(bod=bod)
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    print(finish(sc, f"07_lauters_{bod}.png", out))
