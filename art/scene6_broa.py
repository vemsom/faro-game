"""Scene 6 - Broa färjeläge: Fåröfärjan, Broa Kiosken och vägen in på ön."""
import random

import numpy as np
from PIL import Image, ImageDraw

import scene3_kutens as s3
from scumm import (Sc, W, H, SH, BAYER, vgrad, cloud, dash_texture, tufts, birds,
                   draw_text, text_mask, stamp_mask, oskar, oskar_shadow, finish, draw_ui,
                   MONACO, ROCKWELL, DIN, GEORGIA_B, lerp, shade, tint)


def ferry(sc):
    """Fårösundsleden's little yellow road ferry (M/S Bodilla) moored at the quay."""
    d = sc.d
    YEL = (244, 198, 66)
    YEL_H = (255, 232, 128)
    YEL_M = (214, 162, 44)
    YEL_D = (158, 110, 32)
    EDGE = (58, 46, 40)
    WHITE = (244, 240, 228)
    WHITE_S = (186, 182, 172)
    NAVY = (30, 46, 78)
    # soft reflection / shadow in the water under the hull
    s3.soft_shadow(sc, 62, 104, 62, 4, color=(30, 56, 84), alpha=0.5, seed=3)
    # funnel behind the bridge
    d.rectangle([46, 56, 55, 82], fill=(50, 56, 68))
    d.rectangle([46, 62, 55, 66], fill=YEL)
    d.rectangle([46, 72, 55, 76], fill=YEL_M)
    d.rectangle([45, 54, 56, 57], fill=(30, 34, 42))
    d.line([(46, 54), (55, 54)], fill=(120, 124, 134))
    # hull outline
    d.polygon([(3, 86), (12, 81), (112, 81), (123, 86), (121, 100), (115, 106), (11, 106), (4, 100)], fill=EDGE)
    d.polygon([(6, 86), (13, 82), (111, 82), (119, 87), (117, 101), (112, 104), (14, 104), (7, 100)], fill=YEL)
    # yellow hull shading: darker bilge, lit upper strake
    d.polygon([(8, 96), (117, 97), (116, 101), (112, 103), (14, 103), (9, 100)], fill=YEL_M)
    d.line([(10, 100), (114, 101)], fill=YEL_D)
    d.line([(15, 104), (112, 104)], fill=(84, 62, 36))
    # white sheer strake + dark boot-top at the waterline
    d.polygon([(6, 86), (13, 82), (111, 82), (119, 87), (118, 91), (111, 88), (13, 88), (7, 91)], fill=WHITE)
    d.line([(7, 91), (118, 91)], fill=WHITE_S)
    d.line([(8, 92), (117, 92)], fill=NAVY)
    d.line([(13, 88), (111, 88)], fill=(196, 190, 178))
    # hull plating hints
    for (x, y) in [(30, 96), (46, 97), (62, 96), (78, 97), (94, 96), (108, 95)]:
        d.point((x, y), fill=YEL_H)
        d.point((x, y + 1), fill=YEL_D)
    # the ferry's name painted on the hull
    draw_text(sc, "BODILLA", 26, 91, DIN, 11, NAVY, threshold=104)
    d.line([(26, 102), (60, 102)], fill=YEL_M)
    # waterline foam
    d.line([(2, 105), (120, 105)], fill=(216, 234, 230))
    d.line([(8, 106), (24, 106)], fill=(238, 246, 240))
    d.line([(40, 105), (62, 105)], fill=(232, 242, 238))
    # deck railing (empty car deck)
    for px in range(18, 112, 7):
        d.line([(px, 74), (px, 83)], fill=(154, 150, 144))
    d.line([(16, 74), (112, 74)], fill=(212, 208, 196))
    d.line([(16, 75), (112, 75)], fill=(118, 114, 112))
    d.line([(16, 78), (112, 78)], fill=(150, 146, 140))
    # orange life rings on the rail
    for lx in (62, 86):
        d.ellipse([lx - 3, 66, lx + 3, 73], fill=(222, 112, 58))
        d.ellipse([lx - 1.5, 67.5, lx + 1.5, 71.5], fill=(240, 234, 220))
    # bridge / wheelhouse (left): white cabin with a yellow roof trim
    d.rounded_rectangle([12, 53, 46, 84], radius=3, fill=EDGE)
    d.rounded_rectangle([13, 54, 45, 83], radius=3, fill=WHITE)
    d.rectangle([11, 52, 47, 55], fill=YEL)
    d.line([(12, 55), (46, 55)], fill=YEL_D)
    d.line([(13, 56), (45, 56)], fill=(188, 184, 174))
    # windows
    d.rectangle([17, 60, 41, 69], fill=(56, 86, 110))
    for gx in (25, 33):
        d.line([(gx, 60), (gx, 69)], fill=WHITE, width=2)
    for (x0, x1) in [(18, 24), (27, 32), (35, 40)]:
        d.line([(x0, 61), (x1, 61)], fill=(160, 194, 212))
        d.line([(x0 + 2, 63), (x0 + 4, 63)], fill=(112, 150, 176))
    d.line([(14, 71), (44, 71)], fill=(40, 58, 92))
    d.rectangle([27, 74, 33, 83], fill=(84, 92, 102))
    d.rectangle([28, 75, 32, 77], fill=(150, 186, 204))
    # mast + radar
    d.line([(29, 52), (29, 43)], fill=(98, 94, 96))
    d.line([(24, 45), (34, 45)], fill=(204, 200, 188))
    d.line([(26, 48), (32, 48)], fill=(140, 136, 134))
    # the Swedish flag at the mast
    d.polygon([(30, 44), (36, 44), (38, 47), (30, 49)], fill=(40, 92, 162))
    d.polygon([(32, 45), (34, 45), (34, 48), (32, 48)], fill=(252, 206, 62))
    d.line([(31, 46), (37, 46)], fill=(252, 206, 62))


def ferry_ramp(sc):
    d = sc.d
    # the lowered gangway from the ferry down onto the quay
    d.polygon([(110, 83), (119, 79), (166, 110), (158, 117), (151, 113), (113, 94)], fill=(58, 56, 60))
    d.polygon([(112, 84), (118, 81), (164, 110), (158, 115), (152, 111), (114, 92)], fill=(168, 164, 154))
    d.polygon([(114, 85), (118, 83), (162, 110), (159, 113)], fill=(206, 202, 190))
    # cross ribs on the gangway
    for k in range(1, 9):
        t = k / 9.0
        ax = 114 + (152 - 114) * t
        ay = 92 + (111 - 92) * t
        bx = 118 + (158 - 118) * t
        by = 84 + (115 - 84) * t
        d.line([(ax, ay), (bx, by)], fill=(116, 112, 108))
    # side rail
    d.line([(119, 80), (166, 110)], fill=(60, 58, 62))
    d.line([(111, 84), (114, 94)], fill=(60, 58, 62))


def car_red(sc, x, y):
    d = sc.d
    s3.soft_shadow(sc, x + 20, y, 24, 3, alpha=0.45, seed=5)
    # body
    d.rounded_rectangle([x, y - 17, x + 40, y - 4], radius=3, fill=(104, 28, 32))
    d.rounded_rectangle([x + 1, y - 17, x + 39, y - 4], radius=3, fill=(184, 58, 50))
    d.line([(x + 3, y - 14), (x + 37, y - 14)], fill=(220, 104, 84))
    d.rectangle([x + 2, y - 8, x + 38, y - 7], fill=(150, 40, 40))
    # cabin
    d.polygon([(x + 8, y - 16), (x + 13, y - 26), (x + 30, y - 26), (x + 35, y - 16)], fill=(104, 28, 32))
    d.polygon([(x + 9, y - 17), (x + 14, y - 25), (x + 29, y - 25), (x + 33, y - 17)], fill=(184, 56, 48))
    d.line([(x + 14, y - 25), (x + 29, y - 25)], fill=(224, 110, 88))
    # windows + pillar
    d.polygon([(x + 12, y - 18), (x + 15, y - 24), (x + 21, y - 24), (x + 21, y - 18)], fill=(72, 102, 126))
    d.polygon([(x + 23, y - 18), (x + 23, y - 24), (x + 28, y - 24), (x + 31, y - 18)], fill=(72, 102, 126))
    d.line([(x + 15, y - 23), (x + 19, y - 23)], fill=(166, 198, 214))
    d.line([(x + 25, y - 23), (x + 27, y - 23)], fill=(166, 198, 214))
    # wheels
    for wx in (x + 9, x + 31):
        d.ellipse([wx - 4, y - 8, wx + 4, y], fill=(32, 30, 34))
        d.ellipse([wx - 2, y - 6, wx + 2, y - 2], fill=(136, 132, 126))
        d.ellipse([wx - 1, y - 5, wx + 1, y - 3], fill=(74, 70, 68))
    # lights, grille, bumpers
    d.rectangle([x, y - 10, x + 2, y - 7], fill=(246, 208, 112))
    d.rectangle([x, y - 16, x + 2, y - 13], fill=(242, 152, 82))
    d.rectangle([x + 1, y - 6, x + 3, y - 3], fill=(192, 190, 180))
    d.rectangle([x + 36, y - 16, x + 39, y - 13], fill=(242, 152, 82))
    d.rectangle([x + 36, y - 10, x + 39, y - 7], fill=(192, 190, 180))


def camper(sc, x, y):
    d = sc.d
    w = 42
    s3.soft_shadow(sc, x + w // 2, y, w // 2 + 4, 4, alpha=0.45, seed=6)
    # body
    d.rounded_rectangle([x, y - 27, x + w, y - 5], radius=4, fill=(92, 86, 82))
    d.rounded_rectangle([x + 1, y - 27, x + w - 1, y - 5], radius=4, fill=(238, 232, 218))
    d.rectangle([x + 2, y - 12, x + w - 2, y - 8], fill=(176, 176, 172))
    d.line([(x + 2, y - 13), (x + w - 2, y - 13)], fill=(216, 124, 68))
    # raised roof
    d.rounded_rectangle([x + 5, y - 32, x + w - 8, y - 26], radius=2, fill=(226, 220, 206))
    d.line([(x + 6, y - 31), (x + w - 9, y - 31)], fill=(250, 246, 236))
    # roof rack with luggage
    d.line([(x + 4, y - 33), (x + w - 4, y - 33)], fill=(120, 112, 104))
    d.rectangle([x + 12, y - 37, x + 26, y - 33], fill=(146, 110, 78))
    d.rectangle([x + 14, y - 36, x + 24, y - 35], fill=(188, 150, 104))
    # windows
    d.polygon([(x + 4, y - 24), (x + 8, y - 25), (x + 8, y - 16), (x + 3, y - 16)], fill=(76, 106, 128))
    d.rectangle([x + 12, y - 25, x + 22, y - 17], fill=(76, 106, 128))
    d.rectangle([x + 25, y - 25, x + 35, y - 17], fill=(76, 106, 128))
    for (x0, y0, x1, y1) in [(4, -23, 7, -23), (13, -24, 17, -24), (26, -24, 30, -24)]:
        d.line([(x + x0, y + y0), (x + x1, y + y1)], fill=(160, 192, 208))
    # door handle + side mirror
    d.rectangle([x + 23, y - 15, x + 25, y - 14], fill=(120, 114, 108))
    # wheels
    for wx in (x + 10, x + w - 10):
        d.ellipse([wx - 4, y - 9, wx + 4, y], fill=(32, 30, 34))
        d.ellipse([wx - 2, y - 7, wx + 2, y - 2], fill=(140, 136, 130))
        d.ellipse([wx - 1, y - 5, wx + 1, y - 3], fill=(74, 70, 68))
    # lights / bumper
    d.rectangle([x, y - 11, x + 2, y - 8], fill=(246, 208, 112))
    d.rectangle([x, y - 7, x + 3, y - 4], fill=(188, 186, 176))
    d.rectangle([x + w - 3, y - 12, x + w, y - 9], fill=(214, 82, 62))


def kiosk(sc, x0=246, base_y=122):
    d = sc.d
    w = 70
    s3.soft_shadow(sc, x0 + w // 2 + 2, base_y, w // 2 + 6, 4, alpha=0.45, seed=31)
    # body: cream painted planks
    d.rectangle([x0, 88, x0 + w - 1, base_y], fill=(74, 58, 52))
    d.rectangle([x0 + 1, 89, x0 + w - 2, base_y - 1], fill=(240, 232, 214))
    for px in range(x0 + 4, x0 + w - 3, 4):
        d.line([(px, 90), (px, base_y - 8)], fill=(214, 204, 186))
        d.line([(px + 1, 90), (px + 1, base_y - 8)], fill=(250, 244, 228))
    # red-brown skirting & trims
    d.rectangle([x0 + 1, base_y - 7, x0 + w - 2, base_y - 1], fill=(158, 70, 54))
    d.line([(x0 + 1, base_y - 7), (x0 + w - 2, base_y - 7)], fill=(212, 122, 88))
    d.rectangle([x0 + 1, 89, x0 + 3, base_y - 1], fill=(158, 70, 54))
    d.rectangle([x0 + w - 4, 89, x0 + w - 2, base_y - 1], fill=(158, 70, 54))
    # roof: low pitched, tiled
    d.polygon([(x0 - 6, 92), (x0 + 2, 78), (x0 + w - 2, 78), (x0 + w + 6, 92)], fill=(60, 42, 42))
    d.polygon([(x0 - 4, 91), (x0 + 3, 79), (x0 + w - 3, 79), (x0 + w + 4, 91)], fill=(168, 82, 58))
    for ty in range(81, 91, 3):
        d.line([(x0 + 1, ty), (x0 + w - 1, ty)], fill=(128, 56, 46))
    for tx in range(x0 + 4, x0 + w - 2, 6):
        d.line([(tx, 81), (tx, 90)], fill=(140, 64, 50))
    d.line([(x0 - 4, 91), (x0 + w + 4, 91)], fill=(232, 182, 122))
    # sign board standing on the roof edge: BROA KIOSKEN
    d.rectangle([x0 + 2, 65, x0 + w - 3, 80], fill=(74, 52, 44))
    d.rectangle([x0 + 3, 66, x0 + w - 4, 79], fill=(246, 236, 214))
    d.line([(x0 + 3, 66), (x0 + w - 4, 66)], fill=(210, 196, 170))
    d.line([(x0 + 3, 79), (x0 + w - 4, 79)], fill=(176, 160, 136))
    draw_text(sc, "BROA KIOSKEN", x0 + w // 2 - 1, 66, DIN, 11, (176, 52, 42), anchor="mt", threshold=122)
    # serving hatch
    d.rectangle([x0 + 8, 94, x0 + 44, 109], fill=(64, 44, 38))
    d.rectangle([x0 + 10, 96, x0 + 42, 108], fill=(46, 38, 46))
    d.line([(x0 + 10, 96), (x0 + 42, 96)], fill=(94, 70, 56))
    # shelves with ice cream boxes & cones
    d.rectangle([x0 + 11, 97, x0 + 41, 98], fill=(118, 84, 54))
    d.rectangle([x0 + 11, 102, x0 + 41, 103], fill=(118, 84, 54))
    for k in range(4):
        c = [(220, 96, 84), (92, 142, 190), (242, 204, 96), (124, 172, 122)][k]
        d.rectangle([x0 + 12 + k * 6, 98, x0 + 15 + k * 6, 101], fill=c)
        d.rectangle([x0 + 13 + k * 6, 99, x0 + 14 + k * 6, 100], fill=(250, 246, 236))
    for k in range(5):
        d.rectangle([x0 + 12 + k * 5, 104, x0 + 14 + k * 5, 107], fill=(228, 192, 122))
    # attendant in the hatch (head & shoulders)
    ax, ay = x0 + 19, 99
    d.polygon([(ax - 8, ay + 9), (ax - 7, ay + 5), (ax - 2, ay + 4), (ax + 3, ay + 4), (ax + 8, ay + 6), (ax + 9, ay + 9)], fill=(96, 132, 162))
    d.rectangle([ax - 1, ay + 1, ax + 1, ay + 5], fill=(198, 148, 110))
    d.ellipse([ax - 5, ay - 4, ax + 5, ay + 5], fill=(240, 192, 152))
    d.ellipse([ax - 6, ay - 6, ax + 5, ay - 1], fill=(122, 78, 48))      # hair
    d.ellipse([ax - 7, ay - 5, ax - 2, ay + 3], fill=(122, 78, 48))
    d.ellipse([ax + 1, ay - 6, ax + 7, ay + 1], fill=(150, 100, 62))      # side hair
    d.rectangle([ax - 1, ay - 1, ax, ay - 1], fill=(42, 34, 40))          # eye
    d.rectangle([ax + 2, ay - 1, ax + 3, ay - 1], fill=(42, 34, 40))
    d.rectangle([ax, ay + 2, ax + 3, ay + 2], fill=(166, 88, 78))         # smile
    d.point((ax - 3, ay + 1), fill=(232, 148, 126))
    d.point((ax + 4, ay + 1), fill=(232, 148, 126))
    # counter ledge
    d.rectangle([x0 + 6, 108, x0 + 46, 112], fill=(120, 82, 54))
    d.rectangle([x0 + 6, 108, x0 + 46, 109], fill=(216, 174, 112))
    d.line([(x0 + 6, 112), (x0 + 46, 112)], fill=(84, 58, 44))
    # hanging ice-cream sign (cone picture)
    d.rectangle([x0 + 46, 93, x0 + 62, 108], fill=(74, 52, 44))
    d.rectangle([x0 + 47, 94, x0 + 61, 107], fill=(246, 236, 214))
    d.polygon([(x0 + 52, 100), (x0 + 56, 100), (x0 + 54, 106)], fill=(198, 152, 94))
    d.line([(x0 + 53, 102), (x0 + 55, 102)], fill=(150, 110, 70))
    d.ellipse([x0 + 50, 95, x0 + 55, 100], fill=(250, 244, 230))
    d.ellipse([x0 + 54, 95, x0 + 59, 100], fill=(248, 240, 224))
    d.ellipse([x0 + 51, 93, x0 + 57, 98], fill=(252, 248, 236))
    d.point((x0 + 52, 96), fill=(232, 150, 170))
    d.point((x0 + 55, 97), fill=(232, 150, 170))
    d.line([(x0 + 51, 98), (x0 + 59, 98)], fill=(216, 160, 140))
    # narrow painted corner board left of the hatch
    d.rectangle([x0 + 1, 94, x0 + 7, 106], fill=(160, 72, 56))
    d.line([(x0 + 2, 95), (x0 + 6, 95)], fill=(214, 126, 90))
    d.line([(x0 + 2, 105), (x0 + 6, 105)], fill=(110, 46, 44))


def pebbles_and_reeds(sc):
    d = sc.d
    r = random.Random(41)
    # pebble strip bottom-left
    for _ in range(90):
        x = r.randint(0, 70)
        y = r.randint(128, 145)
        if y < 128 + (70 - x) * 0.22:
            continue
        c = r.choice([(172, 166, 152), (150, 144, 134), (198, 190, 172), (128, 122, 114), (160, 148, 130)])
        s = r.choice([1, 1, 2])
        d.rectangle([x, y, x + s, y + r.choice([0, 1])], fill=c)
        if r.random() < 0.5:
            d.point((x, y), fill=shade(c, 1.16))
    # reeds / sea grass at the corner
    for (bx, by, h) in [(4, 146, 22), (10, 147, 28), (18, 146, 18), (26, 147, 24), (36, 147, 15), (48, 148, 12)]:
        for k in range(3):
            dx = r.randint(-3, 3)
            d.line([(bx + k - 1, by), (bx + k + dx, by - h * (0.7 + 0.12 * k))],
                   fill=r.choice([(58, 92, 62), (86, 118, 70), (122, 136, 80), (48, 80, 58)]))
    # a couple of dry tufts on the apron edges
    for (bx, by) in [(80, 144), (96, 143), (150, 129), (232, 136), (316, 146)]:
        for k in range(3):
            d.line([(bx + k - 1, by), (bx + k + r.choice([-2, -1, 1, 2]), by - r.randint(2, 5))],
                   fill=r.choice([(104, 126, 74), (132, 136, 82), (86, 108, 68)]))


def build(with_oskar=True):
    sc = Sc()
    d = sc.d
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]

    # ------------------------------------------------------------------- sky
    vgrad(sc, 0, 57, [(0.0, (82, 134, 196)), (0.45, (140, 182, 218)), (0.8, (206, 222, 216)),
                      (1.0, (244, 222, 186))], step=16, noise=16)
    cloud(sc, 64, 16, 82, 24, (252, 247, 236), (200, 206, 218), seed=5)
    cloud(sc, 210, 11, 58, 16, (250, 245, 234), (204, 208, 218), seed=8, shadow_frac=0.4)
    cloud(sc, 294, 28, 54, 17, (248, 238, 224), (206, 204, 214), seed=11, shadow_frac=0.45)

    # --------------------------------------------- far shore: Gotland / Fårösund
    r = random.Random(7)
    d.rectangle([0, 50, 320, 57], fill=(92, 118, 100))
    x = -4
    while x < 324:
        h = r.uniform(3.5, 7.5)
        d.ellipse([x - 5, 50 - h, x + 5, 52], fill=(82, 112, 96))
        d.ellipse([x - 3, 50 - h, x + 2, 50 - h + 3], fill=(104, 132, 106))
        x += r.uniform(4, 8)
    # little houses across the sound
    for (hx, hw, hh, c, rc) in [(56, 10, 6, (236, 226, 206), (152, 68, 56)), (84, 8, 5, (230, 216, 194), (144, 72, 58)),
                                (176, 12, 6, (234, 224, 204), (156, 72, 58)), (198, 8, 5, (226, 214, 192), (142, 66, 56)),
                                (262, 10, 6, (236, 226, 204), (150, 68, 56)), (120, 8, 5, (232, 220, 200), (146, 70, 58))]:
        d.rectangle([hx, 50 - hh, hx + hw, 51], fill=c)
        d.polygon([(hx - 1, 50 - hh), (hx + hw // 2, 50 - hh - 4), (hx + hw + 1, 50 - hh)], fill=rc)
        d.rectangle([hx + 2, 50 - hh + 2, hx + 4, 50 - hh + 3], fill=(80, 96, 110))
    # a white church spire in Fårösund
    d.rectangle([226, 40, 233, 51], fill=(240, 234, 218))
    d.rectangle([224, 45, 235, 51], fill=(232, 226, 210))
    d.rectangle([224, 46, 235, 47], fill=(150, 74, 60))
    d.polygon([(226, 40), (229, 29), (232, 40)], fill=(92, 86, 96))
    d.line([(229, 29), (229, 24)], fill=(70, 64, 70))
    d.line([(227, 26), (231, 26)], fill=(70, 64, 70))
    d.point((229, 37), fill=(74, 90, 108))
    d.line([(0, 51), (320, 51)], fill=(64, 92, 84))

    # ------------------------------------------------------------------ water
    vgrad(sc, 52, 146, [(0.0, (206, 216, 208)), (0.10, (172, 202, 206)), (0.30, (108, 164, 182)),
                        (0.60, (66, 124, 150)), (1.0, (40, 92, 124))], step=16, noise=16)
    wmask = sc.mask(lambda dd: dd.rectangle([0, 53, 320, 111], fill=255))
    dash_texture(sc, wmask, [(228, 238, 230), (150, 188, 196), (86, 140, 160), (190, 214, 212)], 160, seed=21,
                 lmin=2, lmax=14, weights=[2, 3, 3, 2])
    # reflections of the far shore
    shore_refl = sc.mask(lambda dd: dd.rectangle([0, 53, 320, 62], fill=255))
    dash_texture(sc, shore_refl, [(96, 134, 128), (72, 110, 112), (120, 156, 150)], 70, seed=23, lmin=2, lmax=8)
    # sunlight glints on the sound
    glint = sc.mask(lambda dd: dd.polygon([(210, 58), (268, 58), (290, 104), (196, 104)], fill=255))
    dash_texture(sc, glint, [(250, 246, 232), (222, 236, 232), (176, 210, 214)], 90, seed=25, lmin=2, lmax=10)

    # ------------------------------------------------------------------ ferry
    ferry(sc)

    # ------------------------------------------------------------- quay & apron
    # stone coping along the quay edge
    d.rectangle([0, 108, 319, 113], fill=(104, 100, 98))
    for bx in range(0, 320, 16):
        c = (160, 154, 144) if (bx // 16) % 2 == 0 else (142, 136, 128)
        d.rounded_rectangle([bx + 1, 108, bx + 14, 112], radius=1, fill=c)
        d.line([(bx + 2, 108), (bx + 13, 108)], fill=(210, 202, 188))
        d.line([(bx + 1, 112), (bx + 14, 112)], fill=(84, 78, 76))
    d.line([(0, 113), (319, 113)], fill=(72, 68, 68))
    # apron ground
    vgrad(sc, 114, SH, [(0.0, (198, 184, 160)), (0.4, (182, 168, 146)), (1.0, (152, 140, 122))], step=16, noise=14)
    a = sc.arr()
    rng = np.random.default_rng(31)
    gmask = (ys >= 114)
    a[gmask & (rng.random((H, W)) < 0.07)] = (210, 196, 170)
    a[gmask & (rng.random((H, W)) < 0.05)] = (132, 120, 106)
    a[gmask & (rng.random((H, W)) < 0.025)] = (96, 88, 84)
    sc.put(a)
    # worn road strip from the ramp towards the bottom right
    road = sc.mask(lambda dd: dd.polygon([(150, 116), (180, 114), (238, 146), (176, 146)], fill=255))
    sc.fill(road, (176, 162, 140), alpha=0.55, seed=13)
    d.line([(162, 120), (206, 146)], fill=(150, 136, 118))
    d.line([(170, 118), (224, 146)], fill=(150, 136, 118))
    # manhole / patch detail
    d.ellipse([96, 126, 112, 132], fill=(150, 138, 122))
    d.arc([96, 126, 112, 132], 190, 350, fill=(194, 180, 156))
    # seagull on the quay
    d.ellipse([214, 132, 224, 135], fill=(122, 100, 104))
    d.ellipse([215, 127, 223, 133], fill=(244, 238, 226))
    d.ellipse([217, 128, 223, 132], fill=(180, 182, 188))
    d.ellipse([221, 124, 225, 128], fill=(248, 242, 230))
    d.point((222, 126), fill=(40, 34, 40))
    d.line([(225, 126), (228, 127)], fill=(238, 176, 72))
    d.line([(218, 133), (218, 136)], fill=(232, 160, 84)); d.line([(220, 133), (220, 136)], fill=(232, 160, 84))

    # gangway onto the quay
    ferry_ramp(sc)

    # ------------------------------------------------------------------- cars
    car_red(sc, 162, 126)
    camper(sc, 200, 126)
    # traffic cone behind the camper
    d.polygon([(246, 130), (249, 120), (252, 130)], fill=(224, 112, 58))
    d.rectangle([247, 123, 251, 124], fill=(244, 236, 220))
    d.rectangle([244, 130, 254, 131], fill=(150, 74, 54))

    # ------------------------------------------------------------------ kiosk
    kiosk(sc, 246, 122)

    # --------------------------------------------------- pebbles, reeds, tufts
    pebbles_and_reeds(sc)
    for (bx, by, h) in [(150, 114, 6), (178, 114, 5), (238, 115, 5)]:
        for k in range(3):
            d.line([(bx + k, by), (bx + k + 1, by - h + k)], fill=(112, 128, 76))

    # ------------------------------------------------------------------- Oskar
    if with_oskar:
        oskar_shadow(sc, 86, 139, w=26)
        oskar(sc, 86, 139, pose="stand", face="right")

    birds(sc, [(150, 26), (166, 20), (252, 20)], (240, 236, 226), size=2)

    draw_ui(sc, [("Titta på", True), ("kiosken", False)], selected="Titta på")
    return sc


if __name__ == "__main__":
    import sys
    sc = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    print(finish(sc, "06_broa.png", out))
