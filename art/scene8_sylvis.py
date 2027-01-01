"""Scene 8 - Sylvis Döttrar: bageriet och caféet med systrarna, ugnen och lekplatsen."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

import scene2_hagen as s2
import scene3_kutens as s3
from scumm import (Sc, W, H, SH, BAYER, vgrad, cloud, dash_texture, scatter_points, tufts, birds,
                   draw_text, text_mask, stamp_mask, oskar, oskar_shadow, finish, draw_ui,
                   MONACO, ROCKWELL, DIN, GEORGIA_B, IMPACT, lerp, shade, tint)

GRASS_L = (172, 172, 94)
GRASS_M = (130, 148, 80)
GRASS_D = (88, 116, 70)
GRASS_DD = (58, 90, 64)

DOUGH = (224, 174, 104)
DOUGH_H = (248, 212, 148)
DOUGH_D = (168, 116, 66)
BUN = (206, 140, 78)
BUN_D = (150, 92, 54)


def leafy_tree(sc, x, base_y, h, seed=0, r=13, fruit=None):
    """A round deciduous garden tree; (x, base_y) = foot of the trunk."""
    d = sc.d
    rr = random.Random(seed)
    trunk_top = base_y - h * 0.55
    # shadow on the ground
    s3.soft_shadow(sc, x + 3, base_y, r * 0.9, 3, alpha=0.4, seed=seed)
    # trunk with a slight lean + a branch or two
    d.line([(x, base_y), (x + rr.choice([-2, -1, 1, 2]), (base_y + trunk_top) // 2), (x, trunk_top)],
           fill=(92, 68, 52), width=4, joint="curve")
    d.line([(x - 1, base_y), (x - 1, trunk_top)], fill=(138, 104, 72), width=1)
    d.line([(x, trunk_top + 6), (x - r * 0.6, trunk_top - 2)], fill=(92, 68, 52), width=2)
    d.line([(x, trunk_top + 4), (x + r * 0.55, trunk_top - 4)], fill=(92, 68, 52), width=2)
    # canopy blobs: dark under, mid, lit upper-left
    cy = base_y - h + r * 0.9
    dark = (42, 82, 58)
    mid = (64, 106, 64)
    lit = (96, 138, 76)
    hi = (138, 168, 88)
    blobs = []
    for i in range(9):
        ang = rr.uniform(0, 6.28)
        rad = rr.uniform(0, r * 0.55)
        blobs.append((x + math.cos(ang) * rad * 1.15, cy + math.sin(ang) * rad * 0.8, r * rr.uniform(0.55, 0.8)))
    for (bx, by, br) in blobs:
        d.ellipse([bx - br, by - br * 0.85, bx + br, by + br * 0.85], fill=dark)
    for (bx, by, br) in blobs:
        d.ellipse([bx - br + 2, by - br * 0.85 + 1, bx + br - 1, by + br * 0.7], fill=mid)
    for (bx, by, br) in blobs:
        d.ellipse([bx - br + 3, by - br * 0.85 + 1, bx + br - 5, by - 1], fill=lit)
    for (bx, by, br) in blobs[:5]:
        if br > 8:
            d.ellipse([bx - br + 5, by - br * 0.8 + 1, bx - 1, by - 3], fill=hi)
    # leaf clumps
    for _ in range(40):
        px = int(x + rr.uniform(-r, r))
        py = int(cy + rr.uniform(-r * 0.75, r * 0.65))
        if (px - x) ** 2 / (r * 1.02) ** 2 + (py - cy) ** 2 / (r * 0.78) ** 2 > 1.0:
            continue
        d.point((px, py), fill=rr.choice([dark, mid, lit, hi, mid]))
    if fruit:
        r_f = random.Random(seed + 5)
        for _ in range(16):
            ang = r_f.uniform(0, 6.28)
            rad = r_f.uniform(0.15, 0.8) * r
            px = int(x + math.cos(ang) * rad * 1.15)
            py = int(cy + math.sin(ang) * rad * 0.78)
            d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=fruit)
            d.point((px, py - 1), fill=shade(fruit, 1.35))


def swing_set(sc):
    """Wooden swing frame with two swings; a little girl on the left one."""
    d = sc.d
    wood_d = (92, 66, 48)
    wood_m = (148, 112, 76)
    wood_h = (196, 158, 106)
    # ground shadow
    s3.soft_shadow(sc, 284, 112, 32, 4, alpha=0.4, seed=41)
    # A-frame legs
    for (tx, ty, bx, by) in [(260, 64, 249, 112), (260, 64, 271, 112), (308, 64, 297, 112), (308, 64, 319, 112)]:
        d.line([(bx, by), (tx, ty)], fill=wood_d, width=3)
        d.line([(bx - 1, by), (tx - 1, ty)], fill=wood_m, width=1)
    # top bar
    d.line([(252, 64), (316, 64)], fill=wood_d, width=4)
    d.line([(252, 63), (316, 63)], fill=wood_h, width=1)
    d.line([(252, 66), (316, 66)], fill=wood_m, width=1)
    for ex in (252, 316):
        d.rectangle([ex - 1, 62, ex + 1, 66], fill=wood_m)
    # two swings
    for (sx, kid) in ((273, True), (293, False)):
        d.line([(sx - 5, 65), (sx - 5, 95)], fill=(190, 190, 196))
        d.line([(sx + 5, 65), (sx + 5, 95)], fill=(170, 170, 178))
        d.rectangle([sx - 7, 95, sx + 7, 98], fill=wood_d)
        d.rectangle([sx - 6, 95, sx + 6, 96], fill=wood_h)
        d.line([(sx - 7, 98), (sx + 7, 98)], fill=(70, 50, 42))
        if kid:
            d.line([(sx + 1, 94), (sx + 8, 97), (sx + 10, 101)], fill=(240, 196, 156), width=2, joint="curve")
            d.ellipse([sx + 9, 99, sx + 12, 102], fill=(190, 150, 120))
            d.line([(sx - 2, 94), (sx + 4, 98), (sx + 6, 102)], fill=(226, 182, 144), width=2, joint="curve")
            d.ellipse([sx + 5, 100, sx + 8, 103], fill=(176, 138, 112))
            d.polygon([(sx - 4, 85), (sx + 4, 85), (sx + 6, 96), (sx - 5, 96)], fill=(196, 62, 56))
            d.polygon([(sx - 4, 85), (sx + 1, 85), (sx + 2, 96), (sx - 5, 96)], fill=(224, 92, 78))
            d.line([(sx - 5, 95), (sx + 5, 95)], fill=(240, 232, 218))
            d.line([(sx - 4, 87), (sx - 5, 90)], fill=(240, 196, 156), width=2)
            d.line([(sx + 4, 87), (sx + 5, 90)], fill=(226, 182, 144), width=2)
            d.ellipse([sx - 5, 77, sx + 5, 87], fill=(244, 200, 160))
            d.ellipse([sx - 6, 76, sx + 5, 82], fill=(232, 194, 108))
            d.ellipse([sx - 9, 80, sx - 5, 86], fill=(232, 194, 108))
            d.ellipse([sx + 5, 80, sx + 9, 86], fill=(232, 194, 108))
            d.point((sx - 7, 82), fill=(196, 62, 56))
            d.point((sx + 7, 82), fill=(196, 62, 56))
            d.point((sx, 82), fill=(46, 38, 44))
            d.point((sx + 3, 82), fill=(46, 38, 44))
            d.line([(sx + 1, 85), (sx + 3, 85)], fill=(168, 84, 76))
            d.point((sx - 2, 84), fill=(240, 158, 136))


def sandbox(sc, x0=262, x1=312, y0=124, y1=139):
    d = sc.d
    # sand
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=(226, 206, 168))
    r = random.Random(13)
    for _ in range(70):
        px = r.randint(x0 + 2, x1 - 2)
        py = r.randint(y0 + 2, y1 - 2)
        d.point((px, py), fill=r.choice([(244, 228, 192), (204, 184, 150), (236, 216, 178)]))
    # sandcastle with a flag
    d.polygon([(272, 134), (275, 125), (278, 127), (281, 124), (284, 127), (287, 125), (290, 134)], fill=(208, 186, 148))
    d.polygon([(274, 134), (276, 126), (279, 128), (281, 135)], fill=(238, 220, 184))
    d.rectangle([280, 130, 285, 134], fill=(196, 172, 136))
    d.rectangle([282, 129, 284, 132], fill=(120, 90, 66))
    d.line([(284, 124), (284, 116)], fill=(120, 90, 66))
    d.polygon([(285, 116), (291, 118), (285, 121)], fill=(206, 74, 62))
    # bucket + spade
    d.polygon([(294, 130), (302, 130), (301, 137), (295, 137)], fill=(184, 66, 56))
    d.polygon([(294, 130), (298, 130), (298, 137), (295, 137)], fill=(220, 96, 78))
    d.line([(293, 130), (302, 130)], fill=(244, 236, 220))
    d.arc([295, 125, 301, 133], 180, 360, fill=(120, 110, 106))
    d.line([(306, 127), (304, 138)], fill=(214, 170, 84), width=2)
    d.line([(306, 127), (308, 129)], fill=(236, 196, 110), width=2)
    # wooden border planks
    for (bx0, by0, bx1, by1) in [(x0, y1 - 4, x1, y1), (x0, y0, x1, y0 + 3),
                                 (x0, y0, x0 + 4, y1), (x1 - 4, y0, x1, y1)]:
        d.rectangle([bx0, by0, bx1, by1], fill=(96, 70, 52))
        d.rectangle([bx0, by0, bx1, by0 + max(0, (by1 - by0) - 2)], fill=(162, 124, 82))
        d.line([(bx0, by0), (bx1, by0)], fill=(212, 172, 112))
    for kx in range(x0 + 10, x1 - 6, 14):
        d.line([(kx, y1 - 4), (kx, y1)], fill=(90, 64, 48))
        d.line([(kx + 1, y0), (kx + 1, y0 + 3)], fill=(110, 80, 58))


def _face(sc, cx, cy, hair, style="bun", glasses=False, hair_col=(150, 110, 70), skin=(244, 200, 160),
          smile=(168, 84, 76), blush=(242, 160, 140)):
    """A small friendly face in the serving hatch; (cx, cy) = centre of the head, radius ~5."""
    d = sc.d
    if style == "bun":
        d.ellipse([cx - 6, cy - 7, cx + 6, cy + 4], fill=hair)
        d.ellipse([cx - 2, cy - 10, cx + 2, cy - 6], fill=hair)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 6], fill=skin)
        d.ellipse([cx - 5, cy - 6, cx + 2, cy - 3], fill=hair)
        d.ellipse([cx - 6, cy - 3, cx - 3, cy + 3], fill=hair)
        d.line([(cx - 2, cy - 5), (cx + 2, cy - 5)], fill=shade(hair, 1.3))
    elif style == "short":
        d.ellipse([cx - 6, cy - 7, cx + 6, cy + 3], fill=hair)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 6], fill=skin)
        d.ellipse([cx - 6, cy - 6, cx + 3, cy - 3], fill=hair)
        d.ellipse([cx - 6, cy - 3, cx - 4, cy + 2], fill=hair)
        d.ellipse([cx + 3, cy - 4, cx + 6, cy + 1], fill=hair)
        d.line([(cx - 1, cy - 6), (cx + 3, cy - 6)], fill=shade(hair, 1.22))
    else:  # kerchief / headscarf
        d.ellipse([cx - 6, cy - 7, cx + 6, cy + 4], fill=hair)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 6], fill=skin)
    # eyes: two dots with tiny highlights, brows
    d.rectangle([cx - 3, cy - 1, cx - 2, cy], fill=(44, 36, 42))
    d.rectangle([cx + 1, cy - 1, cx + 2, cy], fill=(44, 36, 42))
    d.line([(cx - 4, cy - 3), (cx - 2, cy - 3)], fill=shade(hair, 0.8))
    d.line([(cx + 1, cy - 3), (cx + 3, cy - 3)], fill=shade(hair, 0.8))
    if glasses:
        d.rectangle([cx - 4, cy - 2, cx - 1, cy + 1], outline=(70, 66, 72))
        d.rectangle([cx + 1, cy - 2, cx + 4, cy + 1], outline=(70, 66, 72))
        d.point((cx, cy - 1), fill=(70, 66, 72))
        d.point((cx - 3, cy - 1), fill=(196, 214, 224))
        d.point((cx + 2, cy - 1), fill=(196, 214, 224))
    # nose + smiling mouth + rosy cheeks
    d.point((cx, cy + 1), fill=shade(skin, 0.84))
    d.line([(cx - 2, cy + 3), (cx + 2, cy + 3)], fill=smile)
    d.point((cx - 3, cy + 2), fill=smile)
    d.point((cx + 3, cy + 2), fill=smile)
    d.point((cx - 4, cy + 1), fill=blush)
    d.point((cx + 4, cy + 1), fill=blush)


def sistrarna(sc):
    """The two sisters (Lisa and Barbro) behind the serving hatch."""
    d = sc.d
    # ---- shelves behind them inside the bakery (warm lamplight)
    d.rectangle([50, 93, 102, 108], fill=(74, 52, 44))
    # warm back wall with shelves of bread
    d.rectangle([51, 94, 101, 108], fill=(232, 190, 128))
    a = sc.arr()
    yy = np.arange(H)[:, None]
    inside = sc.mask(lambda dd: dd.rectangle([51, 94, 101, 108], fill=255))
    a[inside & (yy < 97)] = (140, 102, 74)
    a[inside & (yy >= 97) & (yy < 100)] = (206, 158, 102)
    a[inside & (yy >= 100) & (yy < 103)] = (164, 120, 82)
    a[inside & (yy >= 103)] = (212, 166, 108)
    sc.put(a)
    # shelf edges
    for sy in (97, 101, 105):
        d.line([(51, sy), (101, sy)], fill=(112, 76, 56))
        d.line([(51, sy + 1), (101, sy + 1)], fill=(238, 204, 148))
    # loaves and buns on the shelves (behind the sisters)
    rr = random.Random(5)
    for (lx, ly, lw, c) in [(52, 95, 7, DOUGH), (60, 95, 6, BUN), (66, 95, 8, DOUGH_H), (76, 95, 6, DOUGH),
                            (84, 95, 8, BUN), (93, 95, 7, DOUGH_H), (74, 99, 7, DOUGH), (92, 99, 8, DOUGH_H),
                            (52, 103, 6, BUN), (75, 103, 8, DOUGH_H), (96, 103, 5, DOUGH)]:
        d.ellipse([lx, ly - 1, lx + lw, ly + 3], fill=shade(c, 0.6))
        d.ellipse([lx, ly - 2, lx + lw - 1, ly + 1], fill=c)
        d.line([(lx + 1, ly - 2), (lx + lw - 3, ly - 2)], fill=DOUGH_H)
        if c != DOUGH:
            d.point((lx + lw // 2, ly), fill=BUN_D)
    # ---- Sister 1 (Lisa, left): white blouse, red apron, blond bun, waving
    s1x = 60
    d.polygon([(s1x - 8, 108), (s1x - 7, 100), (s1x - 3, 98), (s1x + 4, 98), (s1x + 8, 101), (s1x + 8, 108)],
              fill=(244, 238, 224))
    d.polygon([(s1x - 8, 108), (s1x - 7, 101), (s1x - 4, 100), (s1x - 4, 108)], fill=(212, 206, 194))
    d.polygon([(s1x - 3, 102), (s1x + 4, 102), (s1x + 5, 108), (s1x - 4, 108)], fill=(184, 66, 56))  # apron
    d.line([(s1x - 3, 100), (s1x - 2, 102)], fill=(184, 66, 56))
    d.line([(s1x + 3, 100), (s1x + 3, 102)], fill=(184, 66, 56))
    _face(sc, s1x, 96, (210, 176, 114), style="bun", skin=(246, 204, 164))
    # her raised hand waving with a bun in it? just waving
    d.line([(s1x + 7, 102), (s1x + 11, 99), (s1x + 12, 95)], fill=(244, 238, 224), width=3, joint="curve")
    d.ellipse([s1x + 10, 92, s1x + 14, 97], fill=(246, 204, 164))
    d.point((s1x + 11, 93), fill=(252, 220, 184))
    # ---- Sister 2 (Barbro, right): pale blue dress + white apron, glasses, grey-blond hair
    s2x = 79
    d.polygon([(s2x - 7, 108), (s2x - 6, 100), (s2x - 2, 98), (s2x + 4, 98), (s2x + 7, 101), (s2x + 7, 108)],
              fill=(150, 178, 198))
    d.polygon([(s2x - 7, 108), (s2x - 6, 101), (s2x - 3, 100), (s2x - 3, 108)], fill=(108, 136, 162))
    d.polygon([(s2x - 4, 100), (s2x + 4, 100), (s2x + 4, 108), (s2x - 4, 108)], fill=(246, 240, 228))  # apron
    d.line([(s2x - 2, 100), (s2x - 2, 104)], fill=(222, 216, 204))
    d.line([(s2x + 2, 100), (s2x + 2, 104)], fill=(222, 216, 204))
    _face(sc, s2x, 96, (196, 186, 162), style="short", glasses=True, skin=(240, 196, 156))
    # arm reaching forward with a tray of fresh buns
    d.line([(s2x - 6, 103), (s2x - 10, 106), (s2x - 13, 105)], fill=(150, 178, 198), width=3, joint="curve")
    d.ellipse([s2x - 16, 103, s2x - 12, 107], fill=(240, 196, 156))
    # the tray with buns on the counter in front of her
    tx, ty = 65, 106
    d.rectangle([tx, ty, tx + 18, ty + 2], fill=(150, 152, 160))
    d.line([(tx + 1, ty), (tx + 17, ty)], fill=(220, 222, 230))
    for k in range(3):
        bx = tx + 1 + k * 6
        d.ellipse([bx, ty - 4, bx + 5, ty + 1], fill=BUN_D)
        d.ellipse([bx, ty - 5, bx + 4, ty], fill=BUN)
        d.line([(bx + 1, ty - 4), (bx + 3, ty - 4)], fill=BUN)
        d.point((bx + 2, ty - 3), fill=DOUGH_H)
    # chalkboard note on the counter front
    d.rectangle([56, 109, 100, 112], fill=(120, 82, 56))
    d.line([(56, 109), (100, 109)], fill=(212, 168, 108))
    # counter front board under the hatch
    d.rectangle([48, 108, 104, 112], fill=(104, 72, 54))
    d.rectangle([48, 108, 104, 111], fill=(182, 138, 92))
    d.line([(48, 108), (104, 108)], fill=(226, 188, 130))
    d.line([(48, 112), (104, 112)], fill=(72, 52, 44))


def oven(sc):
    """The wood-fired stone oven at the right gable of the bakery."""
    d = sc.d
    r = random.Random(19)
    # smoke drifting up and away to the right
    for (ex0, ey0, ex1, ey1, al) in [(171, 48, 181, 56, 0.48), (176, 42, 190, 54, 0.42),
                                     (185, 36, 203, 50, 0.36), (198, 30, 220, 46, 0.30),
                                     (215, 26, 241, 42, 0.24)]:
        sm = sc.mask(lambda dd: dd.ellipse([ex0, ey0, ex1, ey1], fill=255))
        sc.fill(sm, (242, 236, 226), alpha=al, seed=ey0)
    # chimney (stone, with a cap)
    d.rectangle([166, 58, 174, 100], fill=(110, 102, 98))
    d.rectangle([167, 59, 173, 100], fill=(168, 154, 138))
    for (sx, sy, sw, c) in [(167, 62, 6, (188, 172, 152)), (167, 69, 5, (146, 132, 120)),
                            (168, 78, 5, (190, 174, 152)), (167, 86, 6, (142, 128, 118)),
                            (168, 95, 5, (184, 168, 148))]:
        d.rectangle([sx, sy, sx + sw, sy + 2], fill=c)
    d.rectangle([164, 56, 176, 59], fill=(84, 78, 80))
    d.rectangle([164, 56, 176, 57], fill=(142, 132, 124))
    # the stone dome
    dome = [(148, 117), (148, 104), (152, 98), (158, 94), (162, 93), (166, 94), (172, 98), (176, 104), (176, 117)]
    dm = sc.mask(lambda dd: dd.polygon(dome, fill=255))
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    a = sc.arr()
    a[dm] = (150, 140, 128)
    a[dm & (((ys // 3 + xs // 5) % 2) == 0)] = (176, 164, 146)
    a[dm & (((ys // 3 * 2 + xs // 4) % 3) == 0)] = (124, 116, 110)
    a[dm & (xs < 154)] = (196, 182, 160)
    a[dm & (xs > 172)] = (104, 98, 98)
    sc.put(a)
    # mortar lines
    for (mx0, my0, mx1, my1) in [(150, 100, 156, 99), (157, 96, 163, 95), (165, 96, 171, 99),
                                 (150, 105, 157, 104), (159, 104, 168, 105), (170, 104, 175, 107),
                                 (149, 110, 156, 110), (170, 110, 176, 111)]:
        d.line([(mx0, my0), (mx1, my1)], fill=(96, 88, 86))
    # arched mouth with glowing embers
    d.pieslice([154, 103, 170, 118], 180, 360, fill=(84, 62, 54))
    d.rectangle([154, 110, 170, 117], fill=(64, 46, 44))
    d.pieslice([156, 105, 168, 117], 180, 360, fill=(120, 50, 36))
    d.rectangle([156, 111, 168, 116], fill=(96, 38, 32))
    # embers & little flames
    for (ex, ey, c) in [(158, 115, (240, 140, 56)), (161, 114, (252, 196, 88)), (164, 115, (232, 104, 48)),
                        (166, 114, (248, 164, 70)), (160, 116, (252, 220, 120)), (163, 116, (240, 140, 56))]:
        d.point((ex, ey), fill=c)
    d.point((160, 112), fill=(252, 214, 110))
    d.point((162, 111), fill=(250, 170, 70))
    d.point((165, 112), fill=(240, 130, 56))
    d.point((161, 110), fill=(255, 232, 150))
    # brick arch around the mouth
    for k in range(9):
        ang = math.pi + k * math.pi / 8
        bx = 162 + math.cos(ang) * 9.5
        by = 111 + math.sin(ang) * 9.5
        d.rectangle([int(bx) - 1, int(by) - 1, int(bx) + 1, int(by) + 1], fill=(186, 130, 96))
        d.point((int(bx) - 1, int(by) - 1), fill=(220, 164, 122))
    # base plinth
    d.rectangle([146, 116, 178, 119], fill=(96, 90, 88))
    d.rectangle([146, 116, 178, 117], fill=(156, 146, 132))
    # a glowing ember spark or two in the smoke
    for (sx, sy) in [(172, 52), (178, 44), (176, 38)]:
        d.point((sx, sy), fill=(250, 170, 80))
    # the long wooden baker's peel leaning on the oven
    d.line([(179, 120), (183, 101)], fill=(158, 116, 72), width=2)
    d.line([(178, 120), (182, 101)], fill=(210, 168, 108), width=1)
    d.ellipse([179, 93, 188, 103], fill=(146, 104, 66))
    d.ellipse([180, 94, 187, 102], fill=(196, 152, 98))
    d.ellipse([181, 95, 186, 101], fill=(220, 178, 118))


def bageri_hus(sc):
    """The bakery building: roof, walls, sign, hatch with the sisters, window and door."""
    d = sc.d
    # ---------- wall: pale painted timber
    wall = sc.mask(lambda dd: dd.rectangle([18, 74, 148, 114], fill=255))
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    a = sc.arr()
    a[wall] = (228, 218, 198)
    a[wall & (((xs - 18) % 6) == 0)] = (198, 188, 170)
    a[wall & (((xs - 18) % 6) == 1)] = (244, 236, 216)
    rng = np.random.default_rng(8)
    a[wall & (rng.random((H, W)) < 0.05)] = (214, 204, 186)
    a[wall & (rng.random((H, W)) < 0.04)] = (238, 230, 212)
    # eaves shadow on the wall
    a[wall & (ys < 80)] = (176, 164, 152)
    a[wall & (ys == 80)] = (196, 184, 168)
    # shaded right end
    a[wall & (xs > 144)] = (188, 176, 160)
    # warm sun patch on the left half of the wall
    a[wall & (xs < 50) & (ys > 79)] = (240, 228, 204)
    sc.put(a)
    # ---------- red tiled roof
    s3.tiled_roof(sc, [(10, 78), (30, 42), (134, 42), (154, 78)], seed=17, top_y=42,
                  base=(174, 86, 60), hi=(216, 128, 86), dark=(120, 56, 46), moss=(152, 118, 76))
    d.line([(30, 42), (134, 42)], fill=(232, 150, 100), width=1)
    d.line([(29, 43), (135, 43)], fill=(92, 42, 38), width=1)
    # ridge tiles
    for rx in range(32, 134, 6):
        d.line([(rx, 41), (rx + 2, 41)], fill=(244, 170, 116))
        d.point((rx + 4, 43), fill=(150, 72, 56))
    # eave fascia
    d.line([(10, 78), (154, 78)], fill=(64, 46, 46), width=2)
    d.line([(11, 80), (153, 80)], fill=(90, 66, 62), width=1)
    d.line([(12, 81), (152, 81)], fill=(214, 200, 180), width=2)
    # snow-guard hooks on the roof (Fårö detail)
    for hx in range(36, 132, 16):
        d.line([(hx, 50), (hx, 56)], fill=(104, 98, 102))
        d.line([(hx - 1, 56), (hx + 1, 56)], fill=(150, 144, 146))
    # chimney with smoke (behind the ridge)
    for (ex0, ey0, ex1, ey1, al) in [(119, 22, 131, 34, 0.50), (127, 16, 141, 30, 0.44),
                                     (138, 11, 156, 26, 0.38), (152, 6, 176, 23, 0.32)]:
        sm = sc.mask(lambda dd: dd.ellipse([ex0, ey0, ex1, ey1], fill=255))
        sc.fill(sm, (246, 240, 230), alpha=al, seed=ex0)
    d.rectangle([116, 30, 128, 52], fill=(138, 82, 64))
    d.rectangle([117, 30, 120, 52], fill=(176, 112, 86))
    d.rectangle([124, 30, 128, 52], fill=(104, 58, 50))
    d.rectangle([112, 27, 132, 31], fill=(84, 70, 68))
    d.rectangle([112, 27, 132, 28], fill=(154, 132, 112))
    # ---------- foundation: grey limestone blocks
    rr = random.Random(7)
    d.rectangle([14, 111, 152, 117], fill=(104, 98, 96))
    bx = 15
    while bx < 151:
        w = rr.randint(6, 11)
        c = rr.choice([(168, 158, 144), (188, 176, 158), (146, 138, 130), (198, 184, 164), (158, 148, 136)])
        d.rounded_rectangle([bx, 111 + rr.randint(0, 1), min(151, bx + w), 111 + rr.randint(3, 5)], radius=2, fill=c)
        d.line([(bx + 1, 112), (min(150, bx + w - 2), 112)], fill=shade(c, 1.13))
        d.line([(bx, 115), (min(151, bx + w), 115)], fill=shade(c, 0.74))
        bx += w + 1
    # ---------- the painted sign board: SYLVIS DÖTTRAR
    d.rectangle([18, 72, 128, 92], fill=(58, 54, 50))
    d.rectangle([19, 73, 127, 91], fill=(248, 240, 222))
    d.rectangle([21, 75, 125, 89], outline=(62, 92, 68))
    d.line([(19, 73), (127, 73)], fill=(214, 198, 170))
    draw_text(sc, "SYLVIS DÖTTRAR", 75, 74, ROCKWELL, 10, (52, 86, 64), anchor="mt", threshold=120,
              shadow=(214, 204, 184))
    # ---------- the serving hatch (frame + window opening)
    d.rectangle([46, 92, 104, 112], fill=(70, 86, 96))
    d.rectangle([47, 93, 103, 111], fill=(158, 178, 186))
    d.line([(47, 93), (103, 93)], fill=(214, 228, 232))
    d.line([(47, 94), (103, 94)], fill=(118, 140, 152))
    d.rectangle([50, 95, 100, 108], fill=(60, 44, 42))
    d.line([(50, 95), (100, 95)], fill=(94, 70, 58))
    sistrarna(sc)
    # hatch frame inner shadow lines
    d.line([(50, 107), (100, 107)], fill=(64, 48, 46))
    # ---------- the window on the left with a flower box
    d.rectangle([24, 96, 44, 109], fill=(70, 86, 96))
    d.rectangle([25, 97, 43, 108], fill=(158, 178, 186))
    d.rectangle([27, 99, 41, 106], fill=(70, 100, 122))
    d.line([(27, 99), (41, 99)], fill=(54, 80, 100))
    d.line([(34, 99), (34, 106)], fill=(232, 238, 236), width=2)
    d.line([(27, 102), (41, 102)], fill=(232, 238, 236), width=1)
    d.line([(28, 100), (32, 100)], fill=(158, 194, 210))
    d.line([(36, 103), (39, 103)], fill=(120, 156, 176))
    # lace curtain corners
    d.polygon([(27, 99), (31, 99), (27, 103)], fill=(240, 234, 220))
    d.polygon([(41, 99), (37, 99), (41, 103)], fill=(240, 234, 220))
    # window sill + flower box with red geraniums
    d.rectangle([21, 108, 47, 110], fill=(206, 198, 182))
    d.line([(21, 110), (47, 110)], fill=(122, 112, 104))
    d.rectangle([23, 110, 45, 115], fill=(112, 74, 56))
    d.rectangle([23, 110, 45, 111], fill=(170, 118, 86))
    for kx in range(25, 45, 5):
        d.line([(kx, 111), (kx, 115)], fill=(86, 56, 44))
    gr = random.Random(31)
    for kx in range(24, 45, 3):
        gy = 109 - gr.randint(0, 2)
        d.ellipse([kx - 2, gy - 2, kx + 2, gy + 2], fill=gr.choice([(58, 104, 62), (80, 128, 74), (46, 86, 60)]))
        d.point((kx, gy - 1), fill=(104, 148, 86))
    for kx in range(25, 45, 4):
        cy = 105 - gr.randint(0, 2)
        d.ellipse([kx - 1, cy - 1, kx + 1, cy + 1], fill=gr.choice([(212, 66, 62), (236, 96, 84), (192, 52, 60)]))
        d.point((kx, cy - 1), fill=(250, 170, 150))
    # ---------- the door (falun red-brown, glazed top, brass handle)
    d.rectangle([127, 86, 147, 116], fill=(74, 60, 54))
    d.rectangle([128, 87, 146, 115], fill=(172, 132, 108))
    d.line([(128, 87), (146, 87)], fill=(214, 178, 146))
    d.line([(128, 87), (128, 115)], fill=(206, 168, 138))
    d.rectangle([130, 89, 144, 114], fill=(134, 70, 54))
    for px_ in range(130, 145, 4):
        d.line([(px_, 89), (px_, 114)], fill=(98, 48, 42))
        d.line([(px_ + 1, 89), (px_ + 1, 114)], fill=(166, 94, 70))
    # glazed upper panel
    d.rectangle([132, 91, 142, 101], fill=(74, 96, 112))
    d.rectangle([133, 92, 141, 100], fill=(92, 122, 140))
    d.line([(137, 92), (137, 100)], fill=(236, 220, 194), width=1)
    d.line([(133, 96), (141, 96)], fill=(236, 220, 194), width=1)
    d.line([(134, 93), (136, 93)], fill=(166, 198, 212))
    d.line([(138, 97), (140, 97)], fill=(130, 162, 180))
    # lower panels
    d.rectangle([132, 103, 142, 112], outline=(96, 46, 40))
    d.line([(132, 103), (142, 103)], fill=(176, 104, 78))
    d.rectangle([143, 103, 145, 105], fill=(228, 190, 96))
    d.point((144, 104), fill=(252, 230, 150))
    # stone step
    d.rectangle([123, 115, 151, 119], fill=(96, 92, 90))
    d.rectangle([123, 115, 151, 117], fill=(174, 162, 146))
    d.line([(124, 116), (150, 116)], fill=(212, 198, 176))


def cafe_table(sc, x0=184, x1=250, base_y=139):
    """The café's long garden table with checked cloth, parasol, cakes & coffee."""
    d = sc.d
    RED = (206, 72, 60)
    RED_D = (156, 46, 48)
    CLOTH = (250, 242, 226)
    CLOTH_S = (220, 208, 190)
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    pcx = (x0 + x1) // 2

    s3.soft_shadow(sc, pcx + 2, base_y, (x1 - x0) // 2 + 6, 4, alpha=0.42, seed=5)

    # ---- parasol (behind the table): pole + striped canopy
    d.line([(pcx, base_y - 4), (pcx, 78)], fill=(128, 110, 96), width=2)
    d.line([(pcx - 1, base_y - 4), (pcx - 1, 78)], fill=(196, 178, 156), width=1)
    top_y = 78
    canopy = [(pcx - 27, top_y), (pcx - 18, top_y - 12), (pcx, top_y - 21), (pcx + 18, top_y - 12),
              (pcx + 27, top_y)]
    cm = sc.mask(lambda dd: (dd.polygon(canopy, fill=255),
                             dd.ellipse([pcx - 27, top_y - 4, pcx + 27, top_y + 4], fill=255)))
    a = sc.arr()
    stripe = ((np.abs(xs - pcx) // 5) % 2 == 0)
    a[cm & stripe] = RED
    a[cm & ~stripe] = CLOTH
    dd_ = np.clip((ys - (top_y - 21)) / 26.0, 0, 1)
    a[cm & (dd_ + (BAYER - 0.5) * 0.4 > 0.66)] = CLOTH_S
    a[cm & stripe & (dd_ + (BAYER - 0.5) * 0.4 > 0.66)] = RED_D
    a[cm & stripe & (xs < pcx - 8) & (dd_ < 0.4)] = (240, 114, 92)
    a[cm & ~stripe & (xs < pcx - 8) & (dd_ < 0.4)] = (255, 250, 238)
    a[cm & (ys > top_y + 2)] = (176, 166, 154)
    sc.put(a)
    # scalloped hem
    for kx in range(pcx - 26, pcx + 26, 4):
        d.arc([kx, top_y + 1, kx + 4, top_y + 5], 0, 180, fill=(176, 166, 154))
    d.line([(pcx, top_y - 21), (pcx, top_y - 24)], fill=(128, 110, 96))
    d.ellipse([pcx - 2, top_y - 27, pcx + 2, top_y - 23], fill=(214, 170, 90))
    d.point((pcx - 1, top_y - 26), fill=(250, 220, 140))

    # ---- the empty chair at the right end (profile, facing left)
    chx = x1 - 6
    for lx_ in (chx + 2, chx + 10):
        d.line([(lx_, 129), (lx_, base_y + 1)], fill=(92, 64, 48), width=2)
        d.line([(lx_ - 1, 129), (lx_ - 1, base_y + 1)], fill=(146, 108, 74), width=1)
    d.rectangle([chx, 127, chx + 13, 129], fill=(164, 124, 82))
    d.line([(chx, 127), (chx + 13, 127)], fill=(214, 174, 116))
    d.line([(chx + 12, 128), (chx + 13, 112)], fill=(104, 74, 54), width=2)
    d.line([(chx + 11, 128), (chx + 12, 112)], fill=(168, 128, 84), width=1)
    d.line([(chx + 12, 116), (chx + 7, 116)], fill=(120, 86, 60), width=2)
    d.line([(chx + 12, 121), (chx + 8, 121)], fill=(120, 86, 60), width=2)
    d.line([(chx, 129), (chx, 121)], fill=(104, 74, 54), width=2)
    d.line([(chx, 121), (chx + 6, 121)], fill=(150, 112, 76), width=2)

    # ---- table legs
    for lx_ in (x0 + 7, x1 - 7):
        d.rectangle([lx_ - 1, 127, lx_ + 1, base_y], fill=(80, 58, 46))
        d.line([(lx_ - 1, 127), (lx_ - 1, base_y)], fill=(140, 104, 76))
    d.line([(x0 + 8, 133), (x1 - 8, 133)], fill=(92, 68, 52), width=2)
    d.line([(x0 + 8, 132), (x1 - 8, 132)], fill=(140, 104, 76), width=1)

    # ---- hanging cloth (front drape) with checks and scalloped hem
    hem = []
    for kx in range(x0, x1 + 1, 4):
        hem.append((kx, 132 + (1 if (kx // 4) % 2 == 0 else 0)))
    poly = [(x0, 124), (x1, 123)] + hem[::-1]
    km = sc.mask(lambda dd: dd.polygon(poly, fill=255))
    a = sc.arr()
    a[km] = CLOTH
    checks = (((xs - x0) // 4 + ((ys - 122) // 4)) % 2 == 0)
    a[km & checks] = (238, 180, 168)
    a[km & (ys > 129)] = (216, 200, 182)
    a[km & (ys > 129) & checks] = (198, 126, 120)
    a[km & (xs > x1 - 18)] = (212, 200, 184)
    a[km & (xs > x1 - 18) & checks] = (184, 114, 110)
    a[km & (xs < x0 + 10)] = (255, 248, 234)
    a[km & (xs < x0 + 10) & checks] = (246, 192, 178)
    sc.put(a)
    # folds
    for fx_ in range(x0 + 12, x1 - 8, 13):
        d.line([(fx_, 125), (fx_, 131)], fill=(214, 198, 180))
    # emblem: a little painted red heart on the cloth front
    hx, hy = pcx, 128
    d.point((hx - 2, hy - 1), fill=RED)
    d.point((hx - 1, hy - 1), fill=RED)
    d.point((hx + 1, hy - 1), fill=RED)
    d.point((hx + 2, hy - 1), fill=RED)
    d.line([(hx - 2, hy), (hx + 2, hy)], fill=RED)
    d.line([(hx - 1, hy + 1), (hx + 1, hy + 1)], fill=RED)
    d.point((hx, hy + 2), fill=RED)

    # ---- the table top (slight 3/4 view) with checks
    top = [(x0 + 3, 119), (x1 - 3, 118), (x1, 124), (x0, 125)]
    tm = sc.mask(lambda dd: dd.polygon(top, fill=255))
    a = sc.arr()
    a[tm] = (252, 246, 232)
    checks_t = (((xs - x0) // 4 + ((ys - 116) // 3)) % 2 == 0)
    a[tm & checks_t] = (240, 186, 174)
    a[tm & (ys >= 123)] = (226, 212, 196)
    a[tm & (ys >= 123) & checks_t] = (204, 140, 132)
    sc.put(a)
    d.line([(x0 + 3, 119), (x1 - 3, 118)], fill=(255, 252, 242))
    d.line([(x0 + 4, 120), (x1 - 4, 119)], fill=(224, 200, 190))
    d.line([(x0, 125), (x1, 124)], fill=(150, 128, 120))

    # ---- things on the table
    ty = 120  # the table-top line
    # basket of cinnamon buns (left of centre, near the guest)
    bx0 = x0 + 26
    d.ellipse([bx0 - 2, ty - 4, bx0 + 20, ty + 2], fill=(150, 106, 66))
    d.ellipse([bx0 - 2, ty - 5, bx0 + 20, ty + 1], fill=(196, 148, 92))
    d.arc([bx0 - 2, ty - 5, bx0 + 20, ty + 1], 0, 180, fill=(128, 88, 56))
    for k in range(3):
        px_ = bx0 + 2 + k * 6
        d.ellipse([px_, ty - 8, px_ + 5, ty - 2], fill=BUN_D)
        d.ellipse([px_, ty - 9, px_ + 5, ty - 3], fill=BUN)
        d.arc([px_ + 1, ty - 8, px_ + 4, ty - 5], 40, 320, fill=(112, 62, 40))
        d.point((px_ + 1, ty - 8), fill=(250, 222, 176))
    d.ellipse([bx0 + 8, ty - 9, bx0 + 13, ty - 4], fill=BUN_D)
    d.ellipse([bx0 + 8, ty - 10, bx0 + 13, ty - 5], fill=(230, 172, 100))
    d.point((bx0 + 10, ty - 8), fill=(252, 226, 186))
    # small vase with daisies
    vx = pcx + 2
    d.rectangle([vx - 1, ty - 8, vx + 2, ty - 1], fill=(160, 190, 196))
    d.line([(vx, ty - 8), (vx, ty - 1)], fill=(226, 242, 244))
    d.rectangle([vx - 1, ty - 5, vx + 2, ty - 4], fill=(96, 130, 142))
    for (fx_, fy_, c) in [(vx - 3, ty - 12, (250, 246, 234)), (vx + 1, ty - 14, (250, 210, 92)),
                          (vx + 4, ty - 11, (246, 240, 226))]:
        d.line([(vx, ty - 8), (fx_, fy_)], fill=(92, 124, 72))
        d.ellipse([fx_ - 2, fy_ - 2, fx_ + 2, fy_ + 2], fill=c)
        d.point((fx_, fy_), fill=(232, 160, 60))
    # tall cake stand with buns & a layer cake
    sx_ = pcx + 16
    d.line([(sx_, ty - 12), (sx_, ty - 1)], fill=(176, 172, 176))
    d.ellipse([sx_ - 9, ty - 2, sx_ + 8, ty + 1], fill=(206, 202, 194))
    d.ellipse([sx_ - 9, ty - 3, sx_ + 8, ty], fill=(248, 244, 234))
    d.ellipse([sx_ - 6, ty - 8, sx_ + 5, ty - 4], fill=(206, 202, 194))
    d.ellipse([sx_ - 6, ty - 9, sx_ + 5, ty - 5], fill=(248, 244, 234))
    # a little layer cake with cream & berries on the top tier
    d.rectangle([sx_ - 4, ty - 13, sx_ + 2, ty - 9], fill=(238, 206, 146))
    d.line([(sx_ - 4, ty - 11), (sx_ + 2, ty - 11)], fill=(250, 240, 224))
    d.line([(sx_ - 4, ty - 10), (sx_ + 2, ty - 10)], fill=(214, 104, 96))
    d.rectangle([sx_ - 5, ty - 14, sx_ + 3, ty - 13], fill=(250, 246, 236))
    d.point((sx_ - 3, ty - 15), fill=(206, 62, 64))
    d.point((sx_, ty - 15), fill=(206, 62, 64))
    d.point((sx_ + 2, ty - 14), fill=(236, 120, 108))
    # buns on the lower tier
    for bx in (sx_ - 8, sx_ + 1):
        d.ellipse([bx, ty - 7, bx + 5, ty - 3], fill=BUN_D)
        d.ellipse([bx, ty - 8, bx + 5, ty - 4], fill=BUN)
        d.point((bx + 2, ty - 6), fill=(252, 224, 178))
    # coffee pot near the right
    px_ = x1 - 26
    d.rectangle([px_ - 2, ty - 9, px_ + 3, ty - 2], fill=(70, 62, 66))
    d.rectangle([px_ - 1, ty - 10, px_ + 2, ty - 2], fill=(208, 204, 208))
    d.line([(px_, ty - 9), (px_, ty - 4)], fill=(248, 244, 240))
    d.line([(px_ + 3, ty - 7), (px_ + 6, ty - 6), (px_ + 3, ty - 4)], fill=(208, 204, 208))
    d.arc([px_ - 6, ty - 8, px_, ty - 3], 90, 270, fill=(150, 146, 152))
    d.ellipse([px_, ty - 11, px_ + 2, ty - 9], fill=(60, 54, 58))
    # cup and saucer for the guest + a slice of apple cake
    d.ellipse([px_ - 20, ty - 1, px_ - 8, ty + 2], fill=(250, 246, 236))
    d.ellipse([px_ - 19, ty - 1, px_ - 9, ty + 1], fill=(202, 196, 186))
    d.polygon([(px_ - 18, ty - 1), (px_ - 10, ty - 1), (px_ - 11, ty - 4), (px_ - 16, ty - 4)],
              fill=(238, 204, 140))
    d.polygon([(px_ - 16, ty - 4), (px_ - 11, ty - 4), (px_ - 12, ty - 6), (px_ - 15, ty - 6)],
              fill=(246, 226, 178))
    d.point((px_ - 14, ty - 5), fill=(214, 160, 96))
    d.point((px_ - 12, ty - 5), fill=(214, 160, 96))
    d.point((px_ - 13, ty - 3), fill=(250, 244, 224))
    # a cheeky sparrow at the right end eyeing the crumbs
    bx_ = x1 - 9
    d.ellipse([bx_ - 3, ty - 7, bx_ + 3, ty - 1], fill=(122, 96, 78))
    d.ellipse([bx_ - 3, ty - 8, bx_ + 2, ty - 4], fill=(170, 140, 112))
    d.ellipse([bx_ + 1, ty - 10, bx_ + 5, ty - 6], fill=(150, 120, 96))
    d.point((bx_ + 4, ty - 8), fill=(36, 30, 36))
    d.polygon([(bx_ + 5, ty - 8), (bx_ + 8, ty - 7), (bx_ + 5, ty - 6)], fill=(228, 170, 74))
    d.line([(bx_ - 1, ty - 1), (bx_ - 1, ty + 1)], fill=(180, 140, 90))
    d.line([(bx_ + 1, ty - 1), (bx_ + 1, ty + 1)], fill=(180, 140, 90))
    d.point((bx_ - 2, ty - 4), fill=(204, 178, 148))
    # crumbs
    for (cx_, cy_) in [(bx_ - 6, ty), (bx_ - 9, ty + 1), (bx_ - 3, ty + 1)]:
        d.point((cx_, cy_), fill=(224, 186, 124))

    # ---- the guest: an elderly lady in a straw sun hat at the left end of the table
    gx = x0 + 6
    base2 = base_y - 1
    # chair behind her (simple slat back)
    d.line([(gx - 8, base2), (gx - 9, base2 - 22)], fill=(104, 74, 54), width=2)
    d.line([(gx - 8, base2 - 10), (gx + 1, base2 - 10)], fill=(120, 86, 60), width=2)
    d.line([(gx - 9, base2 - 18), (gx, base2 - 18)], fill=(150, 112, 76), width=2)
    # dress (light blue with white collar)
    d.polygon([(gx - 5, base2 - 8), (gx - 7, base2 - 22), (gx - 2, base2 - 28), (gx + 5, base2 - 28),
               (gx + 9, base2 - 22), (gx + 9, base2 - 8)], fill=(126, 164, 192))
    d.polygon([(gx - 5, base2 - 8), (gx - 7, base2 - 22), (gx - 3, base2 - 27), (gx - 2, base2 - 8)],
              fill=(92, 130, 162))
    d.polygon([(gx - 1, base2 - 28), (gx + 3, base2 - 24), (gx + 7, base2 - 28), (gx + 5, base2 - 29),
               (gx + 3, base2 - 26), (gx, base2 - 29)], fill=(246, 240, 228))
    # skirt over the knees
    d.polygon([(gx + 1, base2 - 12), (gx + 12, base2 - 12), (gx + 14, base2 - 4), (gx + 1, base2 - 4)],
              fill=(146, 182, 206))
    d.line([(gx + 2, base2 - 11), (gx + 12, base2 - 11)], fill=(190, 216, 232))
    # shoes
    d.rectangle([gx + 11, base2 - 2, gx + 16, base2], fill=(84, 56, 48))
    d.rectangle([gx + 12, base2 - 3, gx + 15, base2 - 1], fill=(120, 82, 66))
    # arm reaching over the cloth with a cup
    d.line([(gx + 5, base2 - 23), (gx + 11, base2 - 19), (gx + 17, base2 - 20)], fill=(126, 164, 192),
           width=4, joint="curve")
    d.line([(gx + 5, base2 - 23), (gx + 11, base2 - 19)], fill=(92, 130, 162), width=1)
    d.ellipse([gx + 17, base2 - 22, gx + 21, base2 - 18], fill=(242, 200, 162))
    # the cup in her hand (on the table edge)
    cx_ = gx + 21
    d.rectangle([cx_, base2 - 23, cx_ + 4, base2 - 19], fill=(248, 244, 236))
    d.rectangle([cx_ + 1, base2 - 22, cx_ + 3, base2 - 20], fill=(124, 76, 48))
    d.line([(cx_, base2 - 23), (cx_ + 4, base2 - 23)], fill=(202, 196, 186))
    # ---- head: Signhild in 3/4 profile facing right, grey bun, small straw hat
    SKIN_L = (246, 204, 168)
    SKIN_M = (224, 174, 138)
    SKIN_D = (204, 152, 118)
    HAIR_G = (188, 184, 174)
    HAIR_D = (158, 154, 146)
    HAIR_H = (216, 212, 204)
    STRAW = (234, 206, 142)
    STRAW_H = (252, 234, 186)
    STRAW_D = (184, 150, 92)
    RIB = (190, 74, 66)
    RIB_H = (226, 118, 100)
    # hair behind the head + bun at the back
    d.ellipse([gx - 5, base2 - 42, gx + 3, base2 - 30], fill=HAIR_G)
    d.ellipse([gx - 8, base2 - 38, gx - 2, base2 - 32], fill=HAIR_D)
    d.ellipse([gx - 7, base2 - 38, gx - 3, base2 - 34], fill=HAIR_G)
    d.point((gx - 6, base2 - 37), fill=HAIR_H)
    # neck
    d.rectangle([gx + 1, base2 - 31, gx + 4, base2 - 27], fill=SKIN_D)
    d.rectangle([gx + 2, base2 - 30, gx + 4, base2 - 27], fill=(228, 180, 142))
    # face (3/4 view)
    d.ellipse([gx - 2, base2 - 41, gx + 9, base2 - 28], fill=SKIN_L)
    d.ellipse([gx - 2, base2 - 32, gx + 1, base2 - 29], fill=SKIN_M)       # jaw shadow
    d.ellipse([gx + 4, base2 - 31, gx + 8, base2 - 28], fill=(250, 214, 178))
    # ear
    d.ellipse([gx - 2, base2 - 35, gx, base2 - 32], fill=SKIN_D)
    d.point((gx - 1, base2 - 34), fill=SKIN_M)
    # grey fringe over the forehead + side hair
    d.ellipse([gx - 3, base2 - 42, gx + 5, base2 - 36], fill=HAIR_G)
    d.ellipse([gx - 3, base2 - 41, gx + 2, base2 - 38], fill=HAIR_H)
    d.ellipse([gx - 4, base2 - 39, gx - 1, base2 - 32], fill=HAIR_G)
    d.point((gx, base2 - 37), fill=HAIR_D)
    # brows
    d.line([(gx + 2, base2 - 36), (gx + 4, base2 - 36)], fill=(146, 130, 118))
    d.line([(gx + 6, base2 - 36), (gx + 8, base2 - 36)], fill=(146, 130, 118))
    # eyes: whites + pupils
    d.rectangle([gx + 2, base2 - 34, gx + 3, base2 - 34], fill=(250, 246, 236))
    d.rectangle([gx + 4, base2 - 34, gx + 4, base2 - 34], fill=(250, 246, 236))
    d.point((gx + 3, base2 - 34), fill=(52, 42, 46))
    d.point((gx + 4, base2 - 33), fill=(52, 42, 46))
    d.rectangle([gx + 6, base2 - 34, gx + 7, base2 - 34], fill=(250, 246, 236))
    d.rectangle([gx + 8, base2 - 34, gx + 8, base2 - 34], fill=(250, 246, 236))
    d.point((gx + 7, base2 - 34), fill=(52, 42, 46))
    d.point((gx + 8, base2 - 33), fill=(52, 42, 46))
    # crow's feet / wrinkles
    d.point((gx - 1, base2 - 34), fill=SKIN_M)
    d.point((gx + 1, base2 - 33), fill=SKIN_M)
    # nose (profile, pointing right)
    d.point((gx + 9, base2 - 34), fill=SKIN_L)
    d.point((gx + 10, base2 - 33), fill=(250, 214, 178))
    d.point((gx + 10, base2 - 32), fill=SKIN_M)
    d.point((gx + 9, base2 - 32), fill=(192, 138, 110))
    # rosy cheeks
    d.point((gx + 1, base2 - 32), fill=(238, 162, 144))
    d.point((gx + 6, base2 - 31), fill=(240, 168, 148))
    # smiling mouth with lips
    d.line([(gx + 3, base2 - 30), (gx + 6, base2 - 30)], fill=(178, 88, 80))
    d.point((gx + 2, base2 - 31), fill=(196, 100, 90))
    d.point((gx + 7, base2 - 31), fill=(196, 100, 90))
    d.point((gx + 4, base2 - 29), fill=SKIN_M)
    # small straw hat with a red ribbon, perched on top of the hair
    d.ellipse([gx - 5, base2 - 45, gx + 8, base2 - 39], fill=STRAW_D)      # brim edge
    d.ellipse([gx - 4, base2 - 45, gx + 7, base2 - 40], fill=STRAW)        # brim
    d.ellipse([gx - 1, base2 - 50, gx + 6, base2 - 42], fill=STRAW)        # crown
    d.ellipse([gx, base2 - 50, gx + 4, base2 - 45], fill=STRAW_H)          # crown highlight
    d.line([(gx - 1, base2 - 43), (gx + 6, base2 - 42)], fill=RIB)         # ribbon band
    d.point((gx - 2, base2 - 43), fill=RIB)
    d.point((gx - 3, base2 - 44), fill=RIB_H)
    d.point((gx - 3, base2 - 42), fill=RIB)
    d.line([(gx - 4, base2 - 40), (gx + 7, base2 - 40)], fill=STRAW_D)     # brim underside


def build(with_oskar=True):
    sc = Sc()
    d = sc.d
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]

    # ------------------------------------------------------------------- sky
    vgrad(sc, 0, 112, [(0.0, (90, 144, 204)), (0.45, (146, 190, 224)), (0.80, (210, 228, 216)),
                       (1.0, (248, 228, 190))], step=16, noise=16)
    cloud(sc, 92, 18, 92, 24, (252, 248, 238), (202, 208, 222), seed=3)
    cloud(sc, 232, 12, 62, 16, (250, 246, 236), (204, 210, 222), seed=6, shadow_frac=0.4)
    cloud(sc, 288, 30, 58, 15, (250, 242, 228), (208, 208, 216), seed=8, shadow_frac=0.45)
    cloud(sc, 172, 26, 48, 11, (250, 244, 232), (212, 214, 222), seed=11, shadow_frac=0.4)

    # ------------------------------------------- distant tree line / fields
    vgrad(sc, 100, 116, [(0.0, (156, 176, 120)), (0.5, (124, 148, 88)), (1.0, (104, 132, 78))],
          step=16, noise=10)
    rr = random.Random(15)
    x = -4
    while x < 324:
        h = rr.uniform(7, 16)
        col = rr.choice([(72, 108, 84), (58, 96, 80), (86, 120, 84), (64, 102, 78)])
        if rr.random() < 0.35:
            s2.far_pine(sc, x, 104 + rr.uniform(-1, 1), h + 6, (52, 82, 78), (68, 98, 84), (118, 132, 92),
                        seed=rr.randrange(999), spread=1.1)
        else:
            for k in range(3):
                bx = x + rr.uniform(-4, 4)
                by = 102 + rr.uniform(-1, 1)
                d.ellipse([bx - h * 0.5, by - h * 0.7, bx + h * 0.5, by], fill=col)
                d.ellipse([bx - h * 0.35, by - h * 0.72, bx + h * 0.25, by - h * 0.3], fill=shade(col, 1.16))
        x += rr.uniform(7, 13)

    # ----------------------------------------------------------------- ground
    g0 = 110 + (1.5 * np.sin(xs * 0.07 + 0.5))
    gr = (ys >= g0) & (ys <= SH - 1)
    a = sc.arr()
    t = np.clip((ys - g0) / 36.0, 0, 1)
    noise = (BAYER - 0.5) * 0.42
    a[gr] = GRASS_M
    a[gr & (t * 0.9 + noise < 0.26)] = GRASS_L
    a[gr & ((t * 1.2 - noise) > 0.66)] = GRASS_D
    a[gr & ((t * 1.1 - noise) > 1.02)] = GRASS_DD
    a[gr & (ys < g0 + 1)] = (182, 178, 102)
    sc.put(a)

    # trees & hedges behind the fence / garden
    leafy_tree(sc, 160, 112, 36, seed=21, r=12)
    leafy_tree(sc, 204, 110, 34, seed=22, r=11)
    leafy_tree(sc, 240, 112, 30, seed=23, r=10)
    leafy_tree(sc, 316, 114, 44, seed=24, r=13)

    # fence along the garden
    s2.fence(sc, 154, 112, 326, 108, posts=10, h=13, seed=3)

    # grass tufts in the garden (behind the furniture)
    tufts(sc, gr & (ys < 122), 90, [GRASS_L, GRASS_D, (184, 176, 100), GRASS_M], seed=31, hmin=2, hmax=4)
    tufts(sc, gr & (ys >= 120) & (ys < 134), 100, [GRASS_L, GRASS_D, (152, 156, 86), GRASS_M], seed=32,
          hmin=2, hmax=5)

    # ------------------------------------------------------ the bakery house
    bageri_hus(sc)
    oven(sc)

    # ------------------------------------------------------- apple tree (left)
    leafy_tree(sc, 8, 124, 66, seed=31, r=17, fruit=(206, 56, 50))
    # fallen apples in the grass
    for (ax_, ay_) in [(20, 131), (24, 134), (14, 138)]:
        d.ellipse([ax_ - 2, ay_ - 2, ax_ + 2, ay_ + 1], fill=(150, 36, 40))
        d.ellipse([ax_ - 2, ay_ - 2, ax_ + 1, ay_], fill=(214, 62, 52))
        d.point((ax_ - 1, ay_ - 1), fill=(250, 160, 130))

    # ----------------------------------------- playground: swings + sandbox
    swing_set(sc)
    sandbox(sc, 262, 312, 124, 139)

    # -------------------------------------------------------- outdoor seating
    cafe_table(sc, 184, 250, 139)

    # ------------------------------------------------- path & gravel apron
    apron = sc.mask(lambda dd: (dd.polygon([(22, 117), (150, 117), (150, 122), (100, 124), (22, 122)], fill=255),
                                dd.polygon([(90, 122), (118, 122), (96, 146), (64, 146), (76, 136)], fill=255)))
    sc.fill(apron, (196, 182, 152))
    a = sc.arr()
    prng = np.random.default_rng(9)
    a[apron & (prng.random((H, W)) < 0.22)] = (172, 158, 132)
    a[apron & (prng.random((H, W)) < 0.14)] = (216, 202, 172)
    a[apron & (prng.random((H, W)) < 0.05)] = (128, 116, 106)
    sc.put(a)
    # stepping stones to the door
    for (sx_, sy_, sw_) in [(130, 121, 11), (137, 124, 9), (144, 121, 8)]:
        d.ellipse([sx_ - sw_ // 3, sy_ - 2, sx_ + sw_, sy_ + 2], fill=(152, 144, 132))
        d.ellipse([sx_ - sw_ // 3, sy_ - 3, sx_ + sw_ - 1, sy_ + 1], fill=(206, 196, 176))

    # foreground grass & flowers
    fg = gr & (ys >= 128) & ~apron
    tufts(sc, fg, 70, [GRASS_D, GRASS_M, (156, 158, 88), GRASS_DD], seed=71, hmin=2, hmax=6)
    fr = random.Random(47)
    for _ in range(46):
        px_, py_ = fr.randint(2, 318), fr.randint(114, 144)
        if py_ < 110 or apron[py_, px_]:
            continue
        if fr.random() < 0.55:
            d.point((px_, py_), fill=(252, 212, 92))
            d.point((px_ + 1, py_), fill=(230, 176, 62))
        else:
            d.point((px_, py_), fill=(252, 246, 232))
            d.point((px_, py_ + 1), fill=(236, 202, 90))
    # daisies in the far left grass
    for (px_, py_) in [(12, 116), (22, 126), (30, 133), (6, 133), (18, 144)]:
        d.line([(px_, py_), (px_, py_ + 3)], fill=(86, 112, 70))
        d.point((px_, py_), fill=(250, 246, 234))
        d.point((px_ + 1, py_), fill=(248, 238, 216))
        d.point((px_, py_ - 1), fill=(252, 250, 240))

    birds(sc, [(152, 22), (168, 15), (204, 22)], (244, 240, 230), size=2)

    if with_oskar:
        oskar_shadow(sc, 108, 143, w=26, color=(46, 42, 44), alpha=0.38)
        oskar(sc, 108, 143, pose="stand", face="right")

    draw_ui(sc, [("Titta på", True), ("systrarna", False)], selected="Titta på")
    return sc


if __name__ == "__main__":
    import sys
    sc = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    print(finish(sc, "08_sylvis.png", out))
